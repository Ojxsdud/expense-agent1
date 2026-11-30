# 💷 Expense Agent: step-by-step setup guide

You'll build a personal AI expense tracker. You type or say things like **"£12 lunch"** on your iPhone,
and an AI agent saves the expense to a Google Sheet. Ask **"how much did I spend on food this month?"** and it answers.

```
iPhone (Siri Shortcut or home-screen web app)
        │
        ▼
Streamlit web app (app.py), hosted free on Streamlit Community Cloud
        │
        ▼
Agent loop (agent.py) ──► Claude API: understands what you typed
        │
        ▼
Tools: add / get / delete ──► Google Sheet (storage.py)
```

**Time needed:** about 2–3 evenings. **Cost:** £0 for everything except Claude API use (likely under £1 a month).

Do the steps in order. Each one ends with something you can check, so you'll know it worked.

---

## Step 1: Downloads and accounts

### Install on your computer (Mac or Windows)
| What | Where | Notes |
|---|---|---|
| **Python 3.12 or newer** | python.org/downloads | **Windows:** tick **"Add python.exe to PATH"** on the first install screen. |
| **VS Code** (code editor) | code.visualstudio.com | After installing, open it, go to Extensions and install **"Python"** (by Microsoft). |

Git is **not** needed. You'll upload files to GitHub through the website.

### Create these free accounts
| Account | Where | Used for |
|---|---|---|
| **Claude Console** | console.anthropic.com | Your API key (separate from Claude Pro, pay-as-you-go) |
| **GitHub** | github.com | Storing your code so Streamlit can run it |
| **Streamlit Community Cloud** | share.streamlit.io (sign in with GitHub) | Hosting your app online for free |
| **Google** (you probably have one) | | Google Sheets for storing expenses |

✅ **Check:** open a terminal and type `python --version` (Mac: `python3 --version`). You should see 3.12 or higher.
(Mac: open the **Terminal** app. Windows: open **PowerShell**.)

---

## Step 2: Get your Claude API key and set a spending limit

1. Go to **console.anthropic.com** and sign in.
2. **Billing:** add a payment card and buy a small amount of credit (the minimum is fine).
3. **Limits:** set a **monthly spend limit** of about £5/$5. This protects you if something goes wrong.
4. **API Keys → Create Key**, name it `expense-agent`, and **copy it straight away** (it starts with `sk-ant-`). You can't see it again later.

🔒 Treat this key like a password. Never paste it into code, chats or screenshots.

---

## Step 3: Set up the project on your computer

1. Unzip the `expense-agent` folder somewhere easy, e.g. your Documents folder.
2. In VS Code: **File → Open Folder…** and choose `expense-agent`.
3. Open the built-in terminal: **Terminal → New Terminal**. Then run these one at a time:

**Mac:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows:**
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

> `venv` makes a private "box" for this project's packages. When it's active you'll see `(.venv)` at the start of the terminal line.
> **Every time** you reopen the project, run the `activate` line again.
> (Windows: if you get a "running scripts is disabled" error, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, type Y, then try again.)

4. Create your secrets file:
   - In the `.streamlit` folder, copy `secrets.toml.example` and rename the copy **`secrets.toml`**.
   - Open it, paste your API key, and choose a password (any long word or phrase).

✅ **Check:** `pip list` shows `anthropic` and `streamlit`.

---

## Step 4: Run it on your computer (your first win 🎉)

```bash
streamlit run app.py
```
Your browser opens at `http://localhost:8501`. Enter your password, then try the prompts in Step 5.

For now, expenses are saved to a file called `expenses.csv` in the project folder.
To stop the app, click the terminal and press **Ctrl + C**.

✅ **Check:** type `£12 lunch`, then open the **Expenses** tab. You should see it there.

---

## Step 5: Prompts to try (these are your "user prompts")

**Logging**
- `£12 lunch`
- `4.50 coffee`
- `£4 coffee and £30 Tesco shop yesterday` → saves 2 expenses
- `uber home 18 quid on friday`
- `$25 netflix` → saves in USD
- `spent a tenner on cinema tickets`

**Questions**
- `how much have I spent this month?`
- `how much on food this week?`
- `what did I spend yesterday?`
- `what's my biggest category in November?`

**Corrections**
- `undo`
- `actually the lunch was £15`

If it ever gets something wrong, that's normal. Improving it is part of building agents (see Step 9).

---

## Step 6: Connect Google Sheets (so your data is saved permanently)

Why: when your app is online, Streamlit Cloud wipes local files like `expenses.csv` whenever the app restarts. A Google Sheet keeps your data safe, and you can open it on your phone too.

This is the fiddliest step. Go slowly.

1. Go to **console.cloud.google.com** → top bar → **Select a project → New Project**, name it `expense-agent`, then **Create**. Make sure it's selected.
2. Search the top bar for **"Google Sheets API"** → **Enable**. Do the same for **"Google Drive API"** → **Enable**.
3. Search **"Service Accounts"** → **Create service account**, name it `expense-bot`, then **Done** (skip the optional steps).
4. Click the new service account → **Keys** tab → **Add key → Create new key → JSON**. A `.json` file downloads.
   🔒 This file is a password too. Don't share it or upload it.
5. Go to **sheets.google.com**, create a blank sheet and name it `Expenses`.
6. Click **Share**, paste the service account's email (it looks like `expense-bot@expense-agent-123.iam.gserviceaccount.com`, and it's in the JSON file as `client_email`), set it to **Editor**, untick "Notify", then **Share**.
7. Copy the **sheet ID** from the address bar. It's the long part between `/d/` and `/edit`:
   `https://docs.google.com/spreadsheets/d/`**`1AbC...xyz`**`/edit`
8. Open `.streamlit/secrets.toml` and remove the `#` at the start of the Google section's lines. Then:
   - Paste your sheet ID into `SHEET_ID`.
   - Fill in each `[gcp_service_account]` value by copying it from the JSON file (open it in VS Code).
   - For `private_key`, copy the **whole** value exactly as it appears in the JSON, including the `\n` bits, inside the quotes.
9. Stop the app (Ctrl + C) and run `streamlit run app.py` again.

✅ **Check:** add `£1 test`. A tab called **Expenses** fills in on your Google Sheet. Then type `undo`.

---

## Step 7: Put it online (free)

### 7a. Upload your code to GitHub
1. On github.com click **+ → New repository**, name it `expense-agent`, choose **Private**, then **Create repository**.
2. Click **"uploading an existing file"** and drag in these files:
   `app.py`, `agent.py`, `storage.py`, `system_prompt.md`, `requirements.txt`, `.gitignore`, `README.md`, `CLAUDE.md`
3. ⚠️ **Do NOT upload** `secrets.toml`, the Google `.json` key, `expenses.csv` or the `.venv` folder.
4. Click **Commit changes**.

> Tip: Mac hides files starting with a dot. In Finder press **Cmd + Shift + .** to show `.gitignore`.

### 7b. Deploy on Streamlit Community Cloud
1. Go to **share.streamlit.io** → **Create app → Deploy a public app from GitHub**.
   (Your *code* stays private on GitHub. The *web page* is reachable by link, which is why the app has a password.)
2. Choose your `expense-agent` repository, branch `main`, main file `app.py`.
3. Optional: set a custom address, e.g. `yourname-expenses`.
4. Open **Advanced settings → Secrets** and paste the **entire contents** of your `secrets.toml`.
5. Click **Deploy** and wait a couple of minutes.

✅ **Check:** open your app's link (e.g. `https://yourname-expenses.streamlit.app`), log in, and add an expense.

> Free apps go to sleep after a while without use. The first visit afterwards may show a "wake up" button and take about 30 seconds. That's normal.

---

## Step 8: Put it on your iPhone

### 8a. Home-screen app (for chatting and viewing)
1. On your iPhone, open your app link in **Safari**.
2. Tap **Share** (the square with an arrow) → **Add to Home Screen** → **Add**.

Tip: open it as `https://YOUR-APP.streamlit.app/?key=YOUR_PASSWORD` before adding it, so it logs you in automatically.

### 8b. Siri Shortcut ("Hey Siri, log expense")
Open the **Shortcuts** app → **+** (new shortcut). Add these actions in order (use the search bar at the bottom to find each one):

| # | Action | Setting |
|---|---|---|
| 1 | **Ask for Input** | Type: Text · Prompt: `What did you spend?` |
| 2 | **URL Encode** | Encode: *Provided Input* (it links to step 1 automatically) |
| 3 | **Text** | `https://YOUR-APP.streamlit.app/?key=YOUR_PASSWORD&add=` then tap the variable button and insert **URL Encoded Text** at the very end |
| 4 | **Open URLs** | Input: *Text* (from step 3) |

Tap the name at the top, rename it **Log Expense**, then tap **Done**.

**Use it:**
- Say **"Hey Siri, Log Expense"**. Siri asks "What did you spend?" and you say *"twelve pounds lunch"*.
- Or tap the shortcut and type.
- To add it to your home screen: long-press the shortcut → **Share → Add to Home Screen**.
- Optional: **Settings → Action Button → Shortcut → Log Expense** (iPhone 15 Pro and later).

Safari opens your app, the expense is saved, and a ✅ confirmation pops up.

> Note: your password is inside the shortcut link. That's fine for a personal app, but don't share the shortcut.

---

## Step 9: Understanding the parts (and how to improve them)

| You asked about… | In this project | File |
|---|---|---|
| **System prompt** | The instructions the AI follows: rules for dates, categories, reply style | `system_prompt.md` |
| **Tools** | Python functions the AI can call: `add_expense`, `get_expenses`, `delete_last_expense`. Their **descriptions** tell the AI when to use each one. | `agent.py` → `TOOLS` and `run_tool` |
| **Agent loop** | Ask Claude → run any tools it asks for → send back the results → repeat until it answers | `agent.py` → `run_agent` |
| **Model** | `claude-haiku-5-5`, which is cheap and fast. Change `MODEL` to `claude-sonnet-5-5` if it makes mistakes (it costs more). | `agent.py` |
| **.md files** | `system_prompt.md` (the AI's instructions), `README.md` (this guide), `CLAUDE.md` (context for Claude Code, if you use it to help you edit) | |
| **Skills** | Not needed here. "Skills" are a feature of the Claude apps. This agent's abilities are its **tools**. | |
| **User prompts** | What you type or say; see Step 5 | |

**Easy first improvements** (great practice):
- **Change the categories:** edit the `CATEGORIES` list in `agent.py`, e.g. add `"Gym"`.
- **Fix a repeated mistake:** add a rule to `system_prompt.md`, e.g. *"Pret, Costa and Starbucks are always Food & Drink."*
- **Change the reply style:** edit the Style section of `system_prompt.md`.

After changing files, re-upload them to GitHub (open the file on GitHub → pencil icon → paste, or use **Add file → Upload files** to replace it). Streamlit Cloud updates automatically within a minute.

Using **Claude Code** (included with your Pro plan) inside the project folder is a great way to get help: it reads `CLAUDE.md` and knows what the project is.

---

## Step 10: Costs

| Item | Cost |
|---|---|
| Streamlit Community Cloud, GitHub, Google Sheets, Shortcuts | Free |
| Claude API (Haiku) | Fractions of a penny per message. A few hundred messages a month is likely well under £1. |

Check your usage any time in the Claude Console under **Usage**. Keep that spend limit on.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `python` / `pip` not found | Windows: reinstall Python and tick **"Add to PATH"**. Mac: use `python3` and `pip3`. |
| `ModuleNotFoundError` | Your venv isn't active. Run the `activate` line from Step 3, then `pip install -r requirements.txt`. |
| "No ANTHROPIC_API_KEY found" | The file must be named exactly `secrets.toml` (not `.txt`) and sit inside the `.streamlit` folder. Online: check the app's **Settings → Secrets**. |
| `authentication_error` / 401 | The API key was pasted wrongly or was deleted. Make a new one. |
| `credit balance is too low` | Add credit in the Claude Console. |
| Model not found error | Check the current model names at docs.claude.com and update `MODEL` in `agent.py`. |
| Google `PermissionError` / 403 | Share the sheet with the service account email as **Editor** (Step 6.6), and check both APIs are enabled. |
| Google "invalid private key" | Copy `private_key` exactly from the JSON, with its `\n` characters, inside quotes. |
| Online app shows an error | On share.streamlit.io open your app → **Manage app** (bottom right) to see the logs. |
| The shortcut adds nothing | Check the link in step 3 of the shortcut: the right app address, `?key=` matching your password, and `&add=` followed by the URL Encoded Text variable. |
| An expense got saved twice | Type `undo`, or delete the row in your Google Sheet. |

---

## What's next?
- A weekly summary sent to your email every Sunday
- Monthly budgets per category, with a warning when you're close
- Snapping a photo of a receipt to log it (Claude can read images)

Then move on to the job-application agent. You'll reuse almost everything you learned here.
