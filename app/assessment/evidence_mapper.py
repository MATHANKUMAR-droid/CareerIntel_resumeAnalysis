import re
STOP={"the","and","for","with","from","that","this","have","has","years","year","will","are","was","were","their","our","your","into","across","such","including","minimum","required","preferred","ability","strong","proven","demonstrated"}
def tokens(text):
    return {t for t in re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{2,}",text.lower()) if t not in STOP}
def match_requirement(requirement, claims):
    need=tokens(requirement.text)
    if not need: return "unknown",[]
    matched=[]
    for i,claim in enumerate(claims):
        hay=tokens(claim.statement+" "+(claim.title or "")+" "+(claim.org or ""))
        overlap=need & hay
        if len(overlap)>=1 and len(overlap)/max(1,min(len(need),5))>=0.2:
            matched.append(claim.claim_id or f"claim-{i+1}")
    if matched: return "supported",matched
    return "not_evidenced",[]
