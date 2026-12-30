Agent Byte: a Detective AI Agent

An AI agent that solves "The Case of the Vanished Samosa Tray". It uses a language model, five case tools, short-term memory and a long-term case notebook. It reads the facts from a case file, weighs evidence by how reliable it is, and names the culprit.

Student: Shahroz Alam | Roll no.: 68485 | Course: Agentic AI (BS Artificial Intelligence) | Assignment 01

What it does

A tray vanished from the Cafeteria between 13:00 and 13:30. Five suspects each have an alibi. Agent Byte:

Searches clues and decodes a Caesar-cipher note.
Checks every suspect's alibi and travel time to the Cafeteria.
Calculates earliest arrival = last confirmed time + travel time and rules suspects out.
Saves what it learns in a notebook that survives restarts.
Retracts a note when stronger evidence appears (nothing is ever deleted).
Handles a late anonymous tip without letting it override stronger evidence.

Result: the culprit is Librarian Loss (left the Library at 13:10, 8 minutes away, so the earliest arrival is 13:18, inside the 13:00 to 13:30 window).

How it works
User question
   |
   v
THINK    LLM reads the rules, the active notebook notes and the last N messages
   |
   v
ACT      LLM names a tool; my Python code runs the real function
   |
   v
OBSERVE  tool result (from case_file.json or the notebook) goes back to the LLM
   |
   v
REMEMBER save_note / retract_note write case_notebook.json
   |
   +--> repeat until the LLM has enough evidence, then it answers

The LLM never runs a tool itself. It only names the tool, and the program runs it. A limit of 25 rounds per question stops endless loops.

Project structure
.
├── agent.py             # agent loop, system prompt, tool schemas, command-line options
├── tools.py             # search_clue, decode_message, check_alibi, travel_time, add_minutes
├── memory.py            # case notebook + save_note, recall_notes, retract_note
├── case_file.json       # case data (the only place facts live)
├── case_notebook.json   # long-term memory (created and updated by the agent)
├── logs/                # evidence transcripts for every level
└── README.md
Run it
powershell
python -m venv venv
venv\Scripts\activate
pip install groq python-dotenv

Create a .env file in the project folder (it is listed in .gitignore and is not uploaded):

GROQ_API_KEY=your_key_here
powershell
python agent.py                      # interactive chat
python agent.py --log run.txt        # same, and save the transcript to logs/
python agent.py --log final_report.txt --ask "Agent Byte, who took the samosa tray? Show your evidence."
python agent.py --log tip.txt --tip  # reveals the late clue (T1) and asks the agent to weigh it
Setup used
LLM: openai/gpt-oss-120b through the Groq API (function calling)
IDE: VS Code, Python 3.10+
Case data: case_file.json. Tools read everything from this file; no suspect names, times or clues are hard-coded in the tools.
Design

Tools (plain Python functions with type hints and docstrings)

Tool	Purpose
search_clue(keyword)	Finds clues by keyword, ignoring case; friendly message if nothing matches
decode_message(text, shift)	Caesar decode in code, because LLMs slip on letter-level ciphers
check_alibi(suspect)	Place, confirmed from/until, source; unknown name returns the valid names
travel_time(place)	Minutes on foot to the Cafeteria; unknown place returns the valid places
add_minutes(time, minutes)	My own fifth tool: clock arithmetic in code, never by the LLM

Short-term memory. A message list; the last N = 6 messages are sent with every call. A small N is cheap and fast but can forget earlier turns. A full history recalls more but costs more tokens and hits rate limits sooner.

Long-term memory. case_notebook.json with the fields id, kind, text, source, confidence, status, retract_reason, timestamp. Active notes are loaded into the system prompt at startup. The memory tools are save_note, recall_notes and retract_note. Notes are never deleted, only retracted with a reason.

Rate limits. create_with_retry waits and retries when Groq returns a 429 error.

Trust policy
Sensor logs, cameras and physical evidence (reliability high) rank highest.
Forensic or medium-reliability clues rank next.
Eyewitnesses rank below that.
Anonymous tips (low) rank lowest and can never override high-reliability evidence.
Guesses and tips are saved as hypothesis, low confidence, and marked "Unverified".
Evidence logs (in logs/)
Level	Files
1. Tools	level1_proof.txt (tool call vs no tool call)
2. Short-term memory	goldfish_before.txt, goldfish_after.txt
3. Long-term memory	restart_run1.txt, restart_run2.txt, red_herring.txt, notebook_before.json, notebook_after.json
4. Final accusation	final_report.txt, tip.txt

The other run_*.txt files are extra practice runs.

Results
Restart test: Run 1 saved three suspect_status notes and the footprints as a hypothesis (0.4). Run 2 answered "Where did we leave off?" from the notebook with no repeated check_alibi calls.
Red herring: after the sprinkler log and the Gardener's alibi, the footprints hypothesis (note #4) was retracted with a reason, not deleted.
Final report: culprit Librarian Loss.
Anonymous tip: saved as a hypothesis (0.3, unverified). It did not change the verdict, because the sprinkler log (high) outranks an anonymous call (low).
Using a different case

Replace case_file.json with another case in the same format (scene, suspects, travel_minutes_to_scene, alibis, clues, late_clues) and reset case_notebook.json to [], so notes from the old case are not mixed in. No code change is needed.

Known weaknesses
In the final report table, ruled-out suspects cite only C1 as evidence instead of their own alibi clues (C5, C6, C7, C9).
In the tip run, the agent did not restate the final verdict name and said other suspects "still need to be evaluated", although they had already been checked.
The agent can still skip a clue or over-call tools; the system prompt reduces this but does not guarantee it.
The free Groq tier's rate limit slows long investigations.
AI assistance disclosure

I used Claude (Anthropic) as an assistant for guidance and debugging: improving the system prompt (the hypothesis rule), adding the rate-limit retry, and drafting this README. I tested the agent myself and ran every test shown in the logs.

What I learned
A tool is a function plus a clear description; if the agent picks wrongly, fix the description or the prompt first.
Long-term memory needs structure (kind, confidence, status) so the agent can weigh evidence and retract instead of piling up facts.
Prompts must stay data-driven, because a rule that names one suspect can break on a surprise Case B.
