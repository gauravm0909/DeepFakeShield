# 🛡️ Deepfake Shield (डीपफेक शील्ड)

> **Local Multi-Modal Deepfake & Synthetic Speech Verification Engine**  
> Analyzes suspicious video or audio clips, computes composite threat scores, generates Grad-CAM heatmaps, and delivers plain-language explanations in **Hindi and English**.

Built for hackathons with 100% free, CPU-optimized pretrained models and a zero-retention privacy architecture.

---

## 🛠️ Prerequisites & Installation

- **Python** 3.10+ (tested on Python 3.14)
- **Node.js** 18+ & **npm**
- Runs 100% locally on **CPU** (no GPU required; FFmpeg binary is bundled via `imageio-ffmpeg`)

### 1. Install Backend Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Install Frontend Dependencies
```bash
cd frontend
npm install
# If Windows PowerShell blocks npm.ps1, run:
npm.cmd install
```

---

## ⚡ Quick Start (One Command Each)

### 1. Start Backend Server
```bash
# Windows double-click:
run_backend.bat

# Or terminal:
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
*Backend API runs at: `http://localhost:8000` (Swagger docs at `/docs`)*

### 2. Start Frontend Dashboard
```bash
# Windows double-click:
run_frontend.bat

# Or terminal:
cd frontend
npm run dev
# Or on Windows PowerShell if scripts are restricted:
npm.cmd run dev
```
*Frontend runs at: `http://localhost:5173`*

> **Running in VS Code:** Open the root folder in VS Code, open two split terminals (`Ctrl + Shift + 5`), run the backend command in Terminal 1 and `cd frontend; npm.cmd run dev` in Terminal 2.

---

## 📂 Project Directory Structure

```
Deepfake shield/
├── backend/
│   ├── models/
│   │   └── yunet.onnx              # Pretrained YuNet face detection model
│   ├── pipeline/
│   │   ├── video_processor.py      # Frame sampling & face/lip tracking (OpenCV)
│   │   ├── audio_processor.py      # Audio extraction (ffmpeg) to 16kHz mono WAV
│   │   ├── visual_detector.py      # Pretrained ViT image classifier & Grad-CAM
│   │   ├── audio_detector.py       # Pretrained Wav2Vec2 synthetic speech detector
│   │   ├── lipsync_detector.py     # Audiovisual lip-sync correlation heuristic
│   │   ├── fusion.py               # Multimodal weighted threat scoring (0-100)
│   │   └── explanations.py         # Bilingual (Hindi/English) explanation engine
│   ├── main.py                     # FastAPI server with /analyze & zero-retention cleanup
│   ├── generate_samples.py         # Test generator for real & fake audio/video
│   ├── test_api.py                 # Automated backend test suite
│   └── requirements.txt            # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── App.jsx                 # Full forensic dashboard UI
│   │   ├── main.jsx                # React root
│   │   └── index.css               # Tailwind CSS & HUD styling
│   ├── public/samples/             # Preloaded verification sample clips
│   ├── package.json
│   └── vite.config.js
├── samples/                        # Verified sample test clips
│   ├── sample_real_audio.wav
│   ├── sample_fake_audio.wav
│   ├── sample_real_video.mp4
│   └── sample_fake_video.mp4
├── run_backend.bat                 # One-click backend launcher
├── run_frontend.bat                # One-click frontend launcher
└── README.md                       # Documentation & Pitch Script
```

---

## 🔬 System Architecture

```mermaid
flowchart TD
    A["User Uploads Video (.mp4) or Audio (.wav/.mp3/.m4a) (<= 60s)"] --> B["FastAPI /analyze"]
    B --> C1["Video Pipeline (OpenCV)"]
    B --> C2["Audio Pipeline (FFmpeg)"]
    C1 --> D1["YuNet Face & Lip ROI Detection"]
    D1 --> E1["ViT Deepfake Classifier (dima806)"]
    E1 --> F1["Grad-CAM Saliency Heatmap"]
    C2 --> E2["Wav2Vec2 Voice Spoof Detector (MelodyMachine)"]
    D1 & C2 --> E3["Lip-Sync Audio-Visual Energy Correlation"]
    E1 & E2 & E3 --> G["Multi-Modal Fusion Engine (0-100 Score & Verdict)"]
    G --> H["Bilingual Template Generator (English & Hindi)"]
    H --> I["Zero-Retention Privacy Cleanup (unlink temp files)"]
    I --> J["React Dashboard UI (Verdict Chip, Heatmap, 1930 Helpline)"]
```

---

## 📡 API Reference

### `GET /health`
Returns server status, device (`CPU`), and whether either model fell back to Demo Mode.

### `POST /analyze`
Accepts `multipart/form-data` with field `file` (`.mp4`, `.wav`, `.mp3`, `.m4a`, max **60 seconds**).

**Response JSON:**
```json
{
  "label": "Likely Fake",
  "risk_score": 82,
  "is_demo_mode": false,
  "reasons": [
    "Facial texture inconsistency and synthetic boundary blending artifacts detected around facial contours.",
    "Synthetic voice signatures detected: artificial spectral envelope and lack of natural vocal tract resonance.",
    "Lip movement does not match speech phonemes, showing audiovisual temporal desynchronization."
  ],
  "heatmap_base64": "data:image/png;base64,...",
  "language_texts": {
    "en": { "verdict_title": "...", "verdict_desc": "...", "reasons": ["..."], "what_to_do": ["..."] },
    "hi": { "verdict_title": "...", "verdict_desc": "...", "reasons": ["..."], "what_to_do": ["..."] }
  },
  "modality_scores": {
    "video": 85.4,
    "audio": 78.2,
    "lipsync": 71.0
  },
  "metadata": {
    "duration_seconds": 3.0,
    "is_pure_audio": false,
    "frames_analyzed": 12
  }
}
```

---

## ⚖️ Transparency for Judges: What is Real vs Heuristic / Fallback

| Component | Status | Details |
|---|---|---|
| **Visual Deepfake Detection** | **REAL PRETRAINED ML** | Vision Transformer (`dima806/deepfake_vs_real_image_detection`) fine-tuned for real vs fake face detection running inference on CPU. |
| **Audio Anti-Spoofing** | **REAL PRETRAINED ML** | Fine-tuned Wav2Vec2 model (`MelodyMachine/Deepfake-audio-detection-V2`) classifying synthetic speech and cloned voices. |
| **Face Detection & ROI** | **REAL PRETRAINED ONNX** | OpenCV YuNet (`yunet.onnx`) running fast ONNX inference to localize faces and isolate the mouth region. |
| **Explainability (Heatmap)** | **REAL ATTENTION GRAD-CAM** | Spatial attention map computed from ViT CLS token to image patches, overlaid with OpenCV Jet colormap. |
| **Lip-Sync Consistency** | **HEURISTIC** | Computes Pearson correlation and mean absolute error between mouth vertical gradient movement and audio RMS energy over 100ms windows. |
| **Multimodal Risk Fusion** | **RULE-BASED WEIGHTED FUSION** | Dynamically weights video (50%), audio (35%), and lip-sync (15%) when both streams exist; adapts for pure audio or silent video. |
| **Demo Mode Fallback** | **HONEST FALLBACK** | If weights or libraries fail to initialize, the app displays a prominent amber banner: `DEMO MODE, not real detection`. Real results are never faked. |
| **Privacy Protection** | **ZERO RETENTION** | Files are buffered in an isolated temporary directory and immediately deleted in a `finally` block before response completion. |

---

## 🧪 Verification Samples

Sample files can be regenerated anytime via `python backend/generate_samples.py`:
- `samples/sample_real_video.mp4` / `sample_real_audio.wav`: Natural harmonics, synchronized facial movement. **Expected Verdict: Likely Real (Score < 35)**.
- `samples/sample_fake_video.mp4` / `sample_fake_audio.wav`: High-frequency noise, robotic cadence, desynchronized lips. **Expected Verdict: Likely Fake (Score >= 65)**.

Run the test suite:
```bash
python backend/test_api.py
```

---

## 🎙️ 2-Minute Hackathon Demo Script

### [0:00 - 0:30] The Hook: The Indian Cyber Crisis
> *"Good morning judges. In India today, over ₹1,700 crores are lost annually to cyber frauds, digital arrests, and AI voice cloning scams where fraudsters impersonate loved ones in distress or officials demanding urgent UPI transfers.*  
> *When an Indian citizen receives a suspicious video or voice note, how do they know if it's real? Existing deepfake tools are heavy, expensive, cloud-dependent, and only in English.*  
> *Meet **Deepfake Shield**—a free, local CPU tool that checks video or audio clips in seconds and explains the result in simple Hindi or English with immediate cyber safety advice."*

### [0:30 - 1:00] Live Upload & Visual Heatmap
> *(Action: Drag and drop `sample_fake_video.mp4` onto the dashboard).*  
> *"Here, someone received a suspicious video call clip. Deepfake Shield limits uploads to 60 seconds and maintains zero retention—no biometric data is ever stored.*  
> *Our pipeline extracts frames with OpenCV, localizes the face with YuNet, and runs a Vision Transformer deepfake classifier directly on CPU.*  
> *Notice the result: **Likely Fake**, threat score of 82/100. And look at the explainability feature: our **Grad-CAM attention heatmap** highlights unnatural pixel blending along the facial contours and jawline."*

### [1:00 - 1:30] Audio Spoofing, Lip-Sync & Hindi Toggle
> *"Behind the scenes, we don't just inspect pixels. A fine-tuned Wav2Vec2 model scans the audio for synthetic robotic frequencies, while our lip-sync tracker compares audio volume envelope with mouth aperture.*  
> *(Action: Click the 'हिन्दी में देखें' button).*  
> *With one click, every reason and instruction switches to Hindi. The user clearly understands: 'होंठों की गति बोले जा रहे शब्दों से मेल नहीं खा रही है' (Lip movement does not match the speech)."*

### [1:30 - 2:00] Citizen Protection & Conclusion
> *"Crucially, the result card doesn't leave the citizen helpless. It features an actionable Indian Cyber Safety Protocol:*  
> *1. Never transfer money or share OTPs.*  
> *2. Call the person on their known offline phone number.*  
> *3. Direct hotline to dial **1930** or file a report at **cybercrime.gov.in**.*  
> *All running locally on CPU with zero subscription cost. Deepfake Shield empowers everyday citizens to fight deepfake fraud before they lose their life savings. Thank you!"*
