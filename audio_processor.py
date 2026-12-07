import os
import subprocess
import numpy as np
import soundfile as sf
import imageio_ffmpeg

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

def extract_or_convert_audio(input_path: str, output_wav_path: str) -> bool:
    """
    Extracts or converts audio from input_path to 16kHz mono WAV.
    Returns True if audio exists and was extracted, False otherwise.
    """
    try:
        cmd = [
            FFMPEG_EXE,
            "-y",
            "-i", input_path,
            "-vn",
            "-acodec", "pcm_s16le",
            "-ar", "16000",
            "-ac", "1",
            output_wav_path
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        if res.returncode == 0 and os.path.exists(output_wav_path) and os.path.getsize(output_wav_path) > 100:
            return True
        return False
    except Exception as e:
        print(f"Error extracting audio: {e}")
        return False

def load_audio_16k(wav_path: str):
    """
    Loads a WAV file as a float32 numpy array normalized between -1.0 and 1.0.
    Returns (audio_array, sample_rate, duration_sec).
    """
    data, sr = sf.read(wav_path, dtype='float32')
    if len(data.shape) > 1:
        data = np.mean(data, axis=1)
    duration_sec = len(data) / float(sr)
    return data, sr, duration_sec
