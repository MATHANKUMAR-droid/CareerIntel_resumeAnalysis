import re, hashlib
from app.schemas.ingestion import NormalizedJob, JobRequirement
SECTION_PREFERRED=re.compile(r"\b(preferred|desired|nice to have|bonus|ideally)\b",re.I)
SECTION_ESSENTIAL=re.compile(r"\b(required|essential|must have|minimum qualifications|mandatory)\b",re.I)
TITLE_RE=re.compile(r"(?im)^\s*(?:job title|position|role)\s*:\s*(.+?)\s*$")
ORG_RE=re.compile(r"(?im)^\s*(?:company|organization|employer)\s*:\s*(.+?)\s*$")
LOCATION_RE=re.compile(r"(?im)^\s*(?:location|based in|work location)\s*:\s*(.+?)\s*$")
SALARY_RE=re.compile(r"(?im)^\s*(?:salary|compensation|pay range)\s*:\s*(.+?)\s*$")
def _field(pattern,text):
    m=pattern.search(text); return m.group(1).strip() if m else None
def _category(line):
    s=line.lower()
    if any(x in s for x in ["location","relocat","onsite","on-site","remote","hybrid","travel"]): return "location"
    if any(x in s for x in ["salary","compensation","pay range","remuneration"]): return "salary"
    if any(x in s for x in ["leadership","lead a team","manage","team","executive","board","strategy","p&l","budget"]): return "leadership"
    if any(x in s for x in ["year","experience","career","industry tenure"]): return "experience"
    if any(x in s for x in ["life sciences","pharma","biotech","clinical","regulatory","gmp","gxp","quality","drug","medical","pharmaceutical","biotechnology","clinical trial"]): return "domain"
    if any(x in s for x in ["skill","proficien","knowledge","expertise","data","software","communication","stakeholder"]): return "skills"
    return "other"
def normalize_job(text: str, job_id: str="job-001") -> NormalizedJob:
    canonical="\n".join(line.strip() for line in text.replace("\r\n","\n").replace("\r","\n").split("\n")).strip()
    title=_field(TITLE_RE,canonical); org=_field(ORG_RE,canonical)
    location=_field(LOCATION_RE,canonical); salary=_field(SALARY_RE,canonical)
    requirements=[]; preferred_mode=False; offset=0
    for raw in canonical.splitlines(keepends=True):
        line=raw.strip()
        if not line:
            offset+=len(raw); continue
        if SECTION_PREFERRED.search(line): preferred_mode=True
        if SECTION_ESSENTIAL.search(line): preferred_mode=False
        cleaned=re.sub(r"^(?:[-*•]\s*|\d+[.)]\s*)","",line).strip()
        is_heading=bool(re.fullmatch(r"(?:required|preferred|essential|desired)?\s*(?:qualifications|requirements|skills|experience|responsibilities)",cleaned,re.I))
        is_metadata=bool(re.match(r"^(job title|position|role|company|organization|employer|location|based in|work location|salary|compensation|pay range)\s*:",cleaned,re.I))
        if cleaned and not is_heading and not is_metadata and len(cleaned)>12:
            priority="preferred" if preferred_mode or SECTION_PREFERRED.search(cleaned) else "essential"
            start=offset+raw.find(line); end=start+len(line)
            rid=hashlib.sha1(f"{job_id}|{start}|{line}".encode()).hexdigest()[:12]
            requirements.append(JobRequirement(requirement_id=rid,text=cleaned,category=_category(cleaned),
                priority=priority,source_text=line,source_start=start,source_end=end))
        offset+=len(raw)
    return NormalizedJob(job_id=job_id,title=title,organization=org,location=location,salary=salary,
        requirements=requirements,normalized_text=canonical)
