"""Stage 4: contractual meaning sensitivity.

Put validation.csv and sensitivity_variants.csv next to this file.
  python stage4_sensitivity.py review                 # blind sheet for reviewers
  python stage4_sensitivity.py eval --sarvam          # Sarvam 105B
  python stage4_sensitivity.py eval --hf MODEL_DIR    # Hugging Face classifier
  python stage4_sensitivity.py eval --ollama NAME     # local Ollama model
"""
import argparse, json, urllib.request
import pandas as pd

LABELS = {"fair", "risky"}

def predict_hf(texts, path, risky_label):
    from transformers import pipeline
    clf = pipeline("text-classification", model=path)
    names = set(clf.model.config.id2label.values())
    if risky_label not in names:
        raise SystemExit(f"Set --risky-label to one of: {sorted(names)}")
    return ["risky" if r["label"] == risky_label else "fair"
            for r in clf(texts, truncation=True)]

def predict_ollama(texts, model):
    out = []
    for t in texts:
        body = {"model": model, "stream": False, "options": {"temperature": 0, "seed": 42},
                "prompt": "Classify this rental agreement clause for the tenant. "
                          f"Answer with one word, Fair or Risky.\n\nClause: {t}\nAnswer:"}
        req = urllib.request.Request("http://localhost:11434/api/generate",
                                     json.dumps(body).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=300) as r:
            words = json.load(r)["response"].lower().split()
        word = words[0].strip(".,:*\"'") if words else ""
        out.append(word if word in LABELS else "invalid")   # invalid counts as wrong
    return out

def predict_sarvam(texts):
    """Same model and prompt as pairs_eval.py. Reads SARVAM_API_KEY from .env."""
    import os, re, time
    from sarvamai import SarvamAI
    with open(".env", encoding="utf-8-sig") as f:
        for line in f:
            if "=" in line:
                k, v = line.strip().split("=", 1)
                os.environ.setdefault(k, v)
    client = SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"])
    out = []
    for n, t in enumerate(texts, 1):
        prompt = ("Label this rental clause for a tenant. 'risky' means it "
                  "clearly takes away a right, gives the landlord one-sided "
                  "power or adds an unreasonable cost. Ordinary duties with "
                  "reasonable limits are 'fair'. Answer with one word: "
                  "risky or fair.\n\n" + t)
        answer = "invalid"   # counts as wrong
        for attempt in range(5):
            try:
                r = client.chat.completions(
                    model="sarvam-105b", reasoning_effort=None,
                    messages=[{"role": "user", "content": prompt}])
                found = re.findall(r"\b(risky|fair)\b",
                                   (r.choices[0].message.content or "").lower())
                answer = found[0] if found else "invalid"
                break
            except Exception as e:
                print("Retrying:", type(e).__name__)
                time.sleep(10 * (attempt + 1))
        out.append(answer)
        print(f"{n}/{len(texts)} {answer}")
        time.sleep(2)
    return out

def review():
    v = pd.read_csv("sensitivity_variants.csv")
    sheet = v[["variant_id", "clause"]].sample(frac=1, random_state=42)
    sheet = sheet.assign(reviewer_1="", reviewer_2="")
    sheet.to_csv("review_sheet.csv", index=False)
    print("Wrote review_sheet.csv. Give each reviewer a separate copy, then merge the two columns.")

def gold_labels(v):
    try:
        r = pd.read_csv("review_sheet.csv")
    except FileNotFoundError:
        print("WARNING: no review_sheet.csv. Using unvalidated expected labels.\n")
        return v.assign(gold=v.expected_label)
    for c in ["reviewer_1", "reviewer_2"]:
        r[c] = r[c].astype(str).str.strip().str.lower()
    if not (r.reviewer_1.isin(LABELS) & r.reviewer_2.isin(LABELS)).all():
        raise SystemExit("review_sheet.csv has empty or unknown labels.")
    print(f"Reviewer agreement: {(r.reviewer_1 == r.reviewer_2).mean():.0%}")
    m = v.merge(r[["variant_id", "reviewer_1", "reviewer_2"]], on="variant_id")
    keep = (m.reviewer_1 == m.expected_label) & (m.reviewer_2 == m.expected_label)
    if (~keep).any():
        print("Excluded (reviewers differ from intended label):", list(m.variant_id[~keep]))
    return m[keep].assign(gold=m.expected_label[keep])

def evaluate(a):
    v = gold_labels(pd.read_csv("sensitivity_variants.csv"))
    s = pd.read_csv("validation.csv")
    s = s[s.clause_id.isin(v.source_clause_id)]
    texts = list(s.clause) + list(v.clause)
    if a.sarvam:
        preds = predict_sarvam(texts)
    elif a.hf:
        preds = predict_hf(texts, a.hf, a.risky_label)
    else:
        preds = predict_ollama(texts, a.ollama)
    base = dict(zip(s.clause_id, preds[:len(s)]))
    gold0 = dict(zip(s.clause_id, s.reviewer_1.str.lower()))
    v = v.assign(pred=preds[len(s):],
                 original_pred=v.source_clause_id.map(base),
                 original_gold=v.source_clause_id.map(gold0))
    v["correct"] = v.pred == v.gold
    v["pair_correct"] = v.correct & (v.original_pred == v.original_gold)

    print(f"\nOriginal accuracy: {sum(base[i] == gold0[i] for i in base) / len(base):.1%} (n={len(base)})")
    for edit, g in v.groupby("edit"):
        print(f"\n{edit} (n={len(g)})")
        print(f"  accuracy:          {g.correct.mean():.1%}")
        print(f"  both correct:      {g.pair_correct.mean():.1%}")
        changed = (g.pred != g.original_pred).mean()
        print(f"  prediction changed: {changed:.1%} (want {'high' if edit == 'flip' else 'low'})")
    print("\nAccuracy by category:")
    print(v.groupby(["type", "edit"]).correct.mean().unstack().round(2).to_string())
    v.to_csv("stage4_results.csv", index=False)
    print("\nPer-clause results saved to stage4_results.csv")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=["review", "eval"])
    p.add_argument("--sarvam", action="store_true")
    p.add_argument("--hf")
    p.add_argument("--ollama")
    p.add_argument("--risky-label", default="LABEL_1")
    a = p.parse_args()
    if a.command == "review":
        review()
    else:
        if sum(map(bool, (a.sarvam, a.hf, a.ollama))) != 1:
            p.error("give exactly one of --sarvam, --hf or --ollama")
        evaluate(a)
