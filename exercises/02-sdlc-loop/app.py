"""Streamlit view. Keep it thin: load state, call poll.core, render."""

import pandas as pd
import streamlit as st

from poll import store
from poll.core import create_poll, results, total_votes, vote

st.set_page_config(page_title="Live Poll", page_icon="🗳️")
st.markdown("<style>h1, h3 { text-align: center !important; }</style>", unsafe_allow_html=True)
st.title("🗳️ Live Poll")

poll = store.load()

if poll is None:
    st.subheader("Create a poll")
    with st.form("create"):
        question = st.text_input("Question")
        options_text = st.text_area("Options, one per line")
        submitted = st.form_submit_button("Create poll")
    if submitted:
        try:
            store.save(create_poll(question, options_text.splitlines()))
        except ValueError as err:
            st.error(str(err))
        else:
            st.rerun()
    st.stop()

st.subheader(poll["question"])

with st.form("vote"):
    choice = st.radio("Your vote", poll["options"])
    if st.form_submit_button("Vote"):
        store.save(vote(poll, choice))
        st.rerun()

poll_results = results(poll)
chart_data = pd.DataFrame(
    [
        (r["option"], r["votes"], f"{r['percent']}%", "🏆" if r["leader"] else "")
        for r in poll_results
    ],
    columns=["Option", "Votes", "Label", "Trophy"],
)
x = {
    "field": "Option",
    "type": "nominal",
    "sort": [r["option"] for r in poll_results],
    "title": None,
}
y = {"field": "Votes", "type": "quantitative", "title": None, "axis": {"tickMinStep": 1}}
st.vega_lite_chart(
    chart_data,
    {
        "padding": {"top": 40},
        "layer": [
            {"mark": {"type": "bar"}, "encoding": {
                    "x": {**x, "axis": {"labelAngle": 0}},
                    "y": y,
                    "tooltip": [{"field": "Option"}, {"field": "Votes"}],
                },
            },
            {
                "mark": {
                    "type": "text",
                    "baseline": "bottom",
                    "dy": -4,
                    "fontSize": 14,
                    "color": "#3d9df3",
                },
                "encoding": {"x": x, "y": y, "text": {"field": "Label"}},
            },
            {
                "mark": {"type": "text", "baseline": "bottom", "dy": -24, "fontSize": 20},
                "encoding": {"x": x, "y": y, "text": {"field": "Trophy"}},
            },
        ],
    },
)
st.caption(f"{total_votes(poll)} votes so far")

if st.button("Reset poll"):
    store.clear()
    st.rerun()
