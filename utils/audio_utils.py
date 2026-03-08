"""
audio_utils.py - Audio format conversion helpers.
Phase 1: stubs only. Full implementation in later phases using librosa + soundfile.
"""

def convert_to_wav(input_path: str, output_path: str, target_sr: int = 16000) -> str:
    """
    Convert any audio file to a 16 kHz mono WAV suitable for the pipeline.

    Args:
        input_path:  Source audio file path.
        output_path: Destination .wav file path.
        target_sr:   Target sample rate (default 16000 Hz).

    Returns:
        output_path on success.
    """
    raise NotImplementedError("Phase 2+: audio_utils.py not yet implemented.")
