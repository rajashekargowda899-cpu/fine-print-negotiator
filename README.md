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

### Findings

Retrieval increased recall by 9 percentage points but reduced precision by 26 percentage points. The retrieved-context configuration flagged more fair clauses as risky, indicating a possible risk-classification bias. The baseline currently achieves the stronger F1-score.

These preliminary results highlight the importance of retrieval relevance, protective conditions in contractual language, and balanced classification prompts. F1-scores are calculated from rounded reported metrics. The evaluation has not been independently validated.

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
├── app.py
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

Both models perform at chance on clause pairs that differ only in a key
term, which suggests they rely on wording. The clauses are partly or fully
AI-generated, and independent label agreement has not been measured.

![Results](C:\Users\HP\Downloads\Mobile Devices\fine-print-negotiator\results.png)

## Future Improvements

- Add many more contrast pairs, especially with different numbers and time limits.
- Have an independent reviewer label a sample and measure agreement.
- Compare Sarvam 105B with both models on the contrast pairs.
- Improve retrieval relevance and reduce false positives.
- Evaluate separately by clause type and language.

## Disclaimer

Rental Clause Coach is an educational and negotiation-practice tool, not a substitute for professional legal advice. AI-generated assessments may be inaccurate, and rental laws vary by jurisdiction. Users should consult a qualified legal professional before making important contractual decisions. Avoid uploading agreements containing unnecessary sensitive personal information.
