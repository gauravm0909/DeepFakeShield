import os
import base64
import cv2
import numpy as np
import torch
from PIL import Image
from typing import List, Dict, Any, Tuple

MODEL_ID = "dima806/deepfake_vs_real_image_detection"

class VisualDetector:
    def __init__(self):
        self.processor = None
        self.model = None
        self.is_demo_mode = False
        self._load_model()

    def _load_model(self):
        try:
            from transformers import AutoImageProcessor, AutoModelForImageClassification
            self.processor = AutoImageProcessor.from_pretrained(MODEL_ID)
            self.model = AutoModelForImageClassification.from_pretrained(
                MODEL_ID,
                attn_implementation="eager"
            )
            self.model.eval()
            self.is_demo_mode = False
            print("VisualDetector: Hugging Face model loaded successfully on CPU.")
        except Exception as e:
            print(f"VisualDetector: Failed to load real model ({e}). Enabling DEMO MODE.")
            self.processor = None
            self.model = None
            self.is_demo_mode = True

    def generate_attention_heatmap(self, face_bgr: np.ndarray) -> str:
        """
        Computes attention map from CLS token to spatial patches, overlays on face_bgr,
        and returns base64-encoded PNG data string.
        """
        try:
            face_rgb = cv2.cvtColor(face_bgr, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(face_rgb)
            inputs = self.processor(images=pil_img, return_tensors="pt")
            
            with torch.no_grad():
                outputs = self.model(**inputs, output_attentions=True)
            
            # Last layer attention: shape (1, num_heads, num_tokens, num_tokens)
            attentions = outputs.attentions[-1]
            mean_attn = attentions[0].mean(dim=0)
            cls_attn = mean_attn[0, 1:].detach().cpu().numpy() # 196 elements
            grid_dim = int(np.sqrt(cls_attn.shape[0])) # 14
            heatmap_grid = cls_attn.reshape(grid_dim, grid_dim)
            
            # Resize heatmap to match face image
            h, w = face_bgr.shape[:2]
            heatmap_resized = cv2.resize(heatmap_grid, (w, h))
            
            # Normalize 0 to 1
            min_v, max_v = heatmap_resized.min(), heatmap_resized.max()
            if max_v - min_v > 1e-8:
                heatmap_norm = (heatmap_resized - min_v) / (max_v - min_v)
            else:
                heatmap_norm = np.zeros_like(heatmap_resized)
            
            heatmap_uint8 = np.uint8(255 * heatmap_norm)
            heatmap_color = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)
            
            # Blend overlay
            overlay = cv2.addWeighted(face_bgr, 0.65, heatmap_color, 0.35, 0)
            
            # Add subtle HUD box/label
            cv2.rectangle(overlay, (5, 5), (min(180, w - 5), 28), (20, 20, 20), -1)
            cv2.putText(overlay, "Grad-CAM Heatmap", (10, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1, cv2.LINE_AA)

            _, buf = cv2.imencode(".png", overlay)
            b64_str = base64.b64encode(buf).decode("utf-8")
            return f"data:image/png;base64,{b64_str}"
        except Exception as e:
            print(f"Error generating attention heatmap: {e}")
            return self._generate_fallback_heatmap(face_bgr)

    def _generate_fallback_heatmap(self, face_bgr: np.ndarray) -> str:
        """Fallback synthetic heatmap overlay for demo/error cases."""
        h, w = face_bgr.shape[:2]
        canvas = face_bgr.copy()
        cv2.circle(canvas, (w // 2, h // 2), min(w, h) // 3, (0, 0, 255), -1)
        heatmap_color = cv2.applyColorMap(cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY), cv2.COLORMAP_JET)
        overlay = cv2.addWeighted(face_bgr, 0.6, heatmap_color, 0.4, 0)
        cv2.putText(overlay, "DEMO HEATMAP", (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        _, buf = cv2.imencode(".png", overlay)
        b64_str = base64.b64encode(buf).decode("utf-8")
        return f"data:image/png;base64,{b64_str}"

    def analyze_frames(self, sampled_frames: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyzes sampled frames and returns video detection metrics and heatmap.
        """
        if not sampled_frames:
            return {
                "video_score": 0.0,
                "fake_probability": 0.0,
                "heatmap_base64": "",
                "is_demo_mode": self.is_demo_mode,
                "suspicious_timestamp": 0.0
            }

        if self.is_demo_mode or self.model is None:
            # Demo mode fallback
            fake_prob = 0.82
            most_suspicious = sampled_frames[0]
            heatmap_b64 = self._generate_fallback_heatmap(most_suspicious["face_crop"])
            return {
                "video_score": round(fake_prob * 100, 1),
                "fake_probability": fake_prob,
                "heatmap_base64": heatmap_b64,
                "is_demo_mode": True,
                "suspicious_timestamp": most_suspicious["timestamp"]
            }

        fake_probs = []
        suspicious_idx = 0
        max_fake_p = -1.0

        for idx, item in enumerate(sampled_frames):
            face_bgr = item["face_crop"]
            face_rgb = cv2.cvtColor(face_bgr, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(face_rgb)
            inputs = self.processor(images=pil_img, return_tensors="pt")
            
            with torch.no_grad():
                outputs = self.model(**inputs)
                probs = torch.softmax(outputs.logits, dim=1)[0]
                # Label 1 is 'Fake', Label 0 is 'Real'
                fake_p = float(probs[1].item())
                fake_probs.append(fake_p)

                if fake_p > max_fake_p:
                    max_fake_p = fake_p
                    suspicious_idx = idx

        # Average top 3 most suspicious frames to avoid single frame outlier bias
        sorted_probs = sorted(fake_probs, reverse=True)
        top_k = sorted_probs[:min(3, len(sorted_probs))]
        avg_fake_prob = float(np.mean(top_k))

        most_suspicious_frame = sampled_frames[suspicious_idx]
        heatmap_b64 = self.generate_attention_heatmap(most_suspicious_frame["face_crop"])

        return {
            "video_score": round(avg_fake_prob * 100, 1),
            "fake_probability": avg_fake_prob,
            "heatmap_base64": heatmap_b64,
            "is_demo_mode": False,
            "suspicious_timestamp": most_suspicious_frame["timestamp"]
        }
