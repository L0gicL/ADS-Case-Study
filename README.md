# ADS-Case-Study – Geräte-Verwaltung an einer Hochschule

Case Study II der Lehrveranstaltung *Algorithmen und Datenstrukturen (ADS)*.

Die Anwendung verwaltet Geräte an einer Hochschule, zum Beispiel Laser-Cutter oder 3D-Drucker. Sie bietet eine Streamlit-Oberfläche und speichert die Daten dauerhaft in einer TinyDB-Datenbankdatei.

## Use Cases

| Use Case | Funktionen |
|---|---|
| **Nutzer-Verwaltung** | Nutzer anzeigen und neu anlegen. Die E-Mail-Adresse dient als ID. |
| **Geräte-Verwaltung** | Geräte anzeigen, anlegen und ändern. Gespeichert werden unter anderem Inventarnummer, Name, verantwortliche Person, End of Life sowie Wartungsdaten und -kosten. |
| **Reservierungs-System** | Reservierungen und Warteschlange anzeigen, Reservierungen anlegen und entfernen. Überschneidungen werden geprüft; die Warteschlange arbeitet nach FIFO. |
| **Wartungs-Management** | Nächste Wartungstermine anzeigen, Wartungstermine ändern und Wartungskosten pro Quartal berechnen und anzeigen. |

## Software-Stack

- Python 3
- [Streamlit](https://streamlit.io/) – Benutzeroberfläche
- [TinyDB](https://tinydb.readthedocs.io/en/latest/) – Speicherung in einer JSON-Datei
- pandas – tabellarische Darstellung der Daten
- Git und GitHub – Versionskontrolle
- `venv` – virtuelle Umgebung für die Abhängigkeiten

## Architektur

Die Anwendung ist in Schichten aufgebaut:

1. **User Interface:** `mockup_ui.py` stellt die Seiten und Formulare mit Streamlit dar.
2. **Business Logic:** Klassen und Services prüfen und verarbeiten Nutzer-, Geräte-, Reservierungs- und Wartungsdaten.
3. **Datenbank:** `database.py` stellt die TinyDB-Verbindung bereit. Die Daten werden in `database.json` gespeichert.

## Projektstruktur

```text
.
├── database.py              # Verbindung zur TinyDB-Datenbank
├── devices.py               # Geräteklasse und Gerätefunktionen
├── main.py                  # Einfacher SetupTest ("Helo World")
├── maintenance_service.py   # Wartungstermine und Wartungskosten
├── mockup_ui.py             # Streamlit-Oberfläche für alle Use Cases
├── reservation_service.py   # Reservierungsregeln und FIFO-Warteschlange
├── reservations.py          # Reservierungsklasse
├── serializable.py          # Gemeinsame Speicher- und Ladefunktionen
├── users.py                 # Nutzerklasse und Nutzerfunktionen
├── requirements.txt         # Python-Abhängigkeiten
├── tests/
│   └── test_case_study.py   # Automatisierte Tests
├── screenshots/             # Screenshots der Anwendung
└── README.md
```

Die Datei `database.json` wird beim Start erzeugt und enthält die gespeicherten Daten. Sie wird nicht in Git eingecheckt.

## Setup

1. Repository klonen:

   ```powershell
   git clone https://github.com/LogicI/ADS-Case-Study.git
   cd ADS-Case-Study
   ```

2. Virtuelle Umgebung erstellen und aktivieren:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Abhängigkeiten installieren:

   ```powershell
   python -m pip install -r requirements.txt
   ```

## Anwendung starten

Im Projektordner und bei aktivierter virtueller Umgebung ausführen:

```powershell
python -m streamlit run .\mockup_ui.py
```

Die Anwendung öffnet sich im Browser unter <http://localhost:8501>.

## Tests ausführen

```powershell
python -m unittest discover -s tests -v
```

Die Tests prüfen unter anderem die Überschneidung von Reservierungszeiträumen und die Berechnung des nächsten Wartungstermins.

## Zusammenarbeit

Die Arbeit an diesem Projekt erfolgte gemeinsam während der Lehrveranstaltungen an einem Computer. Daher wurden die Änderungen von diesem Computer aus in das gemeinsame GitHub-Repository hochgeladen. Die Inhalte und Änderungen wurden gemeinsam erarbeitet.

## Screenshots der Anwendung

### Nutzer-Verwaltung
![Nutzer-Verwaltung](screenshots/1_nutzer_verwaltung.png)

### Geräte-Verwaltung
![Geräte-Verwaltung](screenshots/2_geraete_verwaltung.png)

### Reservierungs-System
![Reservierungs-System](screenshots/3_reservierungs_system.png)

### Wartungs-Management
![Wartungs-Management](screenshots/4_wartungs_management.png)

### Wartungs-Management – Detailansicht
![Wartungs-Management – Detailansicht](screenshots/4.1_wartungs_management.png)