# 💪 FitAgent: Build an AI Health & Fitness Coach with AI Agents

A hands-on project for learning **AI agents in Python** with the
[OpenAI Agents SDK](https://openai.github.io/openai-agents-python/).
You go step by step from a one-line agent to a **guarded, multi-agent coach** with a chat UI.
The coach answers nutrition questions, plans workouts and builds personalised weekly plans.

![python](https://img.shields.io/badge/python-3.11%20|%203.12-blue) ![agents](https://img.shields.io/badge/OpenAI-Agents%20SDK-black) ![llm](https://img.shields.io/badge/LLM-Groq%20|%20Gemini%20|%20OpenAI-4285F4) ![ui](https://img.shields.io/badge/UI-Chainlit-orange)

## ✨ What you will build

```
                 ┌───────────────────────────── Wellness Coach (orchestrator) ─────┐
 user ─▶ 🛡️ topic │  body_metrics_tool (BMI/BMR/TDEE)                               │
    guardrail    │  nutrition_expert ─▶ calorie RAG (ChromaDB) + Exa web search MCP │
                 │  workout_expert   ─▶ exercise MET RAG + calories-burned tool     │
                 │  handoff ──────────▶ Plan Writer ─▶ final weekly plan            │
                 └──────────────────────────────────────────────────────────────────┘
                            💾 per-chat memory (SQLite) · 🔐 login · 🌐 Chainlit UI
```

## 🧭 Learning path

| # | Notebook | Concept |
|---|---|---|
| 01 | [first_agent](notebooks/01_first_agent.ipynb) | Agent, Runner, tracing, streaming |
| 02 | [tool_calling](notebooks/02_tool_calling.ipynb) | `@function_tool`, forcing tool use |
| 03 | [memory](notebooks/03_memory.ipynb) | Sessions / short-term memory |
| 04 | [rag](notebooks/04_rag.ipynb) | Vector search with ChromaDB |
| 05 | [mcp](notebooks/05_mcp.ipynb) | Remote tools via MCP (Exa search) |
| 06 | [multi_agent](notebooks/06_multi_agent.ipynb) | Agents-as-tools and handoffs |
| 07 | [guardrails](notebooks/07_guardrails.ipynb) | Input guardrails vs. jailbreaks |

Then build the chatbot in 5 steps (`app/`):

| Step | File | Adds |
|---|---|---|
| 1 | `1_simple_chatbot.py` | Echo bot, Chainlit basics |
| 2 | `2_agentic_chatbot.py` | Agent + streaming + tool steps in the UI |
| 3 | `3_memory.py` | Per-chat memory + guardrail |
| 4 | `4_authentication.py` | Username/password login |
| 5 | `5_multi_agent.py` | Full multi-agent Wellness Coach |

## 🚀 Quick start

**Prerequisites:** Python 3.11 or 3.12 and **one** LLM key:

| Provider | Cost | Get a key | `.env` settings |
|---|---|---|---|
| **Groq** (default) | Free tier, very fast | [console.groq.com/keys](https://console.groq.com/keys) | `LLM_PROVIDER=groq`, `GROQ_API_KEY=...` |
| Google Gemini | Free tier (low per-minute limits) | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) | `LLM_PROVIDER=gemini`, `GEMINI_API_KEY=...` |
| OpenAI | Paid (very cheap with `gpt-5-nano`) | [platform.openai.com/api-keys](https://platform.openai.com/api-keys) | `LLM_PROVIDER=openai`, `OPENAI_API_KEY=...` |

Groq and Gemini run through their OpenAI-compatible endpoints ([Groq](https://console.groq.com/docs/openai), [Gemini](https://ai.google.dev/gemini-api/docs/openai)), so the agent code is identical for all three
(see [`coach/config.py`](coach/config.py)). Override the model with `LLM_MODEL`.
Optional: an [Exa API key](https://exa.ai) for web search.

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>

python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

cp .env.template .env        # Windows: copy .env.template .env
# then open .env and add your GROQ_API_KEY (or a Gemini / OpenAI key)

python rag_setup/build_vector_db.py   # builds ./chroma (one time)
```

Run the notebooks in VS Code or Jupyter, or start the chatbot:

```bash
chainlit create-secret                 # paste into .env as CHAINLIT_AUTH_SECRET (steps 4-5)
chainlit run app/5_multi_agent.py -w   # opens http://localhost:8000
```

Try these prompts:
- *"I'm 28, male, 78 kg, 176 cm, lightly active. I want to lose fat. Give me a weekly plan."*
- *"How many calories are in 200 g of rice and 150 g of dal?"*
- *"How many calories do I burn swimming butterfly for 20 minutes at 60 kg?"*
- *"Write me a poem about Python."* (the guardrail blocks this)

## 🗂️ Project structure

```
coach/            reusable agent package
  config.py         env, paths, LLM provider (Groq / Gemini / OpenAI)
  calculations.py   BMI, BMR, TDEE, calories burned (pure, tested)
  knowledge.py      ChromaDB search (foods + exercises)
  tools.py          @function_tool wrappers
  web_search.py     optional Exa MCP server
  guardrails.py     topic guardrail
  coaches.py        all agents incl. the Wellness Coach
app/              Chainlit chatbot, steps 1-5
notebooks/        learning notebooks 01-07
rag_setup/        build_vector_db.py
data/             calories.csv, exercises.csv
tests/            pytest
```

## 🧪 Tests and CI

```bash
pytest -v
```
The calculator tests need no API key. The RAG tests run once `chroma/` has been built.
GitHub Actions ([ci.yml](.github/workflows/ci.yml)) checks syntax, builds the DB and runs the tests on every push.

## ☁️ Deploy to Render

[`render.yaml`](render.yaml) deploys the final app (step 5) on Render's free tier.
Create a **Blueprint** from your repo, then set `GROQ_API_KEY`.
To switch provider, change `LLM_PROVIDER` (`groq` / `gemini` / `openai`) and add the matching key in the
service's *Environment* tab. Optionally add `EXA_API_KEY` for web search.
Free tiers have per-minute limits; the app waits and retries automatically (`LLM_MAX_RETRIES`, default 5).
Render generates the login password; you can find it in the service's *Environment* tab.

## 📚 Resources
- [OpenAI Agents SDK docs](https://openai.github.io/openai-agents-python/) · [Tracing UI](https://platform.openai.com/logs?api=traces)
- [Chainlit docs](https://docs.chainlit.io) · [ChromaDB docs](https://docs.trychroma.com)
- [Model Context Protocol](https://modelcontextprotocol.io) · [Smithery MCP hub](https://smithery.ai) · [Exa](https://exa.ai)
- [Understanding async/await in Python](https://realpython.com/async-io-python/)
- Data: [Calories per 100 g (Kaggle, CC0)](https://www.kaggle.com/datasets/kkhandekar/calories-in-food-items-per-100-grams) · Compendium of Physical Activities (MET values)

## ⚠️ Disclaimer
FitAgent is a learning project, **not medical advice**. Talk to a qualified professional
before making major changes to your diet or training.

## 🙏 Credits
Inspired by the *AI Agents Crash Course* (Certometer / Harshit Choudhary) and the "AI Hands on" live session.
The structure and domain of this repo were extended into a fitness coach.
See [PLAN.md](PLAN.md) for the design plan.
