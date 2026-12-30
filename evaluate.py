import os, re, csv, math
from collections import Counter
from sarvamai import SarvamAI
from pypdf import PdfReader
import time

with open(".env", encoding="utf-8-sig") as f:
    for line in f:
        if "=" in line:
            k, v = line.strip().split("=", 1)
            os.environ.setdefault(k, v)
client = SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"])

text = " ".join(" ".join((p.extract_text() or "").split())
                for p in PdfReader("reference.pdf").pages)
chunks = [text[i:i + 1800] for i in range(0, len(text), 1200)]
docs = [Counter(re.findall(r"[a-z]+", c.lower())) for c in chunks]
df = Counter(w for d in docs for w in d)

def retrieve(query):
    words = set(re.findall(r"[a-z]+", query.lower()))
    def score(i):
        total = sum(docs[i].values()) or 1
        return sum(docs[i][w] / total * math.log((len(docs) + 1) / (df[w] + 1))
                   for w in words)
    best = sorted(range(len(chunks)), key=score, reverse=True)[:4]
    return "\n\n".join(chunks[i] for i in best)

rows = list(csv.DictReader(open("test.csv", encoding="utf-8-sig")))

for use_rag in (False, True):
    tp = fp = fn = skipped = 0
    print("\nWITH retrieval" if use_rag else "\nWITHOUT retrieval")
    for row in rows:
        prompt = ("Label this rental clause for a tenant. 'risky' means it "
                  "clearly takes away a right, gives the landlord one-sided "
                  "power or adds an unreasonable cost. Ordinary duties with "
                  "reasonable limits are 'fair'. Answer with one word: "
                  "risky or fair.\n\n" + row["clause"])
        if use_rag:
            prompt += ("\n\nModel law excerpts for reference:\n"
                       + retrieve(row["clause"]))
        answer = ""
        for attempt in range(5):
            try:
                r = client.chat.completions(
                    model="sarvam-105b", reasoning_effort=None,
                    messages=[{"role": "user", "content": prompt}])
                answer = (r.choices[0].message.content or "").lower()
                break
            except Exception as e:
                print("Retrying:", type(e).__name__)
                time.sleep(10 * (attempt + 1))
        time.sleep(2)
        found = re.findall(r"\b(risky|fair)\b", answer)
        if not found:
            skipped += 1
            continue
        pred, true = found[0], row["label"].strip().lower()
        tp += pred == "risky" and true == "risky"
        fp += pred == "risky" and true == "fair"
        fn += pred == "fair" and true == "risky"
        if pred != true:
            print("WRONG:", row["clause"], "->", pred)
    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    print(f"Precision {precision:.0%}, Recall {recall:.0%}, Skipped {skipped}")