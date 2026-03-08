# Project: KidVoice - Local Biometric Learning System

## Project Overview
KidVoice is a 100% local, open-source voice authentication and grading system for children. It prevents parental interference by using voice biometrics and diarization to ensure the child is answering independently.

## Core Tech Stack (Strictly Local)
* **Frontend Interface:** Gradio (`gradio`) - strictly for rapid UI prototyping and audio capture.
* **Speaker Verification:** SpeechBrain (`speechbrain`) - ECAPA-TDNN model for comparing baseline vs. answer audio.
* **Speaker Diarization:** pyannote.audio (`pyannote.audio`) - to detect multiple speakers (the "parent whisper").
* **Speech-to-Text:** faster-whisper (`faster-whisper`) - local transcription.
* **Grading Engine:** Ollama (`ollama` Python client) - communicating with a local LLM (e.g., Llama 3 8B or Phi-3) running on `http://localhost:11434`.
* **Audio Utilities:** `librosa`, `soundfile`, `numpy`.

## Agent Directives & Rules
1.  **No Paid APIs:** Do not implement OpenAI, Anthropic, or any cloud-based API calls. Everything must run locally.
2.  **Modularity:** Do not write a monolithic `app.py`. Separate the logic into distinct modules (see Target Folder Structure).
3.  **Error Handling:** Audio inputs can be empty, noisy, or the wrong format. Implement strict `try/except` blocks for all audio processing and model inference steps. Gracefully surface errors to the Gradio UI.
4.  **Resource Management:** AI models are memory-intensive. Load models into memory only once at application startup, not dynamically inside individual function calls.
5.  **Environment:** Assume a Python environment. Always update `requirements.txt` when adding a new dependency.

## Target Folder Structure
kid-voice-learning/
├── CLAUDE.md
├── requirements.txt
├── main.py                 # Gradio UI and main application loop
├── core/
│   ├── __init__.py
│   ├── auth.py             # SpeechBrain verification logic
│   ├── diarization.py      # pyannote.audio multi-speaker detection
│   ├── transcribe.py       # faster-whisper logic
│   └── grader.py           # Ollama API communication
├── data/
│   ├── baselines/          # Stored child voice profiles (.wav)
│   └── temp/               # Temporary audio from Gradio interactions
└── utils/
    ├── __init__.py
    └── audio_utils.py      # librosa/soundfile format conversions

## Step-by-Step Implementation Plan

**Phase 1: Scaffolding & UI**
* Create the target folder structure.
* Build a mock `main.py` using Gradio with two tabs: "Enroll" (captures baseline audio) and "Quiz" (captures answer audio). Use dummy functions that return static text for now.

**Phase 2: The Security Layer**
* Implement `core/auth.py` using SpeechBrain. Write a function that takes two file paths and returns a boolean (Match/No Match) and a confidence score.
* Implement `core/diarization.py` using pyannote. Write a function that takes one file path and returns the number of distinct speakers detected.

**Phase 3: The Intelligence Layer**
* Implement `core/transcribe.py` using faster-whisper.
* Implement `core/grader.py` using the `ollama` Python library. Create a strict prompt template asking the LLM to output only "Correct" or "Incorrect" along with a 1-sentence explanation.

**Phase 4: Integration**
* Wire the `core/` modules into the Gradio callbacks in `main.py`.
* Ensure the pipeline flows sequentially: Capture -> Diarization Check -> Verification Check -> Transcription -> LLM Grading.
