import streamlit as st
import requests
from PyPDF2 import PdfReader
import pandas as pd
from deep_translator import GoogleTranslator

# ================= PAGE CONFIG =================
st.set_page_config(
    page_title="Startup Funding Intelligence System",
    page_icon="📊",
    layout="centered"
)

# ================= STATE INIT =================
for k in ["doc_summary", "doc_context", "qa_answer", "question_text", "last_file"]:
    if k not in st.session_state:
        st.session_state[k] = ""

# ================= CACHE + STATE RESET =================
def reset_all():
    st.cache_data.clear()
    st.session_state.doc_summary = ""
    st.session_state.doc_context = ""
    st.session_state.qa_answer = ""
    st.session_state.question_text = ""

# ================= UI =================
st.title("Startup Funding Intelligence System")
st.caption("Multilingual startup funding and policy intelligence")

# ================= LANGUAGE =================
LANGUAGES = {
    "English": "en",
    "Hindi": "hi",
    "Tamil": "ta",
    "Telugu": "te",
    "Kannada": "kn"
}

lang = LANGUAGES[st.selectbox("Select language", LANGUAGES.keys())]

def translate(text):
    if lang == "en":
        return text
    try:
        return GoogleTranslator(source="auto", target=lang).translate(text)
    except:
        return text

# ================= FILE UPLOAD =================
st.subheader("Upload PDF or CSV")

uploaded_file = st.file_uploader(
    "Upload document",
    type=["pdf", "csv"]
)

# 🔥 RESET EVERYTHING IF A NEW FILE IS UPLOADED
if uploaded_file:
    if st.session_state.last_file != uploaded_file.name:
        st.session_state.last_file = uploaded_file.name
        reset_all()

def read_pdf(f):
    reader = PdfReader(f)
    return "\n".join(p.extract_text() for p in reader.pages if p.extract_text())

def read_csv(f):
    return pd.read_csv(f).to_string(index=False)

# ================= EXTRACT BUTTON (RESTORED) =================
if uploaded_file and st.button("Extract Key Information"):
    try:
        content = read_pdf(uploaded_file) if uploaded_file.name.endswith(".pdf") else read_csv(uploaded_file)

        res = requests.post(
            "http://127.0.0.1:8000/ingest",
            json={"content": content[:12000]},
            timeout=30
        )

        if res.status_code == 200:
            st.session_state.doc_summary = translate(res.json()["summary"])
            st.session_state.doc_context = content[:12000]
            st.session_state.qa_answer = ""
            st.session_state.question_text = ""
        else:
            st.error("Backend error during document ingestion.")

    except Exception as e:
        st.error(f"Document processing failed: {e}")

# ================= DISPLAY KEY INFO =================
if st.session_state.doc_summary:
    st.subheader("Key Information from Document")
    st.text_area(
        "Document Summary",
        st.session_state.doc_summary,
        height=300,
        label_visibility="collapsed"
    )

# ================= Q&A =================
st.subheader("Ask a Question")

st.session_state.question_text = st.text_input(
    "Enter your question",
    value=st.session_state.question_text
)

if st.button("Search") and st.session_state.question_text.strip():
    try:
        res = requests.post(
            "http://127.0.0.1:8000/query",
            json={
                "question": st.session_state.question_text,
                "context": st.session_state.doc_context
            },
            timeout=30
        )

        if res.status_code == 200:
            st.session_state.qa_answer = translate(res.json()["answer"])
        else:
            st.error("Backend error during question answering.")

    except Exception as e:
        st.error(f"Query failed: {e}")

if st.session_state.qa_answer:
    st.subheader("Answer")
    st.text_area(
        "Answer",
        st.session_state.qa_answer,
        height=200,
        label_visibility="collapsed"
    )
