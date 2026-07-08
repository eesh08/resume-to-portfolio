import re
from pathlib import Path

import docx2txt
from pypdf import PdfReader


EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(\+?\d[\d\-\s]{8,}\d)")


def _parse_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    texts: list[str] = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        texts.append(page_text)
    return "\n".join(texts).strip()


def _parse_docx(path: Path) -> str:
    return docx2txt.process(str(path)).strip()


def parse_resume(file_path: str, original_filename: str) -> tuple[str, dict]:
    path = Path(file_path)
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        raw_text = _parse_pdf(path)
    elif suffix in {".docx", ".doc"}:
        raw_text = _parse_docx(path)
    else:
        raise ValueError("Unsupported file format")

    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    guessed_name = lines[0] if lines else "Portfolio Owner"
    email_match = EMAIL_RE.search(raw_text)
    phone_match = PHONE_RE.search(raw_text)

    skills_pool = [
        "python",
        "java",
        "javascript",
        "typescript",
        "react",
        "next.js",
        "fastapi",
        "django",
        "flask",
        "sql",
        "postgresql",
        "mongodb",
        "aws",
        "docker",
        "machine learning",
    ]
    text_lower = raw_text.lower()
    skills = [skill for skill in skills_pool if skill in text_lower]

    structured = {
        "name": guessed_name,
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0) if phone_match else None,
        "skills": skills,
        "summary": lines[1] if len(lines) > 1 else "",
        "raw_excerpt": lines[:8],
        "source_filename": original_filename,
    }
    return raw_text, structured
