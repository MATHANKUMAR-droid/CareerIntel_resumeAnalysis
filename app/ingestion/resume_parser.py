from pathlib import Path
import hashlib
from app.ingestion.document_loader import extract_document_text
from app.extraction.rules_engine import extract_rules, extract_contacts
from app.extraction.llm_extractor import extract_with_llm
from app.security.prompt_guard import detect_prompt_injection
from app.schemas.ingestion import ResumeExtraction

def parse_resume(path: str) -> ResumeExtraction:
    text=extract_document_text(path)
    if not text.strip():
        raise ValueError("No text extracted. This may be a scanned PDF; OCR is not enabled in this PoC.")
    return parse_resume_text(text, Path(path).name)

def parse_resume_text(text: str, document_id: str="resume.txt") -> ResumeExtraction:
    document_id=document_id or hashlib.sha256(text.encode()).hexdigest()[:16]
    # Pass 1: deterministic rules for role titles, date ranges and contacts.
    rule_claims=extract_rules(text,document_id)
    contact=extract_contacts(text)
    # Pass 2: optional LLM semantic extraction for achievements, domain expertise, etc.
    llm_claims,warnings=extract_with_llm(text,document_id)
    # Deduplicate exact evidence spans and preserve source order.
    seen=set(); claims=[]
    for claim in rule_claims+llm_claims:
        key=(claim.type,claim.source.span_start,claim.source.span_end,claim.statement)
        if key not in seen:
            seen.add(key); claims.append(claim)
    injections=detect_prompt_injection(text)
    if injections:
        warnings.append("Potential prompt-injection content detected in source document; treated as untrusted text.")
    return ResumeExtraction(document_id=document_id,claims=claims,
        contact=contact,parsing_warnings=warnings)
