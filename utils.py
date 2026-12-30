import os
from dotenv import load_dotenv

# =====================================================
# ENVIRONMENT CONFIGURATION
# =====================================================

load_dotenv()

# =====================================================
# LLM PROVIDER CONFIGURATION
# =====================================================

LLM_PROVIDER = os.getenv(
    "LLM_PROVIDER", "ollama"
).strip().lower()

# =====================================================
# OLLAMA CONFIGURATION
# =====================================================

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL", "qwen3:1.7b"
)

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://127.0.0.1:11434"
)

# =====================================================
# OPENAI CONFIGURATION
# =====================================================

OPENAI_MODEL = os.getenv(
    "OPENAI_MODEL", "gpt-4.1-mini"
)

OPENAI_API_KEY = os.getenv(
    "OPENAI_API_KEY", ""
)

# =====================================================
# GOOGLE GEMINI CONFIGURATION
# =====================================================

GEMINI_API_KEY = os.getenv(
    "GEMINI_API_KEY", ""
)

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL", "gemini-2.5-flash"
)

# =====================================================
# EMBEDDING CONFIGURATION
# =====================================================

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "BAAI/bge-m3"
)

# =====================================================
# VECTOR DATABASE CONFIGURATION
# =====================================================

CHROMA_DIR = os.getenv(
    "CHROMA_DIR",
    os.getenv("CHROMA_PERSIST_DIRECTORY", "./chroma_db")
)

COLLECTION_NAME = os.getenv(
    "COLLECTION_NAME",
    "university_knowledge"
)

# =====================================================
# VALIDATION
# =====================================================

SUPPORTED_PROVIDERS = {
    "ollama",
    "openai",
    "gemini"
}

if LLM_PROVIDER not in SUPPORTED_PROVIDERS:
    raise ValueError(
        f"Unsupported LLM_PROVIDER: {LLM_PROVIDER}. "
        "Choose ollama, openai, or gemini."
    )

if LLM_PROVIDER == "openai" and not OPENAI_API_KEY:
    raise ValueError(
        "OPENAI_API_KEY is required when "
        "LLM_PROVIDER=openai."
    )

if LLM_PROVIDER == "gemini" and not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is required when "
        "LLM_PROVIDER=gemini."
    )

# =====================================================
# CONFIGURATION STATUS
# =====================================================

print("Campus AI configuration loaded successfully.")
print(f"LLM Provider: {LLM_PROVIDER}")

if LLM_PROVIDER == "gemini":
    print(f"Gemini Model: {GEMINI_MODEL}")

elif LLM_PROVIDER == "openai":
    print(f"OpenAI Model: {OPENAI_MODEL}")

elif LLM_PROVIDER == "ollama":
    print(f"Ollama Model: {OLLAMA_MODEL}")

print(f"Embedding Model: {EMBEDDING_MODEL}")
print(f"ChromaDB Collection: {COLLECTION_NAME}")