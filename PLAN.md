# FitAgent — Project Plan

A hands-on AI Agents project (Python + OpenAI Agents SDK) modelled on the structure of the
"AI Agents Crash Course" reference repo, but built around a **different domain**: an
**AI Health & Fitness Coach** that combines nutrition *and* workout knowledge.

## Goals
1. Learn every core agent concept step by step (one notebook per concept).
2. Ship a working chatbot UI (Chainlit) that grows from "echo bot" to a guarded multi-agent coach.
3. Keep it deployable (Render) and checked by CI (GitHub Actions).

## What is kept from the reference vs. what is new

| Reference repo (nutrition) | FitAgent (this repo) |
|---|---|
| Calorie RAG (ChromaDB) | Calorie RAG **+ exercise/MET RAG** (two collections) |
| One calorie tool | Calorie lookup, exercise lookup, **deterministic calculators** (BMI, BMR, TDEE, calories burned) |
| Breakfast multi-agent | **Wellness Coach** orchestrator → Nutrition agent, Workout agent, handoff to Plan Writer |
| Food-only guardrail | Health/fitness topic guardrail **handled gracefully in the UI** |
| Shared memory across all users | **Per-chat memory** (SQLite session keyed by chat id) |
| Exa MCP (always required) | Exa MCP **optional** — app runs without an Exa key |
| No tests | **pytest** unit tests for all pure tools (no API key needed) |
| Chroma DB committed as binaries | Vector DB **built by a script** (`rag_setup/build_vector_db.py`) |

## Folder layout
```
AI SKills/
├── coach/                 # Reusable agent package
│   ├── config.py          # env + model settings
│   ├── calculations.py    # pure functions (BMI, BMR, TDEE, MET burn)
│   ├── knowledge.py       # ChromaDB access (lazy)
│   ├── tools.py           # @function_tool wrappers
│   ├── mcp.py             # optional Exa search MCP server
│   ├── guardrails.py      # input guardrail (topic check)
│   └── agents.py          # all agents incl. multi-agent coach
├── app/                   # Chainlit chatbot, step by step
│   ├── 1_simple_chatbot.py
│   ├── 2_agentic_chatbot.py
│   ├── 3_memory.py
│   ├── 4_authentication.py
│   └── 5_multi_agent.py
├── notebooks/             # 7 learning notebooks (01 … 07)
├── rag_setup/             # build the vector DB from CSVs
├── data/                  # calories.csv + exercises.csv
├── tests/                 # pytest
├── .github/workflows/ci.yml
├── render.yaml, requirements.txt, .env.template
└── README.md
```

## Milestones
1. **Setup** — requirements, `.env.template`, `.gitignore`, README.
2. **Data + RAG** — exercises dataset, build script for two Chroma collections.
3. **Core package** — calculators, tools, guardrail, MCP, agents.
4. **Notebooks** — first agent → tools → memory → RAG → MCP → multi-agent → guardrails.
5. **Chatbot** — 5 incremental Chainlit apps.
6. **Quality** — pytest, CI workflow, Render deploy config.
7. **Publish** — `git init`, push to your GitHub.

## Possible next steps
- Swap in other LLMs (Anthropic Claude via LiteLLM extension of the Agents SDK).
- Add output guardrails (e.g. block medical diagnoses).
- Add a progress tracker tool that stores workouts per user.
