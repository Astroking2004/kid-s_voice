"""
main.py - KidVoice Gradio UI
Phases 1-4: Full pipeline integration for voice authentication, verification, transcription, and grading.
Audio is saved to data/temp/ and data/baselines/.
"""

import os
import shutil
from pathlib import Path

import gradio as gr

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Import all Phase 2-3 modules
from core import auth, diarization, transcribe, grader

# ── Directory constants ────────────────────────────────────────────────────────
BASE_DIR      = Path(__file__).parent
BASELINES_DIR = BASE_DIR / "data" / "baselines"
TEMP_DIR      = BASE_DIR / "data" / "temp"

BASELINES_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(parents=True, exist_ok=True)

# ── Global state (models loaded at startup) ────────────────────────────────────
_models_initialized = False


def initialize_models():
    """
    Initialize all Phase 2-3 AI models at application startup.
    This happens once and models stay in memory for fast inference.
    """
    global _models_initialized
    if not _models_initialized:
        try:
            print("[main.py] Initializing Phase 2: Security modules...")
            auth.init_model()
            diarization.init_model()
            
            print("[main.py] Initializing Phase 3: Intelligence modules...")
            transcribe.init_model(model_size="base")  # Use base for faster startup
            
            print("[main.py] Checking Ollama connection for grading...")
            if not grader.check_ollama_connection():
                print("[main.py] WARNING: Ollama not running. Grading will fail.")
                print("[main.py] Start Ollama with: ollama serve")
            
            _models_initialized = True
            print("[main.py] ✓ All models initialized successfully!")
        except Exception as e:
            print(f"[main.py] ERROR during model initialization: {e}")
            raise


# ── Enrollment Handler ─────────────────────────────────────────────────────────

def enroll_child(child_name: str, audio_path: str | None) -> str:
    """
    Enroll a child by saving their baseline voice sample.
    This is used for future speaker verification.
    """
    try:
        if not child_name or not child_name.strip():
            return "❌ ERROR: Please enter the child's name before enrolling."
        if audio_path is None:
            return "❌ ERROR: No audio detected. Please record a voice sample first."

        safe_name = child_name.strip().replace(" ", "_").lower()
        dest_path = BASELINES_DIR / f"{safe_name}.wav"
        shutil.copy2(audio_path, dest_path)

        return (
            f"✅ Enrollment complete!\n"
            f"  Child    : {child_name.strip()}\n"
            f"  Baseline : {dest_path}\n\n"
            f"Your voice profile is now saved and will be used to verify future answers."
        )
    except Exception as exc:
        return f"❌ ERROR during enrollment: {exc}"


# ── Quiz Answer Handler (Full Pipeline) ─────────────────────────────────────────

def submit_answer(child_name: str, question: str, audio_path: str | None) -> str:
    """
    Full end-to-end pipeline for quiz answer submission.
    
    Pipeline:
      1. Validate inputs
      2. Check diarization (is it just one speaker?)
      3. Verify speaker (is it the same child?)
      4. Transcribe answer
      5. Grade with LLM
      6. Return results
    """
    try:
        # ── Input validation ───────────────────────────────────────────────────
        if not child_name or not child_name.strip():
            return "❌ ERROR: Please enter the child's name."
        if not question or not question.strip():
            return "❌ ERROR: Please enter the quiz question."
        if audio_path is None:
            return "❌ ERROR: No audio detected. Please record an answer first."

        safe_name = child_name.strip().replace(" ", "_").lower()
        dest_path = TEMP_DIR / f"{safe_name}_answer.wav"
        shutil.copy2(audio_path, dest_path)

        # ── Pipeline begins ───────────────────────────────────────────────────
        results = [
            f"📋 Grading answer for: {child_name.strip()}\n",
            f"❓ Question: {question.strip()}\n",
            f"🎤 Audio saved: {dest_path}\n",
            "\n" + "=" * 70 + "\n",
        ]

        # ──────────────────────────────────────────────────────────────────────
        # Step 1: DIARIZATION - Check for multiple speakers
        # ──────────────────────────────────────────────────────────────────────
        try:
            results.append("🔍 Step 1: Checking for multiple speakers...\n")
            num_speakers = diarization.count_speakers(str(dest_path))
            
            if num_speakers > 1:
                results.append(
                    f"❌ FAILED: Detected {num_speakers} speakers.\n"
                    f"  (Did someone help you? Only ONE speaker allowed.)\n\n"
                )
                return "".join(results)
            
            results.append(f"✅ PASS: Single speaker detected.\n\n")
        
        except Exception as e:
            results.append(f"❌ ERROR during diarization: {e}\n\n")
            return "".join(results)

        # ──────────────────────────────────────────────────────────────────────
        # Step 2: SPEAKER VERIFICATION - Is it the same child?
        # ──────────────────────────────────────────────────────────────────────
        try:
            results.append("🔐 Step 2: Verifying speaker...\n")
            
            baseline_path = BASELINES_DIR / f"{safe_name}.wav"
            if not baseline_path.exists():
                results.append(
                    f"❌ ERROR: No baseline found for '{child_name.strip()}'.\n"
                    f"  Please enroll first in the 'Enroll' tab.\n\n"
                )
                return "".join(results)
            
            is_match, score = auth.verify(str(baseline_path), str(dest_path))
            
            if not is_match:
                results.append(
                    f"❌ FAILED: Voice does not match baseline.\n"
                    f"  (Similarity score: {score:.4f})\n"
                    f"  This may be a different speaker or poor audio quality.\n\n"
                )
                return "".join(results)
            
            results.append(f"✅ PASS: Voice verified ({score:.4f} confidence).\n\n")
        
        except Exception as e:
            results.append(f"❌ ERROR during verification: {e}\n\n")
            return "".join(results)

        # ──────────────────────────────────────────────────────────────────────
        # Step 3: TRANSCRIPTION - What did the child say?
        # ──────────────────────────────────────────────────────────────────────
        try:
            results.append("📝 Step 3: Transcribing audio...\n")
            transcript = transcribe.transcribe(str(dest_path))
            results.append(f"✅ Transcript: \"{transcript}\"\n\n")
        
        except Exception as e:
            results.append(f"❌ ERROR during transcription: {e}\n\n")
            return "".join(results)

        # ──────────────────────────────────────────────────────────────────────
        # Step 4: GRADING - Is the answer correct?
        # ──────────────────────────────────────────────────────────────────────
        try:
            results.append("🧠 Step 4: Grading answer with LLM...\n")
            verdict, explanation = grader.grade(question.strip(), transcript)
            
            if verdict == "Correct":
                results.append(f"✅ CORRECT!\n")
            else:
                results.append(f"❌ INCORRECT.\n")
            
            results.append(f"   {explanation}\n\n")
        
        except Exception as e:
            results.append(f"⚠️  ERROR during grading: {e}\n")
            results.append("   (Could not grade - check Ollama server, selected model, and timeout settings)\n\n")

        # ──────────────────────────────────────────────────────────────────────
        # Summary
        # ──────────────────────────────────────────────────────────────────────
        results.append("=" * 70)
        return "".join(results)

    except Exception as exc:
        return f"❌ PIPELINE ERROR: {exc}"


# ── Gradio UI ──────────────────────────────────────────────────────────────────

def build_ui() -> gr.Blocks:
    with gr.Blocks(title="KidVoice - Local Biometric Learning System") as demo:
        gr.Markdown(
            "# 🎤 KidVoice\n"
            "**Local, private voice authentication & AI-powered quiz grading for children.**\n\n"
            "✅ Phases 1-4: Full pipeline implemented\n"
            "- Voice biometrics (speaker verification) prevents parental interference\n"
            "- Local LLM grading ensures privacy (100% offline)"
        )

        with gr.Tab("Enroll"):
            gr.Markdown(
                "### 📝 Enroll a Child's Voice\n"
                "Record a 5–10 second voice sample. This baseline is saved and used "
                "to verify the child is answering independently in the Quiz tab."
            )
            enroll_name = gr.Textbox(
                label="Child's Name",
                placeholder="e.g. Alice",
            )
            enroll_audio = gr.Audio(
                sources=["microphone"],
                type="filepath",
                label="Record Voice Sample",
            )
            enroll_btn = gr.Button("✅ Enroll Voice", variant="primary")
            enroll_status = gr.Textbox(
                label="Status",
                interactive=False,
                lines=6,
            )

            enroll_btn.click(
                fn=enroll_child,
                inputs=[enroll_name, enroll_audio],
                outputs=[enroll_status],
            )

        with gr.Tab("Quiz"):
            gr.Markdown(
                "### ❓ Quiz the Child\n"
                "1. Type the question\n"
                "2. Have the child record their spoken answer\n"
                "3. The pipeline will:\n"
                "   - Verify speaker (no parental help)\n"
                "   - Transcribe the answer\n"
                "   - Grade with AI\n\n"
                "**Requirements:** Child must be enrolled first!"
            )
            quiz_name = gr.Textbox(
                label="Child's Name",
                placeholder="e.g. Alice",
            )
            quiz_question = gr.Textbox(
                label="Quiz Question",
                placeholder="e.g. What is photosynthesis?",
                lines=2,
            )
            quiz_audio = gr.Audio(
                sources=["microphone"],
                type="filepath",
                label="Record Answer",
            )
            quiz_btn = gr.Button("🚀 Submit Answer", variant="primary")
            quiz_result = gr.Textbox(
                label="Pipeline Result",
                interactive=False,
                lines=14,
            )

            quiz_btn.click(
                fn=submit_answer,
                inputs=[quiz_name, quiz_question, quiz_audio],
                outputs=[quiz_result],
            )

    return demo


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("  🎤 KidVoice - Local Biometric Learning System")
    print("=" * 70 + "\n")
    
    print("Loading AI models (this may take 1-2 minutes on first run)...\n")
    initialize_models()
    
    print("\n✅ All systems ready! Starting Gradio UI...\n")
    print("Open your browser to: http://localhost:7860\n")
    
    app = build_ui()
    app.launch()
