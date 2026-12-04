import streamlit as st
from mock_api import get_properties, get_property, compare_to_asking
from utils.helpers import page_header, money, demo_note

page_header("PROPERTY PROFILE", "Property details", "Review the listing specifications, asking price and illustrative estimate.")
df = get_properties()
ids = df.id.astype(int).tolist()
current = st.session_state.get("selected_property_id")
if current not in ids: current = ids[0]
idx = ids.index(current)
chosen = st.selectbox("Select a property", ids, index=idx, format_func=lambda pid: f"{df.loc[df.id==pid,'name'].iloc[0]} — {df.loc[df.id==pid,'locality'].iloc[0]}, {df.loc[df.id==pid,'city'].iloc[0]}")
st.session_state.selected_property_id = int(chosen)
r = get_property(df, int(chosen)); verdict = compare_to_asking(r.asking_price, r.predicted_value)
st.markdown(f"## {r['name']}")
st.caption(f"{r['locality']}, {r['city']} · {r['property_type']} · {r['listing_type']}")
a,b,c = st.columns(3)
a.metric("Asking price", money(r.asking_price, True)); b.metric("Demo estimated value", money(r.predicted_value, True)); c.metric("Price / sq ft", money(r.price_per_sqft))
st.success(f"{verdict['verdict']} ({verdict['pct']:+.1f}% vs. demo estimate)")
st.subheader("Property specifications")
items = [("Configuration",f"{int(r.bhk)} BHK"),("Bathrooms",int(r.bathrooms)),("Built-up area",f"{int(r.area_sqft):,} sq ft"),("Property age",f"{int(r.age_years)} years"),("Floor",f"{int(r.floor)} of {int(r.total_floors)}"),("Parking",r.parking),("Furnishing",r.furnishing),("Nearest transit",r.nearest_station or "Not available"),("Transit distance",f"{r.metro_distance_km:.2f} km" if r.metro_distance_km else "Not available")]
for start in range(0,len(items),3):
    cols=st.columns(3)
    for col,(label,value) in zip(cols,items[start:start+3]): col.markdown(f"**{label}**\n\n{value}")
st.subheader("Amenities")
st.write(" · ".join(r.amenity_list))
st.subheader("About this listing")
st.write(r.description)
if st.button("Add to comparison", type="primary", disabled=(int(r.id) in st.session_state.compare_ids or len(st.session_state.compare_ids)>=3)):
    st.session_state.compare_ids.append(int(r.id)); st.success("Added to comparison tray.")
demo_note()
