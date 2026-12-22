from datetime import datetime
from pathlib import Path

FOLDER = Path(__file__).with_name("drafts")


def save_draft(to, subject, body):
    """Save an email draft as a text file. Nothing is sent."""
    FOLDER.mkdir(exist_ok=True)
    path = FOLDER / f"draft_{datetime.now():%Y%m%d_%H%M%S_%f}.txt"
    path.write_text(f"To: {to}\nSubject: {subject}\n\n{body}\n", encoding="utf-8")
    return f"Draft saved as {path.name} in the drafts folder. Nothing was sent."
