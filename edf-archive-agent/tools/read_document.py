"""
tool: read_document
Extracts raw text content from a document file.
Supports: .pdf, .docx, .pptx, .txt
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def _read_txt(path: Path) -> str:
    for enc in ("utf-8", "latin-1", "cp1252"):
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    return path.read_bytes().decode("utf-8", errors="replace")


def _read_docx(path: Path) -> str:
    from docx import Document
    doc = Document(str(path))
    parts = []
    for para in doc.paragraphs:
        if para.text.strip():
            parts.append(para.text.strip())
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(c.text.strip() for c in row.cells if c.text.strip())
            if row_text:
                parts.append(row_text)
    return "\n".join(parts)


def _read_pptx(path: Path) -> str:
    from pptx import Presentation
    prs = Presentation(str(path))
    parts = []
    for i, slide in enumerate(prs.slides, 1):
        slide_parts = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                slide_parts.append(shape.text.strip())
        if slide_parts:
            parts.append(f"[Slide {i}] " + " | ".join(slide_parts))
    return "\n".join(parts)


def _read_pdf(path: Path) -> str:
    import pdfplumber
    pages = []
    with pdfplumber.open(str(path)) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text and text.strip():
                pages.append(text.strip())
    return "\n\n".join(pages)


def read_document(file_path: str) -> dict:
    """
    Extracts text content from a document file.

    Args:
        file_path: Absolute or relative path to the document.

    Returns:
        dict with keys:
          - file_name (str)
          - file_type (str)
          - text (str)  — extracted content, empty string if unreadable
          - error (str | None)
    """
    path = Path(file_path).resolve()
    suffix = path.suffix.lower()

    result = {
        "file_name": path.name,
        "file_path": str(path),
        "file_type": suffix,
        "text": "",
        "error": None,
    }

    if not path.exists():
        result["error"] = f"Fichier introuvable : {path}"
        return result

    readers = {
        ".txt": _read_txt,
        ".docx": _read_docx,
        ".pptx": _read_pptx,
        ".pdf": _read_pdf,
    }

    reader = readers.get(suffix)
    if reader is None:
        result["error"] = f"Format non supporté : {suffix}"
        return result

    try:
        result["text"] = reader(path)
    except Exception as exc:
        result["error"] = f"Erreur de lecture ({type(exc).__name__}): {exc}"

    return result


if __name__ == "__main__":
    import json, sys
    fp = sys.argv[1] if len(sys.argv) > 1 else "input/doc1.txt"
    out = read_document(fp)
    print(json.dumps({**out, "text": out["text"][:300] + "..." if len(out["text"]) > 300 else out["text"]}, ensure_ascii=False, indent=2))
