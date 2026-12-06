import os

from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_MODELS = [
    m.strip()
    for m in os.getenv(
        "OPENROUTER_MODELS", "meta-llama/llama-3.3-70b-instruct:free"
    ).split(",")
    if m.strip()
]
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"