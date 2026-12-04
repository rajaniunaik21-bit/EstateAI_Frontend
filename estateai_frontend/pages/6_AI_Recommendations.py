import streamlit as st
from mock_api import get_properties, recommend
from config import CITY_CODES, PROPERTY_TYPES
from utils.helpers import page_header, money, property_card, demo_note

page_header("PERSONALISED DISCOVERY", "AI recommendations", "Set your requirements to rank matching demonstration listings.")
df=get_properties()
with st.form("recommendations"):
    a,b,c=st.columns(3)
    listing=a.selectbox("I want to",["Buy","Rent"])
    city=b.selectbox("Preferred city",["Any"]+list(CITY_CODES))
    budget=c.number_input("Maximum budget (₹)",min_value=100000,value=8000000,step=500000)
    a,b,c=st.columns(3)
    bhk=a.selectbox("BHK preference",["Any",1,2,3,4,5])
    ptype=b.selectbox("Property type",["Any"]+PROPERTY_TYPES)
    max_transit=c.selectbox("Maximum transit distance",["Any",2.0,5.0,10.0])
    locality=st.selectbox("Preferred locality",["Any"]+sorted(df.locality.unique().tolist()))
    submit=st.form_submit_button("Find recommended properties",type="primary",use_container_width=True)
if submit:
    prefs={"listing_type":listing,"city":city,"budget":budget,"bhk":bhk,"property_type":ptype,"locality":locality,"max_transit_km":None if max_transit=="Any" else max_transit}
    result=recommend(df,prefs,top_n=5)
    if result.empty: st.warning("No suitable listings found. Increase your budget or broaden your preferences.")
    else:
        st.success(f"Found {len(result)} recommended properties.")
        for _,r in result.iterrows():
            with st.container(border=True):
                st.markdown(f"### {r['name']} · {r['reco_score']:.1f}/100")
                st.caption(f"{r['locality']}, {r['city']} · {r['property_type']} · {int(r['bhk'])} BHK")
                st.markdown(f"**Asking price:** {money(r['asking_price'],True)}  ·  **Demo estimate:** {money(r['predicted_value'],True)}")
                st.write("**Why it matches:** "+("; ".join(r['reasons']) if r['reasons'] else "General preference match"))
                x,y=st.columns(2)
                with x:
                    if st.button("View details",key=f"reco_view_{int(r.id)}"):
                        st.session_state.selected_property_id=int(r.id); st.switch_page("pages/3_Property_Details.py")
                with y:
                    if st.button("Add to compare",key=f"reco_cmp_{int(r.id)}",disabled=int(r.id) in st.session_state.compare_ids or len(st.session_state.compare_ids)>=3):
                        st.session_state.compare_ids.append(int(r.id)); st.rerun()
demo_note()
