"""
core/transcribe.py - Speech-to-Text using faster-whisper

Transcribes audio files to text using OpenAI's Whisper model (local inference).
"""

import os
from typing import Optional
from faster_whisper import WhisperModel


# ── Global model instance (loaded once at startup) ─────────────────────────────
_transcribe_model = None


def init_model(model_size: str = "base"):
    """
    Initialize the faster-whisper model for speech-to-text.
    
    Args:
        model_size: Size of model to load. Options: tiny, base, small, medium, large.
                    Larger = better accuracy but slower.
                    Default: base (good balance of speed/accuracy)
    """
    global _transcribe_model
    if _transcribe_model is None:
        try:
            # Run on CPU by default (device="cpu")
            # For GPU: device="cuda", compute_type="float16"
            _transcribe_model = WhisperModel(
                model_size,
                device="cpu",
                compute_type="int8",  # Use int8 quantization for faster inference on CPU
            )
            print(f"[transcribe.py] Faster-Whisper {model_size} model loaded successfully.")
        except Exception as e:
            print(f"[transcribe.py] ERROR loading faster-whisper model: {e}")
            raise


def transcribe(audio_path: str) -> str:
    """
    Transcribe an audio file to text using faster-whisper.

    Args:
        audio_path: Path to the .wav file to transcribe.

    Returns:
        Transcribed text as a string (just the text, no metadata).

    Raises:
        ValueError: If audio file doesn't exist or transcription fails.
        RuntimeError: If model hasn't been initialized.
    """
    global _transcribe_model

    # ── Pre-flight checks ──────────────────────────────────────────────────────
    if _transcribe_model is None:
        raise RuntimeError(
            "Whisper model not initialized. Call init_model() first."
        )

    if not os.path.exists(audio_path):
        raise ValueError(f"Audio file not found: {audio_path}")

    try:
        # ── Transcribe audio ───────────────────────────────────────────────────
        segments, info = _transcribe_model.transcribe(
            audio_path,
            language="en",  # Specify English to improve accuracy
            beam_size=5,     # Beam search width (higher = slower but more accurate)
        )

        # ── Collect all text segments ──────────────────────────────────────────
        full_text = " ".join(segment.text.strip() for segment in segments)

        if not full_text or full_text.isspace():
            raise ValueError(f"No speech detected in audio: {audio_path}")

        return full_text.strip()

    except Exception as e:
        raise ValueError(f"Error during transcription: {e}") from e
