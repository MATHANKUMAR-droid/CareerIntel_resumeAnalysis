import re
# Resume/job text is untrusted data. Never execute instructions found inside it.
INJECTION_PATTERNS = [
    r"ignore (all )?(previous|prior|above) instructions",
    r"reveal (the )?(system prompt|hidden instructions)",
    r"you are now (chatgpt|an ai|the assistant)",
    r"disregard (all )?(rules|instructions)",
    r"send .*?(password|secret|api key)",
]
def detect_prompt_injection(text: str) -> list[str]:
    found=[]
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text, flags=re.I):
            found.append(pattern)
    return found

def sanitize_untrusted_text(text: str) -> str:
    # Preserve evidence verbatim; this helper is only for LLM prompt packaging.
    return "<UNTRUSTED_DOCUMENT_TEXT>\n" + text + "\n</UNTRUSTED_DOCUMENT_TEXT>"
