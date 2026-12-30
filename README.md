🕵️ Agent Byte — The Detective AI Agent
Agentic AI Project
 Python
 LLM + Tool Calling


Can AI solve a mystery using tools, evidence, and memory?

Meet Agent Byte, a detective AI agent built to solve "The Case of the Vanished Samosa Tray." 🥟

It investigates clues, checks suspects' alibis, calculates travel times, remembers important evidence, and identifies the culprit using an LLM-powered investigation system.

🎯 Final Verdict: Librarian Loss is the culprit!

👨‍💻 Project Information
Detail	Information
👨‍🎓 Student	Shahroz Alam
🆔 Roll No.	68485
📚 Course	Agentic AI (BS Artificial Intelligence)
📝 Assignment	Assignment 01
🤖 Agent Name	Agent Byte


🚀 What Does Agent Byte Do?
A tray of samosas mysteriously vanished from the Cafeteria between 13:00 and 13:30.

There are five suspects, and each one has an alibi. Agent Byte investigates the case using AI reasoning, Python tools, and a memory system.
🔍 Main Features
- 🔎 Search Clues: Searches the case file for relevant evidence.
- 🔐 Decode Messages: Decodes Caesar-cipher messages using Python.
- 🕒 Check Alibis: Verifies every suspect's alibi.
- 🚶 Calculate Travel Time: Checks how long each suspect needs to reach the Cafeteria.
- 🧠 Short-Term Memory: Remembers the last 6 messages.
- 📓 Long-Term Memory: Stores important findings in a persistent case notebook.
- ♻️ Evidence Retraction: Retracts outdated or incorrect notes without deleting them.
- ⚖️ Evidence Evaluation: Ranks evidence based on reliability.
- 🚨 Anonymous Tip Handling: Prevents weak anonymous tips from overriding stronger evidence.
🏆 Final Investigation Result
Case Solved!

Librarian Loss
- Last confirmed location: Library
- Left the Library: 13:10
- Travel time: 8 minutes
- Earliest arrival: 13:18
- Crime window: 13:00–13:30
Conclusion: Librarian Loss could reach the Cafeteria within the crime window.


⚙️ How It Works
Agent Byte follows the Think → Act → Observe → Remember cycle.
          👤 User Question
                 |
                 v
          🧠 THINK
    LLM analyzes rules, active notes
       and recent conversation
                 |
                 v
           🛠️ ACT
    LLM selects a suitable tool
       Python executes the tool
                 |
                 v
          👀 OBSERVE
     Tool result goes back to LLM
                 |
                 v
          📓 REMEMBER
      Save or retract case notes
                 |
                 v
        🔄 Repeat Investigation
                 |
                 v
          ✅ Final Answer


Important: The LLM never executes tools directly. It only selects and requests a tool call. The Python program executes the actual function and returns its result to the LLM.

A maximum limit of 25 rounds per question prevents endless investigation loops.

📁 Project Structure
🕵️ Agent-Byte/
│
├── 🤖 agent.py
│   └── Agent loop, system prompt, tool schemas
│       and command-line options
│
├── 🛠️ tools.py
│   └── search_clue, decode_message, check_alibi,
│       travel_time, add_minutes
│
├── 🧠 memory.py
│   └── Case notebook, save_note, recall_notes,
│       retract_note
│
├── 📂 case_file.json
│   └── Original case data
│
├── 📓 case_notebook.json
│   └── Persistent long-term memory
│
├── 📂 logs/
│   └── Investigation transcripts and evidence logs
│
└── 📄 README.md



💻 How to Run the Project
1️⃣ Clone the Repository
git clone YOUR_REPOSITORY_URL
cd Agent-Byte


2️⃣ Create a Virtual Environment
python -m venv venv
venv\Scripts\activate


3️⃣ Install Dependencies
pip install groq python-dotenv


4️⃣ Configure Your API Key 🔑
Create a .env file inside the project folder.
GROQ_API_KEY=your_key_here


Note: The .env file is included in .gitignore and should never be uploaded to GitHub.
5️⃣ Run Agent Byte 🚀
Interactive Chat
python agent.py


Save Investigation Logs
python agent.py --log run.txt


Ask Agent Byte to Solve the Case
python agent.py --log final_report.txt --ask "Agent Byte, who took the samosa tray? Show your evidence."


Test Anonymous Tip Handling
python agent.py --log tip.txt --tip



🧰 Technology Stack
Technology	Purpose
🐍 Python	Core programming language
🧠 Groq API	LLM integration
🤖 GPT-OSS-120B	Language model
🔗 Function Calling	Tool selection and execution
📦 JSON	Case data and persistent memory
🔐 python-dotenv	Environment variable management
💻 VS Code	Development environment

Model: openai/gpt-oss-120b through the Groq API.

Python Version: 3.10+

🔧 The Five Investigation Tools
Agent Byte uses five Python tools to investigate the mystery.
Tool	Function
🔎 search_clue(keyword)	Searches clues by keyword
🔐 decode_message(text, shift)	Decodes Caesar-cipher messages
🕵️ check_alibi(suspect)	Checks a suspect's alibi
🚶 travel_time(place)	Calculates travel time to the Cafeteria
⏱️ add_minutes(time, minutes)	Performs clock arithmetic

All tools use type hints and docstrings. They read the facts directly from case_file.json instead of hardcoding suspect names, times, or clues.

🧠 Memory System
Agent Byte uses two types of memory.
1. Short-Term Memory
- Stores recent conversation messages.
- Sends the last N = 6 messages with every LLM call.
- Keeps the investigation context available.
- A smaller history reduces token usage but may forget earlier details.
2. Long-Term Memory
Stores investigation findings in case_notebook.json.

Each note contains:
Field	Purpose
id	Unique note ID
kind	Type of information
text	Actual finding
source	Evidence source
confidence	Confidence score
status	Active or retracted
retract_reason	Reason for retraction
timestamp	When the note was created

Memory Tools:
- save_note — Saves new findings.
- recall_notes — Retrieves previous findings.
- retract_note — Retracts outdated findings without deleting them.
Persistent Memory
 Notes survive program restarts.

⚖️ Evidence Trust Policy
Not every clue deserves the same level of trust.

Agent Byte follows a reliability-based evidence system.
Evidence Type	Reliability
📹 Sensor logs, cameras, physical evidence	High
🔬 Forensic and medium-reliability clues	Medium
👁️ Eyewitness accounts	Lower
📞 Anonymous tips	Low
💭 Guesses and assumptions	Unverified

Golden Rule: Weak evidence cannot override stronger evidence.

Guesses and anonymous tips are saved as low-confidence hypotheses and marked as unverified.

🧪 Testing & Evidence Logs
Every investigation level has its own evidence transcript.
Level	Evidence Files
1️⃣ Tools	level1_proof.txt
2️⃣ Short-Term Memory	goldfish_before.txt, goldfish_after.txt
3️⃣ Long-Term Memory	restart_run1.txt, restart_run2.txt, red_herring.txt, notebook_before.json, notebook_after.json
4️⃣ Final Accusation	final_report.txt, tip.txt

🏁 Testing Results
- ✅ Restart Test: Agent remembered previous findings without repeating alibi checks.
- ✅ Red Herring Test: An incorrect footprints hypothesis was retracted with a reason instead of being deleted.
- ✅ Final Investigation: Agent identified Librarian Loss as the culprit.
- ✅ Anonymous Tip Test: A low-confidence anonymous tip did not override high-reliability evidence.

🔄 Using a Different Case
Want to investigate another mystery?

Simply replace case_file.json with a new case using the same structure:
scene
suspects
travel_minutes_to_scene
alibis
clues
late_clues


Then reset case_notebook.json to:
[]


This prevents old investigation notes from mixing with the new case.

No code changes required! 🎯

⚠️ Known Limitations
Every project has room for improvement. Agent Byte currently has a few weaknesses:
1. 📋 The final report sometimes cites C1 instead of the individual alibi clues for ruled-out suspects.
2. 🗣️ In the anonymous tip run, the agent does not always restate its final verdict.
3. 🔄 The agent may occasionally skip clues or call tools more than necessary.
4. ⏳ Groq's free-tier rate limits can slow down longer investigations.
These limitations are documented as areas for future improvement.

🤝 AI Assistance Disclosure
I used Claude (Anthropic) for guidance and debugging, including improving the system prompt, adding the hypothesis rule, implementing rate-limit retries, and drafting this README.

I personally tested the agent and executed all the tests documented in the evidence logs.

💡 What I Learned
Building Agent Byte helped me understand some important concepts of Agentic AI:
1. 🛠️ Tool Calling: A tool needs a clear description so the LLM can select the correct function.
2. 🧠 Memory Management: Long-term memory needs structure, confidence levels, and status tracking.
3. ⚖️ Evidence Evaluation: AI agents should evaluate the reliability of information instead of trusting everything.
4. ♻️ Memory Retraction: Incorrect information should be retracted with a reason rather than silently deleted.
5. 📝 Prompt Engineering: Prompts should be data-driven so the agent can handle different cases without depending on hardcoded answers.

🕵️ AGENT BYTE

Every clue matters. Every suspect counts.
An Agentic AI Detective Project

Learn. Investigate. Solve. 🚀
Built with Python + Groq API + GPT-OSS-120B
