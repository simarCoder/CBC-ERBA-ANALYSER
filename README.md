# Erba H560 CBC Analyzer — Desktop & Labora+ LIMS Bridge

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/GUI-PySide6%20(Qt)-41CD52?logo=qt&logoColor=white)](https://doc.qt.io/qtforpython-6/)
[![Protocol](https://img.shields.io/badge/Protocol-HL7%20MLLP%20%28ORU%5ER01%29-0ea5e9)](https://www.hl7.org/)
[![Live LIMS](https://img.shields.io/badge/Connected%20LIMS-laboralims.vercel.app-0d9488?logo=vercel&logoColor=white)](https://laboralims.vercel.app)

A production-deployed Windows desktop application (**Python, PySide6, TCP/IP HL7 MLLP, SQLite3, openpyxl**) that receives live Complete Blood Count (CBC) results from an **Erba H560** hematology analyzer over TCP/IP, stores patient records locally in SQLite, generates Excel/PDF reports with histograms, and syncs results to **[Labora+ LIMS](https://laboralims.vercel.app)**.

> **Production Footprint:** Actively deployed across **5 diagnostic laboratories and 2 hospitals in Punjab, India**.  
> **Related Repositories:** [Labora+ LIMS Full-Stack](https://github.com/simarCoder/LIMS-Mern-Stack) ([Live Demo](https://laboralims.vercel.app)) · [Erba EM200 ASTM Bridge](https://github.com/simarCoder/EM200-software-Integrated-with-LIMS-MERN-)

---

## Features

- **Live HL7 MLLP TCP Server**: Listens on a configurable IP/port for Erba H560 HL7 v2.3.1 (`ORU^R01`) messages and automatically sends `MSA|AA` acknowledgments.
- **26–34 Parameter CBC Parsing**:
  - **26 core UI parameters** across RBC (8), WBC% (6), WBC Absolute `#` (5), and Platelets (7).
  - **Extended HL7 parameters** when sent by the analyzer (including `ALY#/%`, `LIC#/%`, `NRBC#/%`, `Mentzr`, `RDWI`) plus Base64 **WBC, RBC, and PLT histograms/scattergrams**.
- **Unit Conversion & Custom Reference Ranges**: Switch absolute WBC counts between `10³/μL` and `cells/μL` with configurable reference ranges per unit.
- **Excel, PDF & Print Reports**: Export formatted CBC reports to Excel (`.xlsx`) and PDF (with optional histograms and doctor signature) or send directly to a printer.
- **Local SQLite Storage & Backups**: Stores all patient records, raw HL7 messages, and referring doctor lists in `cbc_records.db` with one-click database backup.
- **Labora+ LIMS Sync**:
  - Look up LIMS patients/orders by Patient ID (e.g., `P1`) or Order No (e.g., `R1`).
  - Auto-sync on save or manual sync to `/api/lis/cbc-results` with an offline background retry queue (`LimsSyncWorker`).

---

## Tech Stack

- **Python 3.10+**
- **PySide6** (Desktop GUI & background `QThread` workers)
- **SQLite3** (Local record storage & LIMS sync outbox)
- **openpyxl** + **pywin32** (Excel report generation, PDF export, and printing)
- **urllib** (Stdlib HTTP/HTTPS client for Labora+ LIMS Bridge)

---

## Setup & Configuration

1. **Clone the repository and install dependencies**:
   ```bash
   git clone https://github.com/simarCoder/CBC-ERBA-ANALYSER.git
   cd CBC-ERBA-ANALYSER
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure environment variables**:
   Copy `.env.example` to `.env` and set your LIMS server URL and API key (do **not** commit `.env` or `config.json`):
   ```env
   LIMS_URL=https://your-lims-server.example.com
   LIS_API_KEY=your-secret-lis-api-key
   ```

3. **Run the application**:
   ```bash
   python main.py
   ```

---

## Screenshots

| Main CBC Workspace | Machine & LIMS Configuration |
| --- | --- |
| ![Main Window](docs/screenshots/main-window.png) | ![Config Dialog](docs/screenshots/config-dialog.png) |

---

## Security Notes

- Never commit `.env`, `config.json`, `license.dat`, `*.key`, `*.db`, or generated patient `*.xlsx` / `*.pdf` files.
- Always use `https://` for remote LIMS connections and bind the HL7 TCP listener to your local analyzer network interface rather than exposing it to untrusted networks.

---

## Author

**Harsimran Singh** · [GitHub](https://github.com/simarCoder) · [LinkedIn](https://www.linkedin.com/in/harsimransingh1009) · [Labora+ LIMS Live](https://laboralims.vercel.app)
