import os
import time
import base64
import streamlit as st
from sarvamai import SarvamAI
from pypdf import PdfReader

with open(".env" if os.path.exists(".env") else os.devnull, encoding="utf-8-sig") as f:
    for line in f:
        if "=" in line:
            k, v = line.strip().split("=", 1)
            os.environ.setdefault(k, v)

client = SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"])

def ask(prompt):
    for attempt in range(3):
        try:
            r = client.chat.completions(
                model="sarvam-105b", reasoning_effort=None,
                messages=[{"role": "user", "content": prompt}])
            answer = r.choices[0].message.content
            if answer:
                return answer
        except Exception as e:
            print("Chat error:", e)
        time.sleep(2 * (attempt + 1))
    st.error("Sarvam is not responding right now. Please try again in a minute.")
    st.stop()

def kannada(text, code):
    t = None
    for model in ["sarvam-translate:v1", "mayura:v1", "sarvam-translate:v1"]:
        try:
            out = client.text.translate(
                input=text[:900], source_language_code="en-IN",
                target_language_code=code, model=model).translated_text
            if code == "kn-IN" and any("\u0c00" <= ch <= "\u0c7f" for ch in out):
                raise ValueError("Telugu letters in output")
            t = out
            break
        except Exception as e:
            print("Translate error:", model, e)
            time.sleep(2)
    if t is None:
        return "Translation is unavailable right now.", None
    for attempt in range(3):
        try:
            s = client.text_to_speech.convert(
                text=t[:2000], language_code=code,
                model="bulbul:v3", speaker="shubh")
            return t, base64.b64decode(s.audios[0])
        except Exception as e:
            print("Audio error:", e)
            time.sleep(2)
    return t, None

def show(m):
    with st.chat_message(m["role"]):
        st.write(m["en"])
        if m.get("kn"):
            st.write(m["kn"])
        if m.get("audio"):
            st.audio(m["audio"], format="audio/wav")
        if m.get("coach"):
            st.info("Coach: " + m["coach"])

st.title("Rental Clause Coach")
state = st.session_state
if st.button("Start over"):
    state.clear()
state.setdefault("chat", [])
state.setdefault("clause", None)
LANGS = {"Kannada": "kn-IN", "Hindi": "hi-IN", "Tamil": "ta-IN", "Telugu": "te-IN"}
lang = st.selectbox("Reply language", list(LANGS))

with st.chat_message("assistant"):
    st.write("Paste one clause from your rental agreement, for example: "
             "*The deposit is non-refundable.* I'll check it, then you can "
             "practise negotiating. This is not legal advice.")
pdf = st.file_uploader("Or upload an agreement (PDF)", type="pdf")
if pdf and st.button("Scan agreement"):
    text = "\n".join(p.extract_text() or "" for p in PdfReader(pdf).pages)
    if not text.strip():
        st.warning("No text found. Scanned or photo PDFs won't work.")
    else:
        with st.spinner("Scanning..."):
            state.scan = ask(
                "List up to 5 clauses in this rental agreement that are risky "
                "for the tenant, riskiest first. Quote each exactly and give a "
                "one-line reason. Do not cite laws.\n\n" + text[:8000])
if state.get("scan"):
    st.markdown(state.scan)
    st.info("Copy one clause into the chat box to practise.")
for m in state.chat:
    show(m)

msg = st.chat_input("Type here")

if state.clause:
    mic = st.audio_input("Or speak your reply (under 30 seconds)",
                         key=f"mic{len(state.chat)}")
    if mic and not msg:
        try:
            msg = client.speech_to_text.transcribe(
                file=("reply.wav", mic.getvalue(), "audio/wav"),
                model="saaras:v3", mode="translate").transcript
        except Exception as e:
            st.warning("Couldn't process the audio. Try again or type.")
            print("Speech error:", e)

if msg:
    user = {"role": "user", "en": msg}
    show(user)
    coach = None
    with st.spinner("Thinking..."):
        if state.clause is None:
            en = ask("Rate this rental clause's risk for a tenant and give one "
                     "negotiation line. Do not cite laws. Never accept the "
                     "unfair term. Write in English only. Under 60 words: " + msg)
            en += "\n\nNow tell your landlord what you want changed."
            state.clause = msg
        else:
            history = "\n".join(
                ("Tenant: " if m["role"] == "user" else "Landlord: ") + m["en"]
                for m in state.chat[2:])
            en = ask(
                f"You play a firm but reasonable landlord. Clause: {state.clause}\n"
                f"Chat so far:\n{history}\nTenant says: {msg}\n"
                "Reply as the landlord in under 40 words. "
                "Write in English only. Give only the reply.")
            coach = ask(
                f"You coach a TENANT negotiating this clause: {state.clause}\n"
                f"Tenant said: {msg}\n"
                "Say one thing the tenant did well, if anything, then give one "
                "stronger line that protects the tenant. No score. "
                "Do not cite laws. Under 50 words.")
        kn, audio = kannada(en, LANGS[lang])
    state.chat += [user, {"role": "assistant", "en": en, "kn": kn,
                          "audio": audio, "coach": coach}]
    st.rerun()
