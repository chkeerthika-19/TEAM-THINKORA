"""College chatbot front end (Streamlit).

Run:
    pip install streamlit
    streamlit run college_chatbot.py
"""
import re
import streamlit as st

COLLEGE_NAME = "Raghu Engineering College"  # change to your college's name

# Sample answers: replace with your college's real information.
# topic: (keywords, answer)
FAQ = {
    "Admissions": (["admission", "admissions", "apply", "eligibility"],
                   "Admissions are through the entrance exam and counselling. "
                   "Keep your marks memos, rank card and ID ready."),
    "Courses": (["course", "courses", "branch", "branches", "department"],
                "We offer CSE, ECE, EEE, Mechanical and Civil Engineering."),
    "Fees": (["fee", "fees", "scholarship", "scholarships"],
             "Fees vary by course and category. The accounts office has the "
             "current fee structure and scholarship forms."),
    "Exams": (["exam", "exams", "result", "results", "timetable"],
              "Exam timetables and results are posted on the notice board "
              "and the college website."),
    "Library": (["library", "book", "books"],
                "The library is open Monday to Saturday, 9 am to 6 pm."),
    "Hostel": (["hostel", "hostels", "room", "mess"],
               "Separate hostels are available for men and women. "
               "Apply at the hostel office."),
    "Placements": (["placement", "placements", "job", "jobs", "internship"],
                   "The placement cell runs training and campus drives "
                   "for pre-final and final year students."),
}

GREETING = (f"Hello! I'm  RecNexa,the chatbot of Raghu Engineering College. Ask me a question "
            "or pick a topic on the left.")


def get_reply(text: str) -> str:
    """Keyword matching. Swap this for an AI model or database later."""
    words = set(re.findall(r"[a-z]+", text.lower()))
    answers = [ans for keys, ans in FAQ.values() if words & set(keys)]
    if answers:
        return "\n\n".join(answers)
    if words & {"hi", "hello", "hey"}:
        return "Hello! What would you like to know?"
    return "I don't have that yet. Try asking about: " + ", ".join(FAQ) + "."


def ask(question: str) -> None:
    st.session_state.messages.append(("user", question))
    st.session_state.messages.append(("assistant", get_reply(question)))


st.set_page_config(page_title=f"REC HELP DESK", page_icon="🎓")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@700&family=Figtree:wght@400;600&display=swap');

.stApp, [data-testid="stHeader"], [data-testid="stBottom"] > div {
    background: #F3F6F4;
}
.stApp, .stApp p, .stApp textarea, .stApp button {
    font-family: 'Figtree', sans-serif;
    color: #14261F;
}
[data-testid="stSidebar"] { background: #0F4C3A; }
[data-testid="stSidebar"] h2, [data-testid="stSidebar"] > div p {
    color: #FFFFFF;
}
[data-testid="stSidebar"] button { background: #FFFFFF; border: 0; }
[data-testid="stSidebar"] button p { color: #0F4C3A; font-weight: 600; }
[data-testid="stSidebar"] button:hover { background: #F2B705; }

.banner {
    background: #0F4C3A;
    border-bottom: 8px solid #F2B705;
    border-radius: 14px 14px 0 0;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
}
.banner h1 {
    font-family: 'Bricolage Grotesque', sans-serif;
    color: #FFFFFF; margin: 0; padding: 0; font-size: 2rem;
}
.banner p { color: #D5E8DF; margin: .3rem 0 0; }

[data-testid="stChatMessage"] {
    background: #FFFFFF;
    border: 1px solid #D5E0DA;
    border-radius: 12px;
}
[data-testid="stChatInput"] textarea { background: #FFFFFF; }
</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = [("assistant", GREETING)]

with st.sidebar:
    st.header("Quick topics")
    for topic, (keys, _) in FAQ.items():
        if st.button(topic, use_container_width=True):
            ask(topic)
    st.divider()
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = [("assistant", GREETING)]

st.markdown(
    f'<div class="banner"><h1>{COLLEGE_NAME} Help Desk</h1>'
    "<p>Admissions, exams, hostel, placements and more</p></div>",
    unsafe_allow_html=True,
)

question = st.chat_input("Enter your queries here...")
if question:
    ask(question)

for role, message in st.session_state.messages:
    with st.chat_message(role, avatar="🎓" if role == "assistant" else "🧑"):
        st.write(message)