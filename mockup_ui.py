import streamlit as st

st.set_page_config(page_title="Gerätemanagement", layout="wide")

if "current_device" not in st.session_state:
    st.session_state.current_device = "Gerät_A"

st.title("Gerätemanagement")
st.write("Mock-up: Gerät auswählen und Wartungsdaten ansehen")

