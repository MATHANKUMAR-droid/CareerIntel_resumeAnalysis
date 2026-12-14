import json
from pathlib import Path
from app.ingestion.resume_parser import parse_resume
from app.evaluation.synthetic_resumes import build_samples
def evaluate():
    labels=build_samples()
    role_total=date_total=role_found=date_found=0
    details=[]
    for label in labels:
        path=Path("data/synthetic_resumes")/f'{label["candidate_id"]}.txt'
        result=parse_resume(str(path))
        role_total+=1
        role=next((c for c in result.claims if c.type=="role"),None)
        role_ok=bool(role and label["title"].lower() == (role.title or "").lower() and label["organization"].lower() == (role.org or "").lower())
        role_found+=int(role_ok)
        date_total+=2
        date_ok=bool(role and role.start_date and role.end_date)
        date_found+=2 if date_ok else 0
        details.append({"candidate_id":label["candidate_id"],"role_and_org_recovered":role_ok,
            "dates_recovered":date_ok,"extracted_title":role.title if role else None,
            "start_date":role.start_date if role else None,"end_date":role.end_date if role else None})
    report={"resume_count":len(labels),"role_recovery_rate":role_found/role_total,
        "date_field_recovery_rate":date_found/date_total,"results":details,
        "note":"WP11 target threshold was not present in the supplied repository ZIP; rates are reported without claiming threshold compliance."}
    Path("outputs").mkdir(exist_ok=True)
    Path("outputs/task2_evaluation.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    return report
if __name__=="__main__": print(json.dumps(evaluate(),indent=2))
