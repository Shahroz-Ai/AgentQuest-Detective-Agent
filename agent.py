import os
import json
import argparse
from datetime import datetime
from dotenv import load_dotenv
from groq import Groq

import tools
import memory

load_dotenv()

MODEL = "openai/gpt-oss-120b"
N = 6  # short-term memory: set to the smallest N that passed your Goldfish test

BASE_PROMPT = """You are Agent Byte, a detective robot investigating a theft.
Rules:
- Get case facts only from tools. Never invent clues, names or times.
- General-knowledge questions (e.g. 'what is a Caesar cipher?') are answered directly WITHOUT any tool.
- If a clue contains a cipher, find the shift from the clue itself, then decode it with the tool.
- Opportunity: earliest arrival = confirmed-until time + travel minutes (use add_minutes, never do clock math yourself). A suspect could do it only if earliest arrival is at or before the end of the theft window.
- To judge every suspect, call check_alibi and travel_time for each one. Do not skip suspects.
- Do ONLY what the user asks in the current message. Do not check other suspects, search other clues or decode messages unless the user asked for it or the question is the final accusation.
NOTEBOOK HABITS (long-term memory):
1. The active notes below were loaded at startup. They are things you already know.
2. BEFORE calling a case tool, check them (or call recall_notes). If the fact is already known, do NOT look it up again.
3. After every important finding, call save_note with its source and confidence.
   - Ruling a suspect in/out -> kind 'suspect_status', high confidence.
      - Raw evidence that proves something directly (e.g. a camera log) -> kind 'clue'.
   - Whenever you are asked what a clue SUGGESTS, or you infer who might be involved from physical evidence (footprints, soil, crumbs), save that inference as kind 'hypothesis', confidence 0.4, and start the text with 'Unverified:'. Do not save it as 'clue', and do not use confidence above 0.5 for a hypothesis. NEVER save a guess as a fact.
4. NEVER delete. When stronger evidence contradicts an old note, call retract_note with a clear reason, then save the corrected note.
5. Trust policy: sensor logs, cameras and physical evidence (reliability high) outrank forensic/medium clues, which outrank eyewitnesses, which outrank anonymous tips (low). A low-reliability tip must never override high-reliability evidence. Save tips as hypothesis, low confidence, and say 'unverified'.

FINAL REPORT FORMAT (when asked who took the tray):
- A table: Suspect | Last confirmed place and time | Travel (min) | Earliest arrival | Could do it? (yes/no) | Evidence (clue ids)
- Verdict: one culprit with a confidence level.
- Trail: the chain of clues in order.
- Doubts: what could change the verdict.

ACTIVE NOTEBOOK NOTES (loaded from case_notebook.json):
{notes}
"""

TOOL_FUNCS = {
    "search_clue": tools.search_clue,
    "decode_message": tools.decode_message,
    "check_alibi": tools.check_alibi,
    "travel_time": tools.travel_time,
    "add_minutes": tools.add_minutes,
    "save_note": memory.save_note,
    "recall_notes": memory.recall_notes,
    "retract_note": memory.retract_note,
}


def make_schema(func, params: dict, required: list) -> dict:
    return {
        "type": "function",
        "function": {
            "name": func.__name__,
            "description": " ".join(func.__doc__.split()),
            "parameters": {"type": "object", "properties": params, "required": required},
        },
    }


S = {"type": "string"}
TOOL_SCHEMAS = [
    make_schema(tools.search_clue,
                {"keyword": {**S, "description": "One word to search for, e.g. 'note', 'footprints', 'crumbs'"}},
                ["keyword"]),
    make_schema(tools.decode_message,
                {"text": {**S, "description": "The coded text to decode"},
                 "shift": {"type": "integer", "description": "Caesar shift number found in the clue"}},
                ["text", "shift"]),
    make_schema(tools.check_alibi,
                {"suspect": {**S, "description": "Full suspect name"}}, ["suspect"]),
    make_schema(tools.travel_time,
                {"place": {**S, "description": "Place name from the alibi"}}, ["place"]),
    make_schema(tools.add_minutes,
                {"time": {**S, "description": "Clock time in HH:MM (24-hour)"},
                 "minutes": {"type": "integer", "description": "Minutes to add"}},
                ["time", "minutes"]),
    make_schema(memory.save_note,
                {"kind": {**S, "enum": memory.VALID_KINDS, "description": "clue, suspect_status or hypothesis"},
                 "text": {**S, "description": "The note text"},
                 "source": {**S, "description": "Where this fact came from"},
                 "confidence": {"type": "number", "description": "0.0 to 1.0"}},
                ["kind", "text", "source", "confidence"]),
    make_schema(memory.recall_notes,
                {"kind": {**S, "description": "Optional filter: clue, suspect_status or hypothesis"},
                 "keyword": {**S, "description": "Optional keyword filter"},
                 "include_retracted": {"type": "boolean", "description": "Include retracted notes (default false)"}},
                []),
    make_schema(memory.retract_note,
                {"note_id": {"type": "integer", "description": "Id of the note to retract"},
                 "reason": {**S, "description": "Why the note is no longer supported"}},
                ["note_id", "reason"]),
]

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
history = []  # short-term memory
log_file = None


def log(text: str, echo: bool = True):
    if echo:
        print(text)
    if log_file:
        log_file.write(text + "\n")
        log_file.flush()

import time
from groq import RateLimitError

def create_with_retry(**kwargs):
    for _ in range(5):
        try:
            return client.chat.completions.create(**kwargs)
        except RateLimitError:
            print("   [rate limit - waiting 15s]")
            time.sleep(15)
    return client.chat.completions.create(**kwargs)

def ask(question: str) -> str:
    """Send one question to the LLM, running any tool calls it asks for."""
    system = BASE_PROMPT.format(notes=memory.active_notes_text())
    messages = [{"role": "system", "content": system}] + history[-N:]
    messages.append({"role": "user", "content": question})

    for _ in range(25):  # safety limit on tool rounds
        response = create_with_retry(
            model=MODEL, messages=messages, tools=TOOL_SCHEMAS, tool_choice="auto"
        )
        msg = response.choices[0].message
        if not msg.tool_calls:
            answer = msg.content or "(no answer)"
            break

        messages.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [
                {"id": c.id, "type": "function",
                 "function": {"name": c.function.name, "arguments": c.function.arguments}}
                for c in msg.tool_calls
            ],
        })
        for call in msg.tool_calls:
            args = json.loads(call.function.arguments or "{}")
            func = TOOL_FUNCS.get(call.function.name)
            try:
                result = func(**args) if func else {"error": f"Unknown tool {call.function.name}"}
            except TypeError as e:
                result = {"error": f"Bad arguments: {e}"}
            log(f"   [TOOL CALL] {call.function.name}({args}) -> {result}")
            messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)})
    else:
        answer = "(stopped: too many tool rounds)"

    history.append({"role": "user", "content": question})
    history.append({"role": "assistant", "content": answer})
    return answer


def main():
    global log_file
    parser = argparse.ArgumentParser()
    parser.add_argument("--log", default=None, help="log file name inside logs/")
    parser.add_argument("--ask", default=None, help="ask one question and exit")
    parser.add_argument("--tip", action="store_true", help="deliver the late clue from case_file.json")
    args = parser.parse_args()

    os.makedirs("logs", exist_ok=True)
    name = args.log or f"run_{datetime.now().strftime('%H%M%S')}.txt"
    log_file = open(os.path.join("logs", name), "w", encoding="utf-8")

    log(f"=== Agent Byte | model={MODEL} | N={N} ===")
    log("Notebook at startup:\n" + memory.active_notes_text() + "\n")

    if args.tip:
        late = tools.load_case().get("late_clues", [])
        if not late:
            log("No late clues in this case file.")
        for clue in late:
            q = (f"A late clue just arrived (id {clue['id']}, source: {clue['source']}, "
                 f"reliability: {clue['reliability']}): {clue['text']} "
                 "Save it in the notebook as low-confidence and unverified, compare it with the "
                 "evidence on file, weigh each source's reliability, and say whether your verdict "
                 "stays or changes, and why.")
            log(f"You (late clue): {q}")
            log(f"Agent Byte: {ask(q)}\n")
        log_file.close()
        return

    if args.ask:
        log(f"You: {args.ask}")
        log(f"Agent Byte: {ask(args.ask)}\n")
        log_file.close()
        return

    log("Type your question (or 'quit').\n")
    while True:
        try:
            q = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print()
            break
        if q.lower() in ("quit", "exit"):
            break
        if not q:
            continue
        log(f"You: {q}", echo=False)
        log(f"Agent Byte: {ask(q)}\n")

    log_file.close()


if __name__ == "__main__":
    main()