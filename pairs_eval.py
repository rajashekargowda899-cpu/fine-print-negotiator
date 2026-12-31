import os
import re
import csv
import time
from sarvamai import SarvamAI

with open(".env", encoding="utf-8-sig") as f:
    for line in f:
        if "=" in line:
            k, v = line.strip().split("=", 1)
            os.environ.setdefault(k, v)

client = SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"])
rows = list(csv.DictReader(open("contrast_pairs.csv", encoding="utf-8-sig")))

for row in rows:
    prompt = ("Label this rental clause for a tenant. 'risky' means it "
              "clearly takes away a right, gives the landlord one-sided "
              "power or adds an unreasonable cost. Ordinary duties with "
              "reasonable limits are 'fair'. Answer with one word: "
              "risky or fair.\n\n" + row["clause"])
    row["pred"] = ""
    for attempt in range(5):
        try:
            r = client.chat.completions(
                model="sarvam-105b", reasoning_effort=None,
                messages=[{"role": "user", "content": prompt}])
            found = re.findall(r"\b(risky|fair)\b",
                               (r.choices[0].message.content or "").lower())
            row["pred"] = found[0] if found else ""
            break
        except Exception as e:
            print("Retrying:", type(e).__name__)
            time.sleep(10 * (attempt + 1))
    if row["pred"] != row["label"]:
        print("WRONG:", row["id"], row["clause"], "->", row["pred"] or "no answer")
    time.sleep(2)

right = sum(r["pred"] == r["label"] for r in rows)
pair_ids = sorted({r["pair_id"] for r in rows})
both = sum(all(r["pred"] == r["label"] for r in rows if r["pair_id"] == p)
           for p in pair_ids)
skipped = sum(not r["pred"] for r in rows)
print(f"\nClauses correct: {right} of {len(rows)}")
print(f"Pairs with both correct: {both} of {len(pair_ids)}")
print("No answer:", skipped)

with open("pairs_results.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
    