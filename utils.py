import os
from pathlib import Path
from dotenv import load_dotenv

# Load local environment variables without overriding
# environment variables supplied by cloud hosting.
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=False)

# Gemini configuration
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini").strip().lower()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
).strip()

# Document storage
DATA_DIR = BASE_DIR / "data"

if LLM_PROVIDER != "gemini":
    raise ValueError(
        "This lightweight deployment currently supports "
        "Gemini only. Set LLM_PROVIDER=gemini."
    )

if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing. Configure it in your "
        "local .env file or cloud environment variables."
    )

print("Campus AI configuration loaded successfully.")
print(f"LLM Provider: {LLM_PROVIDER}")
print(f"Gemini Model: {GEMINI_MODEL}")
print(f"Document Directory: {DATA_DIR}")