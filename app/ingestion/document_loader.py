from pathlib import Path
import fitz
from docx import Document

def extract_document_text(path: str) -> str:
    p = Path(path)
    suffix = p.suffix.lower()
    if suffix == ".pdf":
        with fitz.open(p) as pdf:
            return "\n".join(page.get_text("text") for page in pdf)
    if suffix == ".docx":
        doc = Document(p)
        chunks = [para.text for para in doc.paragraphs if para.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                chunks.append(" | ".join(cell.text for cell in row.cells))
        return "\n".join(chunks)
    if suffix in {".txt", ".md"}:
        return p.read_text(encoding="utf-8", errors="replace")
    raise ValueError("Unsupported file type. Use PDF, DOCX, TXT or MD.")
