import streamlit as st
import nltk
import os
from nltk.tokenize import sent_tokenize
from collections import Counter
import string
import PyPDF2

# -----------------------------
# 🔥 NLTK FIX FOR STREAMLIT CLOUD
# -----------------------------
nltk_data_path = "/tmp/nltk_data"
os.makedirs(nltk_data_path, exist_ok=True)
nltk.data.path.append(nltk_data_path)

nltk.download('punkt', download_dir=nltk_data_path)
nltk.download('punkt_tab', download_dir=nltk_data_path)

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="AI Text Summarizer",
    page_icon="🧠",
    layout="wide"
)

# -----------------------------
# UI DESIGN
# -----------------------------
st.markdown("""
<style>
body {
    background: linear-gradient(135deg, #1f4037, #99f2c8);
}
.block-container {
    max-width: 850px;
    margin: auto;
}
h1 {
    text-align: center;
    color: white;
}
.stTextArea textarea {
    border-radius: 12px;
    padding: 10px;
}
.stButton>button {
    background: linear-gradient(135deg, #4facfe, #00f2fe);
    color: white;
    border-radius: 12px;
    padding: 10px 25px;
    font-size: 16px;
}
.stButton>button:hover {
    transform: scale(1.05);
}
.summary-box {
    background: white;
    padding: 20px;
    border-radius: 12px;
    margin-top: 20px;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# TITLE
# -----------------------------
st.markdown("<h1>🧠 AI Text Summarizer</h1>", unsafe_allow_html=True)

# -----------------------------
# FILE UPLOAD
# -----------------------------
uploaded_file = st.file_uploader("📂 Upload TXT or PDF", type=["txt", "pdf"])

text = ""

if uploaded_file:
    if uploaded_file.type == "application/pdf":
        pdf_reader = PyPDF2.PdfReader(uploaded_file)
        for page in pdf_reader.pages:
            if page.extract_text():
                text += page.extract_text()
    else:
        text = uploaded_file.read().decode("utf-8")

# -----------------------------
# TEXT INPUT
# -----------------------------
text_input = st.text_area("Or paste your text here 👇", height=250)

if text_input.strip():
    text = text_input

# -----------------------------
# SLIDER
# -----------------------------
summary_length = st.slider(
    "📏 Summary Length (words)",
    50, 1000, 200, step=50
)

# -----------------------------
# SUMMARIZATION FUNCTION
# -----------------------------
def summarize(text, max_words):
    sentences = sent_tokenize(text)

    words = text.lower().split()
    words = [word.strip(string.punctuation) for word in words]

    freq = Counter(words)

    sentence_scores = {}

    for sentence in sentences:
        for word in sentence.lower().split():
            word = word.strip(string.punctuation)
            if word in freq:
                sentence_scores[sentence] = sentence_scores.get(sentence, 0) + freq[word]

    ranked_sentences = sorted(sentence_scores, key=sentence_scores.get, reverse=True)

    summary = []
    word_count = 0

    for sentence in ranked_sentences:
        words_in_sentence = sentence.split()
        if word_count + len(words_in_sentence) <= max_words:
            summary.append(sentence)
            word_count += len(words_in_sentence)
        if word_count >= max_words:
            break

    return " ".join(summary)

# -----------------------------
# BUTTON
# -----------------------------
if st.button("✨ Generate Summary"):
    if text.strip() == "":
        st.warning("⚠️ Please provide text or upload a file")
    else:
        with st.spinner("Generating summary..."):
            summary = summarize(text, summary_length)

        st.success("✅ Summary Generated!")

        # 📄 Summary
        st.markdown(f"""
        <div class="summary-box">
        <h3>📄 Summary</h3>
        <p>{summary}</p>
        </div>
        """, unsafe_allow_html=True)

        # 📥 Download
        st.download_button(
            label="📥 Download Summary",
            data=summary,
            file_name="summary.txt",
            mime="text/plain"
        )

        # 📋 Copy box
        st.text_area("📋 Copy Summary", summary, height=150)

# -----------------------------
# FOOTER
# -----------------------------
st.markdown("""
<hr>
<p style='text-align:center; color:white;'>
Mini Project • AI Text Summarizer • Streamlit
</p>
""", unsafe_allow_html=True)
