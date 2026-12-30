import json
from datetime import datetime
from pathlib import Path

NOTEBOOK_PATH = Path(__file__).parent / "case_notebook.json"
VALID_KINDS = ["clue", "suspect_status", "hypothesis"]


def _load() -> list:
    if not NOTEBOOK_PATH.exists():
        return []
    try:
        with open(NOTEBOOK_PATH, encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []


def _save(notes: list) -> None:
    with open(NOTEBOOK_PATH, "w", encoding="utf-8") as f:
        json.dump(notes, f, indent=2, ensure_ascii=False)


def save_note(kind: str, text: str, source: str, confidence: float) -> dict:
    """Save a new note in the case notebook (long-term memory on disk).
    Use this after every important finding. kind must be 'clue',
    'suspect_status' or 'hypothesis'. Always give the source and a
    confidence between 0 and 1. Guesses (like muddy footprints) are
    'hypothesis' with low confidence, not facts."""
    if kind not in VALID_KINDS:
        return {"error": f"Invalid kind '{kind}'.", "valid_kinds": VALID_KINDS}
    notes = _load()
    note = {
        "id": max([n["id"] for n in notes], default=0) + 1,
        "kind": kind,
        "text": text,
        "source": source,
        "confidence": max(0.0, min(1.0, float(confidence))),
        "status": "active",
        "retract_reason": None,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }
    notes.append(note)
    _save(notes)
    return {"saved": True, "note": note}


def recall_notes(kind: str = "", keyword: str = "", include_retracted: bool = False) -> dict:
    """Look up notes in the case notebook. Optionally filter by kind
    ('clue', 'suspect_status', 'hypothesis') and/or a keyword. By default
    only active notes are returned. Use this BEFORE calling a case tool,
    to avoid looking up facts that are already known."""
    notes = _load()
    result = []
    for n in notes:
        if not include_retracted and n["status"] != "active":
            continue
        if kind and n["kind"] != kind:
            continue
        if keyword and keyword.lower() not in n["text"].lower():
            continue
        result.append(n)
    return {"count": len(result), "notes": result}


def retract_note(note_id: int, reason: str) -> dict:
    """Retract a note that is no longer supported by the evidence. Never
    deletes: the note stays in the notebook with status 'retracted' and
    your reason, as an audit trail. Use this when stronger evidence
    contradicts an earlier note."""
    notes = _load()
    for n in notes:
        if n["id"] == note_id:
            if n["status"] == "retracted":
                return {"error": f"Note {note_id} is already retracted."}
            n["status"] = "retracted"
            n["retract_reason"] = reason
            _save(notes)
            return {"retracted": True, "note": n}
    return {"error": f"No note with id {note_id}.", "valid_ids": [n["id"] for n in notes]}


def active_notes_text() -> str:
    """Compact text of all active notes, loaded into the prompt on startup."""
    notes = [n for n in _load() if n["status"] == "active"]
    if not notes:
        return "The notebook is empty. This is a fresh investigation."
    lines = [
        f"[#{n['id']}] ({n['kind']}, conf {n['confidence']}) {n['text']} (source: {n['source']})"
        for n in notes
    ]
    return "\n".join(lines)