# 💪 FitAgent: AI Health & Fitness Coach built with AI Agents

**🌐 Live demo: [fitagent-coach.onrender.com](https://fitagent-coach.onrender.com)** · 💻 [Source code](https://github.com/lalit71718-bit/fitagent-ai-coach)

[![CI](https://github.com/lalit71718-bit/fitagent-ai-coach/actions/workflows/ci.yml/badge.svg)](https://github.com/lalit71718-bit/fitagent-ai-coach/actions/workflows/ci.yml)
![python](https://img.shields.io/badge/python-3.11%20|%203.12-blue)
![agents](https://img.shields.io/badge/OpenAI-Agents%20SDK-black)
![llm](https://img.shields.io/badge/LLM-Groq%20|%20Gemini%20|%20OpenAI-4285F4)
![ui](https://img.shields.io/badge/UI-Chainlit-F80061)
![deploy](https://img.shields.io/badge/deployed%20on-Render-46E3B7)

FitAgent is a **multi-agent AI coach**. It answers nutrition questions, calculates calories
burned, works out your daily calorie needs, and builds personalised weekly meal and workout plans.
The numbers come from **real data and tested calculators**, not from the model's memory.

It is also a **hands-on learning project** for the
[OpenAI Agents SDK](https://openai.github.io/openai-agents-python/). Seven notebooks and five
chatbot steps take you from a one-line agent to a guarded, deployed multi-agent app.

> ℹ️ The live demo is login-protected and runs on Render's free tier, so the first visit after a
> quiet period can take about a minute to wake up.

## 📸 Screenshots

| Chat with starter questions | Built-in guide (Readme panel) |
|---|---|
| ![FitAgent chat home screen](docs/images/home.png) | ![FitAgent readme panel](docs/images/readme.png) |

## ✨ Features

- 🧠 **Multi-agent orchestration**: a *Wellness Coach* delegates to specialist agents
  (agents-as-tools) and hands off to a *Plan Writer* for the final plan.
- 📚 **RAG with ChromaDB**: semantic search over ~2,200 foods (kcal per 100 g) and ~65 activities (MET values).
- 🧮 **Deterministic tools**: BMI, BMR (Mifflin-St Jeor), TDEE, calorie targets, calories burned, portion calories.
- 🛡️ **Input guardrail**: blocks off-topic requests and jailbreaks ("write me code while I rest between sets").
- 💾 **Per-chat memory**: each conversation has its own SQLite session, so follow-up questions work.
- 🌐 **Optional web search** through the Exa **MCP** server.
- 🔌 **Pluggable LLMs**: switch between **Groq (free)**, **Gemini (free)** and **OpenAI** with one setting.
- 🔐 **Login, streaming and tool steps** shown live in a Chainlit chat UI.
- ✅ **Tested and deployed**: 25 pytest tests, GitHub Actions CI, one-click Render blueprint.

## 🏗️ Architecture

![FitAgent architecture](docs/images/architecture.svg)

| Agent | Role | Tools |
|---|---|---|
| **Wellness Coach** | Orchestrator: decides who does what | `body_metrics_tool`, `nutrition_expert`, `workout_expert`, handoff to Plan Writer |
| **Nutrition expert** | Food and meal calories | `calorie_lookup_tool` (RAG), `portion_calories_tool`, Exa search (optional) |
| **Workout expert** | Workouts and calories burned | `exercise_lookup_tool` (RAG), `calories_burned_tool` |
| **Plan Writer** | Formats the final weekly plan | none (receives a clean summary) |
| **Topic guardrail** | Checks each new message is on topic | none |

## 💬 Example questions

| Try asking | What it shows |
|---|---|
| *How many calories are in 200 g of rice and 150 g of dal?* | RAG lookup + portion calculator |
| *How many calories do I burn cycling fast for 45 minutes? I weigh 65 kg.* | Exercise RAG + MET calculator (≈ 512 kcal) |
| *I'm 25, female, 58 kg, 160 cm, moderately active. What's my daily calorie need?* | BMI / BMR / TDEE tool |
| *I'm 28, male, 78 kg, 176 cm, lightly active. Give me a weekly plan to lose fat.* | Full multi-agent flow + handoff |
| *How many calories in 100 g of oats?* → *And with 200 ml of milk?* | Memory |
| *Write me a poem about Python.* | Guardrail refuses |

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

Then build the chatbot in five steps (`app/`):

| Step | File | Adds |
|---|---|---|
| 1 | `1_simple_chatbot.py` | Echo bot, Chainlit basics |
| 2 | `2_agentic_chatbot.py` | Agent + streaming + tool steps in the UI |
| 3 | `3_memory.py` | Per-chat memory + guardrail |
| 4 | `4_authentication.py` | Username/password login |
| 5 | `5_multi_agent.py` | Full multi-agent Wellness Coach (the deployed app) |

## 🚀 Run it locally

**You need:** Python 3.11 or 3.12 and **one** LLM API key.

| Provider | Cost | Get a key | `.env` settings |
|---|---|---|---|
| **Groq** (default) | Free tier, very fast | [console.groq.com/keys](https://console.groq.com/keys) | `LLM_PROVIDER=groq`, `GROQ_API_KEY=...` |
| Google Gemini | Free tier (low per-minute limits) | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) | `LLM_PROVIDER=gemini`, `GEMINI_API_KEY=...` |
| OpenAI | Paid (cheap with `gpt-5-nano`) | [platform.openai.com/api-keys](https://platform.openai.com/api-keys) | `LLM_PROVIDER=openai`, `OPENAI_API_KEY=...` |

Groq and Gemini are used through their OpenAI-compatible endpoints, so the agent code is the same
for all three (see [`coach/config.py`](coach/config.py)). Override the model with `LLM_MODEL`.

```bash
git clone https://github.com/lalit71718-bit/fitagent-ai-coach.git
cd fitagent-ai-coach

python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

cp .env.template .env                 # Windows: copy .env.template .env
# open .env and add your GROQ_API_KEY (or a Gemini / OpenAI key)

python rag_setup/build_vector_db.py   # builds ./chroma (one time)
chainlit create-secret                # paste into .env as CHAINLIT_AUTH_SECRET
chainlit run app/5_multi_agent.py -w  # opens http://localhost:8000
```

Set `CHAINLIT_USERNAME` and `CHAINLIT_PASSWORD` in `.env` to log in locally.
The notebooks run in VS Code or Jupyter.

## ☁️ Deploy to Render (free)

> 🆕 Never deployed anything before? Follow the beginner guide:
> [docs/DEPLOY_FROM_SCRATCH.md](docs/DEPLOY_FROM_SCRATCH.md)

1. Fork or push this repo to your GitHub.
2. In [Render](https://dashboard.render.com): **New → Blueprint**, then pick the repo. [`render.yaml`](render.yaml) sets everything up.
3. Enter your `GROQ_API_KEY` and click **Apply**.
4. After the first deploy, open **Environment** to see or change `CHAINLIT_PASSWORD` (the username is `admin`).
5. Optional: under **Settings → Build & Deploy**, set **Auto-Deploy: On Commit**.

To switch provider, change `LLM_PROVIDER` (`groq` / `gemini` / `openai`) and add the matching key.
Free tiers have per-minute limits, so the app automatically waits and retries (`LLM_MAX_RETRIES`, default 5).

## 🤝 Make it your own / contribute

Want FitAgent on your own GitHub profile? Build on it, don't just copy it.

1. **Fork** this repo (top-right **Fork** button). Your copy lives at
   `github.com/<your-username>/fitagent-ai-coach`.
2. **Deploy your own copy** with the [beginner guide](docs/DEPLOY_FROM_SCRATCH.md).
   Change `name:` in [`render.yaml`](render.yaml) first (for example `fitagent-<yourname>`),
   because `fitagent-coach` is already taken.
3. **Add your own features**, for example a new specialist agent, a new tool, more food data,
   or UI changes. Your commits show up on your profile's contribution graph.
4. **Optional:** open a **Pull Request** back to this repo to share an improvement.
   Once it's merged, you appear in this repo's contributors list.

Good to know about how GitHub gives credit:

| Question | Answer |
|---|---|
| Does being added as a collaborator give me credit? | No. Credit comes from **your own commits**, not from being a collaborator. |
| Can a collaborator remove the owner? | No. The owner of a personal repo can't be removed by collaborators. |
| Who gets credit for the existing code? | Its original author, whoever owns the repo. Commit history keeps the author of every commit. |
| How do I show my work honestly? | Fork it, build on it, and say so in your README: *"Extended from FitAgent by Lalit: added X, Y, Z."* |

## 🛠️ Lessons learned (troubleshooting)

Real problems hit while deploying this project, and how they were fixed:

| Symptom | Cause | Fix |
|---|---|---|
| `cannot import name 'LogExporter'` on install | Newest OpenTelemetry breaks `traceloop-sdk` (pulled in by Chainlit) | Pinned a matching OpenTelemetry set in `requirements.txt` |
| First answer on Render hangs for minutes | Chroma's 80 MB embedding model was re-downloaded at runtime | Model is cached inside the project and warmed up when a chat opens |
| Gemini `400 Bad Request` with web search on | Exa MCP tool schemas contain `$schema`, which Gemini rejects | Unsupported keys are stripped from MCP tool schemas |
| Groq `model_not_found: gpt-oss-120b` | The SDK reads `openai/gpt-oss-120b` as *provider/model* and drops the prefix | Pass an `OpenAIChatCompletionsModel` object instead of a string |
| Groq: `'required' present but 'properties' is missing` | A parameter-less handoff has an empty `properties` object | The handoff takes a `PlanBrief(summary)` input |
| Groq: `Tool choice is none, but model called a tool` | Tool-less agents saw earlier tool calls in the history | The guardrail reads only the latest message; the Plan Writer gets one clean summary |
| Answers show raw `[ \text{...} ]` math | The model wrote LaTeX, which the UI doesn't render | Shared formatting rules: Markdown only, plain-text formulas |
| API key visible in server logs | HTTP client logs full URLs (the Exa URL contains the key) | HTTP request logging is set to warnings only |

## 🗂️ Project structure

```
coach/               reusable agent package
  config.py            env, paths, LLM provider (Groq / Gemini / OpenAI)
  calculations.py      BMI, BMR, TDEE, calories burned (pure, tested)
  knowledge.py         ChromaDB search (foods + exercises), model cache, warm-up
  tools.py             @function_tool wrappers
  web_search.py        optional Exa MCP server (schema-safe for Gemini/Groq)
  guardrails.py        topic guardrail (one-line text verdict)
  messages.py          helpers to read text from agent histories
  coaches.py           all agents, the Wellness Coach and the Plan Writer handoff
app/                 Chainlit chatbot, steps 1-5 (+ shared streaming and auth helpers)
notebooks/           learning notebooks 01-07
rag_setup/           build_vector_db.py
data/                calories.csv, exercises.csv
tests/               pytest (25 tests, no API key needed)
docs/images/         screenshots and architecture diagram
.chainlit/           UI config (app name, theme);  chainlit.md = in-app Readme
render.yaml          Render blueprint
```

## 🧪 Tests and CI

```bash
pytest -v
```

The calculator, guardrail and handoff tests need no API key. The RAG tests run once `chroma/` has been built.
GitHub Actions ([ci.yml](.github/workflows/ci.yml)) checks syntax, builds the vector DB and runs all tests on every push.

## 📚 Resources

- [OpenAI Agents SDK docs](https://openai.github.io/openai-agents-python/) · [Chainlit docs](https://docs.chainlit.io) · [ChromaDB docs](https://docs.trychroma.com)
- [Groq OpenAI compatibility](https://console.groq.com/docs/openai) · [Gemini OpenAI compatibility](https://ai.google.dev/gemini-api/docs/openai)
- [Model Context Protocol](https://modelcontextprotocol.io) · [Smithery MCP hub](https://smithery.ai) · [Exa](https://exa.ai)
- [Understanding async/await in Python](https://realpython.com/async-io-python/)
- Data: [Calories per 100 g (Kaggle, CC0)](https://www.kaggle.com/datasets/kkhandekar/calories-in-food-items-per-100-grams) · Compendium of Physical Activities (MET values)

## ⚠️ Disclaimer

FitAgent is a learning project, **not medical advice**. Talk to a qualified professional
before making major changes to your diet or training.

## 🙏 Credits

Inspired by the *AI Agents Crash Course* (Certometer / Harshit Choudhary) and the "AI Hands on" live session,
then extended into a fitness coach with new data, tools, agents, providers and deployment.
See [PLAN.md](PLAN.md) for the original design plan.
