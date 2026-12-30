import json
from pathlib import Path

CASE_PATH = Path(__file__).parent / "case_file.json"


def load_case() -> dict:
    """Load the case file fresh each time, so swapping in Case B needs no code change."""
    with open(CASE_PATH, encoding="utf-8") as f:
        return json.load(f)


def search_clue(keyword: str) -> dict:
    """Search the case file for clues matching a keyword (case-insensitive).
    Use this whenever you need evidence about footprints, notes, cameras,
    crumbs, logs, or any suspect. Returns every matching clue with its id,
    text, source and reliability, or a friendly message if nothing matches."""
    case = load_case()
    kw = keyword.strip().lower()
    matches = []
    for clue in case["clues"]:
        in_keywords = any(kw in k.lower() for k in clue["keywords"])
        in_text = kw in clue["text"].lower()
        if kw and (in_keywords or in_text):
            matches.append({
                "id": clue["id"],
                "text": clue["text"],
                "source": clue["source"],
                "reliability": clue["reliability"],
            })
    if not matches:
        return {"found": False, "message": f"No clues found for '{keyword}'. Try another keyword."}
    return {"found": True, "clues": matches}


def decode_message(text: str, shift: int) -> dict:
    """Decode a Caesar-cipher message by shifting each letter back by `shift`.
    Use this when a clue contains a coded note. Find the shift by searching
    the clue first; do not guess it. Returns the decoded text."""
    result = []
    for ch in text:
        if ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            result.append(chr((ord(ch) - base - shift) % 26 + base))
        else:
            result.append(ch)
    return {"decoded": "".join(result)}


def check_alibi(suspect: str) -> dict:
    """Return where `suspect` was confirmed to be, from when until when, and
    the source of that confirmation. Use this to know if a suspect could have
    been at the Cafeteria. Valid names come from case_file.json."""
    case = load_case()
    alibis = case["alibis"]
    for name, info in alibis.items():
        if name.lower() == suspect.strip().lower():
            return {"suspect": name, **info}
    return {"error": f"Unknown suspect '{suspect}'.", "valid_suspects": list(alibis.keys())}


def travel_time(place: str) -> dict:
    """Return the minutes it takes to walk from `place` to the scene of the
    crime. Use this together with an alibi's confirmed-until time to work out
    the earliest a suspect could have arrived."""
    case = load_case()
    times = case["travel_minutes_to_scene"]
    for name, minutes in times.items():
        if name.lower() == place.strip().lower():
            return {"place": name, "minutes_to_scene": minutes, "scene": case["scene"]}
    return {"error": f"Unknown place '{place}'.", "valid_places": list(times.keys())}

def add_minutes(time: str, minutes: int) -> dict:
    """Add minutes to a 24-hour clock time 'HH:MM' and return the new time.
    Use this to compute the earliest arrival: confirmed-until time plus
    travel minutes. Never do clock arithmetic yourself."""
    try:
        h, m = map(int, time.strip().split(":"))
        total = h * 60 + m + int(minutes)
        return {"result": f"{(total // 60) % 24:02d}:{total % 60:02d}"}
    except ValueError:
        return {"error": f"Time '{time}' is not in HH:MM format."}

if __name__ == "__main__":
    # Quick manual tests: run `python tools.py`
    print(search_clue("note"))
    print(decode_message("FUXPEV OHDG WR D TXLHW SODFH", 3))
    print(check_alibi("prof. pixel"))
    print(check_alibi("Bob"))          # bad input test
    print(travel_time("Library"))
    print(travel_time("Moon"))         # bad input test