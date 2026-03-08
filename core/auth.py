"""
core/auth.py - Speaker Verification using SpeechBrain ECAPA-TDNN

Provides voice biometric authentication by comparing a baseline voice profile
against an answer recording to determine if they are the same speaker.
"""

import os
from typing import Tuple

import torch
import soundfile as sf
import numpy as np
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
            # pymodule_file="" to skip fetching custom.py (doesn't exist for this model)
            _verification_model = SpeakerRecognition.from_hparams(
                source="speechbrain/spkrec-ecapa-voxceleb",
                savedir="pretrained_models/spkrec-ecapa-voxceleb",
                pymodule_file="",  # Skip custom.py (model doesn't have one)
                run_opts={"device": "cpu"},  # Force CPU to avoid CUDA issues
            )
            print("[auth.py] SpeechBrain ECAPA-TDNN model loaded successfully.")
        except Exception as e:
            print(f"[auth.py] ERROR loading SpeechBrain model: {e}")
            raise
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
        # ── Load and validate audio files using soundfile (avoids torchcodec issues) ──
        signal1, sr1 = sf.read(baseline_path, dtype='float32')
        signal2, sr2 = sf.read(answer_path, dtype='float32')
        
        # Convert to torch tensors and ensure correct shape [channels, samples]
        if signal1.ndim == 1:
            signal1 = signal1.reshape(1, -1)
        else:
            signal1 = signal1.T  # soundfile returns [samples, channels], we need [channels, samples]
            
        if signal2.ndim == 1:
            signal2 = signal2.reshape(1, -1)
        else:
            signal2 = signal2.T
        
        signal1 = torch.from_numpy(signal1)
        signal2 = torch.from_numpy(signal2)

        if signal1.shape[1] == 0:
            raise ValueError(f"Baseline audio is empty: {baseline_path}")
        if signal2.shape[1] == 0:
            raise ValueError(f"Answer audio is empty: {answer_path}")

        # ── Compute similarity score ───────────────────────────────────────────
        # Instead of verify_files (which uses torchaudio internally),
        # compute embeddings directly using our pre-loaded audio
        
        # Encode both audio files to get embeddings
        # embeddings shape: [1, embedding_dim]
        embedding1 = _verification_model.encode_batch(signal1)
        embedding2 = _verification_model.encode_batch(signal2)
        
        # Compute cosine similarity between embeddings
        # Normalize embeddings and compute dot product
        embedding1_norm = torch.nn.functional.normalize(embedding1, dim=-1)
        embedding2_norm = torch.nn.functional.normalize(embedding2, dim=-1)
        
        # Cosine similarity is the dot product of normalized vectors
        similarity = torch.sum(embedding1_norm * embedding2_norm, dim=-1)
        score = similarity.item()
        
        # Threshold for speaker verification (typically around 0.25-0.30)
        # Higher score = more similar (range: -1 to 1)
        threshold = 0.25
        is_match = score > threshold

        return is_match, float(score)

    except Exception as e:
        raise ValueError(f"Error during speaker verification: {e}") from e
