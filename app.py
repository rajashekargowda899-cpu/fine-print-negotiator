import os
from sarvamai import SarvamAI

with open(".env", encoding="utf-8-sig") as f:
    for line in f:
        if "=" in line:
            k, v = line.strip().split("=", 1)
            os.environ.setdefault(k, v)

client = SarvamAI(api_subscription_key=os.environ["sk_mzxtsa5s_E4mv2eVdjwfXrP1ObZ81blKq"])

clauses = [
    "The deposit is non-refundable.",
    "Owner may raise rent at any time without notice.",
    "Tenant must give 3 months notice. Owner may give 7 days.",
]

for c in clauses:
    r = client.chat.completions(
        model="sarvam-105b",
        reasoning_effort=None,
        messages=[{"role": "user", "content":
            "Rate this rental clause's risk for a tenant and give one "
            "negotiation line. Do not cite laws. Under 60 words: " + c}],
    )
    answer = r.choices[0].message.content
    print("\nCLAUSE:", c)
    print(answer)

    t = client.text.translate(
        input=answer[:900],
        source_language_code="en-IN",
        target_language_code="kn-IN",
    )
    print(t.translated_text)
    
