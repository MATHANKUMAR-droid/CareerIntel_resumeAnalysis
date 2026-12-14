<<<<<<< HEAD
# CareerIntel – Career Evidence Graph PoC (Task 2)

Evidence-first resume ingestion, job-description normalization and explainable candidate assessment. This is a local proof of concept; it does **not** produce a weighted 0–100 fit score.

## What is included

- PDF, DOCX, TXT and Markdown resume ingestion (PyMuPDF + python-docx).
- Rules-first extraction for senior role titles, employment date ranges, email and phone details.
- Optional LLM semantic extraction. The application runs without an LLM endpoint or paid API key.
- Claim proposals include an exact source quote and character offsets.
- Deterministic job-description normalization with essential/preferred requirement tags.
- Location and salary constraint checks, with `unknown` when candidate preferences are not supplied.
- Five-category evidence-based assessment; `score` is always `null`.
- Prompt-injection warning/sanitization for the optional LLM path.
- 12 synthetic senior life-sciences resumes and an extraction evaluation script.
- Existing Career Evidence Graph PoC components and PostgreSQL/pgvector schema are retained.

## Windows quick start (PowerShell)

Requirements: Python 3.10+ (3.11 or 3.12 recommended). Internet is needed only to install Python packages. PostgreSQL/Docker is **not required** for the resume parsing, job normalization, assessment API or Task 2 tests.

```powershell
# 1. Extract the ZIP and open PowerShell in the extracted project folder

# 2. Create and activate a virtual environment
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1

# If PowerShell blocks activation, run this once in the current terminal:
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1

# 3. Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# 4. Start the API
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Open **http://127.0.0.1:8000/docs** for interactive API documentation. Health check: http://127.0.0.1:8000/health

If `py -3.11` is unavailable, use `python -m venv .venv` with an installed Python version 3.10+.

### One-click Windows scripts

- Double-click `RUN_WINDOWS.bat` to create the virtual environment, install dependencies and launch the API.
- Run `RUN_TASK2_TESTS.bat` to execute the Task 2 pipeline tests.
- Run `RUN_EVALUATION.bat` to regenerate the 12 synthetic resumes and the extraction report.

The API window must remain open while using `/docs`.

## API usage

### 1. Parse a resume

`POST /v1/resumes/parse` — multipart form upload with field name `file`. Supported: `.pdf`, `.docx`, `.txt`, `.md` (maximum 15 MB).

Example using PowerShell after starting the API:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/v1/resumes/parse" -F "file=@data/synthetic_resumes/LS001.txt"
```

Each claim contains a `source` object with `document_id`, `span_start`, `span_end` and the exact `quote`. Offsets are zero-based character offsets into the extracted document text. Scanned PDFs are not OCR-processed in this PoC and will return a useful extraction error if no text is available.

### 2. Normalize a job description

`POST /v1/jobs/normalize`

```powershell
$body = @{ text = @'
Job Title: Vice President, Clinical Operations
Company: Example Pharma
Location: Boston, MA / Hybrid
Salary: $180,000-$220,000
Required Qualifications
- 15+ years of life-sciences experience.
- Experience leading global clinical operations teams.
Preferred Qualifications
- Oncology trial experience.
'@ } | ConvertTo-Json -Depth 10
Invoke-RestMethod -Uri "http://127.0.0.1:8000/v1/jobs/normalize" -Method Post -ContentType "application/json" -Body $body
```

Each requirement includes `priority` (`essential` or `preferred`), category, original source text and source offsets. Repeated normalization of identical job text with the same `job_id` is deterministic.

### 3. Assess a resume against a normalized job

`POST /v1/assess` — send the normalized job object returned by step 2, plus the resume's extracted text. Example:

```powershell
$job = Invoke-RestMethod -Uri "http://127.0.0.1:8000/v1/jobs/normalize" -Method Post -ContentType "application/json" -Body $body
$resumeText = Get-Content "data/synthetic_resumes/LS001.txt" -Raw
$assessmentBody = @{ job = $job; resume_text = $resumeText; preferences = @{ location = "Boston, MA"; minimum_salary = 170000 } } | ConvertTo-Json -Depth 20
Invoke-RestMethod -Uri "http://127.0.0.1:8000/v1/assess" -Method Post -ContentType "application/json" -Body $assessmentBody
```

The response contains constraint results and five explanatory categories. It does not calculate a percentage or rank candidates.

## Run Task 2 tests and evaluation

```powershell
# Focused Task 2 tests (does not require a running database)
python -m pytest -q tests/test_task2_pipeline.py

# Regenerate and evaluate the 12 synthetic senior life-sciences resumes
python -m app.evaluation.evaluate_extraction

# Run the API locally
uvicorn app.main:app --reload
```

The supplied synthetic evaluation currently reports role/organization recovery and date-field recovery for 12 labelled synthetic resumes. This is a small controlled test, not evidence of production accuracy. The supplied ZIP did not include the WP11 acceptance threshold, so the report does not claim WP11 compliance. Validate on independently labelled real resumes before making an accuracy claim.

## Optional PostgreSQL / pgvector

The legacy Career Evidence Graph persistence and benchmark components are retained. They are separate from the local Task 2 API path. To use them, configure `.env` from `.env.example`, start Docker Desktop, then run:

```powershell
docker compose up -d
```

PostgreSQL connection defaults and schema are documented in `postgres/`. Do not expose the sample development credentials to the internet. The Task 2 API's resume parsing, normalization and assessment do not require PostgreSQL.

## Important limitations

- Scanned-image PDF OCR is not included.
- The LLM pass is optional and requires an OpenAI-compatible chat-completions endpoint if enabled; no API key is bundled.
- Rule-based extraction is intentionally conservative. Unusual resume layouts and loosely phrased career histories need additional labelled test coverage.
- Salary parsing is a PoC-level constraint check; currency conversion, compensation frequency and bonus/equity normalization are not implemented.
- Prompt-injection detection is a defense-in-depth warning, not a security guarantee. Never treat resume text as trusted instructions.
- The synthetic benchmark has 12 examples. It must not be presented as real-world accuracy.

## Project structure

```text
app/
  ingestion/       PDF, DOCX and text ingestion; resume parser
  extraction/      deterministic rules and optional LLM extraction
  normalization/   deterministic job normalization
  assessment/      constraints, evidence mapping and explanations
  security/        untrusted prompt-content checks
  evaluation/      synthetic data and extraction evaluation
  schemas/         Pydantic contracts
  main.py          FastAPI application
  cli.py           command-line entry point
postgres/          PostgreSQL and pgvector schemas / PoC
neo4j/             retained graph PoC
networkx/           retained in-memory graph PoC
benchmark/          existing database/graph benchmark artifacts
tests/              Task 2 and existing project tests
```
=======
# CareerIntel

CareerIntel is a local-first resume parsing and explainable job-fit assessment app. It extracts verifiable resume evidence, parses job requirements, matches evidence, scores five dimensions, and supports user-approved clarification evidence.

## Quick start

**Python 3.11+ (including 3.13):**

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env  # Windows: copy .env.example .env
uvicorn app.main:app --reload
```

Open http://localhost:8000. API documentation: http://localhost:8000/docs. `run.bat` and `run.sh` automate environment setup and startup. SQLite is created automatically; PostgreSQL is optional using `docker compose up -d postgres` and a `DATABASE_URL` in `.env`.

## Architecture

```mermaid
flowchart TD
 A[Resume PDF DOCX TXT Image] --> B[Text extraction + preprocessing]
 B --> C[NLP and taxonomy extraction]
 C --> D[Candidate profile + evidence]
 E[Job description] --> F[Requirement parser]
 D --> G[Semantic and graph matching]
 F --> G
 G --> H[Explainable five-dimension scoring]
 H --> I[Evidence report + clarifications]
 I --> J[User approval]
 J --> K[(career_evidence database)]
 K --> L[Re-score and reuse evidence]
```

## Pipeline and scoring

1. Extract text with PyMuPDF, python-docx or plain-text decoding. Image/scanned PDF OCR uses pytesseract when installed and returns a clear message otherwise.
2. Normalize unicode, line breaks, bullets and hyphenation.
3. Extract email, phone, skills, experience ranges, education and quantified achievements using deterministic NLP/regex plus a 280-entry skills taxonomy. Evidence quotes are retained in profile records.
4. Parse job requirements and infer mandatory/preferred status.
5. Match direct evidence, role responsibilities and taxonomy graph paths. Numeric year/degree checks are deterministic.
6. Score five dimensions and show evidence, confidence, strengths, gaps and clarification prompts.
7. Approved user clarifications are persisted and included in subsequent matches for the same resume.

Default weights: skills 0.35, experience 0.25, education 0.10, responsibilities 0.15, achievements 0.15. Weights are normalized to sum to one. `raw = Σ(weight × dimension_score)`. `adjusted = raw × (0.9 + 0.1 × mean_evidence_confidence)`. Classification thresholds: 85 Excellent, 70 Strong, 55 Moderate, 40 Weak, otherwise Poor. Mandatory missing requirements are separately flagged.

The contribution chart uses exact additive Shapley values for this linear weighted score relative to a neutral 50-point baseline: `contribution_i = weight_i × (dimension_i − 50)`. This is the exact Shapley decomposition for an additive model, rather than a KernelExplainer approximation.

## LLM providers

`LLM_PROVIDER=none` is the default and works offline. Provider adapters are included for `anthropic`, `openai` and `ollama`; set the relevant API key/model in `.env`. The current baseline extraction/matching pipeline remains deterministic and local; provider adapters expose `extract_json` for structured extraction extensions. Do not select a cloud provider if your resume must remain local. The UI displays a cloud-provider privacy notice.

## Optional ML acceleration

The core installation intentionally uses plain `uvicorn` rather than `uvicorn[standard]`. The standard extra pulls optional packages such as PyYAML, which may try to compile from source on some Python 3.15 Windows setups; the app does not need those extras to run or use `--reload`. The deterministic baseline works without large model downloads. Optional ML dependencies are isolated in `requirements-ml.txt`; install that file only when your Python release has compatible wheels. `requirements-llm.txt` installs cloud provider SDKs. OCR can be enabled with the Tesseract binary plus `pytesseract` and Pillow. Sentence-transformer embeddings, FAISS retrieval and cross-encoder reranking are not enabled in this baseline build; lexical evidence matching and NetworkX graph inference are used instead. SHAP package is an optional dependency; score contributions are computed exactly for the additive score formula.

For scanned images/PDFs install the Tesseract binary plus `pytesseract` and Pillow. OCR errors are explicit; the app does not silently treat image bytes as text.

## API

- `POST /api/resumes` multipart `file`
- `GET /api/resumes/{id}` and `PUT /api/resumes/{id}`
- `POST /api/jobs` form `text` or `file`
- `POST /api/match` JSON `{ "resume_id": "...", "job_id": "...", "weights": {...} }`
- `GET /api/match/{id}`
- `POST /api/match/{id}/clarifications/{qid}` JSON `{ "answer": "...", "action": "approve|reject|skip" }`
- `POST /api/match/{id}/rescore`
- `GET /api/evidence?resume_id=...`
- `POST /api/demo`
- `GET /api/health`, `GET /api/config`

## Tests

Run `python -m pytest -q` from the project root. The included test suite covers extraction, overlapping date ranges, graph inference, deterministic scoring and API demo flow. Verified in the build environment: **8 passed**. API smoke checks returned HTTP 200 for `/`, `/api/health`, `/api/config`, `/docs`, and `POST /api/demo` (demo score 89.9, Excellent Match).

## Limitations and privacy

This is an engineering baseline, not a hiring decision system. Resume parsing is heuristic and should be reviewed by a human; evidence is shown to support that review. The local `none` provider keeps content on the machine running the server. Cloud providers may receive prompts/document text if wired into extraction. SQLite is the default; uploaded resume text and profiles are stored locally for matching and clarification reuse. Delete `careerintel.db` to remove local demo records. Do not use the app as the sole basis for employment decisions.

## cd "C:\Users\Gigabyte\OneDrive\Desktop\SpaceMarvel\CareerIntel-Complete-Project-Python315-Fix"
## Exection code - ".\run.bat "
>>>>>>> 1cbaf08a5854947ec07ec191ee8567bc8684fbfe
