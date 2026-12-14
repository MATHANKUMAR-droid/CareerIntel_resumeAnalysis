from pathlib import Path
import tempfile, json
from fastapi import FastAPI, UploadFile, File, HTTPException
from app.ingestion.resume_parser import parse_resume, parse_resume_text
from app.normalization.normalize_job import normalize_job
from app.assessment.explanation_engine import assess
from app.schemas.ingestion import NormalizedJob

app=FastAPI(title="CareerIntel – Career Evidence Graph",version="3.0.0",
 description="Evidence-first resume ingestion, job normalization and explainable assessment. No weighted fit score.")

# Preserve the supplied claim/evidence/review API when PostgreSQL dependencies are installed.
try:
    from app.api.claims import router as claims_router
    app.include_router(claims_router)
except ModuleNotFoundError as exc:
    if exc.name != "psycopg":
        raise

@app.get("/")
def root(): return {"name":"CareerIntel","version":"3.0.0","status":"running"}
@app.get("/health")
def health(): return {"status":"healthy"}
@app.post("/v1/resumes/parse")
async def parse_resume_upload(file: UploadFile=File(...)):
    suffix=Path(file.filename or "").suffix.lower()
    if suffix not in {".pdf",".docx",".txt",".md"}: raise HTTPException(400,"Upload PDF, DOCX, TXT or MD.")
    data=await file.read()
    if len(data)>15*1024*1024: raise HTTPException(413,"File exceeds 15 MB.")
    with tempfile.NamedTemporaryFile(suffix=suffix,delete=False) as tmp:
        tmp.write(data); path=tmp.name
    try: return parse_resume(path).model_dump()
    except Exception as exc: raise HTTPException(422,str(exc))
    finally: Path(path).unlink(missing_ok=True)
@app.post("/v1/jobs/normalize")
def normalize_job_endpoint(payload: dict):
    text=payload.get("text")
    if not isinstance(text,str) or not text.strip(): raise HTTPException(400,"Provide non-empty text.")
    return normalize_job(text,payload.get("job_id","job-001")).model_dump()
@app.post("/v1/assess")
def assess_endpoint(payload: dict):
    try:
        job=NormalizedJob.model_validate(payload["job"])
        resume=parse_resume_text(payload["resume_text"],payload.get("document_id","resume.txt"))
        return assess(payload.get("candidate_id","candidate-001"),job,resume,payload.get("preferences",{})).model_dump()
    except KeyError as exc: raise HTTPException(400,f"Missing field: {exc}")
    except Exception as exc: raise HTTPException(422,str(exc))
