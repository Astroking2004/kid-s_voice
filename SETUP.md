# KidVoice - Complete Setup & Running Guide

## Phase 3-4: Running the Full System with Ollama

Phase 3-4 requires **Ollama** - a local LLM runtime for grading answers. Follow these steps:

### Step A: Install Ollama

Visit https://ollama.ai and download the installer for your OS, or use your package manager:

```bash
# Linux via curl
curl -fsSL https://ollama.ai/install.sh | sh

# Or Arch
sudo pacman -S ollama

# Or Fedora
sudo dnf install ollama

# Or Ubuntu (snap)
sudo snap install ollama
```

Verify installation:
```bash
ollama --version
```

### Step B: Start Ollama Server (in a separate terminal)

```bash
# This will start Ollama on http://localhost:11434
ollama serve
```

### Step C: Pull a Language Model (one-time, in another terminal)

```bash
# Pull the default model (llama2) - ~4 GB
ollama pull llama2

# Or use a smaller/faster model:
ollama pull phi           # ~6.7 GB, faster
ollama pull mistral       # ~26 GB, more powerful
ollama pull neural-chat   # ~5 GB, fast and good
```

Check available models:
```bash
ollama list
```

### Step D: Run the Complete Application

In your original terminal with `.venv` activated:

```bash
cd /home/vedanth/kids_voice
source .venv/bin/activate
python main.py
```

This will print:
```
Running on local URL:  http://127.0.0.1:7860
```

Open **http://localhost:7860** in your browser.

## Daily Usage Workflow

**Terminal 1 - Start Ollama Server:**
```bash
ollama serve
```

**Terminal 2 - Start KidVoice Application:**
```bash
cd /home/vedanth/kids_voice
source .venv/bin/activate
python main.py
```

Then open http://localhost:7860 in your browser.

## How the Full Pipeline Works

```
┌──────────────────────────────────────────────────────┐
│             ENROLLMENT TAB                            │
│  1. Enter child's name                               │
│  2. Record baseline voice ("Hello, my name is ...")  │
│  3. Saved to: data/baselines/{name}.wav              │
└──────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│             QUIZ TAB - Full 4-Step Pipeline                  │
├──────────────────────────────────────────────────────────────┤
│ Input:  Question + Child's Audio Answer                      │
│                                                               │
│ Step 1: DIARIZATION (Detect multiple speakers)              │
│   → pyannote.audio analyzes audio                           │
│   → ✓ PASS if only 1 speaker (child alone)                 │
│   → ✗ FAIL if 2+ speakers (parent whisper detected!)       │
│                                                               │
│ Step 2: SPEAKER VERIFICATION (Verify it's the enrolled child)
│   → SpeechBrain compares voice to baseline                  │
│   → Computes cosine similarity (0.0 - 1.0)                 │
│   → ✓ PASS if similarity > 0.25                            │
│   → ✗ FAIL if different person speaking                    │
│                                                               │
│ Step 3: TRANSCRIPTION (Convert audio to text)               │
│   → faster-whisper transcribes audio to English              │
│   → Output: Text of what child said                         │
│                                                               │
│ Step 4: GRADING (LLM judges if answer is correct)           │
│   → Format prompt: Question + Child's Answer              │
│   → Send to Ollama (local LLM on localhost:11434)          │
│   → LLM returns: "Correct" or "Incorrect" + explanation    │
│                                                               │
│ Output: Pass/Fail + Detailed Report of all 4 steps         │
└──────────────────────────────────────────────────────────────┘
```

## System Component Descriptions

| Component | Purpose | Technology |
|-----------|---------|-------------|
| **Enrollment** | Capture & store baseline voice | Gradio + soundfile |
| **Diarization** | Detect if multiple people are speaking | pyannote.audio |
| **Verification** | Confirm it's the same child speaking | SpeechBrain ECAPA-TDNN |
| **Transcription** | Convert speech to text | faster-whisper |
| **Grading** | Judge if answer is correct | Ollama + local LLM |

## Daily Usage

Every time you open a new terminal to work on KidVoice:

```bash
cd /home/vedanth/kids_voice
source .venv/bin/activate
```

## Troubleshooting

### "Ollama returned status 404" or connection error
- **Problem:** Ollama server isn't running or no model installed
- **Solution 1:** Start Ollama: `ollama serve` (in separate terminal)
- **Solution 2:** Install a model: `ollama pull llama2`
- **Solution 3:** Check Ollama settings in `.env` file

### "Cannot connect to Ollama at http://localhost:11434"
- Ollama isn't running. Start it: `ollama serve`
- Using custom Ollama host? Update `.env`:
   ```
   OLLAMA_HOST=http://your-machine-ip:11434
   ```

### "No module named 'faster_whisper'" or other import errors
- Make sure you've activated the virtual environment: `source .venv/bin/activate`
- Verify packages installed: `pip list`
- If missing, reinstall: `pip install -r requirements.txt`

### "No module named 'speechbrain'" or similar errors
- Make sure you've activated the virtual environment: `source .venv/bin/activate`
- Verify packages are installed: `pip list | grep speechbrain`

### pyannote.audio authentication errors
- Ensure you've accepted the terms on Hugging Face Hub
- Set your HF_TOKEN environment variable or edit `core/diarization.py`

### Out of memory errors during model loading
- These models require ~4-8 GB of RAM
- Close other applications to free up memory
- Consider using a smaller model variant if available

### Audio capture issues in Gradio
- Grant microphone permissions to browser
- Try a different browser (Chrome, Firefox)
- Use headphones to avoid audio feedback loop
- Check browser console for errors (F12)

### "HF_TOKEN" authentication errors
- Ensure token is correctly set in `.env` file
- Token must have read access
- Must have accepted model terms on HuggingFace Hub

## Performance Tips

**For faster transcription:**
```python
# In core/transcribe.py, change:
transcribe.init_model(model_size="tiny")  # Fast (32 MB)
# vs
transcribe.init_model(model_size="base")  # Balanced (140 MB)
```

**For faster LLM grading:**
```bash
# Use smaller, faster model
ollama pull phi          # ~6.7 GB, very fast
ollama pull neural-chat  # ~5 GB, good speed/quality
```

**For lower RAM usage:**
- Use smaller models as above
- Close other applications
- Consider running on a machine with more RAM
# KidVoice - Phase 2 Setup Instructions

## Prerequisites

Your system requires a Python virtual environment to install the project dependencies. Follow these steps:

### Step 1: Install python3-venv (if not already installed)

```bash
sudo apt install python3.12-venv
```

### Step 2: Create a virtual environment

```bash
cd /home/vedanth/kids_voice
python3 -m venv venv
```

### Step 3: Activate the virtual environment

```bash
source venv/bin/activate
```

You should see `(venv)` appear in your terminal prompt.

### Step 4: Install Phase 2 dependencies

```bash
pip install -r requirements.txt
```

**Note:** This will download ~2-4 GB of models (PyTorch, SpeechBrain, pyannote.audio).
The installation may take 5-10 minutes depending on your internet connection.

### Step 5: Set up Hugging Face token (REQUIRED for pyannote.audio)

pyannote.audio requires authentication and accepting terms:

1. **Create a Hugging Face account** (if you don't have one):
   - Go to https://huggingface.co/join

2. **Accept the model terms** (required for each model):
   - https://huggingface.co/pyannote/speaker-diarization-3.1 - Click "Agree and access repository"
   - https://huggingface.co/pyannote/segmentation-3.0 - Click "Agree and access repository"
   - https://huggingface.co/pyannote/speaker-diarization-community-1 - Click "Agree and access repository"

3. **Get your access token**:
   - Go to https://huggingface.co/settings/tokens
   - Click "New token" or use an existing one (needs read access)
   - Copy the token

4. **Add the token to the `.env` file**:
   ```bash
   # Edit .env file and add your token:
   nano .env
   ```
   
   Replace `HF_TOKEN=` with your actual token:
   ```
   HF_TOKEN=hf_YourActualTokenHere
   ```
   
   **Alternative:** Set as environment variable:
   ```bash
   export HF_TOKEN=hf_YourActualTokenHere
   ```
   
   To make it permanent, add it to your `~/.bashrc`:
   ```bash
   echo 'export HF_TOKEN=hf_YourActualTokenHere' >> ~/.bashrc
   source ~/.bashrc
   ```

### Step 6: Test Phase 2 implementation

```bash
python test_phase2.py
```

This will test both `core/auth.py` (speaker verification) and `core/diarization.py` (speaker diarization).

## Daily Usage

Every time you open a new terminal to work on KidVoice:

```bash
cd /home/vedanth/kids_voice
source venv/bin/activate
python main.py  # or test_phase2.py
```

To deactivate the virtual environment:

```bash
deactivate
```

## Troubleshooting

### "No module named 'speechbrain'" or similar errors
- Make sure you've activated the virtual environment: `source venv/bin/activate`
- Verify packages are installed: `pip list | grep speechbrain`

### pyannote.audio authentication errors
- Ensure you've accepted the terms on Hugging Face Hub
- Set your HF_TOKEN environment variable or edit `core/diarization.py`

### Out of memory errors during model loading
- These models require ~4-8 GB of RAM
- Close other applications to free up memory
- Consider using a smaller model variant if available
