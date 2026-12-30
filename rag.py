import json
import chromadb
import ollama

from sentence_transformers import SentenceTransformer
from google import genai
from google.genai import types

from utils import (
    LLM_PROVIDER,
    OLLAMA_MODEL,
    OPENAI_MODEL,
    OPENAI_API_KEY,
    GEMINI_API_KEY,
    GEMINI_MODEL,
    EMBEDDING_MODEL,
    CHROMA_DIR,
    COLLECTION_NAME,
)


# ==========================================
# CACHED RESOURCES
# ==========================================

_embedder = None
_collection = None
_openai_client = None
_gemini_client = None


# ==========================================
# DATABASE AND EMBEDDING INITIALIZATION
# ==========================================

def get_retriever():

    global _embedder, _collection

    if _embedder is None:

        _embedder = SentenceTransformer(
            EMBEDDING_MODEL
        )

        client = chromadb.PersistentClient(
            path=CHROMA_DIR
        )

        _collection = client.get_or_create_collection(
            name=COLLECTION_NAME
        )

    return _embedder, _collection


# ==========================================
# DOCUMENT RETRIEVAL
# ==========================================

def retrieve(question: str, k: int = 4):

    if not question or not question.strip():
        return []

    embedder, collection = get_retriever()

    if collection.count() == 0:
        return []

    vector = embedder.encode(
        [question.strip()],
        normalize_embeddings=True
    ).tolist()

    result = collection.query(
        query_embeddings=vector,
        n_results=min(k, collection.count()),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    rows = []

    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]
    distances = result.get("distances", [[]])[0]

    for doc, meta, distance in zip(
        documents,
        metadatas,
        distances
    ):

        if doc and doc.strip():

            rows.append({
                "text": doc,
                "source": (meta or {}).get(
                    "source", "unknown"
                ),
                "distance": (
                    float(distance)
                    if distance is not None
                    else None
                )
            })

    return rows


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
13. NEVER mention document filenames or file extensions.
14. NEVER mention internal file paths or retrieval metadata.
15. Do not refer to sources using technical filenames.
16. Answer directly without discussing where the information
    was retrieved from.
17. Keep the conversational answer separate from source metadata.
18. Do not unnecessarily repeat disclaimers.

BEFORE SUBMITTING YOUR ANSWER:

- Check that every relevant topic is included.
- Check that numbering is correct.
- Check that no sentence is incomplete.
- Check that no unrelated information is added.
- Check that no filenames appear anywhere in the answer.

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

    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is missing from .env."
        )

    if _gemini_client is None:
        _gemini_client = genai.Client(
            api_key=GEMINI_API_KEY
        )

    return _gemini_client


# ==========================================
# OLLAMA LLM
# ==========================================

def generate_with_ollama(prompt: str):

    response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a precise university student "
                    "assistant. Follow supplied documents "
                    "strictly and never invent information. "
                    "Preserve complete numbered lists."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        options={
            "temperature": 0.1,
            "num_predict": 900
        }
    )

    return (
        response.message.content or ""
    ).strip()


# ==========================================
# OPENAI LLM
# ==========================================

def generate_with_openai(prompt: str):

    global _openai_client

    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY is missing.")

    if _openai_client is None:

        from openai import OpenAI

        _openai_client = OpenAI(
            api_key=OPENAI_API_KEY
        )

    response = _openai_client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a precise university student "
                    "assistant. Never invent information. "
                    "Preserve complete numbered lists."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1,
        max_completion_tokens=900
    )

    return (
        response.choices[0].message.content or ""
    ).strip()


# ==========================================
# GOOGLE GEMINI LLM
# ==========================================

def generate_with_gemini(prompt: str):

    client = get_gemini_client()

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.1,
            max_output_tokens=900,
            system_instruction=(
                "You are a precise university student "
                "assistant. Follow supplied documents "
                "strictly. Never invent information. "
                "Preserve complete numbered lists."
            )
        )
    )

    answer = response.text

    if not answer:
        raise ValueError(
            "Gemini returned an empty response."
        )

    return answer.strip()


# ==========================================
# LLM PROVIDER ROUTER
# ==========================================

def generate_response(prompt: str):

    if LLM_PROVIDER == "ollama":
        return generate_with_ollama(prompt)

    elif LLM_PROVIDER == "openai":
        return generate_with_openai(prompt)

    elif LLM_PROVIDER == "gemini":
        return generate_with_gemini(prompt)

    raise ValueError(
        f"Unsupported LLM provider: {LLM_PROVIDER}"
    )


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

    prompt = build_prompt(
        question,
        contexts
    )

    answer = generate_response(prompt)

    if not answer:
        answer = (
            "I couldn't generate a complete answer. "
            "Please try asking again."
        )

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
            "reason": (
                "Missing answer or supporting documents."
            )
        }

    context_text = "\n\n".join(
        f"[Source: {item.get('source', 'unknown')}]\n"
        f"{item.get('text', '')}"
        for item in contexts
    )

    prompt = f"""
You are a strict answer verification system
for a university student AI assistant.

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
7. If all important claims are supported AND the answer
   is complete, use supported.
8. If claims are contradicted or invented, use unsupported.
9. If requested information is absent, use insufficient_evidence.
10. An answer correctly stating that information is absent
    should receive insufficient_evidence.
11. Preserve fictional and demonstration distinctions.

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

        # OLLAMA VERIFICATION

        if LLM_PROVIDER == "ollama":

            response = ollama.chat(
                model=OLLAMA_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a strict verification system. "
                            "Return only a valid JSON object."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                format="json",
                options={
                    "temperature": 0,
                    "num_predict": 400
                }
            )

            result = (
                response.message.content or ""
            ).strip()

        # OPENAI VERIFICATION

        elif LLM_PROVIDER == "openai":

            global _openai_client

            if _openai_client is None:

                from openai import OpenAI

                _openai_client = OpenAI(
                    api_key=OPENAI_API_KEY
                )

            response = _openai_client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a strict verification system. "
                            "Return valid JSON only."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={
                    "type": "json_object"
                },
                temperature=0
            )

            result = (
                response.choices[0].message.content or ""
            ).strip()

        # GEMINI VERIFICATION

        elif LLM_PROVIDER == "gemini":

            client = get_gemini_client()

            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0,
                    max_output_tokens=400,
                    response_mime_type="application/json",
                    system_instruction=(
                        "You are a strict answer verification "
                        "system. Return only valid JSON."
                    )
                )
            )

            result = (
                response.text or ""
            ).strip()

        else:

            raise ValueError(
                f"Unsupported LLM provider: {LLM_PROVIDER}"
            )

        if not result:
            raise ValueError(
                "The verification model returned empty content."
            )

        data = json.loads(result)

        status = data.get("status")
        reason = data.get(
            "reason",
            "No explanation provided."
        )

        allowed_statuses = {
            "supported",
            "unsupported",
            "insufficient_evidence"
        }

        if status not in allowed_statuses:
            raise ValueError(
                f"Invalid verification status: {status}"
            )

        return {
            "status": status,
            "reason": str(reason)
        }

    except Exception as error:

        return {
            "status": "insufficient_evidence",
            "reason": (
                "Verification could not be completed: "
                f"{error}"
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
        print(f"Distance: {item.get('distance')}")
        print("-" * 40)
        print(item["text"][:1000])

    print("\n" + "=" * 60)