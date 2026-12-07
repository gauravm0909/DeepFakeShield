import os
import shutil
import tempfile
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

from pipeline.audio_processor import extract_or_convert_audio, load_audio_16k
from pipeline.video_processor import VideoProcessor
from pipeline.visual_detector import VisualDetector
from pipeline.audio_detector import AudioDetector
from pipeline.lipsync_detector import LipSyncDetector
from pipeline.fusion import fuse_multimodal_scores
from pipeline.explanations import generate_bilingual_explanations

app = FastAPI(
    title="Deepfake Shield API",
    description="Local CPU deepfake detection and bilingual explainability engine",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize pipeline components once at startup
video_proc = VideoProcessor()
visual_det = VisualDetector()
audio_det = AudioDetector()
lipsync_det = LipSyncDetector()

ALLOWED_EXTENSIONS = {".mp4", ".wav", ".mp3", ".m4a"}
MAX_DURATION_SECONDS = 60.0

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "visual_model_demo_mode": visual_det.is_demo_mode,
        "audio_model_demo_mode": audio_det.is_demo_mode,
        "device": "CPU"
    }

@app.post("/analyze")
async def analyze_media(file: UploadFile = File(...)):
    filename = file.filename or "media_upload"
    ext = os.path.splitext(filename)[1].lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format '{ext}'. Allowed: .mp4, .wav, .mp3, .m4a"
        )

    is_pure_audio = ext in {".wav", ".mp3", ".m4a"}

    # Create temporary directory for isolated per-request processing
    temp_dir = tempfile.mkdtemp(prefix="dfshield_")
    uploaded_filepath = os.path.join(temp_dir, f"input_{filename}")
    extracted_wav_path = os.path.join(temp_dir, "extracted_audio.wav")

    try:
        # Save uploaded file
        with open(uploaded_filepath, "wb") as f_out:
            shutil.copyfileobj(file.file, f_out)

        audio_data = None
        sr = 16000
        duration_sec = 0.0

        # Duration validation & audio extraction
        if is_pure_audio:
            conv_ok = extract_or_convert_audio(uploaded_filepath, extracted_wav_path)
            if not conv_ok:
                raise HTTPException(status_code=400, detail="Could not decode uploaded audio file.")
            audio_data, sr, duration_sec = load_audio_16k(extracted_wav_path)
            if duration_sec > MAX_DURATION_SECONDS:
                raise HTTPException(
                    status_code=400,
                    detail=f"Audio duration ({duration_sec:.1f}s) exceeds the 60-second limit."
                )
            
            sampled_frames = []
            video_res = {"video_score": 0.0, "fake_probability": 0.0, "heatmap_base64": "", "is_demo_mode": visual_det.is_demo_mode}
            audio_res = audio_det.analyze_audio(audio_data, sr)
            lipsync_res = {"applicable": False, "lipsync_score": 0.0}

        else:
            # Video pipeline
            v_info = video_proc.get_video_info(uploaded_filepath)
            if not v_info["valid"]:
                raise HTTPException(status_code=400, detail="Could not read video stream from uploaded file.")
            duration_sec = v_info["duration"]
            if duration_sec > MAX_DURATION_SECONDS:
                raise HTTPException(
                    status_code=400,
                    detail=f"Video duration ({duration_sec:.1f}s) exceeds the 60-second limit."
                )

            # Sample frames and detect faces
            sampled_frames = video_proc.sample_frames(uploaded_filepath, max_samples=12)
            video_res = visual_det.analyze_frames(sampled_frames)

            # Extract audio from video if present
            has_extracted_audio = extract_or_convert_audio(uploaded_filepath, extracted_wav_path)
            if has_extracted_audio:
                audio_data, sr, _ = load_audio_16k(extracted_wav_path)
                audio_res = audio_det.analyze_audio(audio_data, sr)
                lipsync_res = lipsync_det.evaluate_consistency(sampled_frames, audio_data, sr)
            else:
                audio_res = {"audio_score": 0.0, "fake_probability": 0.0, "has_audio": False, "is_demo_mode": False}
                lipsync_res = {"applicable": False, "lipsync_score": 0.0}

        # Multimodal fusion
        fused = fuse_multimodal_scores(
            video_result=video_res,
            audio_result=audio_res,
            lipsync_result=lipsync_res,
            is_pure_audio=is_pure_audio
        )

        # Generate bilingual explanations
        expl = generate_bilingual_explanations(
            label=fused["label"],
            risk_score=fused["risk_score"],
            video_res=video_res,
            audio_res=audio_res,
            lipsync_res=lipsync_res,
            is_pure_audio=is_pure_audio
        )

        response_payload = {
            "label": fused["label"],
            "risk_score": fused["risk_score"],
            "is_demo_mode": fused["is_demo_mode"],
            "reasons": expl["reasons"],
            "heatmap_base64": video_res.get("heatmap_base64", ""),
            "language_texts": expl["language_texts"],
            "modality_scores": fused["modality_scores"],
            "metadata": {
                "duration_seconds": round(duration_sec, 2),
                "is_pure_audio": is_pure_audio,
                "frames_analyzed": len(sampled_frames)
            }
        }
        return response_payload

    finally:
        # Zero-retention privacy cleanup: Delete all uploaded and temporary files
        try:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir, ignore_errors=True)
        except Exception as e:
            print(f"Error during privacy cleanup: {e}")
