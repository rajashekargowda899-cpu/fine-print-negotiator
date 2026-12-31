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

## Run Locally

### 1. Install dependencies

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
├── ui.py                          # Streamlit app
├── pages/                         # Full report and grounded check
├── evaluate.py                    # Retrieval comparison (test.csv)
├── pairs_eval.py                  # Sarvam 105B on contrast pairs
├── model_comparison.ipynb         # TF-IDF and XLM-RoBERTa
├── multilingual_eval.py           # Multilingual classification
├── resume_multilingual_eval.py    # Resumes a multilingual run
├── stage4_sensitivity.py          # Paraphrase and flip test
├── rental_clauses_multilingual.csv
├── dataset.csv, contrast_pairs.csv, validation.csv, sensitivity_variants.csv
├── results/                       # Predictions, tables and charts
├── reference.pdf
└── requirements.txt               # App dependencies
```

## Evaluation

The studies below use different test sets, so compare numbers only within a table.

### Model comparison (5-fold cross-validation, 490 clauses)

450 clauses plus 20 contrast pairs (40 clauses), split so that both halves of a pair stay in the same fold. Code: [model_comparison.ipynb](model_comparison.ipynb).

| Model | Accuracy | Macro F1 | Risky precision | Risky recall | Contrast clauses correct | Pairs fully correct |
|---|---:|---:|---:|---:|---:|---:|
| TF-IDF + logistic regression | 84% | 0.84 | 0.84 | 0.85 | 20/40 | 2/20 |
| XLM-RoBERTa (fine-tuned) | 81% | 0.80 | 0.86 | 0.73 | 22/40 | 4/20 |

Both models are close to chance on the contrast clauses, which differ in a key term. This suggests they rely heavily on wording.

![Results](results.png)

Per-category scores are in [results/category_results.csv](results/category_results.csv). Each category has only 46 to 52 clauses.

### Sarvam 105B on the contrast pairs

Sarvam 105B labelled 35 of 40 clauses correctly (15 of 20 pairs). Four of its five errors were risky terms called fair. This is not a like-for-like comparison: the trained models saw other pairs during cross-validation, while Sarvam received a prompt defining "risky". Code: `pairs_eval.py`.

### Multilingual classification with Sarvam 105B (50 clauses)

| Language | Accuracy | Risky recall | Fair clauses called risky |
|---|---:|---:|---:|
| English | 90% | 100% | 5 |
| Kannada | 86% | 100% | 7 |
| Telugu | 86% | 96% | 6 |
| Tamil | 84% | 96% | 7 |
| Hindi | 82% | 100% | 9 |

All five languages gave the same label on 36 of 50 clauses, and all five were correct on 34. With 50 clauses, one clause is worth 2 points, so small differences between languages are not meaningful. Translation quality was not separately measured. Code: `multilingual_eval.py`, with `resume_multilingual_eval.py` to resume and retry a run. Input: `rental_clauses_multilingual.csv`. These scripts also need `pandas`, `matplotlib` and `scikit-learn`. The prompt differs from the one used for the contrast pairs, so do not compare the two scores directly.

### Sarvam 105B with and without retrieval (68 clauses)

| Metric | Without retrieval | With retrieval |
|---|---:|---:|
| Precision | 96% | 88% |
| Recall | 77% | 83% |
| F1 (approx.) | 85% | 85% |

The prompt was tuned after reviewing mistakes on this test set, so these results are not from unseen data.

### Meaning sensitivity (paraphrase and flip)

`stage4_sensitivity.py` and `sensitivity_variants.csv` test whether a label stays the same after a paraphrase and changes after the meaning is reversed. Results are not reported here until the result and review files are added.

## Label review

The dataset is partly or fully AI-generated. Two reviewers checked 50 clauses across 10 categories ([validation.csv](validation.csv)), and their labels match the dataset on all 50. This is reported as a review, not as a blind inter-annotator agreement study or legal expert validation.

## Future Improvements

- Add many more contrast pairs where a number or time limit carries the risk.
- Run a blind labelling study and obtain legal expert review.
- Check translation quality and expand the multilingual test set.
- Improve retrieval relevance and reduce false positives.

## Disclaimer

Rental Clause Coach is an educational and negotiation-practice tool, not a substitute for professional legal advice. AI-generated assessments may be inaccurate, and rental laws vary by jurisdiction. Users should consult a qualified legal professional before making important contractual decisions. Avoid uploading agreements containing unnecessary sensitive personal information.
