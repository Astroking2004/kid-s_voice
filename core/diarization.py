"""
core/diarization.py - Speaker Diarization using pyannote.audio

Detects multiple speakers in an audio file to ensure only the child is speaking
(i.e., no parent whispering in the background).
"""

import os
from pathlib import Path
from typing import Dict, List

from pyannote.audio import Pipeline

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / ".env"
    load_dotenv(dotenv_path=env_path)
except ImportError:
    pass  # dotenv not installed, will use system environment variables


# ── Global pipeline instance (loaded once at startup) ──────────────────────────
_diarization_pipeline = None


def init_model():
    """
    Initialize the pyannote.audio speaker diarization pipeline.
    Call this once at application startup to avoid repeated model loading.

    NOTE: pyannote.audio models require accepting the terms on Hugging Face Hub.
    You may need to:
    1. Accept the terms at https://huggingface.co/pyannote/speaker-diarization-3.1
    2. Set your HF token via: export HF_TOKEN=<your_token>
       or pass token parameter below.
    """
    global _diarization_pipeline
    if _diarization_pipeline is None:
        try:
            import os
            token = os.environ.get("HF_TOKEN", None)
            
            # Try loading with token if available
            # Note: We're using pyannote 3.1 which has issues with torchcodec
            # The pipeline will fall back to torchaudio/soundfile for audio loading
            _diarization_pipeline = Pipeline.from_pretrained(
                "pyannote/speaker-diarization-3.1",
                token=token  # Updated from use_auth_token to token
            )
            
            # Patch the audio loading to use torchaudio instead of torchcodec
            # This avoids the AudioDecoder error
            try:
                from pyannote.audio.core.io import Audio as AudioIO
                # Force use of torchaudio backend
                _diarization_pipeline._audio = AudioIO(mono="downmix", sample_rate=16000)
            except Exception as audio_patch_error:
                print(f"[diarization.py] Warning: Could not patch audio loader: {audio_patch_error}")
            
            print("[diarization.py] pyannote.audio pipeline loaded successfully.")
        except Exception as e:
            print(f"[diarization.py] ERROR loading pyannote pipeline: {e}")
            print("[diarization.py] Hint: You may need to accept terms on Hugging Face Hub")
            print("[diarization.py] and set HF_TOKEN environment variable.")
            raise


def count_speakers(audio_path: str) -> int:
    """
    Detect the number of distinct speakers in an audio file.

    Args:
        audio_path: Path to the .wav file to analyse.

    Returns:
        Number of distinct speakers detected (int).

    Raises:
        ValueError: If audio file doesn't exist or is invalid.
        RuntimeError: If pipeline hasn't been initialized.
    """
    global _diarization_pipeline

    # ── Pre-flight checks ──────────────────────────────────────────────────────
    if _diarization_pipeline is None:
        raise RuntimeError(
            "Diarization pipeline not initialized. Call init_model() first."
        )

    if not os.path.exists(audio_path):
        raise ValueError(f"Audio file not found: {audio_path}")

    try:
        # ── Run diarization ────────────────────────────────────────────────────
        # Use a dict input to bypass torchcodec audio loading issues
        import soundfile as sf
        import torch
        
        # Load audio using soundfile to avoid torchcodec
        waveform, sample_rate = sf.read(audio_path, dtype='float32')
        
        # Convert to torch tensor with shape [channels, samples]
        if waveform.ndim == 1:
            waveform = waveform.reshape(1, -1)
        else:
            waveform = waveform.T
        
        waveform = torch.from_numpy(waveform)
        
        # Create audio dict for pyannote
        audio = {
            "waveform": waveform,
            "sample_rate": sample_rate
        }
        
        diarization = _diarization_pipeline(audio)

        # ── Extract unique speaker labels ──────────────────────────────────────
        # Get the actual Annotation object
        annotation = diarization.speaker_diarization
        
        unique_speakers = set()
        for turn, _, speaker in annotation.itertracks(yield_label=True):
            unique_speakers.add(speaker)

        num_speakers = len(unique_speakers)
        return num_speakers

    except Exception as e:
        raise ValueError(f"Error during speaker diarization: {e}") from e


def get_detailed_diarization(audio_path: str) -> List[Dict[str, any]]:
    """
    Get detailed speaker diarization results with timestamps.

    Args:
        audio_path: Path to the .wav file to analyse.

    Returns:
        List of dicts with keys: 'start', 'end', 'speaker'
        Example: [
            {'start': 0.5, 'end': 2.3, 'speaker': 'SPEAKER_00'},
            {'start': 2.5, 'end': 4.1, 'speaker': 'SPEAKER_01'},
        ]

    Raises:
        ValueError: If audio file doesn't exist or is invalid.
        RuntimeError: If pipeline hasn't been initialized.
    """
    global _diarization_pipeline

    if _diarization_pipeline is None:
        raise RuntimeError(
            "Diarization pipeline not initialized. Call init_model() first."
        )

    if not os.path.exists(audio_path):
        raise ValueError(f"Audio file not found: {audio_path}")

    try:
        # Use soundfile to load audio and pass as dict to avoid torchcodec
        import soundfile as sf
        import torch
        
        waveform, sample_rate = sf.read(audio_path, dtype='float32')
        
        if waveform.ndim == 1:
            waveform = waveform.reshape(1, -1)
        else:
            waveform = waveform.T
        
        waveform = torch.from_numpy(waveform)
        
        audio = {
            "waveform": waveform,
            "sample_rate": sample_rate
        }
        
        result = _diarization_pipeline(audio)
        annotation = result.speaker_diarization

        segments = []
        for turn, _, speaker in annotation.itertracks(yield_label=True):
            segments.append({
                'start': turn.start,
                'end': turn.end,
                'speaker': speaker
            })

        return segments

    except Exception as e:
        raise ValueError(f"Error during speaker diarization: {e}") from e
