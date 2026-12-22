import re
from pathlib import Path

from pypdf import PdfReader

FOLDER = Path(__file__).with_name("sandbox")


def words_in(text):
    return set(re.findall(r"[a-z0-9]{3,}", text.lower()))


def search_pdf(filename, question):
    """Return the passages of a sandbox PDF that best match the question."""
    name = Path(filename).name
    matches = sorted(FOLDER.rglob(name)) if name.lower().endswith(".pdf") else []
    if not matches:
        return f"No PDF named {name} in the sandbox folder."
    try:
        pages = PdfReader(matches[0]).pages
        words = " ".join(page.extract_text() or "" for page in pages).split()
    except Exception as error:
        return f"Could not read the PDF: {error}"
    if not words:
        return "No text found. The PDF may be a scanned image."
    chunks = [" ".join(words[i:i + 120]) for i in range(0, len(words), 100)]
    wanted = words_in(question)
    best = sorted(chunks, key=lambda c: len(wanted & words_in(c)), reverse=True)[:2]
    return "\n---\n".join(best)
