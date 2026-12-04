import streamlit as st
from config import CITY_CODES, PROPERTY_TYPES, BHK_OPTIONS, PARKING_OPTIONS, LOCALITY_PROFILE
from mock_api import estimate_value
from utils.helpers import page_header, money, demo_note

page_header("VALUATION STUDIO", "AI property valuation", "Enter property characteristics to calculate an illustrative market estimate.")
with st.form("valuation_form"):
    c1,c2,c3=st.columns(3)
    city=c1.selectbox("City",list(CITY_CODES))
    locality=c2.selectbox("Locality",list(LOCALITY_PROFILE[city]))
    ptype=c3.selectbox("Property type",PROPERTY_TYPES)
    c1,c2,c3=st.columns(3)
    bhk=c1.selectbox("BHK",BHK_OPTIONS,index=1)
    area=c2.number_input("Built-up area (sq ft)",min_value=200,max_value=10000,value=1200,step=50)
    baths=c3.number_input("Bathrooms",min_value=1,max_value=10,value=2)
    c1,c2,c3=st.columns(3)
    age=c1.number_input("Property age (years)",min_value=0,max_value=100,value=5)
    floor=c2.number_input("Floor number",min_value=0,max_value=100,value=2)
    parking=c3.selectbox("Parking",PARKING_OPTIONS,index=2)
    submitted=st.form_submit_button("Estimate property value",type="primary",use_container_width=True)
if submitted:
    features={"city":city,"locality":locality,"property_type":ptype,"bhk":bhk,"area_sqft":area,"bathrooms":baths,"age_years":age,"floor":floor,"parking":parking}
    result=estimate_value(features)
    st.divider(); st.subheader("Valuation result")
    a,b,c=st.columns(3)
    a.metric("Estimated property value",money(result['predicted_value'],True))
    b.metric("Estimated price / sq ft",money(result['price_per_sqft']))
    c.metric("Illustrative range",f"{money(result['low'],True)} – {money(result['high'],True)}")
    st.caption(f"Model: {result['model_name']}")
    st.subheader("What influenced the estimate?")
    for line in result['explanation']: st.write("• "+line)
    st.caption("The range is a simple ±7% demonstration interval, not a statistical confidence interval.")
demo_note()
