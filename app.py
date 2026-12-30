
import os
import requests
import streamlit as st

# =========================================================
# 1. CONFIGURATION
# =========================================================

# Read backend URL from environment variables or Streamlit secrets.
API_URL = os.getenv("API_URL", "").strip()

if not API_URL:
    try:
        API_URL = st.secrets["API_URL"]
    except (KeyError, FileNotFoundError):
        API_URL = "http://127.0.0.1:8001"

API_URL = API_URL.rstrip("/")

CHAT_URL = f"{API_URL}/chat"
HEALTH_URL = f"{API_URL}/health"

st.set_page_config(
    page_title="Campus AI | University Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# 2. ORIGINAL CAMPUS AI DESIGN SYSTEM
# =========================================================

st.html("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --background: #0b1025;
    --sidebar: #151b38;
    --card: #20294b;
    --border: #354267;
    --purple: #7650e8;
    --text: #f5f6ff;
    --muted: #9ba9ce;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: var(--background) !important;
    color: var(--text);
}

/* MAIN PAGE */

[data-testid="stAppViewContainer"] {
    background: var(--background);
}

[data-testid="stHeader"] {
    background: transparent;
}

.main .block-container {
    max-width: 1450px;
    padding-top: 2.2rem;
    padding-bottom: 5rem;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #151b38,
        #11172f
    ) !important;

    border-right: 1px solid #354267;
}

[data-testid="stSidebar"] > div:first-child {
    padding: 1.4rem 0.9rem;
}

.sidebar-brand {
    color: #ffffff;
    font-size: 22px;
    font-weight: 800;
    margin-bottom: 8px;
}

.sidebar-subtitle {
    color: #aab6d5;
    font-size: 10px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

.sidebar-divider {
    border: none;
    border-top: 1px solid #354267;
    margin: 30px 0;
}

.sidebar-heading {
    color: #ffffff;
    font-size: 15px;
    font-weight: 700;
    margin-bottom: 15px;
}

/* SYSTEM STATUS */

.status-card {
    background: #f0fdf4;
    border-radius: 11px;
    padding: 19px 15px;
    margin: 15px 0;
}

.status-card,
.status-card * {
    color: #14532d !important;
    -webkit-text-fill-color: #14532d !important;
    opacity: 1 !important;
}

.status-card strong {
    font-size: 13px;
    font-weight: 700;
}

.status-offline {
    background: #fff1f2;
}

.status-offline,
.status-offline * {
    color: #9f1239 !important;
    -webkit-text-fill-color: #9f1239 !important;
}

.powered-text {
    color: #8796bc;
    font-size: 12px;
    margin-top: 15px;
}

/* SIDEBAR BUTTONS */

[data-testid="stSidebar"] .stButton > button {
    background: linear-gradient(
        100deg,
        #563ee5,
        #8735e8
    ) !important;

    color: #ffffff !important;
    border: none !important;
    border-radius: 11px;
    min-height: 43px;
    font-weight: 600;
}

[data-testid="stSidebar"] .stButton > button:hover {
    background: linear-gradient(
        100deg,
        #684bf0,
        #9947f0
    ) !important;
}

/* HERO BANNER */

.hero {
    background: linear-gradient(
        110deg,
        #4338ca 0%,
        #7938e8 52%,
        #2563eb 100%
    );

    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 21px;
    padding: 38px 40px;
    margin-bottom: 30px;

    box-shadow: 0 12px 35px rgba(0,0,0,0.18);
}

.hero h1 {
    color: #ffffff !important;
    font-size: 35px;
    font-weight: 800;
    margin: 0 0 18px 0;
}

.hero p {
    color: #f0edff !important;
    font-size: 14px;
    line-height: 1.9;
    margin: 0;
}

/* FEATURE CARDS */

.feature-card {
    background: linear-gradient(
        145deg,
        #253158,
        #1b2342
    );

    border: 1px solid #465580;
    border-radius: 17px;
    padding: 23px 22px;
    min-height: 145px;

    transition: all 0.2s ease;
}

.feature-card:hover {
    border-color: #9872ff;
    transform: translateY(-2px);
}

.feature-card h3 {
    color: #d7baff !important;
    font-size: 17px;
    font-weight: 700;
    margin: 0 0 15px 0;
}

.feature-card p {
    color: #e0e7ff !important;
    font-size: 12px;
    line-height: 1.8;
    margin: 0;
}

/* SECTION HEADINGS */

.section-heading {
    color: #d7baff;
    font-size: 19px;
    font-weight: 750;
    margin-top: 37px;
    margin-bottom: 20px;
}

/* SUGGESTED QUESTION BUTTONS */

.stButton > button {
    background: #202b50;
    color: #ffffff;
    border: 1px solid #354267;
    border-radius: 11px;
    font-size: 12px;
    font-weight: 500;
    min-height: 42px;
}

.stButton > button:hover {
    background: #303d69;
    border-color: #8965ed;
    color: #ffffff;
}

/* CONVERSATION */

[data-testid="stChatMessage"] {
    background: #1c2949;
    border: 1px solid #40517e;
    border-radius: 15px;
    padding: 13px 16px;
    margin-bottom: 13px;
}

[data-testid="stChatMessage"] p {
    color: #f1f4ff;
    font-size: 14px;
    line-height: 1.8;
}

/* CHAT INPUT */
/* Preserve Streamlit's original light input background. */

[data-testid="stBottom"] {
    background: #0b1025 !important;
}

[data-testid="stBottomBlockContainer"] {
    background: #0b1025 !important;
}

[data-testid="stChatInput"] {
    border: 1px solid #7650e8 !important;
    border-radius: 13px !important;
    box-shadow: 0 0 0 1px rgba(118,80,232,0.12);
}

[data-testid="stChatInput"] textarea {
    color: #26324b !important;
    -webkit-text-fill-color: #26324b !important;
    caret-color: #7650e8 !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #8490a5 !important;
    -webkit-text-fill-color: #8490a5 !important;
    opacity: 1 !important;
}

/* SOURCE DOCUMENTS */

[data-testid="stExpander"] {
    background: #1c2949;
    border: 1px solid #354267;
    border-radius: 12px;
}

[data-testid="stExpander"] summary {
    color: #d7baff !important;
}

/* FOOTER */

.footer {
    text-align: center;
    color: #8493b8;
    font-size: 12px;
    margin-top: 45px;
    padding: 20px;
}

/* Fix invisible AI response text */
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] li,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] span,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] strong,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h1,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h2,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h3 {
    color: #ffffff !important;
}

</style>
""")

# =========================================================
# 3. SESSION STATE
# =========================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "question_count" not in st.session_state:
    st.session_state.question_count = 0

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# =========================================================
# 4. BACKEND STATUS
# =========================================================

def check_backend():

    try:
        response = requests.get(
            HEALTH_URL,
            timeout=4
        )

        return response.status_code == 200

    except requests.RequestException:
        return False


backend_online = check_backend()


# =========================================================
# 5. SIDEBAR
# =========================================================

with st.sidebar:

    st.html("""
    <div class="sidebar-brand">
        🎓 Campus AI
    </div>

    <div class="sidebar-subtitle">
        Your University Learning Companion
    </div>

    <hr class="sidebar-divider">

    <div class="sidebar-heading">
        🖥 System Status
    </div>
    """)

    if backend_online:

        st.html("""
        <div class="status-card">
            <strong>● AI Backend Connected</strong>
        </div>
        """)

    else:

        st.html("""
        <div class="status-card status-offline">
            <strong>● AI Backend Offline</strong>
        </div>
        """)

    st.html("""
    <div class="powered-text">
        Powered by Google Gemini
    </div>

    <hr class="sidebar-divider">

    <div class="sidebar-heading">
        💬 Navigation
    </div>
    """)

    if st.button(
        "＋ New Conversation",
        use_container_width=True,
        key="new_conversation"
    ):

        st.session_state.messages = []
        st.session_state.question_count = 0
        st.session_state.pending_question = None

        st.rerun()

    st.html("""
    <div class="sidebar-heading" style="margin-top:30px;">
        🕒 Current Conversation
    </div>
    """)

    st.markdown(
        f"**{st.session_state.question_count} questions asked**"
    )

    st.html("""
    <hr class="sidebar-divider">
    """)


# =========================================================
# 6. WELCOME BANNER
# =========================================================

st.html("""
<div class="hero">

    <h1>
        🎓 Welcome to Campus AI
    </h1>

    <p>
        Your intelligent university companion.
        <br>
        Ask questions, explore course materials,
        and get academic support.
    </p>

</div>
""")


# =========================================================
# 7. FEATURE CARDS
# =========================================================

col1, col2, col3 = st.columns(
    3,
    gap="medium"
)

with col1:

    st.html("""
    <div class="feature-card">

        <h3>
            📚 Course Assistant
        </h3>

        <p>
            Explore course outlines, topics, lecture materials
            and learning resources.
        </p>

    </div>
    """)

with col2:

    st.html("""
    <div class="feature-card">

        <h3>
            🧠 Smart Answers
        </h3>

        <p>
            Get AI-generated answers based on your
            university knowledge base.
        </p>

    </div>
    """)

with col3:

    st.html("""
    <div class="feature-card">

        <h3>
            🔎 Verified Sources
        </h3>

        <p>
            See which university documents support
            your answers.
        </p>

    </div>
    """)


# =========================================================
# 8. SUGGESTED QUESTIONS
# =========================================================

st.html("""
<div class="section-heading">
    💡 Suggested Questions
</div>
""")

suggestions = [
    "What topics are covered in the database systems course outline?",
    "Explain the university admission requirements.",
    "What academic documents are available?"
]

suggestion_cols = st.columns(3)

for index, question in enumerate(suggestions):

    with suggestion_cols[index]:

        if st.button(
            question,
            key=f"suggestion_{index}",
            use_container_width=True
        ):

            st.session_state.pending_question = question
            st.rerun()


# =========================================================
# 9. API FUNCTION
# =========================================================

def ask_assistant(question):

    try:

        response = requests.post(
            CHAT_URL,
            json={
                "question": question
            },
            timeout=300
        )

        response.raise_for_status()

        result = response.json()

        return {
            "success": True,
            "answer": result.get(
                "answer",
                "I could not generate an answer."
            ),
            "sources": result.get("sources", []),
            "evidence_found": result.get("evidence_found"),
            "evaluation_status": result.get(
                "evaluation_status"
            ),
            "verification_reason": result.get(
                "verification_reason"
            )
        }

    except requests.Timeout:

        return {
            "success": False,
            "answer": (
                "The request timed out. "
                "Please try again."
            )
        }

    except requests.RequestException as error:

        return {
            "success": False,
            "answer": (
                f"Could not connect to the backend: {error}"
            )
        }

    except (ValueError, TypeError) as error:

        return {
            "success": False,
            "answer": f"Invalid API response: {error}"
        }


# =========================================================
# 10. SOURCE DOCUMENT DISPLAY
# =========================================================

def display_sources(sources):

    if not sources:
        return

    with st.expander("📄 View Verified Sources"):

        for index, source in enumerate(
            sources,
            start=1
        ):

            if isinstance(source, dict):

                name = (
                    source.get("source")
                    or source.get("filename")
                    or source.get("name")
                    or f"Document {index}"
                )

                st.markdown(f"**{index}. {name}**")

                content = source.get("content")

                if content:
                    st.caption(str(content)[:1200])

            else:

                st.markdown(f"**{index}. {source}**")


# =========================================================
# 11. CONVERSATION
# =========================================================

st.html("""
<div class="section-heading">
    💬 Conversation
</div>
""")


# =========================================================
# 12. DISPLAY CONVERSATION HISTORY
# =========================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            display_sources(
                message.get("sources", [])
            )

            status = message.get("evaluation_status")

            if status:
                st.caption(
                    f"Evaluation Status: {status}"
                )

            reason = message.get("verification_reason")

            if reason:
                st.caption(
                    f"Verification: {reason}"
                )

            evidence = message.get("evidence_found")

            if evidence is not None:
                st.caption(
                    f"Evidence Found: {evidence}"
                )


# =========================================================
# 13. PROCESS QUESTION
# =========================================================

def process_question(question):

    question = question.strip()

    if not question:
        return

    # Save user message

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    st.session_state.question_count += 1

    # Display user message

    with st.chat_message("user"):
        st.markdown(question)

    # Backend availability

    if not check_backend():

        error_message = (
            "The AI backend is offline. "
            "Please start the FastAPI server."
        )

        st.session_state.messages.append({
            "role": "assistant",
            "content": error_message
        })

        with st.chat_message("assistant"):
            st.error(error_message)

        return

    # Generate answer

    with st.chat_message("assistant"):

        with st.spinner(
            "Campus AI is searching your university knowledge base..."
        ):

            result = ask_assistant(question)

        answer = result["answer"]

        if not result["success"]:

            st.error(answer)

        else:

            st.markdown(answer)

            display_sources(
                result.get("sources", [])
            )

            if result.get("evaluation_status"):

                st.caption(
                    f"Evaluation Status: "
                    f"{result['evaluation_status']}"
                )

            if result.get("verification_reason"):

                st.caption(
                    f"Verification: "
                    f"{result['verification_reason']}"
                )

            if result.get("evidence_found") is not None:

                st.caption(
                    f"Evidence Found: "
                    f"{result['evidence_found']}"
                )

        # Store assistant response

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "sources": result.get("sources", []),
            "evaluation_status": result.get(
                "evaluation_status"
            ),
            "verification_reason": result.get(
                "verification_reason"
            ),
            "evidence_found": result.get(
                "evidence_found"
            )
        })


# =========================================================
# 14. CHAT INPUT
# =========================================================

user_question = st.chat_input(
    "Ask anything about your university..."
)

pending_question = st.session_state.pending_question

if pending_question:
    st.session_state.pending_question = None

question_to_process = user_question or pending_question

if question_to_process:

    process_question(question_to_process)

    st.rerun()


# =========================================================
# 15. FOOTER
# =========================================================

st.html("""
<div class="footer">

    Campus AI | University Student Assistant

    <br><br>

    Powered by Streamlit • FastAPI • LangGraph • Google Gemini

</div>
""")
