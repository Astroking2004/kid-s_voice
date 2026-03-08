"""
core/diarization.py - Speaker Diarization using pyannote.audio

Detects multiple speakers in an audio file to ensure only the child is speaking
(i.e., no parent whispering in the background).
"""

import os
from typing import Dict, List

from pyannote.audio import Pipeline


# ── Global pipeline instance (loaded once at startup) ──────────────────────────
_diarization_pipeline = None


def init_model():
    """
    Initialize the pyannote.audio speaker diarization pipeline.
    Call this once at application startup to avoid repeated model loading.

    NOTE: pyannote.audio models require accepting the terms on Hugging Face Hub.
    You may need to:
    1. Accept the terms at https://huggingface.co/pyannote/speaker-diarization
    2. Set your HF token via: export HF_TOKEN=<your_token>
       or pass use_auth_token parameter below.
    """
    global _diarization_pipeline
    if _diarization_pipeline is None:
        try:
            # Try loading without auth token first (for models already cached)
            _diarization_pipeline = Pipeline.from_pretrained(
                "pyannote/speaker-diarization-3.1",
                # Uncomment if you need to authenticate:
                # use_auth_token="YOUR_HF_TOKEN_HERE"
            )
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
        diarization = _diarization_pipeline(audio_path)

        # ── Extract unique speaker labels ──────────────────────────────────────
        # diarization is an Annotation object with segments and labels
        unique_speakers = set()
        for turn, _, speaker in diarization.itertracks(yield_label=True):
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
        diarization = _diarization_pipeline(audio_path)

        segments = []
        for turn, _, speaker in diarization.itertracks(yield_label=True):
            segments.append({
                'start': turn.start,
                'end': turn.end,
                'speaker': speaker
            })

        return segments

    except Exception as e:
        raise ValueError(f"Error during speaker diarization: {e}") from e
