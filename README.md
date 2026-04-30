# Kylas CRM Merger — Streamlit App

A daily-use tool to merge your three Kylas CRM exports (Deals, Contacts, Notes)
into one consolidated Excel file.

---

## ⚡ Quick Setup (one time)

### 1. Install Python (if not already)
Download from https://python.org (3.9 or higher)

### 2. Install dependencies
Open terminal / command prompt in this folder and run:

```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
streamlit run app.py
```

The app opens automatically in your browser at http://localhost:8501

---

## 📅 Daily Usage

1. Export 3 CSVs from Kylas CRM:
   - **Deals** → `Kylas_Deal_data_export_*.csv`
   - **Contacts** → `Kylas_Contact_data_export_*.csv`
   - **Notes** → `Kylas_note_data_export_*.csv`

2. Open the app (`streamlit run app.py`)

3. Upload the 3 files in the sidebar

4. Click **⚡ Merge & Export**

5. Filter / search as needed, then download Excel or CSV

---

## 🔑 How the join works

| File     | Key column           |
|----------|----------------------|
| Deals    | `ID`                 |
| Contacts | `Associated Entity Id` |
| Notes    | `Associated entity id` |

All contacts and notes are aggregated per deal (multiple values joined with ` | `).

---

## 🖥️ Shortcut (Windows)

Create a `run.bat` file with:
```bat
@echo off
streamlit run app.py
pause
```
Double-click it every morning to launch the app instantly.

## 🖥️ Shortcut (Mac/Linux)

Create a `run.sh` file with:
```bash
#!/bin/bash
streamlit run app.py
```
Then `chmod +x run.sh` and double-click or run `./run.sh`.
