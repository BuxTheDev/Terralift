# TerraLift

Internal operations platform: deal intake, buyer CRM, and contract management.

## How to Run (Windows)

**Double-click `run.bat`** — it installs dependencies and starts the server automatically.

Then open your browser to: **http://localhost:8000**

---

## How to Run (Manual / Mac/Linux)

```bash
# 1. Install dependencies (one time)
pip install -r requirements.txt

# 2. Start the server
python -m uvicorn main:app --reload --port 8000
```

Then open: **http://localhost:8000**

---

## What's Inside

| Tab | What it does |
|-----|-------------|
| **Deals** | Track off-market land leads (address, acres, price, status) |
| **Buyers** | CRM for investors, developers, and builders |
| **Contracts** | Assignment contracts with e-sign and document upload |

## Stopping the Server

Press `Ctrl+C` in the terminal window.

## Data

All data is stored locally in `terralift.db` (SQLite). No internet connection or external database required.
