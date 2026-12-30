import os
import json
import streamlit as st
from sarvamai import SarvamAI
from pypdf import PdfReader

with open(".env" if os.path.exists(".env") else os.devnull, encoding="utf-8-sig") as f:
    for line in f:
        if "=" in line:
            k, v = line.strip().split("=", 1)
            os.environ.setdefault(k, v)

client = SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"])

def ask(prompt, limit):
    r = client.chat.completions(
        model="sarvam-105b", reasoning_effort=None, max_tokens=limit,
        messages=[{"role": "user", "content": prompt}])
    return r.choices[0].message.content or ""

def split(text, size=2000):
    part = ""
    for line in text.splitlines():
        if part and len(part) + len(line) > size:
            yield part
            part = ""
        part += line + "\n"
    if part.strip():
        yield part

def check(part):
    answer = ask(
        "Check EVERY clause in this rental agreement text for a tenant. "
        "Return only a JSON array. Each item has keys: quote (copied "
        "exactly), risk (High, Medium or Low), why (one plain sentence), "
        "rewrite (a fairer clause). Do not cite laws.\n\n" + part, 4000)
    items = json.loads(answer[answer.find("["):answer.rfind("]") + 1])
    return [x for x in items if isinstance(x, dict)]

def missing(text):
    answer = ask(
        "Read the rental agreement below. For each topic, decide whether "
        "the agreement covers it, even if the term is unfair. Topics: "
        "deposit refund deadline, allowed deductions, repair responsibility, "
        "notice period, rent increase limit, landlord entry notice. Return "
        "only a JSON array, one item per topic, with keys topic, covered "
        "(true or false) and suggestion (if not covered, a complete clause "
        "to add, otherwise empty). Do not cite laws.\n\nAGREEMENT:\n"
        + text[:12000], 1500)
    print("Missing answer:", answer)
    items = json.loads(answer[answer.find("["):answer.rfind("]") + 1])
    if len(items) < 6:
        raise ValueError("Not all topics were checked")
    lines = [f"- **{x.get('topic')}:** {x.get('suggestion')}"
             for x in items if str(x.get("covered")).lower() != "true"]
    return "\n".join(lines) or "None found."


st.title("Full Agreement Report")
st.write("Checks the clauses in a text-based PDF. Not legal advice.")
pdf = st.file_uploader("Agreement (PDF)", type="pdf")

if pdf and st.button("Create report"):
    text = "\n".join(p.extract_text() or "" for p in PdfReader(pdf).pages)
    if not text.strip():
        st.warning("No text found in this PDF.")
        st.stop()

    parts, rows, failed = list(split(text)), [], 0
    bar = st.progress(0.0)
    for n, part in enumerate(parts, 1):
        try:
            rows += check(part)
        except Exception as e:
            print("Report error:", e)
            failed += 1
        bar.progress(n / len(parts))

    order = {"High": 0, "Medium": 1, "Low": 2}
    rows.sort(key=lambda x: order.get(x.get("risk"), 3))
    clean = " ".join(text.split()).lower()
    report = "# Agreement report\n\nNot legal advice.\n"
    if failed:
        report += f"\n**Warning: {failed} of {len(parts)} sections were not checked.**\n"

    for x in rows:
        quote = " ".join(str(x.get("quote", "")).split())
        found = quote and quote.lower() in clean
        note = "" if found else " (not found word for word, check manually)"
        report += (f"\n## {x.get('risk')} risk\n\n> {quote}{note}\n\n"
                   f"**Why:** {x.get('why')}\n\n"
                   f"**Fairer wording:** {x.get('rewrite')}\n")

    try:
        report += "\n## Possibly missing\n\n" + (missing(text) or "Check failed.") + "\n"
    except Exception as e:
        print("Missing check error:", e)
        report += "\n**Missing-clause check failed.**\n"
    if len(text) > 12000:
        report += "\nOnly the first part was checked for missing clauses.\n"
    st.session_state.report = report

if "report" in st.session_state:
    st.download_button("Download report", st.session_state.report, "report.md")
    st.markdown(st.session_state.report)