"""Streamlit chat window. Start with:  streamlit run app.py"""
import pandas as pd
import streamlit as st

from src.config import get_today
from src.dialogue import responses
from src.factory import build_chatbot
from src.nlu.vocab import CATEGORIES, PAYMENT_METHODS
from src.team import GROUP, member_rows

EXAMPLES = [
    "How much did I spend in October?",
    "What about groceries?",
    "Show my top 5 expenses in September",
    "How much did I spend by credit card in October?",
    "Compare October and September",
    "Set my dining budget to 5000",
    "Am I over budget on dining?",
]

st.set_page_config(page_title="Budgeting Coach", page_icon="💰", layout="wide")

# Compact header that stays pinned to the top while the chat scrolls.
# Streamlit wraps every element in a layout wrapper, so the wrapper is what must be sticky.
st.markdown("""
<style>
[data-testid="stLayoutWrapper"]:has(> .st-key-header) {
    position: sticky; top: 3.5rem; z-index: 999; background: var(--background-color, #0e1117);
}
.st-key-header { padding: .4rem .6rem; }
.st-key-header h3 { margin: 0; padding: 0; font-size: 1.15rem; line-height: 1.3; }
.st-key-header [data-testid="stCaptionContainer"] { line-height: 1.3; }
</style>
""", unsafe_allow_html=True)

with st.container(key="header", border=True):
    left, right = st.columns([4, 8], vertical_alignment="center", gap="medium")
    with left:
        st.markdown("### 💰 Personal Budgeting Conversation Coach")
        st.caption(f"Conversational AI · Assignment 1 Phase I · Project P29 · Group {GROUP}")
        st.caption("📊 Sample data only: made-up spending, June to November 2026.")
    with right:
        st.dataframe(pd.DataFrame(member_rows()), hide_index=True, width="stretch", row_height=26, height=146,
                     column_config={"member": st.column_config.TextColumn("Group %s member" % GROUP, width=145),
                                    "BITS ID": st.column_config.TextColumn(width=95),
                                    "contribution": st.column_config.TextColumn("contribution", width=225),
                                    "%": st.column_config.NumberColumn("%", format="%d%%", width=45)})

if "bot" not in st.session_state:
    st.session_state.bot = build_chatbot(today=get_today())
    st.session_state.messages = []

bot = st.session_state.bot


def handle(text):
    answer = bot.reply(text)
    st.session_state.messages.append({"role": "user", "text": text})
    st.session_state.messages.append({"role": "assistant", "text": answer, "trace": dict(bot.trace)})


with st.sidebar:
    st.header("Try these")
    for example in EXAMPLES:
        if st.button(example, key=example):
            handle(example)
            st.rerun()
    st.header("Categories I know")
    st.write(" · ".join(CATEGORIES))
    st.caption("Everyday words work too, like food, cab, bills, movies or medical.")
    st.header("Payment methods I know")
    st.write(" · ".join(PAYMENT_METHODS))
    st.caption("Card numbers, PINs and passwords are never shown (try: show me my credit card number).")
    st.header("What I remember")
    st.write("Conversation context:", bot.memory.all_context() or "nothing yet")
    st.write("Saved budgets:", bot.memory.all_budgets() or "none yet")
    if st.button("Clear conversation context"):
        bot.memory.clear_context()
        st.session_state.messages = []
        st.rerun()

with st.chat_message("assistant"):
    st.text(responses.WELCOME)

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.text(message["text"])   # st.text shows plain text, so user input is never rendered as HTML/markdown

user_text = st.chat_input("Ask about your spending, e.g. groceries in October")
if user_text:
    handle(user_text)
    st.rerun()

if st.session_state.messages:
    last = st.session_state.messages[-1]
    if last["role"] == "assistant":
        with st.expander("How the bot handled the last message"):
            st.json(last["trace"])
