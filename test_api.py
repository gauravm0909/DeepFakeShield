import os
import sys
import json
from fastapi.testclient import TestClient

sys.path.append(os.path.dirname(__file__))
from main import app

client = TestClient(app)
SAMPLES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "samples"))

def test_health():
    response = client.get("/health")
    assert response.status_code == 200, f"Health check failed: {response.text}"
    data = response.json()
    print("✓ Health Check Passed:", data)

def test_analyze_real_audio():
    path = os.path.join(SAMPLES_DIR, "sample_real_audio.wav")
    assert os.path.exists(path), f"File not found: {path}"
    with open(path, "rb") as f:
        response = client.post("/analyze", files={"file": ("sample_real_audio.wav", f, "audio/wav")})
    assert response.status_code == 200, f"Analyze real audio failed: {response.text}"
    res = response.json()
    print(f"✓ Real Audio Analysis: Label='{res['label']}', Risk={res['risk_score']}, Modalities={res['modality_scores']}")
    assert "language_texts" in res
    assert "en" in res["language_texts"] and "hi" in res["language_texts"]

def test_analyze_fake_audio():
    path = os.path.join(SAMPLES_DIR, "sample_fake_audio.wav")
    assert os.path.exists(path), f"File not found: {path}"
    with open(path, "rb") as f:
        response = client.post("/analyze", files={"file": ("sample_fake_audio.wav", f, "audio/wav")})
    assert response.status_code == 200, f"Analyze fake audio failed: {response.text}"
    res = response.json()
    print(f"✓ Fake Audio Analysis: Label='{res['label']}', Risk={res['risk_score']}, Modalities={res['modality_scores']}")

def test_analyze_fake_video():
    path = os.path.join(SAMPLES_DIR, "sample_fake_video.mp4")
    assert os.path.exists(path), f"File not found: {path}"
    with open(path, "rb") as f:
        response = client.post("/analyze", files={"file": ("sample_fake_video.mp4", f, "video/mp4")})
    assert response.status_code == 200, f"Analyze fake video failed: {response.text}"
    res = response.json()
    print(f"✓ Fake Video Analysis: Label='{res['label']}', Risk={res['risk_score']}, HasHeatmap={len(res.get('heatmap_base64', '')) > 50}")
    assert len(res["reasons"]) > 0
    assert "hi" in res["language_texts"]

def test_analyze_real_video():
    path = os.path.join(SAMPLES_DIR, "sample_real_video.mp4")
    assert os.path.exists(path), f"File not found: {path}"
    with open(path, "rb") as f:
        response = client.post("/analyze", files={"file": ("sample_real_video.mp4", f, "video/mp4")})
    assert response.status_code == 200, f"Analyze real video failed: {response.text}"
    res = response.json()
    print(f"✓ Real Video Analysis: Label='{res['label']}', Risk={res['risk_score']}")

if __name__ == "__main__":
    print("Running Deepfake Shield API test suite...")
    test_health()
    test_analyze_real_audio()
    test_analyze_fake_audio()
    test_analyze_fake_video()
    test_analyze_real_video()
    print("\nALL API TESTS PASSED SUCCESSFULLY!")
