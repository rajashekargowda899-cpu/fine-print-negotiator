import os
import json
import streamlit as st
from sarvamai import SarvamAI
from pypdf import PdfReader
import re
import math
from collections import Counter

with open(".env" if os.path.exists(".env") else os.devnull, encoding="utf-8-sig") as f:
    for line in f:
        if "=" in line:
            k, v = line.strip().split("=", 1)
            os.environ.setdefault(k, v)

client = SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"])

@st.cache_data
def load_chunks():
    text, starts = "", []
    for n, page in enumerate(PdfReader("reference.pdf").pages, 1):
        starts.append((len(text), n))
        text += " ".join((page.extract_text() or "").split()) + " "
    return [([n for s, n in starts if s <= i][-1], text[i:i + 1800])
            for i in range(0, len(text), 1200)]

def retrieve(query, chunks, k=4):
    docs = [Counter(re.findall(r"[a-z]+", t.lower())) for _, t in chunks]
    df = Counter(w for d in docs for w in d)
    words = set(re.findall(r"[a-z]+", query.lower()))

    def score(i):
        total = sum(docs[i].values()) or 1
        return sum(docs[i][w] / total * math.log((len(docs) + 1) / (df[w] + 1))
                   for w in words)

    best = sorted(range(len(chunks)), key=score, reverse=True)[:k]
    return [chunks[i] for i in best]

st.title("Grounded Clause Check")
st.write("Compares a clause with the Model Tenancy Act, 2021. Not legal advice.")
clause = st.text_area("Clause")

if st.button("Compare") and clause.strip():
    hits = retrieve(clause, load_chunks())
    context = "\n\n".join(f"[Page {n}] {t}" for n, t in hits)
    try:
        r = client.chat.completions(
            model="sarvam-105b", reasoning_effort=None,
            messages=[{"role": "user", "content":
                "Using ONLY the excerpts, say whether the clause differs from "
                "them. Read each provision to its end, including items (a) and "
                "(b) and any limits. A clause that exceeds a limit Differs, even "
                "if the excerpts say the parties may agree the amount. Quote the "
                "words that state the limit. Return only JSON with keys verdict "
                "(Differs, Consistent or Not covered), why (one sentence) and "
                "quote (copied exactly from the excerpts). "
                "Call the source a model law, not a statutory limit."
                f"\n\nCLAUSE: {clause}\n\nEXCERPTS:\n{context}"}])
    except Exception as e:
        print("Chat error:", e)
        st.error("Sarvam is not responding right now. Please try again.")
        st.stop()
    answer = r.choices[0].message.content or ""
    try:
        x = json.loads(answer[answer.find("{"):answer.rfind("}") + 1])
    except ValueError:
        st.error("Couldn't read the answer. Please try again.")
        st.stop()
    quote = " ".join(str(x.get("quote", "")).split())
    page = next((n for n, t in hits if quote and quote.lower() in t.lower()), None)
    st.subheader(x.get("verdict", "No verdict"))
    st.write(x.get("why", ""))
    if page:
        st.success(f"Quote found on PDF page {page}: “{quote}”")
    else:
        st.warning("No verified quote. Don't rely on this verdict.")
    for n, t in hits:
        with st.expander(f"Page {n}"):
            st.write(t)