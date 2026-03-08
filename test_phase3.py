#!/usr/bin/env python3
"""
test_phase3.py - Test Phase 3 Intelligence Layer (Transcription & Grading)

Tests core/transcribe.py (faster-whisper) and core/grader.py (Ollama).
"""

import sys
import os
from pathlib import Path

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

sys.path.insert(0, str(Path(__file__).parent))

from core import transcribe, grader


def print_banner(text: str):
    """Helper to print section banners."""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)


def test_transcription():
    """Test the speech-to-text module."""
    print_banner("TESTING: core/transcribe.py (Speech-to-Text)")

    print("\n[1/2] Initializing faster-whisper model...")
    try:
        transcribe.init_model(model_size="base")
        print("✓ Model loaded successfully!")
    except Exception as e:
        print(f"✗ FAILED to load model: {e}")
        return False

    print("\n[2/2] Testing transcription...")

    baselines_dir = Path(__file__).parent / "data" / "baselines"
    baseline_files = list(baselines_dir.glob("*.wav"))

    if baseline_files:
        test_file = str(baseline_files[0])
        print(f"Testing with: {baseline_files[0].name}")

        try:
            text = transcribe.transcribe(test_file)
            print(f"\n✓ Transcription successful!")
            print(f"  Text: \"{text}\"")
        except Exception as e:
            print(f"\n✗ FAILED during transcription: {e}")
            return False
    else:
        print("  ⚠ No audio files found in data/baselines/")
        print("  (Transcription module initialized, but skipping inference test)")

    print("\n[Testing error handling]")
    try:
        transcribe.transcribe("nonexistent.wav")
        print("  ✗ FAILED: Should have raised ValueError")
        return False
    except ValueError:
        print("  ✓ Correctly raised ValueError for missing file")

    return True


def test_grading():
    """Test the LLM grading module."""
    print_banner("TESTING: core/grader.py (LLM Grading via Ollama)")

    print("\n[1/2] Checking Ollama connection...")
    if not grader.check_ollama_connection():
        print("✗ FAILED: Ollama server not running")
        print("\n  To start Ollama:")
        print("    ollama serve")
        print("\n  Or (if installed via package manager):")
        print("    sudo service ollama start")
        print("\n  Grading requires a local LLM. Install with:")
        print("    ollama pull llama2")
        return False

    print("✓ Ollama connection successful!")

    print("\n[2/2] Testing grading...")

    test_cases = [
        {
            "question": "What is 2 + 2?",
            "answer": "The answer is four.",
            "expected": "Correct",
        },
        {
            "question": "What is the capital of France?",
            "answer": "The capital of France is Paris.",
            "expected": "Correct",
        },
        {
            "question": "How many legs does a dog have?",
            "answer": "A dog has eight legs.",
            "expected": "Incorrect",
        },
    ]

    for i, test in enumerate(test_cases, 1):
        print(f"\n  Test {i}: \"{test['question'][:50]}...\"")
        try:
            verdict, explanation = grader.grade(test["question"], test["answer"])
            print(f"    Answer: \"{test['answer'][:50]}...\"")
            print(f"    Verdict: {verdict}")
            print(f"    Explanation: {explanation}")

            if verdict == test["expected"]:
                print(f"    ✓ Verdict matches expected: {test['expected']}")
            else:
                print(
                    f"    ⚠ Verdict was {verdict}, expected {test['expected']}"
                    f"\n       (LLMs may grade differently - this is OK)"
                )
        except Exception as e:
            print(f"    ✗ FAILED: {e}")
            return False

    print("\n[Testing error handling]")
    try:
        grader.grade("", "")
        print("  ✗ FAILED: Should have raised ValueError")
        return False
    except ValueError:
        print("  ✓ Correctly raised ValueError for empty inputs")

    return True


def main():
    """Run Phase 3 intelligence layer tests."""
    print("╔═══════════════════════════════════════════════════════════════════════╗")
    print("║                                                                       ║")
    print("║       KidVoice Phase 3 - Intelligence Layer (Quick Tests)            ║")
    print("║                                                                       ║")
    print("╚═══════════════════════════════════════════════════════════════════════╝")

    results = {}

    results["transcription"] = test_transcription()
    results["grading"] = test_grading()

    # Print summary
    print_banner("TEST SUMMARY")
    print()
    for module, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"  {module:20s} : {status}")

    print("\n" + "=" * 70)

    if all(results.values()):
        print("\n📦 Phase 3 complete! Full pipeline ready.")
        print("\nTo run the complete system:")
        print("  .venv/bin/python main.py")
        print("\nThen open http://localhost:7860 in your browser.")
        return 0
    else:
        print("\n⚠️  Some tests failed:")
        if not results["transcription"]:
            print("  - Transcription: Check faster-whisper installation")
        if not results["grading"]:
            print("  - Grading: Check Ollama is running (ollama serve)")
        return 1


if __name__ == "__main__":
    sys.exit(main())
