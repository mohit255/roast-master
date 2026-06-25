import os
import requests
from prompts import ROAST_MASTER_SYSTEM_PROMPT

# Ollama runs at this address by default
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "phi3:mini")

# Local model can be slow on CPU, especially on the first request after
# the model gets loaded into memory (cold start), so timeout is kept generous
REQUEST_TIMEOUT_SECONDS = 120


def get_ollama_roast_response(user_message: str, history: list[dict] | None = None) -> str:
    """
    Sends the user's message to Ollama (local LLM) along with the
    roast-master system prompt, and returns the roast reply.

    history: list of past query-answer pairs, format:
             [{"user_message": "...", "ai_reply": "..."}, ...]
    """
    # Build the messages list — Ollama accepts an OpenAI-style chat format
    messages = [{"role": "system", "content": ROAST_MASTER_SYSTEM_PROMPT}]

    if history:
        for turn in history:
            messages.append({"role": "user", "content": turn["user_message"]})
            messages.append({"role": "assistant", "content": turn["ai_reply"]})

    messages.append({"role": "user", "content": user_message})

    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={
                "model": OLLAMA_MODEL,
                "messages": messages,
                "stream": False
            },
            timeout=REQUEST_TIMEOUT_SECONDS
        )
        response.raise_for_status()

        data = response.json()
        reply_text = data.get("message", {}).get("content", "").strip()

        if not reply_text:
            raise RuntimeError("Ollama returned an empty response, something went wrong.")

        return reply_text

    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Could not connect to Ollama. Make sure Ollama is running in the background "
            "(via 'ollama serve' or the Ollama app)."
        )
    except requests.exceptions.Timeout:
        raise RuntimeError("Ollama took too long to respond. Please try again.")
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Error calling Ollama API: {str(e)}")