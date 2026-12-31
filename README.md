# Rental Clause Coach | Fine Print Negotiator

**Understand the fine print. Identify rental risks. Negotiate with confidence.**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-red)](https://rental-clause-coach.streamlit.app)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![AI](https://img.shields.io/badge/AI-Sarvam-blue)
![RAG](https://img.shields.io/badge/Architecture-RAG-green)

**[Launch the live application](https://rental-clause-coach.streamlit.app)**

## Overview

Rental Clause Coach is a multilingual AI-powered assistant that helps tenants understand potentially unfair rental agreement clauses and practise negotiating with landlords. It aims to reduce language and communication barriers, particularly for students and people relocating to unfamiliar regions.

## Key Features

- **Clause risk assessment:** Identify potentially risky or fair rental terms.
- **PDF analysis:** Upload a rental agreement to identify potentially problematic clauses.
- **Legal reference retrieval:** Retrieve relevant excerpts from a reference document to support clause assessment.
- **AI negotiation simulator:** Practise conversations with an AI landlord and receive coaching.
- **Multilingual support:** Receive guidance in Kannada, Hindi, Tamil or Telugu.
- **Voice interaction:** Listen to guidance and respond using speech in supported languages.

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Sarvam 105B | Risk assessment, landlord simulation and negotiation coaching |
| Sarvam Translate (Mayura fallback) | Translation into supported Indian languages |
| Bulbul v3 | Text-to-speech |
| Saaras v3 | Speech-to-text |
| Streamlit | Interactive web interface |
| Python | Application logic and evaluation |
| pypdf | PDF text extraction |
| Retrieval-augmented generation (RAG) | Reference-grounded clause assessment |

## Conceptual Workflow

```mermaid
flowchart TD
    A[Rental clause or PDF] --> B[Clause text]
    B --> C[Retrieve relevant legal excerpts]
    B --> D[Sarvam 105B]
    C --> D
    D --> E[Risk assessment and explanation]
    E --> F[Translation and speech output]
    E --> G[AI landlord and negotiation coach]
    H[Voice reply] --> I[Saaras v3 speech-to-text]
    I --> G
```

## Experimental Evaluation: Sarvam 105B

Tested with and without retrieval on 68 labelled clauses (`test.csv`).

| Metric | Without Retrieval | With Retrieval |
|---|---:|---:|
| Precision | 96% | 88% |
| Recall | 77% | 83% |
| F1-score (approx.) | 85% | 85% |
| Skipped predictions | 0 | 0 |

Retrieval raised recall by 6 points but lowered precision by 8 points,
leaving F1 almost unchanged. The prompt was tuned after reviewing mistakes
on this test set, so these results are not from unseen data. They are not
directly comparable with the 490-clause model comparison.

## Run Locally

### 1. Install dependencies

```bash
pip install sarvamai streamlit pypdf
```

If using the repository's maintained dependency file, install it instead:

```bash
pip install -r requirements.txt
```

### 2. Configure your API key

Create a `.env` file in the project root:

```env
SARVAM_API_KEY=your_key
```

Never commit your API key or `.env` file to GitHub.

### 3. Launch the application

```bash
python -m streamlit run ui.py
```

### 4. Run the classification evaluation

```bash
python evaluate.py
```

## Project Structure

```text
fine-print-negotiator/
├── ui.py
├── pages/
│   ├── 1_Full_Report.py
│   └── 2_Grounded_Check.py
├── evaluate.py
├── reference.pdf
├── test.csv
├── requirements.txt
├── .gitignore
└── README.md
```
## Model comparison (5-fold cross-validation, 490 clauses)
| Model | Macro F1 | Risky recall | Contrast-pair accuracy |
|---|---|---|---|
| TF-IDF + logistic regression | 0.84 | 0.84 | 0.50 |
| XLM-RoBERTa (fine-tuned) | 0.78 | 0.72 | 0.48 |

Both models achieve near-chance accuracy on contrast-pair clauses that differ only in a key contractual term, indicating limited sensitivity to changes in contractual meaning.

Although the dataset contains AI-generated clauses, a representative sample of 50 clauses across 10 contractual categories was manually validated by two reviewers with practical residential tenancy experience in separate households.

### Human Validation and Label Agreement

| Metric | Result |
|---|---:|
| Human reviewers | 2 |
| Validated clauses | 50 |
| Contractual categories | 10 |
| Observed agreement | 100% |
| Cohen's Kappa | 1.00 |
| Disagreements | 0 |

The recorded annotations demonstrate complete agreement across the validation sample. Professional legal expert validation and improved contrast-pair performance remain areas for future work.

[View Human Validation Dataset](validation.csv)

![Results](results.png)
### Meaning sensitivity: paraphrase and flip test (Sarvam 105B, English)

Across 20 contrast pairs, TF-IDF assigned the same label to both clauses in 16 pairs, and XLM-RoBERTa did so in 14. The models correctly classified both members of only 2 and 4 pairs, respectively. This suggests that both models often missed changes in wording that altered the assigned risk label.

- Reviewer agreement: 100% (40 of 40)
- Variants excluded after review: 0
- Original clause accuracy: 95% (19 of 20)

| Edit | n | Accuracy | Original and variant both correct | Prediction changed |
|---|---|---|---|---|
| Paraphrase | 20 | 100% | 95% | 5% (lower is better) |
| Flip | 20 | 85% | 80% | 80% (higher is better) |

All three errors were fair variants of risky clauses that the model still
labelled risky (property damage, tenant responsibilities, access and privacy).

Limitations: small sample, English only, and TF-IDF and XLM-RoBERTa
were not tested on these variants.

### Sarvam 105B on the 40 contrast-pair clauses

Sarvam 105B labelled 35 of 40 clauses correctly (15 of 20 pairs fully
correct), against 20 of 40 for TF-IDF and 19 of 40 for XLM-RoBERTa. Four of
its five errors were risky terms called fair. The comparison is not like for
like: the two trained models saw other pairs during cross-validation, while
Sarvam received a prompt with a definition of "risky".



## Future Improvements

- Add many more contrast pairs, especially with different numbers and time limits.
- Have an independent reviewer label a sample and measure agreement.
- Improve retrieval relevance and reduce false positives.
- Evaluate separately by clause type and language.

## Disclaimer

Rental Clause Coach is an educational and negotiation-practice tool, not a substitute for professional legal advice. AI-generated assessments may be inaccurate, and rental laws vary by jurisdiction. Users should consult a qualified legal professional before making important contractual decisions. Avoid uploading agreements containing unnecessary sensitive personal information.
