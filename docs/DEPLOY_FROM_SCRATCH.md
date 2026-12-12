# 🚀 Deploy FitAgent from scratch (beginner guide)

This guide is for someone who has **nothing set up yet**: no GitHub account, no Render account,
no API key. Follow it top to bottom. It takes about **20–30 minutes** and costs **nothing**.

You do **not** need to install Python or run anything on your computer to deploy.
Everything happens in the browser.

---

## ✅ What you will end up with

- Your own copy of the code on GitHub
- Your own live website: `https://<your-app-name>.onrender.com`
- A login (username `admin` + a password) to protect it

---

## Step 1: Create a GitHub account

1. Go to [github.com/signup](https://github.com/signup) and create a free account.
2. Verify your email.

## Step 2: Copy (fork) the project into your account

1. Open [github.com/lalit71718-bit/fitagent-ai-coach](https://github.com/lalit71718-bit/fitagent-ai-coach).
2. Click **Fork** (top right) → **Create fork**.
3. You now have `github.com/<your-username>/fitagent-ai-coach`. This is the copy you will deploy.

> 💡 If you want it to look like *your own* project rather than a fork, use
> **"Use this template"** or create a new repo and push the code instead. A fork is fine to start.

## Step 3: Get a free Groq API key (the AI "brain")

1. Go to [console.groq.com](https://console.groq.com) and sign in (Google login works).
2. Open **API Keys** → **Create API Key**, give it any name.
3. **Copy the key right away** (it starts with `gsk_`). You can't see it again later.
4. Keep it private: don't paste it in chats, screenshots, or the code.

## Step 4: Create a Render account

1. Go to [dashboard.render.com/register](https://dashboard.render.com/register).
2. Choose **Sign up with GitHub** (easiest: Render can then see your repos).
3. When asked, allow Render to access your **fitagent-ai-coach** repo
   (or "All repositories").

## Step 5: Deploy with the Blueprint (one click)

The project already has a `render.yaml` file that tells Render exactly how to build and run it.

1. In Render, click **New +** → **Blueprint**.
2. Pick your **fitagent-ai-coach** repo → **Connect**.
3. Give the Blueprint any name (for example `fitagent`).
4. Render shows one service, **fitagent-coach**, and asks for **GROQ_API_KEY**.
   Paste the key from Step 3.
5. Click **Apply** (or **Deploy Blueprint**).

> ⚠️ The name `fitagent-coach` is already taken by the original app. If Render complains,
> or you want a different URL, edit `name:` in `render.yaml` on GitHub first
> (e.g. `fitagent-<yourname>`), then do Step 5.

## Step 6: Wait for the first build (~5–10 minutes)

1. Open the service → **Logs**. You'll see packages installing and the food/exercise database
   being built.
2. It's done when you see **"Your service is live 🎉"** and the status turns green.

## Step 7: Find your password and log in

1. In the service, open **Environment**.
2. Find **CHAINLIT_PASSWORD**, click the eye icon to reveal it (Render generated it).
   You can change it to something you'll remember → **Save changes**.
3. Open your URL (top of the service page), log in with:
   - Username: `admin`
   - Password: the value of `CHAINLIT_PASSWORD`
4. Try: *"How many calories are in 200 g of rice and 150 g of dal?"*

🎉 Done, the app is live.

---

## 🔁 Updating the app later

1. Change files on GitHub (edit in the browser, or push from your computer).
2. Render should redeploy automatically. If it doesn't:
   - Service → **Settings → Build & Deploy → Auto-Deploy: On Commit**, or
   - Click **Manual Deploy → Deploy latest commit**.
3. Check **Events**: the latest deploy should show the commit you just made.

---

## 🧯 Common problems

| What you see | What to do |
|---|---|
| Site takes ~1 minute to open | Normal on Render's free tier: it sleeps when unused and wakes on the first visit. |
| Build fails during `pip install` | Open **Logs**, scroll to the first red error. Make sure `PYTHON_VERSION` is `3.12.8` in **Environment**. |
| Login doesn't work | Re-check `CHAINLIT_PASSWORD` in **Environment** (it's case-sensitive). Username is `admin`. |
| Chat says something about rate limits or 429 | Free Groq limits; wait a minute. The app already retries automatically. |
| `401` / `invalid api key` in Logs | The Groq key is wrong or was deleted. Make a new one and update `GROQ_API_KEY` in **Environment**. |
| Pushed a change but the site didn't update | Check **Events** for your commit; if missing, use **Manual Deploy**. |
| Want to use Gemini or OpenAI instead | In **Environment**, set `LLM_PROVIDER` to `gemini` or `openai` and add `GEMINI_API_KEY` or `OPENAI_API_KEY`. |

---

## 💻 Optional: run it on your own computer first

Only needed if you want to change the code and test before deploying.
Needs **Python 3.11 or 3.12** and **Git**.

```bash
git clone https://github.com/<your-username>/fitagent-ai-coach.git
cd fitagent-ai-coach
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.template .env               # macOS/Linux: cp .env.template .env
# open .env: add GROQ_API_KEY, CHAINLIT_PASSWORD
python rag_setup/build_vector_db.py
chainlit create-secret                # paste into .env as CHAINLIT_AUTH_SECRET
chainlit run app/5_multi_agent.py -w  # opens http://localhost:8000
```

**Never upload your `.env` file to GitHub.** It holds your secret keys
(it's already listed in `.gitignore`).
