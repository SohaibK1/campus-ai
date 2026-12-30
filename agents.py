
import re
from typing import TypedDict, List, Literal
from langgraph.graph import StateGraph, END

from rag import retrieve, answer_question, verify_answer


EvaluationStatus = Literal[
    "supported",
    "insufficient_evidence",
    "unsupported"
]


class AssistantState(TypedDict):
    question: str
    contexts: List[dict]
    answer: str
    sources: List[str]
    retrieval_succeeded: bool
    grounded: bool
    evaluation_status: EvaluationStatus
    verification_reason: str


def retrieval_node(state: AssistantState):
    contexts = retrieve(state["question"], k=4)

    return {
        "contexts": contexts,
        "retrieval_succeeded": bool(contexts)
    }


def response_node(state: AssistantState):
    contexts = state.get("contexts", [])

    if not contexts:
        return {
            "answer": (
                "I couldn't find supporting information "
                "in the university knowledge base. "
                "Please consult the official university "
                "portal or relevant office."
            ),
            "sources": []
        }

    result = answer_question(
        state["question"],
        contexts
    )

    return {
        "answer": result["answer"],
        "sources": result["sources"]
    }


def contains_missing_information(answer: str) -> bool:
    """
    Detect answers that explicitly state that
    requested information is unavailable.
    """

    answer_lower = answer.lower()

    missing_patterns = [
        r"\bnot provided\b",
        r"\bnot mentioned\b",
        r"\bnot available\b",
        r"\bnot specified\b",
        r"\bnot found\b",
        r"\bno mention of\b",
        r"\bdoes not mention\b",
        r"\bdoesn't mention\b",
        r"\bdoes not contain\b",
        r"\bdoesn't contain\b",
        r"\bcouldn't find\b",
        r"\bcannot find\b",
        r"\bunable to find\b",
        r"\binsufficient information\b",
        r"\bnot included in\b",
        r"\bno information about\b",
        r"\bno supporting information\b"
    ]

    return any(
        re.search(pattern, answer_lower)
        for pattern in missing_patterns
    )


def evaluation_node(state: AssistantState):

    contexts = state.get("contexts", [])
    answer = state.get("answer", "")

    # Case 1: No retrieved documents or answer
    if not contexts or not answer.strip():
        return {
            "grounded": False,
            "evaluation_status": "insufficient_evidence",
            "verification_reason": (
                "There is not enough information "
                "to verify the answer."
            )
        }

    # Case 2: Answer explicitly identifies missing information
    if contains_missing_information(answer):
        return {
            "grounded": False,
            "evaluation_status": "insufficient_evidence",
            "verification_reason": (
                "The answer indicates that the requested "
                "information is not available in the "
                "retrieved university documents."
            )
        }

    # Case 3: Verify answer against retrieved documents
    try:
        result = verify_answer(
            state["question"],
            answer,
            contexts
        )

        status = result.get("status", "unsupported")

        if status not in [
            "supported",
            "insufficient_evidence",
            "unsupported"
        ]:
            status = "unsupported"

        return {
            "grounded": status == "supported",
            "evaluation_status": status,
            "verification_reason": result.get(
                "reason",
                "Verification completed."
            )
        }

    except Exception as error:
        return {
            "grounded": False,
            "evaluation_status": "unsupported",
            "verification_reason": (
                f"Verification failed: {str(error)}"
            )
        }


def build_graph():

    graph = StateGraph(AssistantState)

    graph.add_node("retrieve", retrieval_node)
    graph.add_node("respond", response_node)
    graph.add_node("evaluate", evaluation_node)

    graph.set_entry_point("retrieve")

    graph.add_edge("retrieve", "respond")
    graph.add_edge("respond", "evaluate")
    graph.add_edge("evaluate", END)

    return graph.compile()


assistant_graph = build_graph()


def run_assistant(question: str):

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    result = assistant_graph.invoke({
        "question": question.strip(),
        "contexts": [],
        "answer": "",
        "sources": [],
        "retrieval_succeeded": False,
        "grounded": False,
        "evaluation_status": "insufficient_evidence",
        "verification_reason": ""
    })

    return result
