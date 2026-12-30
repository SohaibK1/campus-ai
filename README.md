# University Student AI Assistant
A starter implementation of a student-facing academic assistant using RAG, QLoRA fine-tuning, LangGraph agents, FastAPI, Streamlit, and Docker.

> The included university content is fictional sample data for demonstration. Replace it with verified documents from your institution before real use.

## Architecture
1. `data/` contains sample university documents.
2. `ingest.py` chunks documents, embeds them with BGE-M3, and stores them in ChromaDB.
3. `rag.py` retrieves relevant chunks and asks Qwen3 to answer using that context.
4. `agents.py` provides a LangGraph workflow with retrieval, answer generation, and a groundedness check.
5. `api.py` exposes a FastAPI endpoint.
6. `app.py` provides a Streamlit chat interface.
7. `finetuning/` contains an example QLoRA supervised fine-tuning pipeline.

## Recommended development environment
- Python 3.10 or 3.11
- NVIDIA GPU recommended for local LLM inference and fine-tuning
- Google Colab GPU is a practical option for fine-tuning
- For CPU-only testing, use a smaller instruct model or a hosted inference endpoint

## Setup
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux
```

Set `LLM_MODEL` in `.env`. The default is `Qwen/Qwen3-8B`; use a smaller compatible instruct model if your hardware cannot load it.

## 1) Ingest the sample knowledge base
```bash
python ingest.py
```

Supported document types in this starter: `.txt` and `.md`. Add PDF/DOCX loaders as needed.

## 2) Start the API
```bash
uvicorn api:app --reload
```
Open `http://127.0.0.1:8000/docs`.

## 3) Start the chat UI
In another terminal:
```bash
streamlit run app.py
```

## 4) Fine-tuning
Prepare JSONL training data in `finetuning/train.jsonl`, one record per line:
```json
{"instruction":"Explain what a credit hour is.","input":"","output":"A credit hour is ..."}
```
Then run:
```bash
python finetuning/train_qlora.py
```
Fine-tuning is optional for the first prototype. Establish a RAG baseline and evaluation set before training. Fine-tuning should teach response format, tutoring behavior, and task-following—not memorize frequently changing university facts.

## 5) Docker
```bash
docker compose up --build
```
The compose file starts the API and Streamlit UI. For GPU inference, configure the Docker runtime and model-serving environment for your machine.

## Evaluation checklist
- Retrieval relevance: do the retrieved chunks contain the answer?
- Groundedness: is every university-specific claim supported by a source?
- Citation correctness: do cited source names match retrieved documents?
- Abstention: does the assistant say it cannot verify an answer when sources are missing?
- Latency and memory: measure response time and GPU/RAM use.
- Safety/privacy: never expose grades, schedules, or student records without authentication and authorization.

## Production upgrades
- Replace sample data with approved university policies and course documents.
- Add PDF/DOCX ingestion, OCR for scanned documents, metadata filters, and document versioning.
- Add login and role-based access control before connecting private student data.
- Add human approval for actions such as sending emails, changing registrations, or creating official records.
- Add tests, logging, monitoring, backups, rate limits, and secrets management.
