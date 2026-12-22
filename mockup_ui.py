"""Streamlit-Oberfläche für die Geräte-Verwaltung."""

from datetime import date, timedelta

import pandas as pd
import streamlit as st

from devices import Device
from maintenance_service import MaintenanceService
from reservation_service import ReservationService
from reservations import Reservation
from users import User


st.set_page_config(
    page_title="Geräte-Verwaltung",
    page_icon="🛠️",
    layout="wide",
)


def _users_by_id():
    """Lädt alle Nutzer und ordnet sie nach ihrer E-Mail-Adresse."""
    return {user.id: user for user in User.find_all()}


def _device_label(device):
    return f"{device.id} – {device.name}"


def _format_reservations(reservations):
    """Erstellt eine Tabelle für bestätigte und wartende Reservierungen."""
    users = _users_by_id()
    rows = []

    for reservation in reservations:
        user = users.get(reservation.user_id)

        rows.append(
            {
                "Nutzer": user.name if user else reservation.user_id,
                "E-Mail": reservation.user_id,
                "Von": reservation.start_date,
                "Bis (exklusiv)": reservation.end_date,
                "Status": reservation.status,
                "ID": reservation.id,
            }
        )

    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Use Case 1: Nutzer-Verwaltung
# ---------------------------------------------------------------------------

def page_users():
    st.header("👤 Nutzer-Verwaltung")

    tab_list, tab_new = st.tabs(
        ["Nutzer anzeigen", "Neuen Nutzer anlegen"]
    )

    with tab_list:
        users = User.find_all()

        if users:
            user_table = pd.DataFrame(
                [
                    {"E-Mail (ID)": user.id, "Name": user.name}
                    for user in users
                ]
            )
            st.dataframe(
                user_table,
                hide_index=True,
                width="stretch",
            )
        else:
            st.info("Noch keine Nutzer angelegt.")

    with tab_new:
        with st.form("form_new_user", clear_on_submit=True):
            name = st.text_input(
                "Name",
                placeholder="Vorname Nachname",
            )
            user_id = st.text_input(
                "E-Mail-Adresse (ID)",
                placeholder="name@mci.edu",
            )
            submitted = st.form_submit_button("Nutzer speichern")

        if submitted:
            try:
                normalized_id = user_id.strip().lower()

                if User.exists(normalized_id):
                    raise ValueError(
                        "Diese E-Mail-Adresse ist bereits angelegt."
                    )

                User(user_id, name).store_data()
                st.success("Nutzer wurde gespeichert.")

            except ValueError as error:
                st.error(str(error))


# ---------------------------------------------------------------------------
# Formular zum Anlegen und Ändern eines Geräts
# ---------------------------------------------------------------------------

def device_form(form_key, device=None):
    users = User.find_all()

    if not users:
        st.warning(
            "Lege zuerst einen Nutzer an. "
            "Er wird als verantwortliche Person ausgewählt."
        )
        return

    user_ids = [user.id for user in users]

    if device and device.responsible_person_id in user_ids:
        selected_index = user_ids.index(device.responsible_person_id)
    else:
        selected_index = 0

    with st.form(form_key):
        left, right = st.columns(2)

        with left:
            device_id = st.number_input(
                "Inventarnummer (ID)",
                min_value=1,
                step=1,
                value=device.id if device else 1001,
                disabled=device is not None,
                key=f"{form_key}_device_id",
            )

            name = st.text_input(
                "Name",
                value=device.name if device else "",
                key=f"{form_key}_name",
            )

            responsible_person_id = st.selectbox(
                "Verantwortliche Person",
                user_ids,
                index=selected_index,
                format_func=lambda value: next(
                    user.name for user in users if user.id == value
                ),
                key=f"{form_key}_responsible",
            )

            end_of_life = st.date_input(
                "End of Life",
                value=(
                    device.end_of_life
                    if device
                    else date.today() + timedelta(days=365 * 5)
                ),
                key=f"{form_key}_end_of_life",
            )

        with right:
            first_maintenance = st.date_input(
                "Erste Wartung",
                value=(
                    device.first_maintenance
                    if device
                    else date.today()
                ),
                key=f"{form_key}_first_maintenance",
            )

            maintenance_interval = st.number_input(
                "Wartungsintervall (Tage)",
                min_value=1,
                step=1,
                value=(
                    device.maintenance_interval
                    if device
                    else 90
                ),
                key=f"{form_key}_interval",
            )

            if device:
                default_next = device.next_maintenance
            else:
                default_next = MaintenanceService.calculate_next(
                    first_maintenance,
                    int(maintenance_interval),
                    date.today(),
                )

            next_maintenance = st.date_input(
                "Nächste Wartung",
                value=default_next,
                key=f"{form_key}_next_maintenance",
            )

            maintenance_cost = st.number_input(
                "Wartungskosten pro Wartung (€)",
                min_value=0.0,
                step=10.0,
                value=(
                    device.maintenance_cost
                    if device
                    else 0.0
                ),
                key=f"{form_key}_cost",
            )

        submitted = st.form_submit_button("Gerät speichern")

    if submitted:
        try:
            if not User.exists(responsible_person_id):
                raise ValueError(
                    "Die verantwortliche Person existiert nicht."
                )

            if device is None:
                if Device.exists(int(device_id)):
                    raise ValueError(
                        "Diese Inventarnummer ist bereits vergeben."
                    )

                new_device = Device(
                    device_id=int(device_id),
                    name=name,
                    responsible_person_id=responsible_person_id,
                    end_of_life=end_of_life,
                    first_maintenance=first_maintenance,
                    next_maintenance=next_maintenance,
                    maintenance_interval=int(maintenance_interval),
                    maintenance_cost=maintenance_cost,
                )
                new_device.store_data()
            else:
                device.update(
                    name=name,
                    responsible_person_id=responsible_person_id,
                    end_of_life=end_of_life,
                    first_maintenance=first_maintenance,
                    next_maintenance=next_maintenance,
                    maintenance_interval=int(maintenance_interval),
                    maintenance_cost=maintenance_cost,
                )

            st.success("Gerät wurde gespeichert.")

        except ValueError as error:
            st.error(str(error))


# ---------------------------------------------------------------------------
# Use Case 2: Geräte-Verwaltung
# ---------------------------------------------------------------------------

def page_devices():
    st.header("🛠️ Geräte-Verwaltung")

    tab_list, tab_edit, tab_new = st.tabs(
        [
            "Geräte anzeigen",
            "Gerät ändern",
            "Neues Gerät anlegen",
        ]
    )

    with tab_list:
        devices = Device.find_all()

        if devices:
            users = _users_by_id()
            rows = []

            for device in devices:
                responsible = users.get(device.responsible_person_id)

                rows.append(
                    {
                        "Inventarnummer": device.id,
                        "Name": device.name,
                        "Verantwortlich": (
                            responsible.name
                            if responsible
                            else device.responsible_person_id
                        ),
                        "End of Life": device.end_of_life,
                        "Erste Wartung": device.first_maintenance,
                        "Nächste Wartung": device.next_maintenance,
                        "Intervall (Tage)": device.maintenance_interval,
                        "Kosten/Wartung (€)": device.maintenance_cost,
                    }
                )

            st.dataframe(
                pd.DataFrame(rows),
                hide_index=True,
                width="stretch",
            )
        else:
            st.info("Noch keine Geräte angelegt.")

    with tab_edit:
        devices = Device.find_all()

        if devices:
            selected_id = st.selectbox(
                "Gerät auswählen",
                [device.id for device in devices],
                format_func=lambda value: _device_label(
                    next(device for device in devices if device.id == value)
                ),
                key="edit_device_id",
            )

            selected_device = Device.find_by_id(selected_id)
            device_form("form_edit_device", selected_device)
        else:
            st.info("Zum Ändern muss zuerst ein Gerät angelegt werden.")

    with tab_new:
        device_form("form_new_device")


# ---------------------------------------------------------------------------
# Use Case 3: Reservierungs-System
# ---------------------------------------------------------------------------

def page_reservations():
    st.header("📅 Reservierungs-System")

    devices = Device.find_all()
    users = User.find_all()

    if not devices:
        st.info("Lege zuerst ein Gerät an.")
        return

    selected_id = st.selectbox(
        "Gerät auswählen",
        [device.id for device in devices],
        format_func=lambda value: _device_label(
            next(device for device in devices if device.id == value)
        ),
        key="reservation_device_id",
    )

    confirmed = ReservationService.reservations_for_device(selected_id)
    waiting = ReservationService.queue_for_device(selected_id)

    tab_list, tab_queue, tab_new, tab_remove = st.tabs(
        [
            "Reservierungen",
            "Warteschlange (FIFO)",
            "Reservierung anlegen",
            "Reservierung entfernen",
        ]
    )

    with tab_list:
        if confirmed:
            st.dataframe(
                _format_reservations(confirmed),
                hide_index=True,
                width="stretch",
            )
        else:
            st.info("Für dieses Gerät gibt es keine Reservierungen.")

    with tab_queue:
        st.caption(
            "Die älteste Anfrage steht zuerst. Wenn ihr Zeitraum frei wird, "
            "kann sie aus der Warteschlange übernommen werden."
        )

        if waiting:
            queue_table = _format_reservations(waiting).drop(
                columns=["ID"]
            )
            queue_table.insert(
                0,
                "Position",
                range(1, len(waiting) + 1),
            )
            st.dataframe(
                queue_table,
                hide_index=True,
                width="stretch",
            )
        else:
            st.info("Die Warteschlange ist leer.")

        if users:
            with st.form(
                "form_enqueue_reservation",
                clear_on_submit=True,
            ):
                user_id = st.selectbox(
                    "Nutzer für die Warteschlange",
                    [user.id for user in users],
                    format_func=lambda value: next(
                        user.name for user in users if user.id == value
                    ),
                )

                left, right = st.columns(2)

                with left:
                    start_date = st.date_input(
                        "Gewünschter Beginn",
                        value=date.today(),
                    )

                with right:
                    end_date = st.date_input(
                        "Gewünschtes Ende (exklusiv)",
                        value=date.today() + timedelta(days=1),
                    )

                submitted = st.form_submit_button(
                    "In Warteschlange eintragen"
                )

            if submitted:
                try:
                    ReservationService.enqueue_request(
                        selected_id,
                        user_id,
                        start_date,
                        end_date,
                    )
                    st.success(
                        "Die Anfrage wurde hinten an die "
                        "Warteschlange angefügt."
                    )
                except ValueError as error:
                    st.error(str(error))
        else:
            st.warning("Lege zuerst einen Nutzer an.")

    with tab_new:
        if users:
            with st.form(
                "form_new_reservation",
                clear_on_submit=True,
            ):
                user_id = st.selectbox(
                    "Nutzer",
                    [user.id for user in users],
                    format_func=lambda value: next(
                        user.name for user in users if user.id == value
                    ),
                )

                left, right = st.columns(2)

                with left:
                    start_date = st.date_input(
                        "Beginn",
                        value=date.today(),
                    )

                with right:
                    end_date = st.date_input(
                        "Ende (exklusiv)",
                        value=date.today() + timedelta(days=1),
                    )

                submitted = st.form_submit_button(
                    "Reservierung speichern"
                )

            if submitted:
                try:
                    ReservationService.create_reservation(
                        selected_id,
                        user_id,
                        start_date,
                        end_date,
                    )
                    st.success("Reservierung wurde gespeichert.")
                except ValueError as error:
                    st.error(str(error))
        else:
            st.warning("Lege zuerst einen Nutzer an.")

    with tab_remove:
        all_reservations = confirmed + waiting

        if all_reservations:
            labels = {
                reservation.id: (
                    f"{reservation.start_date} bis "
                    f"{reservation.end_date} – {reservation.user_id} "
                    f"({'Warteschlange' if reservation.status == 'waiting' else 'bestätigt'})"
                )
                for reservation in all_reservations
            }

            with st.form("form_remove_reservation"):
                reservation_id = st.selectbox(
                    "Eintrag auswählen",
                    list(labels),
                    format_func=lambda value: labels[value],
                )
                submitted = st.form_submit_button("Eintrag entfernen")

            if submitted:
                removed = ReservationService.remove_reservation(
                    reservation_id
                )

                if removed:
                    st.success("Eintrag wurde entfernt.")
                else:
                    st.error("Der Eintrag wurde nicht gefunden.")
        else:
            st.info("Es gibt keine Reservierungen zum Entfernen.")


# ---------------------------------------------------------------------------
# Use Case 4: Wartungs-Management
# ---------------------------------------------------------------------------

def page_maintenance():
    st.header("🔧 Wartungs-Management")

    devices = Device.find_all()

    if not devices:
        st.info("Lege zuerst ein Gerät an.")
        return

    today = date.today()
    rows = []

    for device in devices:
        next_date = MaintenanceService.next_for_device(device, today)

        rows.append(
            {
                "_sort_date": next_date or date.max,
                "Inventarnummer": device.id,
                "Gerät": device.name,
                "Nächste Wartung": (
                    next_date.strftime("%d.%m.%Y")
                    if next_date
                    else "Keine weitere Wartung"
                ),
                "Kosten (€)": device.maintenance_cost,
                "End of Life": device.end_of_life,
            }
        )

    st.subheader("Nächste Wartungstermine")
    schedule = (
        pd.DataFrame(rows)
        .sort_values("_sort_date")
        .drop(columns=["_sort_date"])
    )
    st.dataframe(
        schedule,
        hide_index=True,
        width="stretch",
    )

    st.subheader("Wartungstermin ändern")

    selected_id = st.selectbox(
        "Gerät auswählen",
        [device.id for device in devices],
        format_func=lambda value: _device_label(
            next(device for device in devices if device.id == value)
        ),
        key="maintenance_device_id",
    )

    selected_device = Device.find_by_id(selected_id)

    with st.form("form_change_maintenance"):
        new_date = st.date_input(
            "Neuer nächster Wartungstermin",
            value=selected_device.next_maintenance,
        )
        submitted = st.form_submit_button("Termin übernehmen")

    if submitted:
        try:
            MaintenanceService.update_next_date(
                selected_id,
                new_date,
            )
            st.success("Nächster Wartungstermin wurde geändert.")
        except ValueError as error:
            st.error(str(error))

    st.subheader("Wartungskosten pro Quartal")

    year = st.number_input(
        "Jahr",
        min_value=2000,
        max_value=2200,
        value=today.year,
        step=1,
    )

    selected_year = int(year)

    if selected_year == today.year:
        reference = today
    else:
        reference = date(selected_year, 1, 1)

    try:
        quarterly_costs = MaintenanceService.costs_by_quarter(
            selected_year,
            reference,
        )
    except ValueError as error:
        st.error(str(error))
        return

    costs_table = pd.DataFrame(
        [
            {
                "Quartal": f"Q{quarter} {selected_year}",
                "Kosten (€)": quarterly_costs.get(
                    (selected_year, quarter),
                    0.0,
                ),
            }
            for quarter in range(1, 5)
        ]
    )

    left, right = st.columns([1, 2])

    with left:
        st.dataframe(
            costs_table,
            hide_index=True,
            width="stretch",
        )
        st.metric(
            f"Summe {selected_year}",
            f"{costs_table['Kosten (€)'].sum():,.2f} €",
        )

    with right:
        st.bar_chart(
            costs_table,
            x="Quartal",
            y="Kosten (€)",
        )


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

selection = st.sidebar.radio(
    "Bereich auswählen",
    list(PAGES),
    key="current_page",
)

st.title("Geräte-Verwaltung an einer Hochschule")
st.caption("Case Study II – datenbankgestützte Verwaltung")

PAGES[selection]()