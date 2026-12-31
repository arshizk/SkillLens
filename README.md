# SkillLens

**Comparing encoder fine-tuning and large language models for skill extraction and ESCO normalisation in job postings**

Data Science Capstone Project · Winter 2026/2027
**Team:** Arshi Zabeen Khan · Yashwanth Reddy Shyamakura
**Supervisor:** Dr. Humera Noor

![tests](https://github.com/arshizk/SkillLens/actions/workflows/tests.yml/badge.svg)

> **Live demo:** [skilllens-arshi.streamlit.app](https://skilllens-arshi.streamlit.app)
>
> **Status:** v0.3, technical work complete (20 Dec 2026). Four approaches compared on SkillSpan test and on our own 200 labelled USAJOBS sentences, with paired significance tests and an error analysis; JobSpanBERT extracts skills from 553 USAJOBS postings, linked to ESCO, served through a tested REST API and a live Streamlit dashboard. Next: final report (due 4 Jan 2027).

## What this project does

Job postings describe required skills in free text. "ML", "machine-learning models" and "build predictive models in Python" can all mean the same skill, which makes skill demand hard to measure.

SkillLens will:

- **Extract** skill and knowledge mentions from English job postings.
- **Link** them to [ESCO](https://esco.ec.europa.eu/), the European Commission's skills taxonomy.
- **Show** skill demand across data and IT job families in an API and a dashboard.

The core question: which approach gives the best accuracy for its cost? We compare a simple dictionary baseline, fine-tuned BERT-style encoders and large language models.

## Research questions

| ID | Question |
| --- | --- |
| RQ1 | How do a dictionary baseline, fine-tuned BERT, a domain-adapted encoder (JobSpanBERT) and LLMs compare on span-level F1? |
| RQ2 | How well do models trained on one source generalise to job postings from other sources? |
| RQ3 | What are the latency and compute cost of each approach? |
| RQ4 | How accurately can extracted skills be linked to ESCO concepts? |
| RQ5 | What skill-demand differences appear across data and IT roles? |

## Data

Only real, publicly available data is used. No Kaggle or synthetic datasets. Datasets are **not** committed to this repository; scripts in `scripts/` download them.

| Dataset | Source | Use |
| --- | --- | --- |
| SkillSpan | Zhang et al., NAACL 2022 | Training and testing (expert-annotated) |
| ESCO v1.2 | European Commission | Skill taxonomy for linking |
| USAJOBS API | U.S. Office of Personnel Management | Current real postings: new test set, skill-demand analytics and demo |

## Progress

| Sprint | Dates | Done |
| --- | --- | --- |
| 0 | Oct 2026 | Proposal approved, repository and project plan set up |
| 1–2 | 26 Oct – 22 Nov | SkillSpan download and exploration ([report](reports/eda_skillspan.md)), span-level evaluation (strict and partial F1), dictionary baseline B0 ([results](reports/baseline_dev.md)), unit tests |
| 3 | 23 Nov – 6 Dec | BERT and JobSpanBERT fine-tuned on Colab ([B1](reports/results_bert-base-cased_dev.json), [M1](reports/results_jobspanbert-base-cased_dev.json)); USAJOBS collector and cleaner ([summary](reports/usajobs_summary.md)); JobSpanBERT run on all USAJOBS postings with ESCO linking and the first [skill-demand report](reports/skill_demand.md) (core MVP, tag `v0.1-mvp`) |
| 4 | 1 – 4 Dec (planned 7 – 20 Dec) | SQLite store, REST API and Streamlit dashboard; few-shot LLM M2 ([dev](reports/results_qwen2.5-3b-instruct_fewshot_dev.json)); own USAJOBS test set of 200 sentences ([guidelines](annotations/GUIDELINES.md)); final evaluation of all models ([results](reports/results_final.json), tag `v0.2`) |
| 4 (cont.) | 11 – 20 Dec | Final run with saved predictions; [error analysis and paired bootstrap tests](reports/error_analysis.md); end-to-end test, 97% coverage, [load test](reports/load_test.json), rate limit, pip-audit; Dockerfile; live demo on Streamlit Community Cloud (tag `v0.3`) |

## Final results

Strict and partial span F1, overall. Each model is scored once on two test sets that nothing was tuned on: **SkillSpan test** (3,569 sentences) and **our USAJOBS set** (200 sentences from 20 US federal postings, labelled by AZK, 95% bootstrap intervals). Code: [`notebooks/final_evaluation_colab.ipynb`](notebooks/final_evaluation_colab.ipynb); one run per model, seed 42, Tesla T4, commit `f7c6928`.

| Model | SkillSpan test: strict | SkillSpan test: partial | USAJOBS: strict [95% CI] | USAJOBS: partial [95% CI] | Time for 3,569 sentences (T4) |
| --- | --- | --- | --- | --- | --- |
| B0 Dictionary | 0.372 | 0.466 | 0.107 [0.06–0.16] | 0.246 [0.18–0.31] | < 1 s |
| B1 bert-base-cased | 0.549 | 0.758 | 0.372 [0.30–0.43] | **0.649** [0.60–0.70] | 32 s |
| **M1 JobSpanBERT** | **0.569** | **0.766** | **0.374** [0.30–0.44] | **0.649** [0.60–0.69] | 32 s |
| M2 Qwen2.5-3B-Instruct, few-shot | 0.356 | 0.470 | 0.303 [0.24–0.36] | 0.465 [0.41–0.52] | 928 s |

- **RQ1:** fine-tuned encoders are clearly the most accurate (all differences to the LLM and the dictionary significant, paired bootstrap, p ≤ 0.033). JobSpanBERT beats BERT on SkillSpan test by 0.020 strict F1 (p = 0.042).
- **RQ2:** all models lose accuracy on US federal postings (JobSpanBERT 0.569 → 0.374 strict). Partial F1 drops much less (0.766 → 0.649): models usually find the skill but not its exact boundaries. Boundary errors rise from 25% to 35% of gold spans, mostly predictions that stop too early (77 of 103); our skill spans are longer (8.8 tokens vs 4.4 in SkillSpan). JobSpanBERT and BERT are equal on this data (+0.002, p = 0.95). Details: [`reports/error_analysis.md`](reports/error_analysis.md).
- **RQ3:** the few-shot LLM changes least between the two test sets but stays well below the fine-tuned encoders, is about 29× slower, and produced 1,749 phrases on SkillSpan test that overlap no gold span (320 not found in the sentence at all).
- Limitations: one training run per encoder (seed 42); one annotator for the USAJOBS set (no agreement score).

### Model selection on SkillSpan dev

| Model | Strict F1: Skill | Strict F1: Knowledge | Strict F1: overall | Partial F1: overall |
| --- | --- | --- | --- | --- |
| B0 Dictionary baseline | 0.149 | 0.412 | **0.308** | 0.418 |
| B1 bert-base-cased | 0.481 | 0.579 | 0.531 | 0.735 |
| **M1 JobSpanBERT** | **0.520** | **0.588** | **0.554** | **0.757** |
| M2 Qwen2.5-3B few-shot | 0.295 | 0.337 | 0.325 | 0.435 |

Single run each (seed 42, 3 epochs). JobSpanBERT, pre-trained on job postings, is best and is used for the USAJOBS extraction.

The dictionary finds short knowledge terms ("python", "docker") reasonably well but finds under 10% of skills. Skills are longer (4.4 tokens on average vs 1.8 for knowledge) and phrased differently each time. This is the gap the fine-tuned encoders have to close.

## Skill demand in US federal postings (USAJOBS, 24 and 30 Nov 2026)

![Most requested ESCO skills](reports/skill_demand_top.png)

- 553 postings from two snapshots, 36,618 extracted phrases. Before linking, 6,022 phrases in 45 standard template sentences (repeated in at least 5% of postings) are removed.
- **Data & analytics roles (54 postings):** statistics 87%, mathematics 80%, computer science 50%, data science 37%, operations research 33%, machine learning 30%.
- **IT Management roles (471 postings):** computer technology 57%, cyber security 28%, then customer service, knowledge management and problem solving (each about 16%).
- Full tables with 95% bootstrap intervals: [reports/skill_demand.md](reports/skill_demand.md).

**ESCO linking quality** (first manual check of 100 random links each, [v1](annotations/linking_check_v1.csv), [v2](annotations/linking_check.csv)):

| Linker | Links accepted | Fully right | Right or partly right |
| --- | --- | --- | --- |
| v1: MiniLM, cosine 0.60 | 82 of 100 | 38% | 62% |
| v2: mpnet, same type only, cosine 0.75 (one-word 0.85) | 16 of 100 | 56% | 94% |

v2 trades coverage (24% of phrases linked) for precision; 16 accepted links is a small sample, so these are first estimates.

## Approach

- **Baselines:** dictionary matching (B0), fine-tuned `bert-base-cased` (B1)
- **Models:** fine-tuned JobSpanBERT (M1), few-shot open-weight LLM (M2), optional QLoRA-fine-tuned small LLM (M3)
- **Linking:** sentence embeddings + FAISS nearest-neighbour search over ESCO skills
- **Evaluation:** strict and partial span F1, Recall@1/@5 for linking, inter-annotator agreement for our own labels

## How to run

```bash
git clone https://github.com/arshizk/SkillLens.git
cd SkillLens
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

python scripts/download_skillspan.py   # get the data
python scripts/eda_skillspan.py        # data exploration -> reports/
python scripts/run_baseline.py         # dictionary baseline -> reports/baseline_dev.md
python -m pytest                       # unit tests
```

Skill-demand database, API and dashboard (after the Colab extraction, see below):

```bash
python scripts/build_db.py                         # data/skilllens.sqlite from the extraction output
streamlit run dashboard/app.py                     # dashboard at http://localhost:8501
uvicorn skilllens.api:app --app-dir src --reload   # API, interactive docs at http://127.0.0.1:8000/docs
```

| API endpoint | What it returns |
| --- | --- |
| `GET /summary` | Postings, phrases, share linked to ESCO, postings per group |
| `GET /skills/top?label=Skill&group=...&n=20` | Most requested ESCO skills with share of postings |
| `GET /skills/search?q=python` | ESCO skills matching a word |
| `GET /skills/{esco_label}` | How postings word a skill, and which postings ask for it |
| `POST /extract` | Skill and Knowledge phrases in any text (dictionary baseline, live) |

**Docker** (dashboard only, needs `data/skilllens.sqlite`):

```bash
docker build -t skilllens .
docker run -p 8501:8501 skilllens      # http://localhost:8501
```

**Online demo** on Hugging Face Spaces: the files in [`deploy/huggingface/`](deploy/huggingface/) build the dashboard from a tagged version of this repository plus the database.

**Quality checks:** `python -m pytest --cov=skilllens` (coverage, at least 80% enforced in GitHub Actions), `python scripts/load_test.py` (response times), `python scripts/error_analysis.py` (error types and paired bootstrap tests), `python -m pip_audit -r requirements.txt` (known vulnerabilities).

- **BERT training** runs on Google Colab: upload `notebooks/train_bert_colab.ipynb` and choose a T4 GPU runtime.
- **USAJOBS collection** needs a free API key in a local `.env` file (see `.env.example`), then `python scripts/collect_usajobs.py` and `python scripts/clean_usajobs.py`.
- Step-by-step setup for team members: [START_HERE.md](START_HERE.md).

## Repository structure

```
SkillLens/
├── src/skilllens/    package: data loading, spans, evaluation, extractors, USAJOBS cleaning
├── scripts/          download, exploration, baseline and USAJOBS collection scripts
├── tests/            unit tests (run automatically on every push)
├── notebooks/        Colab notebook for BERT / JobSpanBERT training
├── reports/          results and progress reports
├── configs/          experiment configuration files
├── annotations/      annotation guidelines and gold labels
├── dashboard/        Streamlit dashboard (app.py)
└── data/             local data only (git-ignored)
```

## Tech stack

Python · PyTorch · Hugging Face Transformers · sentence-transformers · FAISS · DuckDB · FastAPI · Streamlit · MLflow · pytest · GitHub Actions

## Licence

Code: MIT. Datasets keep their original licences.
