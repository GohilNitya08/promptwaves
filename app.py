import streamlit as st
from data import load_feed

st.title("PromptWaves Signal Desk")
st.caption("Education only, not investment advice. Paper trading only.")

ticker = st.text_input("NSE ticker", "RELIANCE.NS")
if "feed" not in st.session_state or st.button("Reload live data"):
    st.session_state.feed = load_feed(ticker)

with st.form("add"):
    txt = st.text_area("Add an item to the feed (judge input)")
    if st.form_submit_button("Add") and txt.strip():
        n = len(st.session_state.feed) + 1
        st.session_state.feed.append({
            "id": f"D{n}",
            "origin": "user_added",
            "source": "manual entry",
            "url": "",
            "text": txt.strip(),
        })

for d in st.session_state.feed:
    st.markdown(f"**[{d['id']}] {d['origin']}**: {d['text']}")
