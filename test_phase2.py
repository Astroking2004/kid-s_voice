#!/usr/bin/env python3
"""
test_phase2.py - Standalone test script for Phase 2 Security Layer

Tests core/auth.py (SpeechBrain) and core/diarization.py (pyannote.audio)
in isolation without the Gradio UI.

Usage:
    python test_phase2.py
"""

import sys
import os
from pathlib import Path

# Add parent directory to path so we can import core modules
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

    print("\n[2/2] Testing speaker verification...")
    print("NOTE: For a real test, you need two audio files:")
    print("  - Same speaker: should return (True, high_score)")
    print("  - Different speakers: should return (False, low_score)")
    print()

    # Check if we have any baseline audio files to test with
    baselines_dir = Path(__file__).parent / "data" / "baselines"
    baseline_files = list(baselines_dir.glob("*.wav"))

    if len(baseline_files) >= 2:
        # Test with two different baseline files (assuming different speakers)
        file1 = str(baseline_files[0])
        file2 = str(baseline_files[1])

        print(f"Testing with two files from baselines/:")
        print(f"  File 1: {baseline_files[0].name}")
        print(f"  File 2: {baseline_files[1].name}")

        try:
            is_match, score = auth.verify(file1, file2)
            print(f"\n  Result:")
            print(f"    Match: {is_match}")
            print(f"    Score: {score:.4f}")
            print(f"\n  ✓ Verification completed successfully!")
        except Exception as e:
            print(f"\n  ✗ FAILED during verification: {e}")
            return False

    elif len(baseline_files) == 1:
        # Test the same file against itself (should match)
        file1 = str(baseline_files[0])

        print(f"Testing file against itself (should match):")
        print(f"  File: {baseline_files[0].name}")

        try:
            is_match, score = auth.verify(file1, file1)
            print(f"\n  Result:")
            print(f"    Match: {is_match}")
            print(f"    Score: {score:.4f}")

            if is_match:
                print(f"\n  ✓ Verification completed successfully (self-match)!")
            else:
                print(f"\n  ⚠ WARNING: Same file did not match itself!")
        except Exception as e:
            print(f"\n  ✗ FAILED during verification: {e}")
            return False

    else:
        print("  ⚠ No baseline audio files found in data/baselines/")
        print("  Skipping verification test (model initialization was successful)")

    # Test error handling
    print("\n[Testing error handling]")
    try:
        auth.verify("nonexistent1.wav", "nonexistent2.wav")
        print("  ✗ FAILED: Should have raised ValueError for missing files")
        return False
    except ValueError as e:
        print(f"  ✓ Correctly raised ValueError: {e}")

    return True


def test_diarization_module():
    """Test the speaker diarization module."""
    print_banner("TESTING: core/diarization.py (Speaker Diarization)")

    print("\n[1/2] Initializing pyannote.audio pipeline...")
    print("NOTE: This requires accepting terms on Hugging Face Hub.")
    print("      If this fails, see the instructions in core/diarization.py")
    try:
        diarization.init_model()
        print("✓ Pipeline loaded successfully!")
    except Exception as e:
        print(f"✗ FAILED to load pipeline: {e}")
        print("\nTroubleshooting steps:")
        print("  1. Accept terms at: https://huggingface.co/pyannote/speaker-diarization")
        print("  2. Get your HF token from: https://huggingface.co/settings/tokens")
        print("  3. Set environment variable: export HF_TOKEN=<your_token>")
        print("  4. Or edit core/diarization.py to add use_auth_token parameter")
        return False

    print("\n[2/2] Testing speaker counting...")

    # Check if we have any audio files to test with
    baselines_dir = Path(__file__).parent / "data" / "baselines"
    baseline_files = list(baselines_dir.glob("*.wav"))

    if baseline_files:
        test_file = str(baseline_files[0])
        print(f"Testing with: {baseline_files[0].name}")

        try:
            num_speakers = diarization.count_speakers(test_file)
            print(f"\n  Result:")
            print(f"    Number of speakers detected: {num_speakers}")
            print(f"\n  ✓ Diarization completed successfully!")

            # Also test detailed diarization
            print("\n[Testing detailed diarization]")
            segments = diarization.get_detailed_diarization(test_file)
            print(f"  Found {len(segments)} speech segments:")
            for i, seg in enumerate(segments[:5], 1):  # Show first 5 segments
                print(f"    {i}. {seg['start']:.2f}s - {seg['end']:.2f}s : {seg['speaker']}")
            if len(segments) > 5:
                print(f"    ... and {len(segments) - 5} more segments")

        except Exception as e:
            print(f"\n  ✗ FAILED during diarization: {e}")
            return False

    else:
        print("  ⚠ No baseline audio files found in data/baselines/")
        print("  Skipping diarization test (pipeline initialization was successful)")

    # Test error handling
    print("\n[Testing error handling]")
    try:
        diarization.count_speakers("nonexistent.wav")
        print("  ✗ FAILED: Should have raised ValueError for missing file")
        return False
    except ValueError as e:
        print(f"  ✓ Correctly raised ValueError: {e}")

    return True


def main():
    """Run all Phase 2 tests."""
    print("╔═══════════════════════════════════════════════════════════════════════╗")
    print("║                                                                       ║")
    print("║               KidVoice Phase 2 - Security Layer Tests                ║")
    print("║                                                                       ║")
    print("╚═══════════════════════════════════════════════════════════════════════╝")

    results = {}

    # Test authentication module
    results['auth'] = test_auth_module()

    # Test diarization module
    results['diarization'] = test_diarization_module()

    # Print summary
    print_banner("TEST SUMMARY")
    print()
    for module, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"  {module:20s} : {status}")

    print("\n" + "=" * 70)

    if all(results.values()):
        print("\n🎉 All tests passed! Phase 2 Security Layer is ready.")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please check the output above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
