# Campus AI - University Student Assistant

Campus AI is an AI-powered academic assistant that answers university-related
questions using a supplied collection of university documents.

It uses Retrieval-Augmented Generation (RAG), Google Gemini, LangGraph,
FastAPI, and Streamlit.

> The included university documents are fictional sample data for demonstration.
> Replace them with verified institutional documents before real-world use.

## Architecture

- **Frontend:** Streamlit
- **Backend:** FastAPI
- **Agent workflow:** LangGraph
- **LLM:** Google Gemini
- **Retrieval:** Lightweight lexical document retrieval
- **Knowledge base:** Text and Markdown documents in `data/`

## Project Structure

```text
university_student_ai_assistant/
│
├── app.py
├── api.py
├── agents.py
├── rag.py
├── utils.py
├── requirements.txt
├── .env.example
├── data/
│   ├── course_database_systems.txt
│   ├── faq.txt
│   └── student_handbook.txt
└── README.md