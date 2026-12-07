import os
import cv2
import numpy as np
import soundfile as sf
import subprocess
import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
SAMPLES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "samples"))
os.makedirs(SAMPLES_DIR, exist_ok=True)

def generate_samples():
    print("Generating sample media files...")
    sr = 16000
    duration = 3.0
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)

    # 1. Real-sounding audio (natural harmonic frequencies with smooth AM envelope)
    f0 = 140.0
    audio_real = (
        0.5 * np.sin(2 * np.pi * f0 * t) +
        0.25 * np.sin(2 * np.pi * (2 * f0) * t) +
        0.15 * np.sin(2 * np.pi * (3 * f0) * t) +
        0.1 * np.sin(2 * np.pi * (4 * f0) * t)
    )
    # Natural cadence envelope
    envelope = 0.5 * (1.0 + np.sin(2 * np.pi * 1.5 * t))
    audio_real = (audio_real * envelope * 0.7).astype(np.float32)
    real_wav_path = os.path.join(SAMPLES_DIR, "sample_real_audio.wav")
    sf.write(real_wav_path, audio_real, sr)
    print("Created:", real_wav_path)

    # 2. Fake / robotic synthetic speech (harsh square wave harmonics, sudden pitch shifts, robotic buzz)
    f_fake = 180.0 + 80.0 * np.sign(np.sin(2 * np.pi * 4.0 * t))
    phase = 2 * np.pi * np.cumsum(f_fake) / sr
    audio_fake = 0.4 * np.sign(np.sin(phase)) + 0.2 * np.sin(2 * phase) + 0.15 * np.random.normal(0, 0.1, len(t))
    audio_fake = np.clip(audio_fake, -0.9, 0.9).astype(np.float32)
    fake_wav_path = os.path.join(SAMPLES_DIR, "sample_fake_audio.wav")
    sf.write(fake_wav_path, audio_fake, sr)
    print("Created:", fake_wav_path)

    # 3. Create Sample Real Video (.mp4)
    # Simple clean rendering of a face with natural movement
    fps = 25
    num_frames = int(duration * fps)
    temp_real_video = os.path.join(SAMPLES_DIR, "temp_real.avi")
    fourcc = cv2.VideoWriter_fourcc(*'MJPG')
    out = cv2.VideoWriter(temp_real_video, fourcc, fps, (320, 320))

    for i in range(num_frames):
        frame = np.ones((320, 320, 3), dtype=np.uint8) * 230
        # Face contour
        cv2.ellipse(frame, (160, 160), (70, 90), 0, 0, 360, (200, 180, 160), -1)
        # Eyes
        blink = 1.0 if (i % 30) > 4 else 0.2
        cv2.ellipse(frame, (135, 135), (12, int(8 * blink)), 0, 0, 360, (40, 30, 20), -1)
        cv2.ellipse(frame, (185, 135), (12, int(8 * blink)), 0, 0, 360, (40, 30, 20), -1)
        # Mouth moving smoothly in sync
        mouth_open = int(6 + 10 * np.abs(np.sin(2 * np.pi * 1.5 * (i / fps))))
        cv2.ellipse(frame, (160, 205), (20, mouth_open), 0, 0, 360, (60, 40, 140), -1)
        out.write(frame)
    out.release()

    # Mux with real audio into mp4
    real_mp4_path = os.path.join(SAMPLES_DIR, "sample_real_video.mp4")
    cmd_mux_real = [
        FFMPEG, "-y",
        "-i", temp_real_video,
        "-i", real_wav_path,
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-shortest",
        real_mp4_path
    ]
    subprocess.run(cmd_mux_real, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if os.path.exists(temp_real_video):
        os.remove(temp_real_video)
    print("Created:", real_mp4_path)

    # 4. Create Sample Fake Video (.mp4) with warping artifacts and desynced mouth
    temp_fake_video = os.path.join(SAMPLES_DIR, "temp_fake.avi")
    out = cv2.VideoWriter(temp_fake_video, fourcc, fps, (320, 320))

    for i in range(num_frames):
        frame = np.ones((320, 320, 3), dtype=np.uint8) * 230
        # Face with unnatural border blurring and jitter
        jitter_x = int(np.random.randint(-4, 5))
        jitter_y = int(np.random.randint(-4, 5))
        cv2.ellipse(frame, (160 + jitter_x, 160 + jitter_y), (70, 90), 0, 0, 360, (180, 160, 210), -1)
        # Mismatched asymmetric eyes
        cv2.ellipse(frame, (135 + jitter_x, 135), (14, 5), 15, 0, 360, (20, 20, 20), -1)
        cv2.ellipse(frame, (185, 135 + jitter_y), (10, 10), -10, 0, 360, (20, 20, 20), -1)
        # Desynced rapid jitter mouth
        mouth_jitter = int(np.random.randint(2, 22))
        cv2.rectangle(frame, (140, 195), (180, 195 + mouth_jitter), (30, 20, 100), -1)
        # Add high frequency synthetic noise overlay in face region
        noise = np.random.randint(0, 50, (100, 100, 3), dtype=np.uint8)
        frame[110:210, 110:210] = cv2.add(frame[110:210, 110:210], noise)
        out.write(frame)
    out.release()

    fake_mp4_path = os.path.join(SAMPLES_DIR, "sample_fake_video.mp4")
    cmd_mux_fake = [
        FFMPEG, "-y",
        "-i", temp_fake_video,
        "-i", fake_wav_path,
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-shortest",
        fake_mp4_path
    ]
    subprocess.run(cmd_mux_fake, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if os.path.exists(temp_fake_video):
        os.remove(temp_fake_video)
    print("Created:", fake_mp4_path)
    print("All sample files generated successfully!")

if __name__ == "__main__":
    generate_samples()
