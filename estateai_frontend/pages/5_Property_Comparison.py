import streamlit as st
import pandas as pd
import plotly.express as px
from mock_api import get_properties, get_property, compare_to_asking
from utils.helpers import page_header, money, demo_note

page_header("SIDE-BY-SIDE ANALYSIS", "Compare properties", "Compare up to three listings across price, space, configuration and transit access.")
df=get_properties(); ids=st.session_state.compare_ids
if not ids:
    st.info("Your comparison tray is empty. Open Property Discovery and select Add to comparison on up to three listings.")
else:
    selected=[get_property(df,pid) for pid in ids]
    selected=[r for r in selected if r is not None]
    cols=st.columns(len(selected))
    for col,r in zip(cols,selected):
        with col:
            st.markdown(f"### {r['name']}"); st.caption(f"{r['locality']}, {r['city']}")
            st.metric("Asking price",money(r.asking_price,True))
            st.metric("Demo estimate",money(r.predicted_value,True))
            if st.button("Remove",key=f"remove_{int(r.id)}"):
                st.session_state.compare_ids.remove(int(r.id)); st.rerun()
    data=[]
    for r in selected:
        data.append({"Property":r['name'],"City":r.city,"Type":r.property_type,"BHK":int(r.bhk),"Area (sq ft)":int(r.area_sqft),"Bathrooms":int(r.bathrooms),"Asking price":money(r.asking_price),"Estimated value":money(r.predicted_value),"Transit distance (km)":r.metro_distance_km})
    st.subheader("Specification comparison")
    st.dataframe(pd.DataFrame(data),hide_index=True,use_container_width=True)
    chart=pd.DataFrame([{"Property":r['name'],"Asking price":r.asking_price,"Demo estimate":r.predicted_value} for r in selected]).melt("Property",var_name="Metric",value_name="Price")
    st.subheader("Asking price vs. demo estimate")
    fig=px.bar(chart,x="Property",y="Price",color="Metric",barmode="group",template="plotly_white")
    fig.update_layout(yaxis_tickprefix="₹",margin=dict(l=5,r=5,t=20,b=5))
    st.plotly_chart(fig,use_container_width=True)
    if st.button("Clear comparison"):
        st.session_state.compare_ids=[]; st.rerun()
demo_note()
