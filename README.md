# 🫀 Telemedicine Project — ECG Signal Processing & Security

**Politecnico di Torino** — Technologies for Telemedicine (A.Y. 2025/26)

A complete **telemedicine system** for acquiring, processing, visualizing, and securing 3-lead ECG signals. Built with Python and Streamlit, fully GDPR-compliant.

---

## 📋 Project Overview

This project implements an end-to-end pipeline that covers **GDPR** requirements for a telemedicine system:

| Lab | Topic | Main Files |
|:---:|-------|------------|
| **Lab 1** | Interactive ECG visualization | `lab1.py` |
| **Lab 2** | Data pseudonymization (GDPR) | `lab2_1.py`, `lab2_2.py` |
| **Lab 3** | R-peak detection & Heart Rate | `lab3_3.py`, `utilities/data_processing.py` |
| **Lab 4** | Encryption (XorShift64) & Integrity (SHA-256) | `lab4_2.py`, `lab4_4.py`, `lab4_5.py` |
| **Lab 5** | DH-EKE Authentication | `lab5_1.py`, `lab5_2.py` |

---

## 🏗️ Architecture

```
Progetto_Telemedicina/
├── dati/                    # Original ECG signals (3 patients, 8 files)
├── dati_pseudon/            # Pseudonymized signals + lookup_table.csv
├── dati_encr/               # Encrypted signals + hash_lookup.csv
├── utilities/
│   ├── __init__.py
│   ├── data_processing.py   # R-peak detection algorithm (FFT, quantiles)
│   └── encryption.py        # XorShift64 and cryptoSystem classes
├── lab1.py                  # Web-app: basic ECG visualization
├── lab2_1.py                # Script: file pseudonymization
├── lab2_2.py                # Web-app: visualization with pseudonymized data
├── lab3_3.py                # Web-app: ECG + R-peaks + BPM + R-R intervals
├── lab4_2.py                # Script: database encryption
├── lab4_4.py                # Web-app: decryption + integrity + full ECG
├── lab4_5.py                # Script: SHA-256 hash computation for integrity
├── lab5_1.py                # Script: DH-EKE without encryption
└── lab5_2.py                # Script: full DH-EKE with encryption
```

---

## 🔬 Key Features

### 📊 ECG Signal Processing (`utilities/data_processing.py`)
- **Trend removal** via ideal low-pass filter (FFT)
- **Multi-lead R-peak detection** with:
  - Absolute derivative + quantile-based thresholding
  - Weighted sensor combination
  - Expanded search window (±150ms) to capture the full QRS complex
  - Iterative spurious peak removal (median-based + 0.25s physiological floor)
- **Computation** of R-R intervals and instantaneous heart rate (BPM)

### 🔒 Security & Privacy (GDPR-compliant)
- **Pseudonymization**: patient names replaced with random alphanumeric strings + lookup table
- **At-rest encryption**: XorShift64 stream cipher (AES counter-mode-like) with SHA-256 derived key
- **Integrity verification**: SHA-256 hash for each encrypted file with automatic check in the web-app
- **Authentication**: Diffie-Hellman Encrypted Key Exchange (DH-EKE) protocol

### 🌐 Web Application (Streamlit)
- Cascading dropdown menus for patient/date/configuration selection
- Toggle between trended / detrended signal visualization
- Interactive Plotly charts with R-peak markers
- Real-time statistics (Mean, Min, Max for R-R and BPM) within the user-selected time window
- Automatic integrity verification with ✅/❌ indicator
- Smart caching (`@st.cache_data`) for optimal performance

---

## 🚀 Quick Start

### Prerequisites
```bash
pip install streamlit pandas numpy plotly
```

### Run the Full Web-App (with encryption & integrity)
```bash
streamlit run lab4_4.py
```

### Run Standalone Scripts
```bash
# Pseudonymization (run once)
python lab2_1.py

# Database encryption (run once)
python lab4_2.py

# Integrity hash computation (run once)
python lab4_5.py

# DH-EKE authentication test
python lab5_1.py   # without encryption
python lab5_2.py   # with full encryption
```

---

## 📁 ECG Data

Signals are recorded with the **CGM Hi 3 Leads ECG** device at a **512 Hz** sampling rate, with 3 leads for 3 patients:

| Patient  | Configurations | Duration ~(s) |
|----------|:--------------:|:-------------:|
| Alberto  | C1, C2, C3     | 130-140       |
| Giuseppe | C1, C2         | 120-125       |
| Italina  | C1, C2, C3     | 125-230       |

---

## 🛠️ Tech Stack

- **Python 3.10+**
- **Streamlit** — Interactive web framework
- **Pandas & NumPy** — Data processing
- **Plotly** — Interactive charts
- **hashlib** — SHA-256 for integrity and key derivation

---

## 📄 License

Academic project — Politecnico di Torino, Technologies for Telemedicine course.

---

> **Nota sui dati.** I segnali ECG utilizzati nei laboratori non sono inclusi in questo repository: sono dati sanitari riferibili a persone identificabili e non sono ridistribuibili. Sono esclusi anche i file pseudonimizzati, quelli cifrati e le lookup table. Il repository contiene il solo codice; le cartelle `dati/`, `dati_pseudon/` e `dati_encr/` vanno ricreate in locale per eseguirlo.
