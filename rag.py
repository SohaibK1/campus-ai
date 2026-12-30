import json
import logging
import re
from collections import Counter
from functools import lru_cache
from math import log, sqrt

from google import genai
from google.genai import types

from utils import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    DATA_DIR,
)

logger = logging.getLogger(__name__)

_gemini_client = None


# ==========================================
# DOCUMENT LOADING
# ==========================================

def tokenize(text: str):
    return re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())


@lru_cache(maxsize=1)
def load_documents():
    documents = []

    if not DATA_DIR.exists():
        logger.warning("University data directory does not exist.")
        return documents

    for path in sorted(DATA_DIR.glob("*")):

        if path.suffix.lower() not in {".txt", ".md"}:
            continue

        try:
            content = path.read_text(encoding="utf-8").strip()

            if content:
                documents.append({
                    "text": content,
                    "source": path.name,
                    "tokens": Counter(tokenize(content)),
                })

        except (OSError, UnicodeError):
            logger.exception("Could not read a university document.")

    logger.info("Loaded %s university documents.", len(documents))

    return documents


# ==========================================
# LIGHTWEIGHT DOCUMENT RETRIEVAL
# ==========================================

def retrieve(question: str, k: int = 4):

    if not question or not question.strip():
        return []

    documents = load_documents()

    if not documents:
        return []

    query_tokens = set(tokenize(question))

    if not query_tokens:
        return []

    document_count = len(documents)

    # Calculate inverse document frequency.
    idf = {}

    for token in query_tokens:

        containing_docs = sum(
            1 for document in documents
            if document["tokens"].get(token, 0) > 0
        )

        idf[token] = log(
            1 + document_count / (1 + containing_docs)
        )

    results = []

    for document in documents:

        score = 0.0

        for token in query_tokens:

            frequency = document["tokens"].get(token, 0)

            if frequency:
                score += idf[token] * min(frequency, 3)

        # Give a small bonus to exact phrase matches.
        if question.lower().strip() in document["text"].lower():
            score += 2.0

        if score > 0:

            results.append({
                "text": document["text"],
                "source": document["source"],
                "distance": None,
                "score": score / sqrt(len(query_tokens)),
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:max(1, min(k, 10))]


# ==========================================
# PROMPT BUILDER
# ==========================================

def build_prompt(question: str, contexts: list):

    context_text = "\n\n".join(
        f"[University Information]\n{item['text']}"
        for item in contexts
    )

    return f"""
You are a reliable University Student AI Assistant.

Answer student questions using ONLY the supplied documents.

STRICT RULES:

1. Use only information found in the supplied context.
2. Never invent courses, policies, fees, deadlines,
   dates, grades, phone numbers, or university requirements.
3. Preserve every relevant fact from the documents.
4. If the document contains a numbered list,
   reproduce every relevant numbered item.
5. Never skip, merge, truncate, or reorder list items.
6. Keep technical terminology accurate.
7. Do not combine unrelated topics.
8. If information is missing, clearly explain what is missing.
9. Preserve fictional and demonstration content labels.
10. Do not claim information is official unless documents support it.
11. Write complete and clear sentences.
12. Organize longer answers using numbered lists or bullets.
13. Never mention internal file paths or retrieval metadata.
14. Do not unnecessarily repeat disclaimers.

BEFORE SUBMITTING YOUR ANSWER:

- Check that every relevant topic is included.
- Check that numbering is correct.
- Check that no sentence is incomplete.
- Check that no unrelated information is added.

CONTEXT:

{context_text}

STUDENT QUESTION:

{question}

Write a clear, complete and helpful answer.
"""


# ==========================================
# GEMINI CLIENT
# ==========================================

def get_gemini_client():

    global _gemini_client

    if _gemini_client is None:
        _gemini_client = genai.Client(
            api_key=GEMINI_API_KEY
        )

    return _gemini_client


# ==========================================
# GEMINI RESPONSE GENERATION
# ==========================================

def generate_response(prompt: str):

    client = get_gemini_client()

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.1,
            max_output_tokens=900,
            system_instruction=(
                "You are a precise university student assistant. "
                "Follow supplied documents strictly. Never invent "
                "information. Preserve complete numbered lists."
            )
        )
    )

    answer = response.text

    if not answer:
        raise ValueError("Gemini returned an empty response.")

    return answer.strip()


# ==========================================
# ANSWER GENERATION
# ==========================================

def answer_question(question: str, contexts=None):

    if not question or not question.strip():
        return {
            "answer": "Please enter a valid question.",
            "sources": []
        }

    if contexts is None:
        contexts = retrieve(question)

    if not contexts:
        return {
            "answer": (
                "I couldn't find supporting information "
                "in the current university knowledge base. "
                "Please check the official university source "
                "or contact the relevant office."
            ),
            "sources": []
        }

    prompt = build_prompt(question, contexts)

    answer = generate_response(prompt)

    sources = sorted({
        item.get("source", "unknown")
        for item in contexts
    })

    return {
        "answer": answer,
        "sources": sources
    }


# ==========================================
# ANSWER VERIFICATION
# ==========================================

def verify_answer(
    question: str,
    answer: str,
    contexts: list
):

    if not contexts or not answer or not answer.strip():
        return {
            "status": "insufficient_evidence",
            "reason": "Missing answer or supporting documents."
        }

    context_text = "\n\n".join(
        item.get("text", "")
        for item in contexts
    )

    prompt = f"""
You are a strict answer verification system.

Evaluate the generated answer using ONLY
the supplied university documents.

STUDENT QUESTION:
{question}

SUPPLIED DOCUMENTS:
{context_text}

GENERATED ANSWER:
{answer}

VERIFICATION RULES:

1. Check every factual claim against the documents.
2. Do not use outside knowledge.
3. Check whether the answer addresses the question.
4. Check whether all relevant numbered topics are included.
5. Detect missing, merged, or incomplete list items.
6. Detect invented information.
7. If all important claims are supported and complete,
   use supported.
8. If claims are contradicted or invented, use unsupported.
9. If requested information is absent, use insufficient_evidence.
10. An answer correctly stating that information is absent
    should receive insufficient_evidence.

Return ONLY a valid JSON object:

{{
    "status": "supported",
    "reason": "Brief explanation"
}}

Allowed statuses:
- supported
- unsupported
- insufficient_evidence
"""

    try:

        client = get_gemini_client()

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0,
                max_output_tokens=400,
                response_mime_type="application/json",
                system_instruction=(
                    "You are a strict answer verification system. "
                    "Return only valid JSON."
                )
            )
        )

        result = response.text

        if not result:
            raise ValueError("Empty verification response.")

        data = json.loads(result)

        status = data.get("status")
        reason = data.get("reason", "Verification completed.")

        allowed_statuses = {
            "supported",
            "unsupported",
            "insufficient_evidence"
        }

        if status not in allowed_statuses:
            raise ValueError("Invalid verification status.")

        return {
            "status": status,
            "reason": str(reason)
        }

    except Exception:
        logger.exception("Answer verification failed.")

        return {
            "status": "insufficient_evidence",
            "reason": (
                "Answer verification could not be completed. "
                "Please try again."
            )
        }


# ==========================================
# RETRIEVAL DIAGNOSTICS
# ==========================================

def test_retrieval(question: str, k: int = 5):

    results = retrieve(question, k=k)

    if not results:
        print("No documents retrieved.")
        return

    print("\nRETRIEVAL RESULTS")
    print("=" * 60)

    for index, item in enumerate(results, start=1):

        print(f"\nResult {index}")
        print(f"Source: {item['source']}")
        print(f"Score: {item['score']}")
        print("-" * 40)
        print(item["text"][:1000])

    print("\n" + "=" * 60)