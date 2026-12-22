from pathlib import Path

FOLDER = Path(__file__).with_name("sandbox")


def organise_folder():
    """Move files in the sandbox folder into subfolders named by file type."""
    FOLDER.mkdir(exist_ok=True)
    moved = []
    for file in list(FOLDER.iterdir()):
        if not file.is_file():
            continue
        kind = file.suffix.lower().lstrip(".") or "other"
        target = FOLDER / f"{kind}_files" / file.name
        target.parent.mkdir(exist_ok=True)
        if target.exists():
            continue
        file.rename(target)
        moved.append(f"{file.name} -> {target.parent.name}")
    return "\n".join(moved) or "Nothing to organise."
