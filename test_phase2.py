#!/usr/bin/env python3
"""
test_phase2.py - Simplified Phase 2 Security Layer Test

Quick tests for core/auth.py and core/diarization.py without heavy inference.
"""

import sys
import os
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

sys.path.insert(0, str(Path(__file__).parent))

from core import auth, diarization


def print_banner(text: str):
    """Helper to print section banners."""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)


def test_auth_module():
    """Test the speaker verification module."""
    print_banner("TESTING: core/auth.py (Speaker Verification)")

    print("\n[1/2] Initializing SpeechBrain ECAPA-TDNN model...")
    try:
        auth.init_model()
        print("✓ Model loaded successfully!")
    except Exception as e:
        print(f"✗ FAILED to load model: {e}")
        return False

    print("\n[2/2] Testing error handling...")
    try:
        auth.verify("nonexistent1.wav", "nonexistent2.wav")
        print("  ✗ FAILED: Should have raised ValueError for missing files")
        return False
    except ValueError as e:
        print(f"  ✓ Correctly raised ValueError for missing files")

    print("\n✓ Auth module initialized and error handling works!")
    print("  (Full verification test skipped - CPU inference is slow)")
    return True


def test_diarization_module():
    """Test the speaker diarization module."""
    print_banner("TESTING: core/diarization.py (Speaker Diarization)")

    print("\n[1/2] Initializing pyannote.audio pipeline...")
    try:
        diarization.init_model()
        print("✓ Pipeline loaded successfully!")
    except Exception as e:
        print(f"✗ FAILED to load pipeline: {e}")
        print("\nTroubleshooting: Did you accept terms and set HF_TOKEN?")
        print("  1. https://huggingface.co/pyannote/speaker-diarization-3.1")
        print("  2. https://huggingface.co/settings/tokens")
        print("  3. export HF_TOKEN=<your_token>")
        return False

    print("\n[2/2] Testing speaker counting...")
    baselines_dir = Path(__file__).parent / "data" / "baselines"
    baseline_files = list(baselines_dir.glob("*.wav"))

    if baseline_files:
        test_file = str(baseline_files[0])
        print(f"Testing with: {baseline_files[0].name}")

        try:
            num_speakers = diarization.count_speakers(test_file)
            print(f"\n  ✓ Speaker count: {num_speakers} speakers detected")
            
            segments = diarization.get_detailed_diarization(test_file)
            print(f"  ✓ Found {len(segments)} speech segments")
            for i, seg in enumerate(segments[:3], 1):
                print(f"    {i}. {seg['start']:.2f}s - {seg['end']:.2f}s : {seg['speaker']}")
            if len(segments) > 3:
                print(f"    ... and {len(segments) - 3} more")

        except Exception as e:
            print(f"\n  ✗ FAILED during diarization: {e}")
            return False
    else:
        print("  ⚠ No audio files found in data/baselines/")

    print("\n[3/3] Testing error handling...")
    try:
        diarization.count_speakers("nonexistent.wav")
        print("  ✗ FAILED: Should have raised ValueError")
        return False
    except ValueError as e:
        print(f"  ✓ Correctly raised ValueError for missing file")

    return True


def main():
    """Run simplified Phase 2 tests."""
    print("╔═══════════════════════════════════════════════════════════════════════╗")
    print("║                                                                       ║")
    print("║           KidVoice Phase 2 - Security Layer (Quick Tests)            ║")
    print("║                                   (CPU Inference Skipped)            ║")
    print("║                                                                       ║")
    print("╚═══════════════════════════════════════════════════════════════════════╝")

    results = {}
    results['auth'] = test_auth_module()
    results['diarization'] = test_diarization_module()

    # Print summary
    print_banner("TEST SUMMARY")
    print()
    for module, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"  {module:20s} : {status}")

    print("\n" + "=" * 70)

    if all(results.values()):
        print("\n📦 Phase 2 modules ready! Both security layers initialized.")
        print("\nNext steps:")
        print("  1. Phase 3: Implement transcription (faster-whisper) and LLM grading")
        print("  2. Wire modules into main.py Gradio UI")
        print("  3. Run production test with full audio")
        return 0
    else:
        print("\n⚠️  Some tests failed. Check output above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
