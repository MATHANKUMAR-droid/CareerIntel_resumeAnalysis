# Task 2 implementation note

## What was built

The existing Career Evidence Graph repository has been extended with a working ingestion and normalization pipeline:

1. PDF/DOCX/TXT/MD document text extraction using PyMuPDF and python-docx.
2. Rules-first resume pass for senior role titles, date ranges, email and phone details.
3. Optional LLM semantic pass for achievements, responsibilities and domain expertise. It is disabled by default; no paid API is needed for the rules-based demo.
4. Pydantic claim proposals containing exact document ID, zero-based character offsets and source quote.
5. Deterministic `normalize_job()` output with essential/preferred tags, title, organization, location, salary and requirement categories.
6. Constraint-first assessment with five evidence categories and no weighted 0–100 fit score.
7. Prompt-injection detection and untrusted-document handling for the optional LLM path.
8. Twelve synthetic senior life-sciences resumes with a labelled role/date evaluation.
9. FastAPI endpoints and a CLI.

## Local run

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m app.evaluation.synthetic_resumes
python -m app.evaluation.evaluate_extraction
pytest -q tests/test_task2_pipeline.py
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`.

## Verification performed

- Task 2 pipeline tests: 5 passed.
- Python module compilation: passed.
- PDF and DOCX parsing smoke checks: passed.
- Synthetic labelled set: 12 senior life-sciences profiles.
- Role + organization recovery: 12/12 (100%) on the synthetic set.
- Start/end date field recovery: 24/24 (100%) on the synthetic set.
- Identical job text + job ID: deterministic JSON output test passed.

These are results on generated synthetic examples, not a claim of production accuracy. The ZIP did not contain the WP11 section or its numeric target, so target-threshold compliance cannot be confirmed. The original repository's database-dependent legacy tests also require the dependencies in `requirements.txt` and a configured database; the isolated Task 2 test file was run in this environment.

## Important scope notes

- OCR for scanned/image-only PDFs is not included.
- The optional LLM pass requires a compatible endpoint and may incur provider costs; it is not called by default.
- The simple requirement-to-evidence mapper is a transparent baseline and should be reviewed by a human.
- PostgreSQL remains the persistence choice. An optional pgvector migration is provided in `postgres/pgvector_migration.sql`; FAISS and ChromaDB are not used.
