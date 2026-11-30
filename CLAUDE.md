# Project: Expense Agent

A personal expense tracker. I type or say expenses in plain English on my iPhone
("£12 lunch") and an AI agent saves them and answers questions about my spending.

I'm a beginner at Python. When helping me:
- Explain changes in simple words and keep the code simple and readable.
- Make small changes, one at a time, and tell me how to test each one.
- Never put API keys or passwords in code files. They live in .streamlit/secrets.toml.

## Files
- app.py: the Streamlit web page (chat tab + expenses tab, quick-add via ?add=)
- agent.py: the agent loop and the 3 tools (add_expense, get_expenses, delete_last_expense)
- storage.py: saving to expenses.csv (local) or Google Sheets (online)
- system_prompt.md: the instructions the AI follows

## Run locally
    source .venv/bin/activate   (Windows: .venv\Scripts\activate)
    streamlit run app.py
