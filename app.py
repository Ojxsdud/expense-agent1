"""The phone-friendly web page. Run it with:  streamlit run app.py"""
import os
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

from agent import run_agent
from storage import CsvStorage, SheetsStorage

st.set_page_config(page_title="Expense Agent", page_icon="💷", layout="centered")


def secret(name, default=None):
    """Read a setting from .streamlit/secrets.toml (or Streamlit Cloud's Secrets box)."""
    try:
        if name in st.secrets:
            return st.secrets[name]
    except Exception:  # no secrets file yet
        pass
    return os.environ.get(name, default)


API_KEY = secret("ANTHROPIC_API_KEY")
TIMEZONE = secret("TIMEZONE", "Europe/London")
APP_PASSWORD = secret("APP_PASSWORD")

if not API_KEY:
    st.error("No ANTHROPIC_API_KEY found. Add it to .streamlit/secrets.toml (see README, step 3).")
    st.stop()

# --- Simple password, so strangers with your link can't add expenses ----------
if APP_PASSWORD and not st.session_state.get("authed"):
    if st.query_params.get("key") == APP_PASSWORD:
        st.session_state.authed = True
    else:
        st.title("💷 Expense Agent")
        entered = st.text_input("Password", type="password")
        if entered == APP_PASSWORD:
            st.session_state.authed = True
            st.rerun()
        elif entered:
            st.error("Wrong password.")
        st.stop()


@st.cache_resource
def get_storage():
    service_account = secret("gcp_service_account")
    sheet_id = secret("SHEET_ID")
    if service_account and sheet_id:
        return SheetsStorage(dict(service_account), sheet_id)
    return CsvStorage("expenses.csv")


storage = get_storage()
st.session_state.setdefault("history", [])  # what the AI sees
st.session_state.setdefault("chat", [])     # what you see


def ask(text: str) -> str:
    with st.spinner("Thinking…"):
        try:
            reply, st.session_state.history = run_agent(
                text, storage, st.session_state.history, API_KEY, TIMEZONE
            )
        except Exception as e:
            reply = f"⚠️ Something went wrong: {e}"
            st.session_state.history = []
    st.session_state.chat += [("user", text), ("assistant", reply)]
    return reply


# --- Quick add from the iPhone Shortcut:  https://your-app/?key=...&add=£12 lunch
quick = st.query_params.get("add")
if quick:
    del st.query_params["add"]  # remove it first, so refreshing the page doesn't add it twice
    st.toast(ask(quick), icon="✅")

st.title("💷 Expense Agent")
tab_chat, tab_list = st.tabs(["Chat", "Expenses"])

with tab_chat:
    if not st.session_state.chat:
        st.caption("Try: “£12 lunch”, “£4 coffee and £30 Tesco yesterday”, “how much on food this month?”, “undo”")
    for role, text in st.session_state.chat:
        with st.chat_message(role):
            st.markdown(text.replace("$", r"\$"))  # stop $ signs turning into maths formatting

with tab_list:
    rows = storage.all()
    if not rows:
        st.info("No expenses yet. Add one in the Chat tab.")
    else:
        df = pd.DataFrame(rows)
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        this_month = pd.Timestamp(datetime.now(ZoneInfo(TIMEZONE)).date()).to_period("M")
        month_gbp = df[(df["date"].dt.to_period("M") == this_month) & (df["currency"] == "GBP")]
        st.metric("Spent this month", f"£{month_gbp['amount'].sum():,.2f}")
        if not month_gbp.empty:
            st.bar_chart(month_gbp.groupby("category")["amount"].sum())
        st.dataframe(
            df.sort_values("date", ascending=False).drop(columns=["added_at"]),
            hide_index=True,
        )

prompt = st.chat_input("What did you spend? Or ask a question…")
if prompt:
    ask(prompt)
    st.rerun()
