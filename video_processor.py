import os
import cv2
import numpy as np
from typing import List, Dict, Any, Tuple

MODELS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "models"))
YUNET_PATH = os.path.join(MODELS_DIR, "yunet.onnx")

class VideoProcessor:
    def __init__(self):
        self.detector = None
        if os.path.exists(YUNET_PATH):
            try:
                # Initialize with placeholder size, dynamically updated per frame
                self.detector = cv2.FaceDetectorYN_create(YUNET_PATH, "", (320, 320), 0.6, 0.3, 5)
            except Exception as e:
                print(f"Warning: Failed to initialize YuNet face detector: {e}")

    def get_video_info(self, video_path: str) -> Dict[str, Any]:
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return {"valid": False, "duration": 0, "fps": 0, "total_frames": 0}
        
        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        cap.release()
        return {
            "valid": True,
            "duration": duration,
            "fps": fps,
            "total_frames": total_frames
        }

    def detect_face(self, frame_bgr: np.ndarray) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Detects primary face in frame. Returns (cropped_face_bgr, face_meta).
        If no face is detected, returns center crop with face_detected=False.
        """
        h, w = frame_bgr.shape[:2]
        if self.detector is not None:
            self.detector.setInputSize((w, h))
            try:
                _, faces = self.detector.detect(frame_bgr)
                if faces is not None and len(faces) > 0:
                    # Choose largest face
                    best_face = None
                    max_area = 0
                    for f in faces:
                        fx, fy, fw, fh = int(f[0]), int(f[1]), int(f[2]), int(f[3])
                        area = fw * fh
                        if area > max_area:
                            max_area = area
                            best_face = f
                    
                    if best_face is not None:
                        fx, fy, fw, fh = int(best_face[0]), int(best_face[1]), int(best_face[2]), int(best_face[3])
                        # Add 20% margin
                        pad_x = int(fw * 0.2)
                        pad_y = int(fh * 0.2)
                        x1 = max(0, fx - pad_x)
                        y1 = max(0, fy - pad_y)
                        x2 = min(w, fx + fw + pad_x)
                        y2 = min(h, fy + fh + pad_y)
                        
                        cropped = frame_bgr[y1:y2, x1:x2]
                        # Mouth bounding box estimate: lower 35% of face
                        mouth_y1 = int(y1 + 0.65 * (y2 - y1))
                        mouth_y2 = y2
                        mouth_x1 = int(x1 + 0.2 * (x2 - x1))
                        mouth_x2 = int(x2 - 0.2 * (x2 - x1))
                        mouth_crop = frame_bgr[mouth_y1:mouth_y2, mouth_x1:mouth_x2]
                        
                        return cropped, {
                            "face_detected": True,
                            "bbox": [x1, y1, x2 - x1, y2 - y1],
                            "mouth_crop": mouth_crop
                        }
            except Exception as e:
                print(f"Face detection error: {e}")

        # Fallback center crop
        min_dim = min(h, w)
        cx, cy = w // 2, h // 2
        x1 = max(0, cx - min_dim // 2)
        y1 = max(0, cy - min_dim // 2)
        cropped = frame_bgr[y1:y1 + min_dim, x1:x1 + min_dim]
        # Mouth estimate in center lower region
        mouth_crop = cropped[int(min_dim * 0.65):min_dim, int(min_dim * 0.25):int(min_dim * 0.75)]
        return cropped, {
            "face_detected": False,
            "bbox": [x1, y1, min_dim, min_dim],
            "mouth_crop": mouth_crop
        }

    def sample_frames(self, video_path: str, max_samples: int = 12) -> List[Dict[str, Any]]:
        """
        Samples up to max_samples frames evenly across the video.
        Returns list of dicts with frame, face_crop, timestamp, mouth_crop.
        """
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return []

        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if total_frames <= 0:
            cap.release()
            return []

        # Determine indices to sample
        num_samples = min(max_samples, total_frames)
        frame_indices = np.linspace(0, total_frames - 1, num_samples, dtype=int)
        
        extracted = []
        for idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(idx))
            ret, frame = cap.read()
            if not ret or frame is None:
                continue
            
            timestamp = idx / fps
            face_crop, meta = self.detect_face(frame)
            extracted.append({
                "frame_idx": int(idx),
                "timestamp": float(timestamp),
                "full_frame": frame,
                "face_crop": face_crop,
                "face_detected": meta["face_detected"],
                "bbox": meta["bbox"],
                "mouth_crop": meta["mouth_crop"]
            })

        cap.release()
        return extracted
