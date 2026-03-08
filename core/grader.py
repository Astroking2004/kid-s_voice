# Phase 3 placeholder: Ollama LLM grading engine
# Will implement: grade(question, answer) -> (verdict: str, explanation: str)

def grade(question: str, answer: str):
    """
    Grade a child's answer against a question using a local LLM via Ollama.

    Args:
        question: The quiz question that was asked.
        answer:   The transcribed answer from the child.

    Returns:
        Tuple of (verdict: str, explanation: str)
        verdict is either "Correct" or "Incorrect".
    """
    raise NotImplementedError("Phase 3: grader.py not yet implemented.")
