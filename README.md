# Agent Quest: Agent Byte, the Detective Agent

**Student:** Shahroz Alam | **Roll no.:** 68485 | **Agent codename:** Agent Byte
**Course:** Agentic AI (BS Artificial Intelligence) | **Assignment 01**

## How to run

```powershell
python -m venv venv
venv\Scripts\activate
pip install groq python-dotenv
```

Create a `.env` file in the project folder (it is listed in `.gitignore` and is **not** included in the zip):

```
GROQ_API_KEY=your_key_here
```

Commands:

```powershell
python agent.py                      # interactive chat
python agent.py --log run.txt        # same, and save the transcript to logs/
python agent.py --log final_report.txt --ask "Agent Byte, who took the samosa tray? Show your evidence."
python agent.py --log tip.txt --tip  # reveals the late clue (T1) and asks the agent to weigh it
```

## Setup used

- **LLM:** `openai/gpt-oss-120b` through the Groq API (function calling)
- **IDE:** VS Code, Python 3.10+
- **Case data:** `case_file.json` (tools read everything from this file; no suspect names, times or clues are hard-coded in the tools)

## Design in short

- **Tools (plain Python functions with type hints and docstrings):** `search_clue`, `decode_message`, `check_alibi`, `travel_time`. Bad input returns a friendly message with valid options.
- **Fifth tool (own gadget):** `add_minutes(time, minutes)`, so the LLM never does clock arithmetic itself.
- **Short-term memory:** a message list; the last **N = 6** messages are sent with each call. Trade-off: a small N is cheap and fast but can forget earlier turns; a full history recalls more but costs more tokens and hits rate limits sooner.
- **Long-term memory:** `case_notebook.json` with fields `id, kind, text, source, confidence, status, retract_reason, timestamp`. Memory tools: `save_note`, `recall_notes`, `retract_note`. Active notes are loaded into the system prompt at startup. Notes are never deleted, only retracted with a reason.
- **Rate limits:** `create_with_retry` waits and retries when Groq returns a 429 error.

## Trust policy

1. Sensor logs, cameras and physical evidence (reliability **high**) rank highest.
2. Forensic or medium-reliability clues rank next.
3. Eyewitnesses rank below that.
4. Anonymous tips (**low**) rank lowest and can never override high-reliability evidence.
5. Guesses and tips are saved as `hypothesis`, low confidence, and marked "Unverified".

## Evidence logs (in `logs/`)

- Level 1: `level1_proof.txt` (tool vs no-tool)
- Level 2: `goldfish_before.txt`, `goldfish_after.txt`
- Level 3: `restart_run1.txt`, `restart_run2.txt`, `red_herring.txt`, `notebook_before.json`, `notebook_after.json`
- Level 4: `final_report.txt`, `tip.txt`

## Results

- Restart test: Run 1 saved three `suspect_status` notes and the footprints as a `hypothesis` (0.4). Run 2 answered "Where did we leave off?" from the notebook with no repeated `check_alibi` calls.
- Red herring: after the sprinkler log and the Gardener's alibi, the footprints hypothesis (note #4) was retracted with a reason, not deleted.
- Final report: culprit **Librarian Loss** (left the Library at 13:10, 8 min travel, earliest arrival 13:18, inside the 13:00-13:30 window).
- Anonymous tip: saved as a hypothesis (0.3, unverified) and did not change the verdict, because the sprinkler log (high) outranks an anonymous call (low).

## Known weaknesses (honest doubts)

- In the final report table, ruled-out suspects cite only C1 as evidence instead of their own alibi clues (C5, C6, C7, C9).
- In the tip run, the agent did not restate the final verdict name and said other suspects "still need to be evaluated", although they had already been checked.
- The agent can still skip a clue or over-call tools; the system prompt reduces this but does not guarantee it.
- The rate limit of the free Groq tier slows long investigations.

## AI assistance disclosure

I used Claude (Anthropic) as an assistant for guidance and debugging: improving the system prompt (the hypothesis rule), adding the rate-limit retry, and drafting this README. I tested the agent myself and ran every test shown in the logs.

## What I learned

1. A tool is a function plus a clear description; if the agent picks wrongly, fix the description or the prompt first.
2. Long-term memory needs structure (kind, confidence, status) so the agent can weigh evidence and retract instead of piling up facts.
3. Prompts must stay data-driven, because a rule that names one suspect can break on a surprise Case B.
