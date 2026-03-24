"""
Jarvis AI Assistant — Notes & Summary Manager
Save, read, list, and search notes as markdown files.
"""
import os
import datetime
from pathlib import Path
from config import NOTES_DIR


def write_note(title: str, content: str) -> str:
    """Save a note as a markdown file."""
    safe_title = "".join(c if c.isalnum() or c in (" ", "-", "_") else "_" for c in title)
    safe_title = safe_title.strip().replace(" ", "_")
    filepath = NOTES_DIR / f"{safe_title}.md"

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    header = f"# {title}\n\n> Created: {timestamp}\n\n---\n\n"

    if filepath.exists():
        # Append to existing note
        with open(filepath, "a", encoding="utf-8") as f:
            f.write(f"\n\n---\n\n> Updated: {timestamp}\n\n{content}\n")
        return f"Updated note '{title}' at {filepath}"
    else:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(header + content + "\n")
        return f"Created note '{title}' at {filepath}"


def read_note(title: str) -> str:
    """Read a note by title."""
    safe_title = "".join(c if c.isalnum() or c in (" ", "-", "_") else "_" for c in title)
    safe_title = safe_title.strip().replace(" ", "_")
    filepath = NOTES_DIR / f"{safe_title}.md"

    if not filepath.exists():
        # Try fuzzy match
        matches = [f for f in NOTES_DIR.glob("*.md") if safe_title.lower() in f.stem.lower()]
        if matches:
            filepath = matches[0]
        else:
            return f"Note '{title}' not found. Available notes: {list_notes()}"

    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def list_notes() -> str:
    """List all saved notes."""
    notes = list(NOTES_DIR.glob("*.md"))
    if not notes:
        return "No notes found."

    lines = ["📝 **Saved Notes:**\n"]
    for n in sorted(notes, key=lambda x: x.stat().st_mtime, reverse=True):
        mod_time = datetime.datetime.fromtimestamp(n.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
        size = n.stat().st_size
        lines.append(f"  • {n.stem.replace('_', ' ')}  ({mod_time}, {size} bytes)")
    return "\n".join(lines)


def delete_note(title: str) -> str:
    """Delete a note by title."""
    safe_title = "".join(c if c.isalnum() or c in (" ", "-", "_") else "_" for c in title)
    safe_title = safe_title.strip().replace(" ", "_")
    filepath = NOTES_DIR / f"{safe_title}.md"

    if filepath.exists():
        filepath.unlink()
        return f"Deleted note '{title}'"
    return f"Note '{title}' not found."


def search_notes(query: str) -> str:
    """Search for a query string across all notes."""
    results = []
    for note_file in NOTES_DIR.glob("*.md"):
        with open(note_file, "r", encoding="utf-8") as f:
            content = f.read()
        if query.lower() in content.lower():
            results.append(note_file.stem.replace("_", " "))

    if results:
        return f"Found '{query}' in: {', '.join(results)}"
    return f"No notes contain '{query}'."
