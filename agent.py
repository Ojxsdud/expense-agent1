"""The agent: Claude + three tools, in a loop.

How it works:
1. Send Claude the system prompt, the conversation and the list of tools.
2. If Claude asks to use a tool, run the matching Python function below
   and send the result back.
3. Repeat until Claude replies with plain text. That's the answer.
"""
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import anthropic

# Cheap and fast, which is ideal for this job. If it makes mistakes, try "claude-sonnet-5-5".
MODEL = "claude-haiku-5-5"
MAX_STEPS = 8          # safety limit so a bug can never loop forever (and cost money)
MAX_HISTORY = 20       # start a fresh conversation after this many messages, to keep costs low

CATEGORIES = [
    "Food & Drink", "Groceries", "Transport", "Shopping", "Bills",
    "Entertainment", "Health", "Travel", "Other",
]

PROMPT_FILE = Path(__file__).parent / "system_prompt.md"

# --- The tools: what Claude is allowed to do. The descriptions matter! ---------
TOOLS = [
    {
        "name": "add_expense",
        "description": "Save ONE expense. Call it once per item the user spent money on.",
        "input_schema": {
            "type": "object",
            "properties": {
                "amount": {"type": "number", "description": "Amount spent, a positive number, e.g. 12.5"},
                "currency": {"type": "string", "description": "3-letter code. Default GBP."},
                "category": {"type": "string", "enum": CATEGORIES},
                "description": {"type": "string", "description": "1-4 words, e.g. 'lunch'"},
                "date": {"type": "string", "description": "Date of the expense, YYYY-MM-DD"},
            },
            "required": ["amount", "category", "description", "date"],
        },
    },
    {
        "name": "get_expenses",
        "description": (
            "Fetch saved expenses, optionally filtered by date range and category. "
            "Returns ready-made totals. Use for ANY question about past spending."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "start_date": {"type": "string", "description": "YYYY-MM-DD, inclusive"},
                "end_date": {"type": "string", "description": "YYYY-MM-DD, inclusive"},
                "category": {"type": "string", "enum": CATEGORIES},
            },
        },
    },
    {
        "name": "delete_last_expense",
        "description": "Delete the most recently saved expense (for 'undo' or corrections).",
        "input_schema": {"type": "object", "properties": {}},
    },
]


def build_system_prompt(timezone: str) -> str:
    now = datetime.now(ZoneInfo(timezone))
    today = f"{now:%A %d %B %Y} ({now.date().isoformat()})"
    text = PROMPT_FILE.read_text(encoding="utf-8")
    return text.replace("{{TODAY}}", today).replace("{{CATEGORIES}}", ", ".join(CATEGORIES))


def run_tool(name: str, args: dict, storage, timezone: str) -> dict:
    """Run the Python code behind each tool."""
    if name == "add_expense":
        amount = float(args["amount"])
        if amount <= 0:
            raise ValueError("Amount must be more than zero.")
        datetime.strptime(args["date"], "%Y-%m-%d")  # raises an error if the date is malformed
        row = {
            "date": args["date"],
            "amount": round(amount, 2),
            "currency": (args.get("currency") or "GBP").upper(),
            "category": args["category"] if args.get("category") in CATEGORIES else "Other",
            "description": (args.get("description") or "").strip(),
            "added_at": datetime.now(ZoneInfo(timezone)).isoformat(timespec="seconds"),
        }
        storage.add(row)
        return {"saved": row}

    if name == "get_expenses":
        rows = storage.all()
        if args.get("start_date"):
            rows = [r for r in rows if r["date"] >= args["start_date"]]
        if args.get("end_date"):
            rows = [r for r in rows if r["date"] <= args["end_date"]]
        if args.get("category"):
            rows = [r for r in rows if r["category"] == args["category"]]

        # Python does the maths, not the AI, so the totals are always right.
        by_currency, by_category = {}, {}
        for r in rows:
            by_currency[r["currency"]] = round(by_currency.get(r["currency"], 0) + r["amount"], 2)
            key = f'{r["category"]} ({r["currency"]})'
            by_category[key] = round(by_category.get(key, 0) + r["amount"], 2)
        return {
            "count": len(rows),
            "total_by_currency": by_currency,
            "total_by_category": by_category,
            "expenses": rows[-100:],  # the latest 100 is plenty and keeps costs down
        }

    if name == "delete_last_expense":
        removed = storage.delete_last()
        return {"deleted": removed} if removed else {"deleted": None, "note": "There were no expenses to delete."}

    raise ValueError(f"Unknown tool: {name}")


def run_agent(user_message: str, storage, history: list, api_key: str,
              timezone: str = "Europe/London", client=None):
    """Send one user message through the agent loop. Returns (reply_text, updated_history)."""
    client = client or anthropic.Anthropic(api_key=api_key)
    messages = [] if len(history) > MAX_HISTORY else list(history)
    messages.append({"role": "user", "content": user_message})
    system = build_system_prompt(timezone)

    for _ in range(MAX_STEPS):
        response = client.messages.create(
            model=MODEL, max_tokens=1024, system=system, tools=TOOLS, messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            reply = "".join(b.text for b in response.content if b.type == "text").strip()
            return reply or "Done.", messages

        results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            try:
                output, is_error = run_tool(block.name, block.input, storage, timezone), False
            except Exception as e:  # tell Claude what went wrong so it can explain or retry
                output, is_error = {"error": str(e)}, True
            results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": json.dumps(output),
                "is_error": is_error,
            })
        messages.append({"role": "user", "content": results})

    return "Sorry, that took too many steps. Please try rephrasing.", []
