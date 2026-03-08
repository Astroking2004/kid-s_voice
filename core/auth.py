"""
core/auth.py - Speaker Verification using SpeechBrain ECAPA-TDNN

Provides voice biometric authentication by comparing a baseline voice profile
against an answer recording to determine if they are the same speaker.
"""

import os
from typing import Tuple

import torch
import torchaudio
from speechbrain.inference.speaker import SpeakerRecognition


# ── Global model instance (loaded once at startup) ─────────────────────────────
# Set to None initially; will be loaded by init_model()
_verification_model = None


def init_model():
    """
    Initialize the SpeechBrain ECAPA-TDNN speaker recognition model.
    Call this once at application startup to avoid repeated model loading.
    """
    global _verification_model
    if _verification_model is None:
        try:
            _verification_model = SpeakerRecognition.from_hparams(
                source="speechbrain/spkrec-ecapa-voxceleb",
                savedir="pretrained_models/spkrec-ecapa-voxceleb",
            )
            print("[auth.py] SpeechBrain ECAPA-TDNN model loaded successfully.")
        except Exception as e:
            print(f"[auth.py] ERROR loading SpeechBrain model: {e}")
            raise


def verify(baseline_path: str, answer_path: str) -> Tuple[bool, float]:
    """
    Compare two audio files and return a speaker match result.

    Args:
        baseline_path: Path to the enrolled baseline .wav file.
        answer_path:   Path to the answer .wav file to verify.

    Returns:
        Tuple of (is_match: bool, confidence_score: float)
        - is_match: True if the voices match (same speaker), False otherwise.
        - confidence_score: Similarity score (higher = more similar).
                            Typically ranges from -1 to 1 for cosine similarity.

    Raises:
        ValueError: If either audio file doesn't exist or is invalid.
        RuntimeError: If model hasn't been initialized.
    """
    global _verification_model

    # ── Pre-flight checks ──────────────────────────────────────────────────────
    if _verification_model is None:
        raise RuntimeError(
            "SpeechBrain model not initialized. Call init_model() first."
        )

    if not os.path.exists(baseline_path):
        raise ValueError(f"Baseline audio file not found: {baseline_path}")

    if not os.path.exists(answer_path):
        raise ValueError(f"Answer audio file not found: {answer_path}")

    try:
        # ── Load and validate audio files ──────────────────────────────────────
        # SpeechBrain models expect audio as tensors
        signal1, sr1 = torchaudio.load(baseline_path)
        signal2, sr2 = torchaudio.load(answer_path)

        if signal1.shape[1] == 0:
            raise ValueError(f"Baseline audio is empty: {baseline_path}")
        if signal2.shape[1] == 0:
            raise ValueError(f"Answer audio is empty: {answer_path}")

        # ── Compute similarity score ───────────────────────────────────────────
        # verify_files returns a score (higher = more similar)
        score, prediction = _verification_model.verify_files(
            baseline_path, answer_path
        )

        # Convert torch tensor to Python float
        if isinstance(score, torch.Tensor):
            score = score.item()
        if isinstance(prediction, torch.Tensor):
            prediction = prediction.item()

        # prediction is typically 1 (match) or 0 (no match)
        is_match = bool(prediction)

        return is_match, float(score)

    except Exception as e:
        raise ValueError(f"Error during speaker verification: {e}") from e
