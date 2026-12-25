
# CST1510 Streamlit App

**A streamlit app for managing IT, cybersecurity, and AI datasets. Meant for small teams and students looking to visualize and manage data without a specialized database tool.**

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b.svg)](https://streamlit.io/)


---

## About

This app lets students explore and manage data in three fields: IT, cybersecurity, and AI. The AI section uses COVID-19 country data from the disease.sh API. The IT and cybersecurity sections use sample ticket and incident data stored in CSV files.

## Features

- **Login and field access** – users register and choose which fields they want to access.
- **Dashboards** – filter records and view counts, averages, and charts.
- **Manage data** – add, edit, and delete records in SQLite (all CRUD operations).
- **View Data** – see each field's records in a table.
- **Ask AI** – ask AI questions about the dataset (e.g. to summarize the dataset).

## Tech Stack

| Area     | Tools                     |
| -------- | ------------------------- |
| Language | Python 3.11+              |
| Web app  | Streamlit                 |
| Database | SQLite                    |
| Security | bcrypt, Streamlit secrets |
| Data     | pandas, requests          |
| AI       | Groq                      |

## Getting Started

**Prerequisites:** Python 3.11+ and Git.

Run these commands from the `Week 12` project folder:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python load_data.py
streamlit run main.py
```

The CSV files are already in `DATA/`. To refresh the country data, run `python fetch_data.py` and then `python load_data.py`. Loading the CSV files replaces the field tables in the local database.

### Configuration

To use AI features, you need a provider key. The app reads `AI_API_KEY` from the environment or from `.streamlit/secrets.toml`.

```toml
AI_API_KEY = "your-groq-api-key"
```

API keys are stored in `.streamlit/secrets.toml`. **Never commit this file.**

## Usage

1. Register and choose one or more fields (IT, Cybersecurity, and AI).
2. Log in. The sidebar shows only the fields you selected.
3. Open a field and use its Dashboard, Manage, View Data, or Ask AI tab.
4. Open the **Chat AI** page to ask questions about the data.

<img src="docs/screenshot-login.png" alt="Login and register screen" width="400"> <img src="docs/screenshot-chat.png" alt="AI field Ask AI tab" width="400">

## Project Structure

```text
Week 12/
├── main.py
├── pages/
│   ├── 1_IT.py
│   ├── 2_Cybersecurity.py
│   └── 3_AI.py
├── app_model/
│   ├── ai.py
│   ├── db.py
│   ├── records.py
│   ├── schema.py
│   ├── session.py
│   └── users.py
├── DATA/
│   ├── app.db
│   ├── cybersecurity.csv
│   ├── it.csv
│   └── raw.csv
├── .streamlit/
│   └── secrets.toml         
├── fetch_data.py
├── load_data.py
├── requirements.txt
└── README.md
```

## Security

- Passwords are hashed and salted with **bcrypt**; plain-text passwords are never stored.
- All SQL uses **parameterised queries** to prevent SQL injection.
- Each field page checks the logged-in user's field access.
- API keys are kept in `.streamlit/secrets.toml`, which is listed in `.gitignore`.

## Acknowledgements

- **Country data:** [disease.sh COVID-19 API](https://disease.sh/docs/)
- **Libraries:** [Streamlit](https://docs.streamlit.io/), [pandas](https://pandas.pydata.org/), [requests](https://requests.readthedocs.io/), [bcrypt](https://pypi.org/project/bcrypt/), and [openai for python](https://github.com/openai/openai-python)
- **Generative AI:** Not used
