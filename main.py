"""
main.py - KidVoice Gradio UI
Phase 1: Scaffolding with mock (stub) backend functions.
Audio is saved to data/temp/ and data/baselines/.
"""

import os
import shutil
from pathlib import Path

import gradio as gr

# ── Directory constants ────────────────────────────────────────────────────────
BASE_DIR      = Path(__file__).parent
BASELINES_DIR = BASE_DIR / "data" / "baselines"
TEMP_DIR      = BASE_DIR / "data" / "temp"

BASELINES_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(parents=True, exist_ok=True)


# ── Mock / stub handlers ───────────────────────────────────────────────────────

def enroll_child(child_name: str, audio_path: str | None) -> str:
    """
    Phase 1 mock: save the mic recording to data/baselines/<child_name>.wav
    and return a status string.
    """
    try:
        if not child_name or not child_name.strip():
            return "ERROR: Please enter the child's name before enrolling."
        if audio_path is None:
            return "ERROR: No audio detected. Please record a voice sample first."

        safe_name = child_name.strip().replace(" ", "_").lower()
        dest_path = BASELINES_DIR / f"{safe_name}.wav"
        shutil.copy2(audio_path, dest_path)

        return (
            f"[MOCK] Enrollment complete!\n"
            f"  Child : {child_name.strip()}\n"
            f"  Saved : {dest_path}\n\n"
            f"(Phase 2 will run SpeechBrain ECAPA-TDNN to build the voice profile.)"
        )
    except Exception as exc:
        return f"ERROR during enrollment: {exc}"


def submit_answer(child_name: str, question: str, audio_path: str | None) -> str:
    """
    Phase 1 mock: save answer audio to data/temp/ and return a static pipeline
    result string. Real logic is wired in Phase 4.
    """
    try:
        if not child_name or not child_name.strip():
            return "ERROR: Please enter the child's name."
        if not question or not question.strip():
            return "ERROR: Please enter the quiz question."
        if audio_path is None:
            return "ERROR: No audio detected. Please record an answer first."

        safe_name = child_name.strip().replace(" ", "_").lower()
        dest_path = TEMP_DIR / f"{safe_name}_answer.wav"
        shutil.copy2(audio_path, dest_path)

        return (
            f"[MOCK] Answer received!\n"
            f"  Child    : {child_name.strip()}\n"
            f"  Question : {question.strip()}\n"
            f"  Audio    : {dest_path}\n\n"
            f"── Pipeline (all mocked) ────────────────────────────\n"
            f"  1. Diarization  : 1 speaker detected  [PASS]\n"
            f"  2. Verification : Voice match PASSED  [PASS]\n"
            f"  3. Transcript   : 'The child\\'s spoken answer...'\n"
            f"  4. Grade        : Correct\n"
            f"     Explanation  : The answer correctly addresses the question.\n\n"
            f"(Phases 2-4 will replace these mock results.)"
        )
    except Exception as exc:
        return f"ERROR during quiz submission: {exc}"


# ── Gradio UI ──────────────────────────────────────────────────────────────────

def build_ui() -> gr.Blocks:
    with gr.Blocks(title="KidVoice - Local Biometric Learning System") as demo:
        gr.Markdown(
            "# KidVoice\n"
            "**Local, private voice authentication & quiz grading for children.**\n\n"
            "> Phase 1 — UI scaffolding (mock backend)"
        )

        with gr.Tab("Enroll"):
            gr.Markdown(
                "### Enroll a Child's Voice\n"
                "Record a 5–10 second voice sample. "
                "This baseline is saved and used in Phase 2 to verify "
                "the child is answering independently."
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
            enroll_btn = gr.Button("Enroll Voice", variant="primary")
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
                "### Quiz the Child\n"
                "Type the question, then have the child record their spoken answer.\n"
                "The pipeline will verify the voice, transcribe the answer, and grade it."
            )
            quiz_name = gr.Textbox(
                label="Child's Name",
                placeholder="e.g. Alice",
            )
            quiz_question = gr.Textbox(
                label="Quiz Question",
                placeholder="e.g. What is the capital of France?",
                lines=2,
            )
            quiz_audio = gr.Audio(
                sources=["microphone"],
                type="filepath",
                label="Record Answer",
            )
            quiz_btn = gr.Button("Submit Answer", variant="primary")
            quiz_result = gr.Textbox(
                label="Pipeline Result",
                interactive=False,
                lines=12,
            )

            quiz_btn.click(
                fn=submit_answer,
                inputs=[quiz_name, quiz_question, quiz_audio],
                outputs=[quiz_result],
            )

    return demo


if __name__ == "__main__":
    app = build_ui()
    app.launch()
