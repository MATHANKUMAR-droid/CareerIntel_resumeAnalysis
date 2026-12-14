import argparse, json
from pathlib import Path
from app.ingestion.resume_parser import parse_resume
from app.normalization.normalize_job import normalize_job
def main():
    parser=argparse.ArgumentParser(description="CareerIntel evidence-first ingestion")
    sub=parser.add_subparsers(dest="command",required=True)
    r=sub.add_parser("parse-resume"); r.add_argument("file"); r.add_argument("--output")
    j=sub.add_parser("normalize-job"); j.add_argument("file"); j.add_argument("--job-id",default="job-001"); j.add_argument("--output")
    args=parser.parse_args()
    if args.command=="parse-resume": result=parse_resume(args.file).model_dump()
    else: result=normalize_job(Path(args.file).read_text(encoding="utf-8"),args.job_id).model_dump()
    output=json.dumps(result,indent=2,ensure_ascii=False)
    if args.output: Path(args.output).write_text(output,encoding="utf-8")
    else: print(output)
if __name__=="__main__": main()
