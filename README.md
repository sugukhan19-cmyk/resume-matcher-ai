# Smart Resume-to-Job Matching Assistant

Week 1: project setup and synthetic data generation.

## Setup (Windows)

```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Generate data

```
python src\matcher\data_gen.py
```

Creates these files in `data/synthetic/` (fixed seed 42):

- `candidates.csv`: 300 candidates
- `jobs.csv`: 60 job postings
- `applications.csv`: 1,200 application outcomes

All data is synthetic. No paid API keys are needed.

## Run tests

```
pytest
```