from pathlib import Path
import streamlit as st
from config import CSS_PATH, DEMO_NOTICE


def clamp(value, low, high):
    return max(low, min(high, value))


def money(value, compact=False):
    value = float(value or 0)
    if compact:
        if abs(value) >= 1e7:
            return f"₹{value / 1e7:.2f} Cr"
        if abs(value) >= 1e5:
            return f"₹{value / 1e5:.2f} L"
    return f"₹{value:,.0f}"


def init_state():
    defaults = {"compare_ids": [], "selected_property_id": None}
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def inject_css():
    if Path(CSS_PATH).exists():
        st.markdown(f"<style>{Path(CSS_PATH).read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def page_header(eyebrow, title, subtitle):
    st.markdown(f'''<div class="page-heading"><div class="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{subtitle}</p></div>''', unsafe_allow_html=True)


def demo_note():
    st.info(DEMO_NOTICE, icon="ℹ️")


def property_card(row, key_prefix="property"):
    st.markdown(f'''<div class="property-card"><div class="property-top"><span class="property-type">{row['property_type']}</span><span class="property-bhk">{int(row['bhk'])} BHK</span></div><h3>{row['name']}</h3><p class="muted">{row['locality']}, {row['city']}</p><div class="property-price">{money(row['asking_price'], True)}</div><div class="property-meta">{int(row['area_sqft']):,} sq ft &nbsp;·&nbsp; {int(row['bathrooms'])} bath &nbsp;·&nbsp; {row['listing_type']}</div></div>''', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button("View details", key=f"{key_prefix}_view_{int(row['id'])}", use_container_width=True):
            st.session_state.selected_property_id = int(row['id'])
            st.switch_page("pages/3_Property_Details.py")
    with c2:
        pid = int(row['id'])
        selected = pid in st.session_state.compare_ids
        if st.button("✓ Added" if selected else "＋ Compare", key=f"{key_prefix}_cmp_{pid}", use_container_width=True, disabled=(not selected and len(st.session_state.compare_ids) >= 3)):
            if selected:
                st.session_state.compare_ids.remove(pid)
            else:
                st.session_state.compare_ids.append(pid)
            st.rerun()
