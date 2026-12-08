import streamlit as st

st.set_page_config(page_title="Gerätemanagement", layout="wide")

if "current_device" not in st.session_state:
    st.session_state.current_device = "Gerät_A"

st.title("Gerätemanagement")
st.write("Mock-up: Gerät auswählen und Wartungsdaten ansehen")

st.selectbox(
    "Gerät auswählen",
    ["Gerät_A", "Gerät_B"],
    key="current_device"
)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Geräteinformationen")
    st.write(f"Ausgewähltes Gerät: {st.session_state.current_device}")
    st.write("Status: Betriebsbereit")
    st.write("Standort: Werkstatt")

with col2:
    st.subheader("Wartungskosten")
    st.number_input(
        "Kosten in Euro",
        min_value=0,
        value=120,
        step=10
    )

tab1, tab2 = st.tabs(["Übersicht", "Details"])

with tab1:
    st.write("Platzhalter: Geräteübersicht")

with tab2:
    st.write("Platzhalter: weitere Geräteinformationen")