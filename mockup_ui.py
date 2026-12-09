"""UI-Mock-up für die Case Study I: Geräte-Verwaltung an einer Hochschule.

Das Mock-up zeigt nur die Struktur der App (alle vier Use Cases).
Es gibt noch keine Business-Logik und keine Datenbank: alle Daten sind
Platzhalterwerte im st.session_state.
"""

from datetime import date, timedelta

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Geräte-Verwaltung", page_icon="🛠️", layout="wide")


# ---------------------------------------------------------------------------
# Platzhalter-Daten (statt Datenbank)
# ---------------------------------------------------------------------------
if "users" not in st.session_state:
    st.session_state.users = [
        {"id": "max.mustermann@mci.edu", "name": "Max Mustermann"},
        {"id": "erika.musterfrau@mci.edu", "name": "Erika Musterfrau"},
    ]

if "devices" not in st.session_state:
    st.session_state.devices = [
        {
            "id": 1001,
            "name": "Laser-Cutter",
            "responsible_person": "max.mustermann@mci.edu",
            "end_of_life": date(2030, 12, 31),
            "first_maintenance": date(2026, 1, 15),
            "next_maintenance": date(2027, 1, 15),
            "maintenance_interval": 90,
            "maintenance_cost": 250.0,
        },
        {
            "id": 1002,
            "name": "3D-Drucker",
            "responsible_person": "erika.musterfrau@mci.edu",
            "end_of_life": date(2029, 6, 30),
            "first_maintenance": date(2026, 3, 1),
            "next_maintenance": date(2027, 3, 1),
            "maintenance_interval": 180,
            "maintenance_cost": 120.0,
        },
    ]

if "reservations" not in st.session_state:
    st.session_state.reservations = [
        {
            "device": "Laser-Cutter",
            "user": "erika.musterfrau@mci.edu",
            "start": date(2026, 12, 14),
            "end": date(2026, 12, 15),
        },
        {
            "device": "3D-Drucker",
            "user": "max.mustermann@mci.edu",
            "start": date(2026, 12, 16),
            "end": date(2026, 12, 18),
        },
    ]

if "current_device" not in st.session_state:
    st.session_state.current_device = "Laser-Cutter"


def user_ids():
    return [u["id"] for u in st.session_state.users]


def device_names():
    return [d["name"] for d in st.session_state.devices]


# ---------------------------------------------------------------------------
# Use Case 1: Nutzer-Verwaltung
# ---------------------------------------------------------------------------
def page_users():
    st.header("👤 Nutzer-Verwaltung")

    tab_list, tab_new = st.tabs(["Nutzer anzeigen", "Neuen Nutzer anlegen"])

    with tab_list:
        st.dataframe(
            pd.DataFrame(st.session_state.users).rename(
                columns={"id": "E-Mail (ID)", "name": "Name"}
            ),
            hide_index=True,
            width="stretch",
        )

    with tab_new:
        with st.form("form_new_user"):
            st.text_input("Name", placeholder="Vorname Nachname")
            st.text_input("E-Mail-Adresse (ID)", placeholder="name@mci.edu")
            submitted = st.form_submit_button("Nutzer speichern")
        if submitted:
            st.info("Mock-up: Der Nutzer würde jetzt in der Datenbank gespeichert.")


# ---------------------------------------------------------------------------
# Use Case 2: Geräte-Verwaltung
# ---------------------------------------------------------------------------
def page_devices():
    st.header("🛠️ Geräte-Verwaltung")

    tab_list, tab_edit, tab_new = st.tabs(
        ["Geräte anzeigen", "Gerät ändern", "Neues Gerät anlegen"]
    )

    with tab_list:
        st.dataframe(
            pd.DataFrame(st.session_state.devices).rename(
                columns={
                    "id": "Inventarnummer",
                    "name": "Name",
                    "responsible_person": "Verantwortlich",
                    "end_of_life": "End of Life",
                    "first_maintenance": "Erste Wartung",
                    "next_maintenance": "Nächste Wartung",
                    "maintenance_interval": "Intervall (Tage)",
                    "maintenance_cost": "Kosten/Wartung (€)",
                }
            ),
            hide_index=True,
            width="stretch",
        )

    with tab_edit:
        st.selectbox("Gerät auswählen", device_names(), key="current_device")
        device = next(
            d for d in st.session_state.devices
            if d["name"] == st.session_state.current_device
        )
        device_form("form_edit_device", device)

    with tab_new:
        device_form("form_new_device", None)


def device_form(form_key, device):
    """Formular zum Anlegen (device=None) oder Ändern eines Geräts."""
    d = device or {}
    with st.form(form_key):
        col1, col2 = st.columns(2)
        with col1:
            st.number_input(
                "Inventarnummer (ID)",
                min_value=0,
                step=1,
                value=d.get("id", 0),
                disabled=device is not None,
            )
            st.text_input("Name", value=d.get("name", ""))
            users = user_ids()
            st.selectbox(
                "Verantwortliche Person",
                users,
                index=users.index(d["responsible_person"]) if device else 0,
            )
            st.date_input("End of Life", value=d.get("end_of_life", date.today()))
        with col2:
            st.date_input(
                "Erste Wartung", value=d.get("first_maintenance", date.today())
            )
            st.date_input(
                "Nächste Wartung", value=d.get("next_maintenance", date.today())
            )
            st.number_input(
                "Wartungsintervall (Tage)",
                min_value=1,
                step=1,
                value=d.get("maintenance_interval", 90),
            )
            st.number_input(
                "Wartungskosten pro Wartung (€)",
                min_value=0.0,
                step=10.0,
                value=d.get("maintenance_cost", 0.0),
            )
        submitted = st.form_submit_button("Gerät speichern")
    if submitted:
        st.info("Mock-up: Das Gerät würde jetzt in der Datenbank gespeichert.")


# ---------------------------------------------------------------------------
# Use Case 3: Reservierungs-System
# ---------------------------------------------------------------------------
def page_reservations():
    st.header("📅 Reservierungs-System")

    st.selectbox("Gerät auswählen", device_names(), key="current_device")

    reservations = [
        r for r in st.session_state.reservations
        if r["device"] == st.session_state.current_device
    ]

    tab_list, tab_new, tab_remove = st.tabs(
        ["Reservierungen (Warteschlange)", "Reservierung anlegen", "Reservierung entfernen"]
    )

    with tab_list:
        if reservations:
            st.dataframe(
                pd.DataFrame(reservations).rename(
                    columns={"device": "Gerät", "user": "Nutzer", "start": "Von", "end": "Bis"}
                ),
                hide_index=True,
                width="stretch",
            )
        else:
            st.write("Keine Reservierungen für dieses Gerät.")

    with tab_new:
        with st.form("form_new_reservation"):
            st.selectbox("Nutzer", user_ids())
            col1, col2 = st.columns(2)
            with col1:
                st.date_input("Von", value=date.today())
            with col2:
                st.date_input("Bis", value=date.today() + timedelta(days=1))
            submitted = st.form_submit_button("Reservierung speichern")
        if submitted:
            st.info(
                "Mock-up: Die Reservierung würde gegen bestehende Reservierungen "
                "geprüft und gespeichert."
            )

    with tab_remove:
        options = [f"{r['user']}: {r['start']} bis {r['end']}" for r in reservations]
        with st.form("form_remove_reservation"):
            st.selectbox("Reservierung auswählen", options or ["-"])
            submitted = st.form_submit_button("Reservierung entfernen")
        if submitted:
            st.info("Mock-up: Die Reservierung würde jetzt entfernt.")


# ---------------------------------------------------------------------------
# Use Case 4: Wartungs-Management
# ---------------------------------------------------------------------------
def page_maintenance():
    st.header("🔧 Wartungs-Management")

    st.subheader("Nächste Wartungstermine")
    schedule = pd.DataFrame(
        [
            {
                "Inventarnummer": d["id"],
                "Gerät": d["name"],
                "Nächste Wartung": d["next_maintenance"],
                "Kosten (€)": d["maintenance_cost"],
            }
            for d in st.session_state.devices
        ]
    ).sort_values("Nächste Wartung")
    st.dataframe(schedule, hide_index=True, width="stretch")

    st.subheader("Wartungskosten pro Quartal")
    # Platzhalterwerte, später von der Business-Logik berechnet
    costs = pd.DataFrame(
        {"Quartal": ["Q1 2027", "Q2 2027", "Q3 2027", "Q4 2027"],
         "Kosten (€)": [370.0, 250.0, 370.0, 250.0]}
    )
    col1, col2 = st.columns([1, 2])
    with col1:
        st.dataframe(costs, hide_index=True, width="stretch")
        st.metric("Summe 2027", f"{costs['Kosten (€)'].sum():,.2f} €")
    with col2:
        st.bar_chart(costs, x="Quartal", y="Kosten (€)")


# ---------------------------------------------------------------------------
# Navigation
# ---------------------------------------------------------------------------
PAGES = {
    "Nutzer-Verwaltung": page_users,
    "Geräte-Verwaltung": page_devices,
    "Reservierungs-System": page_reservations,
    "Wartungs-Management": page_maintenance,
}

st.sidebar.title("Geräte-Verwaltung")
st.sidebar.caption("Hochschule – Administrator")
selection = st.sidebar.radio("Bereich auswählen", list(PAGES.keys()))

st.title("Geräte-Verwaltung an einer Hochschule")
st.caption("UI-Mock-up – Platzhalterdaten, keine Datenbank angebunden")

PAGES[selection]()
