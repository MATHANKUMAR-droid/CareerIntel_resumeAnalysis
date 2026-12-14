from pathlib import Path
SAMPLES = [
("LS001","Global Vice President, Clinical Development","Northstar Biopharma","Jan 2004 – Present","Led global clinical development strategy across Phase I–III programs and managed a 120-person organization."),
("LS002","Chief Quality Officer","Helix Therapeutics","2010 – Present","Directed global quality systems, GMP compliance and inspection readiness across six manufacturing sites."),
("LS003","Senior Director, Regulatory Affairs","Aurelia Life Sciences","Mar 2007 – Dec 2024","Led regulatory submissions, agency interactions and global product registrations."),
("LS004","Executive Director, Medical Affairs","Crestview Pharma","2005 – Present","Built regional medical affairs teams and evidence-generation strategy for specialty medicines."),
("LS005","Vice President, Clinical Operations","Meridian Biotech","Feb 2002 – Present","Oversaw multinational clinical trial operations, CRO partnerships and a multi-million-dollar portfolio."),
("LS006","Global Head of Pharmacovigilance","Evergreen Medicines","2008 – 2025","Established pharmacovigilance governance, signal detection processes and safety reporting."),
("LS007","Chief Scientific Officer","BluePeak Biologics","2001 – Present","Set scientific strategy and led translational research collaborations from discovery to clinical development."),
("LS008","Senior Vice President, Manufacturing","Orchid Pharma","2006 – Present","Scaled commercial manufacturing and led operational excellence across GMP facilities."),
("LS009","Director, Clinical Quality Assurance","Summit Therapeutics","Apr 2009 – Present","Managed GCP audits, vendor qualification and risk-based quality management."),
("LS010","Global Director, Market Access","Vantage Life Sciences","2003 – 2024","Led market access strategy, payer evidence and health economics partnerships across Europe and Asia."),
("LS011","Chief Medical Officer","Arbor Clinical Group","2011 – Present","Provided medical governance and executive oversight for clinical research programs."),
("LS012","Vice President, R&D Portfolio Strategy","Pinnacle Bio","2002 – Present","Managed R&D portfolio prioritization, investment decisions and cross-functional executive committees."),
]
def build_samples(output_dir="data/synthetic_resumes"):
    root=Path(output_dir); root.mkdir(parents=True,exist_ok=True)
    labels=[]
    for sid,title,org,dates,achievement in SAMPLES:
        start,end=[x.strip() for x in dates.replace("–","-").split("-")]
        text=f"{sid}\n{title} | {org} | {dates}\n{achievement}\nEmail: {sid.lower()}@example.org\n"
        (root/f"{sid}.txt").write_text(text,encoding="utf-8")
        labels.append({"candidate_id":sid,"title":title,"organization":org,"start_date":start,"end_date":end,"achievement":achievement})
    import json
    (root/"labels.json").write_text(json.dumps(labels,indent=2),encoding="utf-8")
    return labels
if __name__=="__main__": build_samples()
