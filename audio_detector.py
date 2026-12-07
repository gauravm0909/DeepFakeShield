import os
import numpy as np
import torch
from typing import Dict, Any

MODEL_ID = "MelodyMachine/Deepfake-audio-detection-V2"

class AudioDetector:
    def __init__(self):
        self.feature_extractor = None
        self.model = None
        self.is_demo_mode = False
        self._load_model()

    def _load_model(self):
        try:
            from transformers import AutoFeatureExtractor, AutoModelForAudioClassification
            self.feature_extractor = AutoFeatureExtractor.from_pretrained(MODEL_ID)
            self.model = AutoModelForAudioClassification.from_pretrained(MODEL_ID)
            self.model.eval()
            self.is_demo_mode = False
            print("AudioDetector: Hugging Face model loaded successfully on CPU.")
        except Exception as e:
            print(f"AudioDetector: Failed to load real model ({e}). Enabling DEMO MODE.")
            self.feature_extractor = None
            self.model = None
            self.is_demo_mode = True

    def analyze_audio(self, audio_data: np.ndarray, sr: int = 16000) -> Dict[str, Any]:
        """
        Analyzes audio array and returns audio spoof/fake probability (0-100).
        """
        if audio_data is None or len(audio_data) < 1000:
            return {
                "audio_score": 0.0,
                "fake_probability": 0.0,
                "is_demo_mode": self.is_demo_mode,
                "has_audio": False
            }

        # Check silence
        rms = np.sqrt(np.mean(audio_data ** 2))
        if rms < 1e-4:
            return {
                "audio_score": 0.0,
                "fake_probability": 0.0,
                "is_demo_mode": False,
                "has_audio": True,
                "is_silent": True
            }

        if self.is_demo_mode or self.model is None:
            # Fallback demo mode score
            fake_prob = 0.78
            return {
                "audio_score": round(fake_prob * 100, 1),
                "fake_probability": fake_prob,
                "is_demo_mode": True,
                "has_audio": True
            }

        try:
            # Chunk long audio into 4-second segments (64000 samples at 16kHz)
            chunk_len = 16000 * 4
            num_chunks = max(1, len(audio_data) // chunk_len)
            chunk_probs = []

            for i in range(min(num_chunks, 6)):  # evaluate up to 6 chunks for speed on CPU
                start = i * chunk_len
                end = min(len(audio_data), start + chunk_len)
                chunk = audio_data[start:end]
                if len(chunk) < 8000:
                    continue

                inputs = self.feature_extractor(chunk, sampling_rate=16000, return_tensors="pt", padding=True)
                with torch.no_grad():
                    outputs = self.model(**inputs)
                    probs = torch.softmax(outputs.logits, dim=-1)[0]
                    # Model config labels: {0: 'fake', 1: 'real'}
                    fake_p = float(probs[0].item())
                    chunk_probs.append(fake_p)

            if not chunk_probs:
                final_fake_p = 0.0
            else:
                # Average probability with slight emphasis on maximum detected anomaly
                final_fake_p = float(0.6 * np.mean(chunk_probs) + 0.4 * np.max(chunk_probs))

            return {
                "audio_score": round(final_fake_p * 100, 1),
                "fake_probability": final_fake_p,
                "is_demo_mode": False,
                "has_audio": True
            }
        except Exception as e:
            print(f"Error in audio analysis: {e}")
            return {
                "audio_score": 50.0,
                "fake_probability": 0.5,
                "is_demo_mode": True,
                "has_audio": True
            }
