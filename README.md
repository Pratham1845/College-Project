# Employee Burnout Prediction and Prevention System

A Streamlit HR application that records employee wellbeing surveys, calculates a transparent experimental risk score and tracks supportive follow-up actions.

## Important disclosure

The existing `model/burnout_model.pkl` is an employee attrition model trained on an attrition-labelled dataset. It is not used by this application and is not a validated burnout model.

The application risk score uses only the 10 survey answers and configurable demonstration weights. It is not a clinical probability or diagnosis.

## Run

```powershell
cd D:\3rdYearProject
.\venv\Scripts\python.exe auth.py
```

Set the displayed `HR_USERNAME` and `HR_PASSWORD_HASH` PowerShell environment variables, then run:

```powershell
.\venv\Scripts\streamlit.exe run app.py
```

Open `http://localhost:8501`.

For a deployed Streamlit app, generate the password hash with `python auth.py`,
then add the following to the app's Streamlit Secrets settings, replacing the
values with the username and hash printed by the setup command:

```toml
[hr]
username = "demo.hr"
password_hash = "$2b$..."
```

The app reads credentials from environment variables or the `[hr]` section in
Streamlit Secrets. Do not put plaintext passwords in deployment settings.

For this workspace, the demo account is also available through the ignored local
`.streamlit/secrets.toml` file:

- Username: `demo.hr`
- Password: `demo123`

## Demo data

Generate explicitly labelled demonstration records:

```powershell
.\venv\Scripts\python.exe generate_demo_data.py
```

This creates demo employees, demo assessments and one demo action in the CSV files. Delete it through Employee Management or remove only those `DEMO-*` records before real use.

## Tests

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Data storage

- `data/employees.csv`
- `data/assessments.csv`
- `data/actions.csv`

CSV writes use a temporary file and atomic replacement to reduce partial-write risk. Employee deletion removes associated assessment and action records.
