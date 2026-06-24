import os
from dotenv import load_dotenv

# .env file se environment variables load karna
load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
PORT = int(os.getenv("PORT", 8001))

if not ANTHROPIC_API_KEY:
    raise ValueError(
        "ANTHROPIC_API_KEY nahi mili! .env file banao aur usme apni key daalo. "
        "Reference ke liye .env.example dekho."
    )

# Claude model ka naam — yahan se change kar sakte ho
CLAUDE_MODEL = "claude-sonnet-4-6"

# Roast response zyada lamba na ho, isliye max_tokens limit rakhi hai
MAX_TOKENS = 300
