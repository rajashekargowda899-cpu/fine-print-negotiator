import os
import base64
import streamlit as st
from sarvamai import SarvamAI

with open(".env", encoding="utf-8-sig") as f:
    for line in f:
        if "=" in line:
            k, v = line.strip().split("=", 1)
            os.environ.setdefault(k, v)

client = SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"])

st.title("Rental Clause Checker")
st.write("Paste one clause from a rental agreement to check its risk. "
         "This is practice help, not legal advice.")
clause = st.text_area("Clause", placeholder="e.g. The deposit is non-refundable.")

if st.button("Check clause"):
    if not clause.strip():
        st.warning("Please paste a clause first.")
    else:
        with st.spinner("Checking..."):
            r = client.chat.completions(
                model="sarvam-105b",
                reasoning_effort=None,
                messages=[{"role": "user", "content":
                    "Rate this rental clause's risk for a tenant and give one "
                    "negotiation line. Do not cite laws. Under 60 words: " + clause}],
            )
            answer = r.choices[0].message.content
            t = client.text.translate(
                input=answer[:900],
                source_language_code="en-IN",
                target_language_code="kn-IN",
            )
        st.subheader("English")
        st.write(answer)
        st.subheader("ಕನ್ನಡ")
        st.write(t.translated_text)

        with st.spinner("Creating audio..."):
            speech = client.text_to_speech.convert(
                text=t.translated_text[:2000],
                language_code="kn-IN",
                model="bulbul:v3",
                speaker="shubh",
            )
        st.audio(base64.b64decode(speech.audios[0]), format="audio/wav")