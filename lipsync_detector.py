import cv2
import numpy as np
from typing import List, Dict, Any

class LipSyncDetector:
    def __init__(self):
        pass

    def evaluate_consistency(self, sampled_frames: List[Dict[str, Any]], audio_data: np.ndarray, sr: int = 16000) -> Dict[str, Any]:
        """
        Computes audiovisual lip-sync discrepancy score (0-100).
        Higher score = greater inconsistency/anomaly.
        """
        if not sampled_frames or audio_data is None or len(audio_data) < 1000:
            return {
                "applicable": False,
                "lipsync_score": 0.0,
                "discrepancy": 0.0,
                "reason": "Missing video frames or audio track"
            }

        valid_frames = [f for f in sampled_frames if f.get("face_detected") and f.get("mouth_crop") is not None]
        if len(valid_frames) < 3:
            return {
                "applicable": False,
                "lipsync_score": 0.0,
                "discrepancy": 0.0,
                "reason": "Insufficient clear face detections for lip sync tracking"
            }

        mouth_energies = []
        audio_energies = []
        half_win = int(sr * 0.1) # 100ms window

        for f in valid_frames:
            ts = f["timestamp"]
            mouth_img = f["mouth_crop"]
            
            # Mouth vertical gradient variance (indicates lip movement/aperture)
            if mouth_img is not None and mouth_img.size > 0:
                gray = cv2.cvtColor(mouth_img, cv2.COLOR_BGR2GRAY)
                sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
                m_energy = float(np.var(sobely))
            else:
                m_energy = 0.0
            mouth_energies.append(m_energy)

            # Audio RMS in corresponding window
            center_idx = int(ts * sr)
            start_idx = max(0, center_idx - half_win)
            end_idx = min(len(audio_data), center_idx + half_win)
            if end_idx > start_idx:
                chunk = audio_data[start_idx:end_idx]
                a_rms = float(np.sqrt(np.mean(chunk ** 2)))
            else:
                a_rms = 0.0
            audio_energies.append(a_rms)

        mouth_arr = np.array(mouth_energies, dtype=np.float32)
        audio_arr = np.array(audio_energies, dtype=np.float32)

        # Normalize arrays to [0, 1]
        m_norm = (mouth_arr - mouth_arr.min()) / (mouth_arr.max() - mouth_arr.min() + 1e-6)
        a_norm = (audio_arr - audio_arr.min()) / (audio_arr.max() - audio_arr.min() + 1e-6)

        # Discrepancy metric: mean absolute error between normalized mouth movement and audio envelope
        mae = float(np.mean(np.abs(m_norm - a_norm)))
        
        # Pearson correlation
        if np.std(m_norm) > 1e-5 and np.std(a_norm) > 1e-5:
            corr = float(np.corrcoef(m_norm, a_norm)[0, 1])
        else:
            corr = 0.0

        # High MAE and low correlation -> higher fake/inconsistency score
        # In natural speech, correlation is positive (~0.4 - 0.9)
        # In desynced or deepfaked speech, correlation drops or is negative
        anomaly_score = (mae * 0.6 + max(0.0, (1.0 - corr) / 2.0) * 0.4) * 100.0
        anomaly_score = float(np.clip(anomaly_score, 0.0, 100.0))

        return {
            "applicable": True,
            "lipsync_score": round(anomaly_score, 1),
            "discrepancy": round(mae, 3),
            "correlation": round(corr, 3),
            "high_mismatch": anomaly_score > 60.0
        }
