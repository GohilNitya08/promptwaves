import streamlit as st

from agents import run_full_analysis
from data import load_feed


st.set_page_config(page_title="PromptWaves Signal Desk", page_icon="📡", layout="wide")
st.title("📡 PromptWaves Signal Desk")
st.caption("Education only • Paper trading only • Not investment advice")


def load_current_feed(ticker):
    with st.spinner("Loading market feed..."):
        st.session_state.feed = load_feed(ticker)
    st.session_state.analysis = None


if "feed" not in st.session_state:
    st.session_state.feed = load_feed("RELIANCE.NS")
if "analysis" not in st.session_state:
    st.session_state.analysis = None
if "previous_analysis" not in st.session_state:
    st.session_state.previous_analysis = None


controls = st.columns([2, 1, 1])
with controls[0]:
    ticker = st.text_input("NSE ticker", "RELIANCE.NS")
with controls[1]:
    if st.button("Reload live data", use_container_width=True):
        load_current_feed(ticker)
with controls[2]:
    if st.button("Run analysis", type="primary", use_container_width=True):
        st.session_state.previous_analysis = st.session_state.analysis
        with st.spinner("Running three analyst roles and judge..."):
            st.session_state.analysis = run_full_analysis(st.session_state.feed)


with st.expander("Add a judge feed item", expanded=False):
    with st.form("add_feed_item"):
        text = st.text_area("Paste a news item, rumour, or shock input")
        submitted = st.form_submit_button("Add item and rerun")
        if submitted and text.strip():
            next_id = len(st.session_state.feed) + 1
            st.session_state.feed.append({
                "id": f"D{next_id}",
                "origin": "user_added",
                "source": "manual judge input",
                "url": "",
                "text": text.strip(),
            })
            st.session_state.previous_analysis = st.session_state.analysis
            st.session_state.analysis = run_full_analysis(st.session_state.feed)


st.subheader("Evidence feed")
for document in st.session_state.feed:
    origin = document.get("origin", "unknown")
    flag = " ⚠️ untrusted" if origin in {"news", "user_added"} else ""
    source = document.get("source") or "source unavailable"
    url = document.get("url")
    label = f"[{document.get('id', '?')}] {origin}{flag} — {source}"
    if url:
        st.markdown(f"**{label}**  \n[{document.get('text', '')}]({url})")
    else:
        st.markdown(f"**{label}**  \n{document.get('text', '')}")


analysis = st.session_state.analysis
if not analysis:
    st.info("Click **Run analysis** to generate the three views, judge forecast, and paper portfolio.")
else:
    if analysis.get("error"):
        st.error(analysis["error"])
    else:
        st.divider()
        st.subheader("Analyst debate")
        role_columns = st.columns(3)
        for column, role in zip(role_columns, analysis["roles"]):
            with column:
                st.markdown(f"**{role['name']}**")
                st.caption(f"Stance: {role['stance']}")
                for claim in role["claims"]:
                    trust = " ⚠️" if claim.get("trust") == "untrusted" else ""
                    citations = ", ".join(claim.get("cites", []))
                    st.markdown(f"- {claim['text']} `{citations}`{trust}")
                if not role["claims"]:
                    st.caption("No verified claims from this view.")

        judge = analysis["judge"]
        st.subheader("Judge forecast")
        metrics = st.columns(3)
        metrics[0].metric("Direction", judge.get("direction", "uncertain").title())
        metrics[1].metric("Probability", f"{judge.get('probability', 0.5):.0%}")
        metrics[2].metric("Horizon", judge.get("horizon", "demo"))
        st.caption(judge.get("method", ""))
        for reason in judge.get("reasons", []):
            st.markdown(f"- {reason['text']} `{', '.join(reason.get('cites', []))}`")

        portfolio = analysis["portfolio"]
        st.subheader("Paper portfolio")
        portfolio_cols = st.columns(4)
        portfolio_cols[0].metric("Action", portfolio.get("action", "paper watch").title())
        portfolio_cols[1].metric("Position", f"{portfolio.get('position_weight', 0):.0%}")
        portfolio_cols[2].metric("Cash", f"{portfolio.get('cash_weight', 1):.0%}")
        portfolio_cols[3].metric("Stress loss", f"{portfolio.get('stress_test', {}).get('estimated_portfolio_loss', 0):.1%}")
        st.caption(
            "Limits: position cap {position:.0%}, sector cap {sector:.0%}, cash buffer {cash:.0%}, "
            "stress drawdown limit {drawdown:.0%}.".format(
                position=portfolio["limits"]["position_cap"],
                sector=portfolio["limits"]["sector_cap"],
                cash=portfolio["limits"]["cash_buffer"],
                drawdown=portfolio["limits"]["stress_drawdown_limit"],
            )
        )
        st.info(portfolio.get("disclosure", "Paper trading only."))

        if analysis.get("ignored"):
            st.subheader("Quarantined items")
            for item in analysis["ignored"]:
                st.warning(f"[{item['id']}] {item['reason']}.")
        st.caption(f"{analysis.get('dropped', 0)} claim(s) dropped because their citations were missing or invalid.")

        previous = st.session_state.previous_analysis
        if previous and previous.get("judge"):
            old = previous["judge"]
            st.subheader("What changed after rerun")
            st.write(
                f"Direction: {old.get('direction', 'uncertain')} → {judge.get('direction', 'uncertain')}  |  "
                f"Probability: {old.get('probability', 0.5):.0%} → {judge.get('probability', 0.5):.0%}"
            )
