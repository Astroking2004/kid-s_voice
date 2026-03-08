# KidVoice

KidVoice is a fully local voice-authenticated quiz system for children.
It verifies the speaker, detects multiple speakers, transcribes speech, and grades answers using a local Ollama model.

## Features

- Local-only pipeline (no cloud API calls)
- Speaker verification with SpeechBrain (ECAPA-TDNN)
- Multi-speaker detection with pyannote.audio
- Speech-to-text with faster-whisper
- LLM grading with Ollama
- Gradio UI with Enroll and Quiz tabs

## Architecture

1. Enroll child voice baseline (`data/baselines/<name>.wav`)
2. Quiz answer pipeline:
   - Diarization: reject if multiple speakers
   - Verification: match answer voice with baseline
   - Transcription: convert speech to text
   - Grading: evaluate answer with Ollama model

## Quick Start

### 1) Create and activate environment

```bash
cd /home/vedanth/kids_voice
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) Configure environment

Create `.env` with at least:

```env
HF_TOKEN=hf_your_token_here
OLLAMA_HOST=http://localhost:11434
# Optional: OLLAMA_MODEL=<model_name>
# Optional: OLLAMA_TIMEOUT_SECONDS=180
```

Notes:
- If `OLLAMA_MODEL` is not set, KidVoice automatically selects the smallest installed Ollama model.
- If `OLLAMA_MODEL` is set but not found, KidVoice falls back to the smallest installed model.

### 3) Start Ollama

```bash
ollama serve
```

Pull at least one model:

```bash
ollama pull qwen3.5:0.8b
# or any other model you prefer
```

### 4) Run app

```bash
source .venv/bin/activate
python main.py
```

Open:
- `http://localhost:7860`
- or `http://127.0.0.1:7860`

## Tests

```bash
source .venv/bin/activate
python test_phase2.py
python test_phase3.py
```

## Common Issues

- `Ollama returned status 404`
  - Model not installed or wrong model name.
  - Run `ollama list` and either install a model or remove `OLLAMA_MODEL` from `.env`.

- `Error during speaker verification: a Tensor with 2 elements cannot be converted to Scalar`
  - Fixed in current code by downmixing multi-channel audio to mono before embedding.

- `torchcodec` / FFmpeg warnings
  - Non-blocking for this project path (audio is loaded via `soundfile`).

## Project Layout

```text
kids_voice/
├── main.py
├── requirements.txt
├── core/
│   ├── auth.py
│   ├── diarization.py
│   ├── transcribe.py
│   └── grader.py
├── data/
│   ├── baselines/
│   └── temp/
├── test_phase2.py
├── test_phase3.py
└── utils/
```

## License

Open-source local project. Add your preferred license file if needed.
