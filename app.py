# app.py
import streamlit as st
from deep_translator import GoogleTranslator
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Simple Translator", layout="centered")

# --- Helper / config ---
LANGUAGES = {
    "Auto-detect": "auto",
    "English": "en",
    "Mongolian": "mn",
    "Russian": "ru",
    "French": "fr",
    "German": "de",
    "Chinese (Simplified)": "zh-cn",
    "Japanese": "ja",
    "Korean": "ko",
}

# Keep language selections in session
if "src_lang" not in st.session_state:
    st.session_state.src_lang = "Auto-detect"
if "tgt_lang" not in st.session_state:
    st.session_state.tgt_lang = "English"

if "history" not in st.session_state:
    st.session_state.history = []


# --- UI ---
st.title("Simple Translator (Streamlit)")
st.markdown("A clean translator using **deep_translator** (no API key).")

col1, mid, col2 = st.columns([4, 1, 4])

with col1:
    src_lang_name = st.selectbox("Source language", list(LANGUAGES.keys()),
                                 index=list(LANGUAGES.keys()).index(st.session_state.src_lang))

with mid:
    st.write("")
    swap_clicked = st.button("Swap")
    st.write("")

with col2:
    tgt_lang_name = st.selectbox("Target language", list(LANGUAGES.keys()),
                                 index=list(LANGUAGES.keys()).index(st.session_state.tgt_lang))

# --- Swap Logic ---
if swap_clicked:
    old_src = st.session_state.src_lang
    old_tgt = st.session_state.tgt_lang
    st.session_state.src_lang = old_tgt
    st.session_state.tgt_lang = old_src
    st.rerun()

# Update selected
st.session_state.src_lang = src_lang_name
st.session_state.tgt_lang = tgt_lang_name

src_code = LANGUAGES[src_lang_name]
tgt_code = LANGUAGES[tgt_lang_name]

st.write("---")

# --- Text input ---
text = st.text_area("Type text to translate", height=140)

# Word counter (input)
st.caption(f"Word count: {len(text.split()) if text else 0}")

translate_btn = st.button("Translate")


# --- Translation logic ---
translated_text = ""
error_msg = None

if translate_btn:
    if not text.strip():
        error_msg = "Please enter some text to translate."
    else:
        try:
            translator = GoogleTranslator(source=src_code, target=tgt_code)
            translated_text = translator.translate(text)

            st.session_state.history.insert(0, {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "src_lang": src_lang_name,
                "tgt_lang": tgt_lang_name,
                "original": text,
                "translated": translated_text,
            })
        except Exception as e:
            error_msg = f"Translation failed: {e}"


# --- Output ---
if error_msg:
    st.error(error_msg)

if translated_text:
    st.subheader("Translated text")
    st.text_area("Result", value=translated_text, height=140)

    # Word counters
    st.caption(f"Translated word count: {len(translated_text.split())}")

    # Chart
    stats_df = pd.DataFrame({"Words": [len(text.split()), len(translated_text.split())]},
                            index=["Original", "Translated"])
    st.write("**Word count comparison**")
    st.bar_chart(stats_df)


# --- History ---
st.write("---")
st.subheader("Translation history")

if st.session_state.history:
    history_df = pd.DataFrame(st.session_state.history)
    st.dataframe(history_df.head(10))

    if st.button("Clear history"):
        st.session_state.history = []
else:
    st.info("No translations yet — try translating something!")
