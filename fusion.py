from typing import Dict, Any

def fuse_multimodal_scores(
    video_result: Dict[str, Any],
    audio_result: Dict[str, Any],
    lipsync_result: Dict[str, Any],
    is_pure_audio: bool = False
) -> Dict[str, Any]:
    """
    Fuses video, audio, and lip-sync results into a composite risk score (0-100)
    and categorical label ('Likely Real', 'Suspicious', 'Likely Fake').
    """
    video_score = video_result.get("video_score", 0.0)
    audio_score = audio_result.get("audio_score", 0.0)
    has_audio = audio_result.get("has_audio", False)
    lipsync_applicable = lipsync_result.get("applicable", False)
    lipsync_score = lipsync_result.get("lipsync_score", 0.0)

    is_demo = video_result.get("is_demo_mode", False) or audio_result.get("is_demo_mode", False)

    if is_pure_audio:
        composite = audio_score
        weights = {"video": 0.0, "audio": 1.0, "lipsync": 0.0}
    elif not has_audio:
        composite = video_score
        weights = {"video": 1.0, "audio": 0.0, "lipsync": 0.0}
    elif lipsync_applicable:
        composite = (0.50 * video_score) + (0.35 * audio_score) + (0.15 * lipsync_score)
        weights = {"video": 0.50, "audio": 0.35, "lipsync": 0.15}
    else:
        composite = (0.60 * video_score) + (0.40 * audio_score)
        weights = {"video": 0.60, "audio": 0.40, "lipsync": 0.0}

    risk_score = int(round(max(0.0, min(100.0, composite))))

    if risk_score < 35:
        label = "Likely Real"
    elif risk_score < 65:
        label = "Suspicious"
    else:
        label = "Likely Fake"

    return {
        "label": label,
        "risk_score": risk_score,
        "is_demo_mode": is_demo,
        "modality_scores": {
            "video": round(float(video_score), 1),
            "audio": round(float(audio_score), 1),
            "lipsync": round(float(lipsync_score), 1) if lipsync_applicable else None
        },
        "weights": weights
    }
