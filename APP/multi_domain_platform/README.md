# Multi‑Domain Intelligence Platform (Streamlit + SQLite)

This project implements the CST1510 Coursework 2 idea: a Streamlit web dashboard in Python for **Cybersecurity**, **Data Science**, and **IT Operations**, with:

- **Secure login + registration** (bcrypt hashing when available)
- **SQLite database** with 4 tables (users, cyber_incidents, datasets_metadata, it_tickets)
- **CRUD screens** for each domain
- **Interactive dashboard** with tables/metrics
- Optional **AI assistant** page (OpenAI API key required)
- Code organized using small **service + model classes** (Week 11 refactor style)

## Run

```bash
pip install -r requirements.txt
streamlit run Home.py
```

## Default admin

If the database has no users, the app creates a default admin:

- username: `admin`
- password: `admin123`

## Enable AI assistant (optional)

Create `.streamlit/secrets.toml` in the project root and add:

```toml
OPENAI_API_KEY = "sk-..."
```

Then open **AI Assistant** from the dashboard.

## Import your Week 8 files (users.txt + CSVs)

If you already have your Week 8 text/CSV data, copy them into:

`data/`

The app will **auto-seed** the SQLite database on first run (only if the corresponding table is empty).

Expected filenames:
- `data/users.txt` (plain-text passwords will be hashed on import)
- `data/cyber_incidents.csv`
- `data/datasets.csv`
- `data/it_tickets.csv`

See `data/README_DATA.md` for supported formats.

## Files

- `Home.py` – Login/Register
- `pages/` – Dashboard + domain pages + AI chat
- `database/` – SQLite init + schema
- `services/` – DatabaseManager, AuthManager, AI wrapper
- `models/` – Entity classes (User, SecurityIncident, Dataset, ITTicket)
