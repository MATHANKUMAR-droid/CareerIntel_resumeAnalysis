import re
def check_constraints(job, candidate_preferences: dict, resume_contact: dict|None=None):
    results=[]
    # Location and salary are only assessed when candidate constraints were supplied.
    candidate_location=candidate_preferences.get("location")
    if job.location:
        if not candidate_location:
            results.append({"constraint":"location","status":"unknown","job_requirement":job.location,"candidate_preference":None})
        else:
            remote=any(x in job.location.lower() for x in ["remote","hybrid"])
            same=job.location.lower() in candidate_location.lower() or candidate_location.lower() in job.location.lower()
            results.append({"constraint":"location","status":"clear" if (remote or same) else "blocked","job_requirement":job.location,"candidate_preference":candidate_location})
    candidate_salary=candidate_preferences.get("minimum_salary")
    if job.salary:
        if candidate_salary is None:
            results.append({"constraint":"salary","status":"unknown","job_requirement":job.salary,"candidate_preference":None})
        else:
            nums=[float(x.replace(",","")) for x in re.findall(r"\d[\d,]*(?:\.\d+)?",job.salary)]
            upper=max(nums) if nums else None
            results.append({"constraint":"salary","status":"clear" if upper is not None and upper>=float(candidate_salary) else ("blocked" if upper is not None else "unknown"),"job_requirement":job.salary,"candidate_preference":candidate_salary})
    statuses={r["status"] for r in results}
    gate="blocked" if "blocked" in statuses else ("needs_information" if "unknown" in statuses else "clear")
    return results,gate
