"""PDF extraction that preserves page numbers and attempts to retain tables."""
from pathlib import Path
import re
import fitz
import pdfplumber

def _clean(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def load_pdf(path: Path) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(
            f"Regulations PDF not found: {path}. Add KLH_Document.pdf to the data folder."
        )
    pages = []
    with fitz.open(path) as doc:
        page_count = len(doc)
    with pdfplumber.open(path) as pdf:
        for index, page in enumerate(pdf.pages):
            text = page.extract_text(layout=False) or ""
            table_blocks = []
            for table in page.extract_tables() or []:
                rows = []
                for row in table:
                    cells = [str(cell).strip() if cell is not None else "" for cell in row]
                    if any(cells):
                        rows.append(" | ".join(cells))
                if rows:
                    table_blocks.append("TABLE:\n" + "\n".join(rows))
            combined = _clean(text + ("\n\n" + "\n\n".join(table_blocks) if table_blocks else ""))
            if combined:
                pages.append({
                    "page": index + 1,
                    "text": combined,
                    "source": path.name,
                    "page_count": page_count
                })
    if not pages:
        raise ValueError("No selectable text was extracted. The PDF may be scanned; OCR is not configured.")
    return pages

def chunk_pages(pages: list[dict], chunk_size: int = 1150, overlap: int = 180) -> list[dict]:
    """Character-based overlapping chunks; each chunk keeps its source PDF page."""
    chunks = []
    for page in pages:
        text = page["text"]
        start = 0
        while start < len(text):
            end = min(len(text), start + chunk_size)
            if end < len(text):
                boundary = max(text.rfind("\n", start, end), text.rfind(". ", start, end))
                if boundary > start + int(chunk_size * 0.55):
                    end = boundary + 1
            content = text[start:end].strip()
            if content:
                heading = next(
                    (line.strip() for line in content.splitlines()
                     if len(line.strip()) < 110 and
                     (line.strip().isupper() or re.match(r"^(\d+(\.\d+)*|[A-Z]\.)\s+", line.strip()))),
                    "Academic Regulations"
                )
                chunks.append({
                    "text": content,
                    "page": page["page"],
                    "section": heading,
                    "source": page["source"]
                })
            if end >= len(text):
                break
            start = max(start + 1, end - overlap)
    return chunks
