"""
core/grader.py - Answer Grading Engine using Ollama

Grades a child's answer against a quiz question using a local LLM via Ollama.
"""

import os
from typing import List, Tuple
import requests


# ── Configuration ──────────────────────────────────────────────────────────────
_ollama_host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
_ollama_model = os.environ.get("OLLAMA_MODEL", "").strip()
_ollama_timeout = int(os.environ.get("OLLAMA_TIMEOUT_SECONDS", "180"))


def _get_available_models() -> List[str]:
    """Return installed Ollama model names from /api/tags."""
    response = requests.get(f"{_ollama_host}/api/tags", timeout=5)
    if response.status_code != 200:
        return []

    data = response.json()
    models = data.get("models", [])
    names: List[str] = []
    for model in models:
        name = model.get("name")
        if isinstance(name, str) and name.strip():
            names.append(name.strip())
    return names


def _select_model() -> str:
    """Choose smallest installed model by default, with optional OLLAMA_MODEL override."""
    response = requests.get(f"{_ollama_host}/api/tags", timeout=5)
    if response.status_code != 200:
        raise ValueError("Could not list Ollama models from /api/tags.")

    models = response.json().get("models", [])
    available_models = [m.get("name", "").strip() for m in models if m.get("name")]
    if not available_models:
        raise ValueError(
            "No Ollama models installed. Install one with: ollama pull qwen3.5:0.8b"
        )

    # Default behavior: always pick the smallest installed model for speed/reliability.
    fallback = min(models, key=lambda m: int(m.get("size", 10**30)))
    fallback_model = fallback.get("name", available_models[0]).strip()

    if not _ollama_model:
        return fallback_model

    if _ollama_model in available_models:
        return _ollama_model

    # Try matching by base name without ':tag' when possible.
    configured_base = _ollama_model.split(":", 1)[0]
    for model_name in available_models:
        if model_name.split(":", 1)[0] == configured_base:
            return model_name

    print(
        f"[grader.py] Configured model '{_ollama_model}' not found. "
        f"Using smallest installed model '{fallback_model}' instead."
    )
    return fallback_model


def check_ollama_connection() -> bool:
    """
    Check if Ollama server is running and accessible.
    
    Returns:
        True if connection successful, False otherwise.
    """
    try:
        response = requests.get(f"{_ollama_host}/api/tags", timeout=2)
        return response.status_code == 200
    except Exception as e:
        print(f"[grader.py] Ollama connection failed: {e}")
        return False


def grade(question: str, answer: str) -> Tuple[str, str]:
    """
    Grade a child's answer against a question using a local LLM via Ollama.

    Args:
        question: The quiz question that was asked.
        answer:   The transcribed answer from the child.

    Returns:
        Tuple of (verdict: str, explanation: str)
        - verdict: either "Correct" or "Incorrect"
        - explanation: 1-2 sentence explanation of the grade

    Raises:
        RuntimeError: If Ollama server is not accessible.
        ValueError: If grading fails.
    """

    # ── Pre-flight checks ──────────────────────────────────────────────────────
    if not check_ollama_connection():
        raise RuntimeError(
            f"Ollama server not accessible at {_ollama_host}. "
            "Please start Ollama: ollama serve"
        )

    if not question or not question.strip():
        raise ValueError("Question cannot be empty")

    if not answer or not answer.strip():
        raise ValueError("Answer cannot be empty")

    try:
        # ── Build grading prompt ───────────────────────────────────────────────
        prompt = f"""You are an educational assessment system. Grade this answer.
    Do not include chain-of-thought, reasoning steps, or extra text.
    Return exactly two lines in this format.

QUESTION: {question.strip()}

STUDENT ANSWER: {answer.strip()}

Respond with ONLY the following format (no other text):
VERDICT: [Correct or Incorrect]
EXPLANATION: [One sentence explanation]

Examples:
VERDICT: Correct
EXPLANATION: The answer correctly identifies photosynthesis as the process plants use to convert sunlight into energy.

VERDICT: Incorrect
EXPLANATION: The answer confuses photosynthesis with respiration; photosynthesis converts light to energy, not the reverse.
"""

        model_to_use = _select_model()

        # ── Call Ollama LLM ────────────────────────────────────────────────────
        response = requests.post(
            f"{_ollama_host}/api/generate",
            json={
                "model": model_to_use,
                "prompt": prompt,
                "stream": False,
                "temperature": 0.3,  # Lower temperature for more consistent grading
                "think": False,
                "options": {
                    "num_predict": 80,
                    "temperature": 0.2,
                },
            },
            timeout=_ollama_timeout,
        )

        if response.status_code != 200:
            body = response.text.strip()
            raise ValueError(
                f"Ollama returned status {response.status_code} for model '{model_to_use}'. {body}"
            )

        # ── Parse response ────────────────────────────────────────────────────
        response_text = response.json()["response"].strip()

        # Extract VERDICT and EXPLANATION
        verdict = "Incorrect"  # Default
        explanation = "Unable to grade."

        for line in response_text.split("\n"):
            if line.startswith("VERDICT:"):
                verdict_text = line.replace("VERDICT:", "").strip()
                vt = verdict_text.lower()
                if "incorrect" in vt:
                    verdict = "Incorrect"
                elif "correct" in vt:
                    verdict = "Correct"
            elif line.startswith("EXPLANATION:"):
                explanation = line.replace("EXPLANATION:", "").strip()

        return verdict, explanation

    except requests.exceptions.Timeout:
        raise ValueError(
            f"LLM grading timed out after {_ollama_timeout}s. "
            "Try a smaller model or increase OLLAMA_TIMEOUT_SECONDS."
        )
    except Exception as e:
        raise ValueError(f"Error during LLM grading: {e}") from e
