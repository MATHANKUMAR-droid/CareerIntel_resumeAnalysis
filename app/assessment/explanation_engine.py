from app.schemas.ingestion import AssessmentResult, AssessmentCategory
from app.assessment.evidence_mapper import match_requirement
from app.assessment.constraint_checker import check_constraints

CATEGORY_NAMES=["Experience alignment","Leadership alignment","Domain alignment","Skills and capability alignment","Practical constraints"]
CATEGORY_MAP={"Experience alignment":"experience","Leadership alignment":"leadership","Domain alignment":"domain","Skills and capability alignment":"skills"}
def assess(candidate_id, job, resume, preferences=None):
    preferences=preferences or {}
    constraints,gate=check_constraints(job,preferences,resume.contact)
    cats=[]
    for label in CATEGORY_NAMES:
        if label=="Practical constraints":
            statuses={c["status"] for c in constraints}
            status="constraint" if "blocked" in statuses else ("unknown" if "unknown" in statuses or not constraints else "supported")
            detail="; ".join(f'{c["constraint"]}: {c["status"]} (job: {c["job_requirement"]})' for c in constraints) or "No location or salary constraint was specified in the job text."
            cats.append(AssessmentCategory(category=label,status=status,explanation=detail))
            continue
        category=CATEGORY_MAP[label]
        reqs=[r for r in job.requirements if r.category==category]
        if not reqs:
            cats.append(AssessmentCategory(category=label,status="unknown",explanation="The job description contains no clearly tagged requirement for this category."))
            continue
        states=[]; supporting=[]
        for req in reqs:
            state,ids=match_requirement(req,resume.claims)
            states.append(state); supporting.extend(ids)
        status="supported" if all(s=="supported" for s in states) else ("partially_supported" if "supported" in states else "not_evidenced")
        detail=f"{sum(s=='supported' for s in states)} of {len(states)} tagged requirements have matching extracted evidence. Absence of evidence is not proof that the candidate lacks the capability."
        cats.append(AssessmentCategory(category=label,status=status,explanation=detail,supporting_claim_ids=sorted(set(supporting))))
    if gate=="blocked":
        overall="An essential practical constraint appears incompatible. Review the constraint details before proceeding; capability alignment is explanatory and does not override this gate."
    elif gate=="needs_information":
        overall="The assessment is provisional because one or more practical constraints are unknown. Confirm candidate location and salary expectations before making a decision."
    else:
        overall="No supplied practical constraint blocks progression. Review the five evidence categories and verify the cited resume spans with the candidate."
    return AssessmentResult(candidate_id=candidate_id,job_id=job.job_id,constraints=constraints,
        constraint_gate=gate,categories=cats,overall_explanation=overall)
