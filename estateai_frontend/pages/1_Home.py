import streamlit as st
import plotly.express as px
from mock_api import get_properties, summary_stats, featured
from utils.helpers import page_header, money, property_card, demo_note

st.markdown('''<div class="hero"><div class="eyebrow-light">SMART PROPERTY INTELLIGENCE</div><h1>Find the right property.<br>Understand its value.</h1><p>Explore homes across Karnataka, compare asking prices with transparent demo estimates, and discover properties that match your priorities.</p></div>''', unsafe_allow_html=True)
df = get_properties(); stats = summary_stats(df)
cols = st.columns(4)
for col, label, value in zip(cols, ["Properties listed", "Cities covered", "For sale", "For rent"], [stats['total'], stats['city_count'], stats['buy_count'], stats['rent_count']]):
    col.metric(label, f"{value:,}")
page_header("OVERVIEW", "Explore EstateAI", "A property discovery and illustrative valuation workspace for Karnataka.")
left, right = st.columns([1.35,1])
with left:
    st.subheader("Featured properties")
    picks = featured(df, 3)
    for _, row in picks.iterrows():
        property_card(row, "home")
with right:
    st.subheader("Listings by city")
    city_df = df.groupby("city", as_index=False).size().rename(columns={"size":"Listings"})
    fig = px.bar(city_df, x="city", y="Listings", color="city", text="Listings", template="plotly_white")
    fig.update_layout(showlegend=False, margin=dict(l=5,r=5,t=20,b=5), xaxis_title="", yaxis_title="Properties")
    st.plotly_chart(fig, use_container_width=True)
    st.subheader("Average asking price")
    buy = df[df.listing_type == "Buy"]
    st.metric("Across sale listings", money(buy.asking_price.mean(), True))
demo_note()
