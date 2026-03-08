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
