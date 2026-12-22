import html
import json
import re
from pathlib import Path

import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE = Path(__file__).parent
THRESHOLD = 0.22

STOPWORDS = set(
    "a an the is are was am be do does did i me my we you your of for to in on at "
    "and or what which when where who how can could will would there any about "
    "please tell know want college much many get".split()
)
SYNONYMS = {
    "fees": "fee",
    "tuition": "fee",
    "cost": "fee",
    "courses": "course",
    "branches": "branch",
    "hostels": "hostel",
    "placements": "placement",
    "job": "placement",
    "jobs": "placement",
    "timing": "timings",
    "exams": "exam",
    "scholarships": "scholarship",
    "documents": "document",
}
GREETINGS = {"hi", "hello", "hey", "good morning", "good afternoon", "good evening"}
FALLBACK_ANSWER = (
    "I'm sorry! I couldn't find the exact information you're looking for. "
    "Please contact the concerned department or college administration for accurate details. "
    "I'm here to help you with other college-related questions!"
)

TOPIC_ICONS = {
    "About": "🏛️",
    "Courses": "📚",
    "Timings": "🕒",
    "Exams": "📝",
    "Admissions": "🎯",
    "Fees": "💳",
    "Placements": "💼",
    "Facilities": "🏫",
    "Contact": "📞",
}

STARTER_QUESTIONS = [
    ("📚", "What courses are offered?", "B.Tech & M.Tech programmes"),
    ("💳", "What is the fee structure?", "Tuition & office fee info"),
    ("🏠", "Is hostel available?", "Student accommodation details"),
    ("💼", "How are the placements?", "Training & top recruiters"),
    ("🎯", "How can I apply for admission?", "AP EAPCET & GATE process"),
    ("📞", "How can I contact the college?", "Phone, email & campus address"),
]


# ---------- Backend ----------
def clean(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return " ".join(SYNONYMS.get(w, w) for w in words if w not in STOPWORDS)


@st.cache_resource
def load_bot():
    faqs = json.loads((BASE / "faqs.json").read_text(encoding="utf-8"))
    corpus = [clean(q) for f in faqs for q in f["questions"]]
    owners = [f for f in faqs for _ in f["questions"]]
    word_vec = TfidfVectorizer(ngram_range=(1, 2))
    char_vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 4))
    return (
        owners,
        word_vec,
        char_vec,
        word_vec.fit_transform(corpus),
        char_vec.fit_transform(corpus),
    )


def find_match(message):
    """Return (answer, category, score) for a user query."""
    cleaned_greeting = message.lower().strip(" !.?")
    if cleaned_greeting in GREETINGS:
        return "Hello! Ask me your queries about Raghu Engineering College.", "Greeting", 1.0

    owners, word_vec, char_vec, word_m, char_m = load_bot()
    text = clean(message)
    if not text:
        return FALLBACK_ANSWER, "Help Desk", 0.0

    scores = (
        0.5 * cosine_similarity(word_vec.transform([text]), word_m)[0]
        + 0.5 * cosine_similarity(char_vec.transform([text]), char_m)[0]
    )
    best = int(scores.argmax())
    best_score = float(scores[best])
    if best_score >= THRESHOLD:
        return owners[best]["answer"], owners[best]["category"], best_score
    return FALLBACK_ANSWER, "Help Desk", best_score


def get_answer(message):
    answer, _, _ = find_match(message)
    return answer


# ---------- Styling ----------
def inject_styles():
    st.markdown(
        """<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

.stApp {
    background: linear-gradient(180deg, #f0f5fc 0%, #f8fafc 45%, #f1f5f9 100%);
}

.block-container {
    max-width: 860px;
    padding-top: 1.5rem;
    padding-bottom: 5.5rem;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background: #ffffff;
    border-right: 1px solid #e2e8f0;
}

[data-testid="stSidebar"] .block-container {
    padding-top: 1.25rem;
    padding-bottom: 1.5rem;
}

.rec-sidebar-brand {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 0.75rem 0.9rem;
    border-radius: 14px;
    background: linear-gradient(135deg, #0f2557 0%, #1d4ed8 100%);
    color: #ffffff;
    margin-bottom: 1rem;
    box-shadow: 0 6px 18px rgba(15, 37, 87, 0.16);
}

.rec-sidebar-icon {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    background: rgba(255, 255, 255, 0.16);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    flex-shrink: 0;
}

.rec-sidebar-title {
    font-size: 1rem;
    font-weight: 800;
    line-height: 1.15;
    letter-spacing: -0.01em;
}

.rec-sidebar-sub {
    font-size: 0.72rem;
    opacity: 0.86;
    margin-top: 2px;
}

.rec-sidebar-label {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #64748b;
    margin: 0.9rem 0 0.35rem 0;
}

.rec-info-card {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 0.85rem 0.95rem;
    font-size: 0.8rem;
    line-height: 1.55;
    color: #334155;
    margin-top: 1rem;
}

.rec-info-card strong {
    display: block;
    color: #0f2557;
    font-size: 0.82rem;
    margin-bottom: 0.3rem;
}

.rec-info-row {
    display: flex;
    justify-content: space-between;
    gap: 8px;
    padding: 2px 0;
}

.rec-info-row span:first-child {
    color: #64748b;
}

.rec-info-row span:last-child {
    font-weight: 600;
    color: #1e293b;
    text-align: right;
}

/* Sidebar buttons */
[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    text-align: left;
    justify-content: flex-start;
    border-radius: 10px;
    border: 1px solid #e2e8f0;
    background: #ffffff;
    color: #1e293b;
    font-size: 0.84rem;
    font-weight: 500;
    padding: 0.55rem 0.75rem;
    line-height: 1.35;
    transition: all 0.16s ease;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
}

[data-testid="stSidebar"] .stButton > button:hover {
    border-color: #1d4ed8;
    background: #eff6ff;
    color: #0f2557;
    transform: translateY(-1px);
}

/* Hero header */
.rec-hero {
