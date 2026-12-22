
import json
import re
from pathlib import Path

import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------------- CONFIGURATION ----------------

BASE = Path(__file__).parent
THRESHOLD = 0.22

st.set_page_config(
    page_title="REC NEXA | Raghu Engineering College",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

STOPWORDS = set(
    "a an the is are was am be do does did i me my we you your "
    "of for to in on at and or what which when where who how "
    "can could will would there any about please tell know want "
    "college much many get".split()
)

SYNONYMS = {
    "fees": "fee",
    "tuition": "fee",
    "cost": "fee",
    "courses": "course",
    "branches": "branch",
    "hostels": "hostel",
    "placements": "placement",
    "jobs": "placement",
    "job": "placement",
    "timing": "timings",
    "exams": "exam",
    "scholarships": "scholarship",
    "documents": "document",
}

GREETINGS = {
    "hi", "hello", "hey",
    "good morning", "good afternoon", "good evening"
}

FALLBACK_ANSWER = (
    "I'm sorry! I couldn't find the exact information you're looking for. "
    "Please contact the concerned department or college administration "
    "for accurate details. I'm here to help with other college-related questions!"
)

# ---------------- TEXT PROCESSING ----------------

def clean(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return " ".join(
        SYNONYMS.get(word, word)
        for word in words
        if word not in STOPWORDS
    )


# ---------------- LOAD FAQ DATA ----------------

@st.cache_resource
def load_bot():
    faq_file = BASE / "faqs.json"

    if not faq_file.exists():
        raise FileNotFoundError("faqs.json file not found!")

    faqs = json.loads(
        faq_file.read_text(encoding="utf-8")
    )

    if not faqs:
        raise ValueError("faqs.json contains no FAQs.")

    corpus = [
        clean(question)
        for faq in faqs
        for question in faq["questions"]
    ]

    owners = [
        faq
        for faq in faqs
        for _ in faq["questions"]
    ]

    if not corpus or not any(corpus):
        raise ValueError("No valid FAQ questions found.")

    word_vec = TfidfVectorizer(ngram_range=(1, 2))
    char_vec = TfidfVectorizer(
        analyzer="char_wb",
        ngram_range=(3, 4)
    )

    word_matrix = word_vec.fit_transform(corpus)
    char_matrix = char_vec.fit_transform(corpus)

    return owners, word_vec, char_vec, word_matrix, char_matrix


# ---------------- CHATBOT ENGINE ----------------

def find_match(message):

    greeting = message.lower().strip(" !.?")
    if greeting in {"how are you", "how are u", "how are you doing"}:
        return (
            "I'm doing great! Thank you for asking. 😊 "
            "I'm REC NEXA, your college information assistant. "
            "How can I help you today?",
            "Greeting",
            1.0
        )

    if greeting in GREETINGS:
        return (
            "Hello! Welcome to REC NEXA. "
            "How can I help you with Raghu Engineering College?",
            "Greeting",
            1.0
        )

    owners, word_vec, char_vec, word_matrix, char_matrix = load_bot()

    text = clean(message)

    if not text:
        return FALLBACK_ANSWER, "Help Desk", 0.0

    word_scores = cosine_similarity(
        word_vec.transform([text]),
        word_matrix
    )[0]

    char_scores = cosine_similarity(
        char_vec.transform([text]),
        char_matrix
    )[0]

    scores = 0.5 * word_scores + 0.5 * char_scores

    best = int(scores.argmax())
    best_score = float(scores[best])

    if best_score >= THRESHOLD:
        return (
            owners[best]["answer"],
            owners[best]["category"],
            best_score
        )

    return FALLBACK_ANSWER, "Help Desk", best_score


def get_answer(message):
    answer, _, _ = find_match(message)
    return answer


# ---------------- DESIGN ----------------

def inject_styles():

    st.markdown("""
    <style>

    @import url(
        'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
    );

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: linear-gradient(
            180deg,
            #ecfdf5,
            #f0fdf4,
            #ffffff
        );
    }

    .block-container {
        max-width: 900px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    [data-testid="stSidebar"] {
        background: #f0fdf4;
        border-right: 1px solid #bbf7d0;
    }

    .rec-brand {
        background: linear-gradient(
            135deg,
            #064e3b,
            #16a34a
        );
        padding: 22px;
        border-radius: 16px;
        color: white;
        text-align: center;
        margin-bottom: 20px;
    }

    .rec-brand h1 {
        font-size: 30px;
        font-weight: 800;
        margin: 0;
    }

    .rec-brand p {
        font-size: 13px;
        margin-top: 8px;
    }

    .rec-hero {
        text-align: center;
        padding: 25px 10px;
    }

    .rec-hero h1 {
        font-size: 38px;
        font-weight: 800;
        color: #0f2557;
    }

    .rec-hero p {
        color: #64748b;
        font-size: 15px;
    }

    .rec-card {
        background: white;
        padding: 17px;
        border-radius: 14px;
        border: 1px solid #e2e8f0;
        margin-bottom: 12px;
    }

    .rec-card h4 {
        color: #0f2557;
        margin: 0;
        font-size: 16px;
    }

    .rec-card p {
        color: #64748b;
        font-size: 12px;
        margin-bottom: 0;
    }

    .stButton button {
        border-radius: 10px;
        font-weight: 600;
    }

    [data-testid="stChatMessage"] {
        border-radius: 14px;
    }

    .rec-footer {
        text-align: center;
        color: #94a3b8;
        font-size: 12px;
        padding: 20px;
    }

    </style>
    """, unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

def sidebar():

    with st.sidebar:

        st.markdown("""
        <div class="rec-brand">
            <h1>🎓 REC NEXA</h1>
            <p>Raghu Engineering College</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### Navigation")

        if st.button("🏠 New Conversation", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

        st.markdown("---")

        st.markdown("### About REC NEXA")

        st.write(
            "Your AI-powered college information assistant. "
            "Ask questions about courses, admissions, fees, "
            "placements, facilities and more."
        )

        st.markdown("---")

        st.markdown("**Developed for Raghu Engineering College**")


# ---------------- MAIN APPLICATION ----------------

def main():

    inject_styles()
    sidebar()

    st.markdown("""
    <div class="rec-hero">
        <h1>REC NEXA</h1>
        <p>Your Smart College Information Assistant</p>
        <p>Ask anything about Raghu Engineering College.</p>
    </div>
    """, unsafe_allow_html=True)

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Starter questions

    if not st.session_state.messages:

        st.markdown("### ✨ Suggested Questions")

        questions = [
            "What courses are offered?",
            "What is the fee structure?",
            "Is hostel available?",
            "How are the placements?",
            "How can I apply for admission?",
            "How can I contact the college?"
        ]

        columns = st.columns(2)

        for i, question in enumerate(questions):

            with columns[i % 2]:

                if st.button(
                    question,
                    key=f"starter_{i}",
                    use_container_width=True
                ):
                    st.session_state.pending_question = question
                    st.rerun()

    # Display previous messages

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Handle starter question

    prompt = st.session_state.pop("pending_question", None)

    # Chat input

    user_input = st.chat_input(
        "Ask your question about Raghu Engineering College..."
    )

    if user_input:
        prompt = user_input

    if prompt:

        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):

            with st.spinner("REC NEXA is thinking..."):

                try:
                    answer = get_answer(prompt)
                except Exception as error:
                    answer = (
                        "Sorry, something went wrong while loading "
                        "college information. Please check your FAQ file. "
                        f"Error: {error}"
                    )

            st.markdown(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

    st.markdown("""
    <div class="rec-footer">
        REC NEXA | Raghu Engineering College
        <br>
        Smart Information. Simple Answers.
    </div>
    """, unsafe_allow_html=True)


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    main()
