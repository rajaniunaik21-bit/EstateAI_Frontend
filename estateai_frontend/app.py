"""EstateAI entry point. Run with:  streamlit run app.py

st.navigation registers the six pages in `pages/` and gives each a title and icon.
"""
import streamlit as st

st.set_page_config(page_title="EstateAI - AI Property Valuation", page_icon="🏠", layout="wide",
                   initial_sidebar_state="expanded")

from utils.helpers import init_state, inject_css  # noqa: E402

init_state()
inject_css()

pages = [
    st.Page("pages/1_Home.py", title="Home", icon=":material/home:", default=True),
    st.Page("pages/2_Property_Discovery.py", title="Property Discovery", icon=":material/map:"),
    st.Page("pages/3_Property_Details.py", title="Property Details", icon=":material/apartment:"),
    st.Page("pages/4_AI_Valuation.py", title="AI Valuation", icon=":material/insights:"),
    st.Page("pages/5_Property_Comparison.py", title="Property Comparison", icon=":material/compare_arrows:"),
    st.Page("pages/6_AI_Recommendations.py", title="AI Recommendations", icon=":material/auto_awesome:"),
]
nav = st.navigation(pages)

with st.sidebar:
    n = len(st.session_state.get("compare_ids", []))
    st.markdown(f"**Comparison tray:** {n}/3 selected")
    st.caption("Demonstration data only.")

nav.run()
