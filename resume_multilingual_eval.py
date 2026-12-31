"""Run beside multilingual_eval.py to resume its saved predictions."""
import hashlib
import json
import re
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import multilingual_eval as original


def read_label(content):
    if not isinstance(content, str):
        return None
    text = content.strip()
    fence = re.fullmatch(r"```(?:json|text)?\s*(.*?)\s*```", text, re.I | re.S)
    if fence:
        text = fence[1].strip()
    try:
        value = json.loads(text)
    except ValueError:
        value = text
    if isinstance(value, dict):
        value = value.get("label", value.get("prediction"))
    if not isinstance(value, str):
        return None
    value = value.strip().lower().strip("*` \"'").rstrip(".!").strip("*` \"'")
    match = re.fullmatch(r"(?:(?:label|prediction|classification)\s*:\s*)?(fair|risky)", value)
    return match[1] if match else None


def predict(clause, key):
    messages = [{"role": "system", "content": original.PROMPT},
                {"role": "user", "content": json.dumps(clause, ensure_ascii=False)}]
    for attempt in range(3):
        payload = {"model": original.MODEL, "reasoning_effort": None,
                   "temperature": 0, "max_tokens": 80, "messages": messages}
        request = Request(original.URL, data=json.dumps(payload).encode(), headers={
            "Content-Type": "application/json", "api-subscription-key": key})
        for retry in range(5):
            try:
                with urlopen(request, timeout=90) as response:
                    choice = json.load(response)["choices"][0]
                break
            except HTTPError as exc:
                if exc.code not in (429, 500, 502, 503, 504) or retry == 4:
                    raise
                after = exc.headers.get("Retry-After", "")
                time.sleep(int(after) if after.isdigit() else 2 ** retry)
            except (TimeoutError, URLError):
                if retry == 4:
                    raise
                time.sleep(2 ** retry)
        content = choice["message"].get("content")
        label = read_label(content)
        if label and choice.get("finish_reason") != "length":
            return label, ""
        if attempt == 0:
            messages[0]["content"] += ' Return only one JSON object with a "label" field containing "fair" or "risky".'
    return None, f"finish_reason={choice.get('finish_reason')}; content={str(content)[:240]}"


def main():
    df = original.pd.read_csv(original.SOURCE, dtype=str, keep_default_na=False)
    for col in ("clause_id", "language", "clause", "label"):
        df[col] = df[col].str.strip()
        if df[col].eq("").any():
            raise ValueError(f"Missing {col}")
    df["label"] = df.label.str.lower()
    grouped = df.groupby("clause_id")
    if (df.empty or not df.label.isin(original.LABELS).all()
            or df.duplicated(["clause_id", "language"]).any()
            or grouped.label.nunique().ne(1).any()
            or grouped.language.nunique().ne(df.language.nunique()).any()):
        raise ValueError("Invalid labels, repeated IDs within a language, or incomplete language coverage.")
    signature = hashlib.sha256(original.SOURCE.read_bytes() +
                               Path(original.__file__).read_bytes()).hexdigest()[:16]
    folder = Path("sarvam_runs") / signature
    folder.mkdir(parents=True, exist_ok=True)
    checkpoint = folder / "checkpoint.json"
    saved = json.loads(checkpoint.read_text()) if checkpoint.exists() else {}
    print(f"Recovered {len(saved)} of {len(df)} predictions.", flush=True)
    failures = []
    key = original.os.environ.get("SARVAM_API_KEY")
    for i, clause in enumerate(df.clause):
        if str(i) in saved:
            continue
        if not key:
            key = original.getpass.getpass("Sarvam API key: ").strip()
        label, diagnostic = predict(clause, key)
        if label is None:
            failures.append(dict(row=i, clause_id=df.at[i, "clause_id"],
                                 language=df.at[i, "language"], diagnostic=diagnostic))
            print(f"Row {i} pending: {diagnostic}", flush=True)
            continue
        saved[str(i)] = label
        temp = checkpoint.with_suffix(".tmp")
        temp.write_text(json.dumps(saved))
        temp.replace(checkpoint)
        if len(saved) % 10 == 0:
            print(f"{len(saved)}/{len(df)} saved", flush=True)
    pending = folder / "pending_rows.csv"
    if failures:
        original.pd.DataFrame(failures).to_csv(pending, index=False)
        print(f"{len(failures)} rows pending. Inspect {pending} and rerun this cell to retry them.")
        return
    pending.unlink(missing_ok=True)
    df["prediction"] = [saved[str(i)] for i in range(len(df))]
    original.report(df, folder)
    print("Ready: multilingual_results.zip")


if __name__ == "__main__":
    main()
