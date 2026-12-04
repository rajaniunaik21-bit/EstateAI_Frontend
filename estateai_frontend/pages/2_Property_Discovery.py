import streamlit as st
import folium
from streamlit_folium import st_folium
from mock_api import get_properties, apply_filters, cities, localities
from config import PROPERTY_TYPES
from utils.helpers import page_header, property_card, demo_note

page_header("PROPERTY SEARCH", "Discover properties", "Filter demonstration listings by location, budget, configuration and connectivity.")
df = get_properties()
with st.sidebar:
    st.subheader("Search filters")
    listing = st.radio("Listing type", ["Buy", "Rent"], horizontal=True)
    query = st.text_input("Search", placeholder="Property, locality or city")
    city = st.selectbox("City", ["All"] + cities(df))
    locs = ["All"] + localities(df, None if city == "All" else city)
    locality = st.selectbox("Locality", locs)
    max_price = float(df[df.listing_type == listing].asking_price.max())
    low, high = st.slider("Budget range (₹)", 0.0, max_price, (0.0, max_price), step=100000.0, format="₹%.0f")
    bhk = st.multiselect("BHK", [1,2,3,4,5])
    ptypes = st.multiselect("Property type", PROPERTY_TYPES)
    max_area = int(df.area_sqft.max())
    amin, amax = st.slider("Area (sq ft)", 0, max_area, (0,max_area), step=50)
    transit = st.selectbox("Maximum distance to transit", ["Any", "2 km", "5 km", "10 km"])
    sort = st.selectbox("Sort by", ["Best value (biggest discount to estimate)", "Asking price: low to high", "Asking price: high to low", "Estimated value: low to high", "Estimated value: high to low", "Nearest metro / transit"])
filters = {"listing_type":listing,"query":query,"city":city,"locality":locality,"budget_min":low,"budget_max":high,"bhk":bhk,"property_type":ptypes,"area_min":amin,"area_max":amax,"max_transit_km":None if transit=="Any" else float(transit.split()[0]),"sort_by":sort}
result = apply_filters(df, filters)
st.caption(f"{len(result)} matching properties")
if result.empty:
    st.warning("No listings match these filters. Try increasing the budget or clearing a filter.")
else:
    tab1, tab2 = st.tabs(["Property cards", "Map view"])
    with tab1:
        for start in range(0, len(result), 3):
            cols = st.columns(3)
            for col, (_, row) in zip(cols, result.iloc[start:start+3].iterrows()):
                with col: property_card(row, "discovery")
    with tab2:
        m = folium.Map(location=[result.lat.mean(), result.lng.mean()], zoom_start=11, control_scale=True)
        for _, r in result.iterrows():
            folium.Marker([r.lat,r.lng], tooltip=r['name'], popup=f"{r['name']}<br>{r['locality']}, {r['city']}<br>₹{r['asking_price']:,.0f}").add_to(m)
        st_folium(m, use_container_width=True, height=520, key="discovery_map")
demo_note()
