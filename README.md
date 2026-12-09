# ADS-Case-Study – Geräte-Verwaltung an einer Hochschule

Case Study I der Lehrveranstaltung *Algorithmen und Datenstrukturen (ADS)*.

Die Software verwaltet Geräte an einer Hochschule (z. B. Laser-Cutter oder 3D-Drucker).
Der einzige Nutzer der Software ist der **Administrator**. Die App deckt vier Use Cases ab:

| Use Case | Inhalt |
|---|---|
| **Nutzer-Verwaltung** | Nutzer anzeigen und neu anlegen (Name, E-Mail-Adresse als ID) |
| **Geräte-Verwaltung** | Geräte anzeigen, anlegen und ändern (Inventarnummer, Name, verantwortliche Person, End of Life, Wartungsdaten, Wartungsintervall, Wartungskosten) |
| **Reservierungs-System** | Reservierungen (Warteschlange) eines Geräts anzeigen, anlegen und entfernen |
| **Wartungs-Management** | Nächste Wartungstermine und Wartungskosten pro Quartal anzeigen |

## Software-Stack

- Python 3
- [streamlit](https://streamlit.io/) – User Interface
- [tinydb](https://tinydb.readthedocs.io/en/latest/) – Datenbank (JSON-Datei)
- Git & GitHub – Versionskontrolle
- `venv` – virtuelle Umgebung für die Abhängigkeiten

Geplante Architektur (Schichten, jede Schicht greift nur auf die darunterliegende zu):

1. **User Interface** (streamlit) – Ein- und Ausgabe der Daten
2. **Business Logic** – Verarbeitung der Daten (Klassen `User`, `Device`, …)
3. **Datenbank** (tinydb) – Speicherung der Daten

## Projektstruktur

```
.
├── main.py           # Test des Setups ("Hello World")
├── mockup_ui.py      # UI-Mock-up aller Use Cases (streamlit)
├── requirements.txt  # Python-Abhängigkeiten
├── screenshots/      # Screenshots des Mock-ups
└── README.md
```

## Setup

1. Repository klonen:

   ```powershell
   git clone <repository-url>
   cd ADS-Case-Study
   ```

2. Virtuelle Umgebung erstellen und aktivieren:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1      # Windows (PowerShell)
   # source .venv/bin/activate       # macOS / Linux
   ```

3. Abhängigkeiten installieren:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Setup testen:

   ```powershell
   python main.py
   ```

   Ausgabe: `Hello World`

## Mock-up starten

```powershell
python -m streamlit run mockup_ui.py
```

Die App öffnet sich im Browser unter <http://localhost:8501>.
Über die Seitenleiste wird zwischen den vier Use Cases gewechselt.

Das Mock-up zeigt nur die **Struktur** der App. Es gibt noch keine Business-Logik und keine Datenbank:
alle angezeigten Daten sind Platzhalterwerte im `st.session_state`, und die Speichern-Buttons zeigen nur einen Hinweis an.

## UI-Mock-up

### Nutzer-Verwaltung
![Mock-up Nutzer-Verwaltung](screenshots/1_nutzer_verwaltung.png)

### Geräte-Verwaltung
![Mock-up Geräte-Verwaltung](screenshots/2_geraete_verwaltung.png)

### Reservierungs-System
![Mock-up Reservierungs-System](screenshots/3_reservierungs_system.png)

### Wartungs-Management
![Mock-up Wartungs-Management](screenshots/4_wartungs_management.png)
