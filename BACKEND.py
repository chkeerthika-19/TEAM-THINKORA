#backend code 
import json
import re
from pathlib import Path

import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE = Path(__file__).parent
THRESHOLD = 0.22

STOPWORDS = set("a an the is are was am be do does did i me my we you your of for to in on at "
                "and or what which when where who how can could will would there any about "
                "please tell know want college much many get".split())
SYNONYMS = {"fees": "fee", "tuition": "fee", "cost": "fee", "courses": "course",
            "branches": "branch", "hostels": "hostel", "placements": "placement",
            "job": "placement", "jobs": "placement", "timing": "timings",
            "exams": "exam", "scholarships": "scholarship", "documents": "document"}
GREETINGS = {"hi", "hello", "hey", "good morning", "good afternoon", "good evening"}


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
    return (owners, word_vec, char_vec,
            word_vec.fit_transform(corpus), char_vec.fit_transform(corpus))


def get_answer(message):
    if message.lower().strip(" !.?") in GREETINGS:
        return "Hello! Ask me your queries."
    owners, word_vec, char_vec, word_m, char_m = load_bot()
    text = clean(message)
    scores = (0.5 * cosine_similarity(word_vec.transform([text]), word_m)[0]
              + 0.5 * cosine_similarity(char_vec.transform([text]), char_m)[0])
    best = scores.argmax()
    if scores[best] >= THRESHOLD:
        return owners[best]["answer"]
    return "I'm sorry! I couldn't find the exact information you're looking for. Please contact the concerned department or college administration for accurate details. I'm here to help you with other college-related questions!"."


# ---------- Screen ----------
st.set_page_config(page_title="RecNexa", page_icon="🎓")
st.title("🎓 RecNexa")

if "messages" not in st.session_state:
    st.session_state.messages = []

st.sidebar.header("Quick questions")
quick = None
for q in ["What courses are offered?", "What is the fee structure?",
          "Is hostel available?", "How are the placements?"]:
    if st.sidebar.button(q):
        quick = q

typed = st.chat_input("Ask about the college...")
question = typed or quick
if question:
    st.session_state.messages.append(("user", question))
    st.session_state.messages.append(("assistant", get_answer(question)))

for role, text in st.session_state.messages:
    with st.chat_message(role):
        st.write(text)

[
    {"id":1,"category":"About","questions":["Tell me about Raghu Engineering College","When was the college established?","Is the college autonomous?"],
  "answer":"Raghu Engineering College is a private autonomous college in Visakhapatnam, established in 2001."},
 {"id":2,"category":"About","questions":["Which university is the college affiliated to?","What are the accreditations?","NAAC grade and NBA"],
  "answer":"Affiliated to JNTU-GV, approved by AICTE, NAAC 'A' grade. NBA accredited for Civil, Mechanical, ECE and CSE."},
 {"id":3,"category":"Courses","questions":["What courses are offered?","Is B.Tech and M.Tech available?"],
  "answer":"The college offers B.Tech and M.Tech programmes."},
 {"id":4,"category":"Courses","questions":["Which branches are available?","List of departments"],
  "answer":"B.Tech branches include Civil, EEE, Mechanical, ECE, CSE, CSE (AI&ML), CSE (Data Science), CSE (Cyber Security) and CSE (IoT)."},
 {"id":5,"category":"Timings","questions":["What are the college timings?","When do classes start and end?"],
  "answer":"Academic hours are 8:00 AM to 4:30 PM."},
 {"id":6,"category":"Timings","questions":["What are the office timings?","When is the admin office open?"],
  "answer":"Office hours are 9:00 AM to 5:00 PM."},
 {"id":7,"category":"Exams","questions":["When are the exams?","Where can I find the exam timetable?"],
  "answer":"Exam timetables are published on raghuenggcollege.com. Check the latest one for your year and semester."},
 {"id":8,"category":"Admissions","questions":["How can I apply for admission?","What is the admission process?","Which entrance exam is required?"],
  "answer":"B.Tech admission is through AP EAPCET. M.Tech admission is based on entrance exams such as GATE."},
 {"id":9,"category":"Fees","questions":["What is the fee structure?","How much are the tuition fees?"],
  "answer":"Please contact the college office for the current year's fees."},
 {"id":10,"category":"Placements","questions":["How are the placements?","Which companies visit for recruitment?"],
  "answer":"The college has a Training and Placement cell. Cognizant and Infosys are one of the recruiters."},
 {"id":11,"category":"Facilities","questions":["Is there a library?","Where can I get books?"],
  "answer":"There is a central library, plus departmental libraries."},
 {"id":12,"category":"Facilities","questions":["Is hostel available?","Accommodation for students"],
  "answer":"Yes, hostel accommodation is available. Contact the office for fees."},
 {"id":13,"category":"Facilities","questions":["Is there a college bus?","Transport and bus routes"],
  "answer":"Yes, a bus facility is available. Contact the office for routes and timings."},
 {"id":14,"category":"Facilities","questions":["Is there a canteen, gym or wifi?","Sports facilities"],
  "answer":"The campus has a cafeteria, gymnasium, sports facilities and Wi-Fi."},
 {"id":15,"category":"Contact","questions":["How can I contact the college?","Phone number and email","Where is the college address?"],
  "answer":"Phone: 08922-248001. Email: info@raghuenggcollege.com. Address: Dakamarri, Bheemunipatnam Mandal, Visakhapatnam 531162."}
]

streamlit_app.py: keep everything above # ---------- Screen ---------- and replace everything from that line down with this:

python
# ---------- Screen ----------
st.set_page_config(page_title="REC Help Desk", page_icon="🎓")
st.title("🎓 Raghu Engineering College Help Desk")

if "messages" not in st.session_state:
    st.session_state.messages = []

faqs = load_bot()[0]
topics = list(dict.fromkeys(f["category"] for f in faqs))

st.sidebar.header("Browse by topic")
topic = st.sidebar.selectbox("Topic", topics)
quick = None
for f in {f["id"]: f for f in faqs if f["category"] == topic}.values():
    if st.sidebar.button(f["questions"][0], key=f["id"]):
        quick = f

if st.sidebar.button("Clear chat"):
    st.session_state.messages = []

typed = st.chat_input("Ask about the college...")
if typed:
    st.session_state.messages += [("user", typed), ("assistant", get_answer(typed))]
elif quick:
    st.session_state.messages += [("user", quick["questions"][0]),
                                  ("assistant", quick["answer"])]

for role, text in st.session_state.messages:
    with st.chat_message(role):
        st.write(text)