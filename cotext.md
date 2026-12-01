# Project Context: Employee Burnout Prediction and Prevention System

## Purpose

This repository contains an HR-focused Streamlit application for registering employees, recording a 10-question wellbeing survey, calculating a transparent experimental burnout-risk indicator, reviewing assessment history, and coordinating supportive follow-up actions.

This system is **not** a clinical burnout detector. It must not be presented as a diagnosis or probability of medical burnout. Its recommendations are supportive and non-punitive.

## Technology Stack

- Python
- Streamlit 1.60.0 for the web interface and navigation
- Pandas 3.0.5 for CSV storage and tabular data handling
- Plotly 6.6.0 for charts and gauges
- bcrypt 5.0.0 for password hashing
- NumPy 2.5.1 and scikit-learn 1.9.0 for the research/model notebook environment
- CSV files for persistent application data
- unittest for automated tests

## Repository Structure

```text
3rdYearProject/
├── app.py                         # Authentication gate and Streamlit page navigation
├── auth.py                        # Credential loading and bcrypt password verification
├── burnout_engine.py              # Survey validation and 0-100 experimental score
├── recommendations.py             # Factor-based supportive HR recommendations
├── data_manager.py                # CSV initialization, reads, updates, and atomic writes
├── generate_demo_data.py          # Creates clearly labelled DEMO-* records
├── requirements.txt               # Python dependencies
├── README.md                      # Setup and run instructions
├── VIVA_GUIDE.md                  # Project presentation and viva questions
├── cotext.md                      # This project and repository context
├── app_pages/
│   ├── dashboard.py               # Workforce summary and latest-risk charts
│   ├── employees.py               # Employee add, search, edit, detail, and delete flows
│   ├── survey.py                  # 10-question assessment entry
│   ├── assessment.py              # Assessment report and factor recommendations
│   ├── actions.py                 # Preventive action-plan creation and updates
│   └── analytics.py               # Trends, completion, action charts, and CSV exports
├── assets/
│   └── styles.css                 # Shared login, dashboard, form, metric, and chart styling
├── data/
│   ├── employees.csv              # Employee records
│   ├── assessments.csv            # Survey answers and calculated risk results
│   └── actions.csv                # Supportive follow-up action plans
├── model/
│   └── burnout_model.pkl          # Legacy employee-attrition model artifact
├── tests/
│   ├── test_burnout_engine.py     # Scoring, classification, reverse scoring, validation
│   └── test_phase2.py             # Authentication and CSV-storage tests
├── eda.ipynb                      # Exploratory analysis of employee attrition data
├── model_pipeline.ipynb           # Training experiments for employee attrition
├── burnout.csv                    # Source attrition dataset
└── burnout_cleaned.csv            # Cleaned attrition dataset
```

## Active Application Architecture

```text
Streamlit login
      |
      v
app.py
  |- auth.py credential and password helpers
  |- data_manager.py ensure and access CSV storage
  |- app_pages/dashboard.py
  |- app_pages/employees.py
  |- app_pages/survey.py
  |     `- burnout_engine.py
  |- app_pages/assessment.py
  |     `- recommendations.py
  |- app_pages/actions.py
  `- app_pages/analytics.py
```

The application starts from `app.py`. It initializes the CSV schema, applies `assets/styles.css`, initializes Streamlit session authentication state, and renders either the login screen or six navigable pages.

Permanent application data is stored in CSV files. Session state is used only for temporary authentication and for passing the most recently submitted assessment to the report page.

## Authentication

Authentication is HR-only. There is no separate employee login.

Credential precedence is:

1. `HR_USERNAME` and `HR_PASSWORD_HASH` environment variables
2. the Streamlit `[hr]` secrets section
3. the local `.streamlit/secrets.toml` file

`HR_DEMO_PASSWORD` can generate a bcrypt hash at runtime when no stored hash is available. Passwords are never saved in the CSV files. `auth.py` can also run interactively to generate a username and bcrypt hash for environment setup.

The demo account documented in the repository README is `demo.hr` / `demo123`.

## CSV Data Model

### `data/employees.csv`

| Column | Meaning |
|---|---|
| `employee_id` | Unique employee identifier |
| `employee_name` | Employee name |
| `department` | Department |
| `designation` | Job designation |
| `email` | Optional email address |
| `date_added` | UTC-style timestamp created by the app |

### `data/assessments.csv`

Contains `assessment_id`, `employee_id`, `assessment_date`, answers `q1` through `q10`, `burnout_score`, and `risk_category`.

An employee can have multiple assessments. Each assessment gets a unique generated ID.

### `data/actions.csv`

Contains `action_id`, `employee_id`, optional `assessment_id`, `action_description`, `follow_up_date`, `status`, `follow_up_notes`, and `date_created`.

Valid action statuses are `Pending`, `In Progress`, and `Completed`.

## Storage Behavior

`data_manager.py`:

- creates `data/` and initializes all CSV files if missing or empty
- adds missing required columns to existing CSV files
- reads CSV files with a safe fallback to an empty, correctly shaped frame
- writes through a temporary file and `os.replace()` for atomic replacement
- generates unique employee, assessment, and action IDs
- provides UTC-style timestamp strings

Deleting an employee removes that employee's assessments and action records, preventing orphaned related records.

## Survey and Scoring Context

The survey has 10 questions. For each response:

- `1` = Never
- `2` = Rarely
- `3` = Sometimes
- `4` = Often
- `5` = Very Often

Questions 8, 9, and 10 are positively worded, so they are reverse-scored with `6 - answer`. The other questions are already concern-oriented.

Each concern answer is normalized to a 0-1 scale:

```text
concern_answer = 1 -> 0.00
concern_answer = 3 -> 0.50
concern_answer = 5 -> 1.00
```

The normalized value is multiplied by the factor weight for that question. The weighted average is converted to a score from 0 to 100.

Risk categories are demonstration assumptions:

- 0-39: Low
- 40-69: Moderate
- 70-100: High

Factors with concern scores of at least 3 are ranked, and the top factors are shown as major contributing factors. The weights and thresholds are configurable in `burnout_engine.py`, but they are not clinically validated.

## Application Pages

### HR Dashboard

Displays registered employee count, employees assessed, latest risk counts, pending survey count, average latest score, survey completion, latest risk distribution, department comparison, and recent assessments. It uses one most recent assessment per employee.

### Employee Management

Supports employee creation, search, department filtering, detail review, assessment history, editing, and cascading deletion of employee-related records.

### Wellbeing Survey

Requires a registered employee and records answers to all 10 questions. Submission calculates and stores the experimental score and returns the user to the assessment report.

The interface warns that answers must come from the employee or an already collected source rather than being invented.

### Assessment Report

Shows employee details, score gauge and category badge, major contributing factors, explanation, supportive recommendations, and previous assessment history.

### Prevention Actions

Creates action plans linked to an employee and optionally an assessment. HR can filter action history by status and update status and follow-up notes.

### Analytics

Provides departmental assessment trend, survey completion, action completion, and CSV downloads for assessment summaries, department reports, and HR actions.

## Legacy Model and Research Files

`eda.ipynb` and `model_pipeline.ipynb` analyze `burnout.csv` and `burnout_cleaned.csv`, while `model/burnout_model.pkl` is an employee attrition model trained around an `Attrition` label.

This artifact is **not** used by `app.py`, `burnout_engine.py`, or the application pages. It must not be described as a burnout model. The active application intentionally uses the transparent survey score instead.

## Demo Data

`generate_demo_data.py` adds:

- three employees with IDs `DEMO-001`, `DEMO-002`, and `DEMO-003`
- low, moderate, and high demonstration assessments
- one in-progress demo action

Demo records are explicitly identified and can be removed by employee deletion or by removing only the `DEMO-*` records.

## Testing

Run the test suite from the project directory:

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

Tests cover:

- low, moderate, and high score classification
- reverse scoring
- rejection of incomplete surveys
- bcrypt password hash verification
- environment and Streamlit secret credential precedence
- missing CSV column restoration
- writing empty CSV frames

## Running the Project

Generate authentication settings:

```powershell
.\venv\Scripts\python.exe auth.py
```

Then set the printed `HR_USERNAME` and `HR_PASSWORD_HASH` environment variables and start the app:

```powershell
.\venv\Scripts\streamlit.exe run app.py
```

Open `http://localhost:8501`.

Optional demo-data generation:

```powershell
.\venv\Scripts\python.exe generate_demo_data.py
```

## Main Limitations

- CSV storage is suitable for a college project or small demo, not a production HR database.
- No multi-user database, role system, audit log, or server-side concurrency control is implemented.
- The survey is experimental and has no clinical validation.
- Risk thresholds and factor weights are demonstration assumptions.
- Data is sensitive HR information and should not be deployed with inadequate access or storage controls.
- The interface is designed for HR entry and management; employees do not submit responses directly.
- The existing notebooks and `.pkl` file demonstrate an earlier attrition approach and should not be represented as the active burnout methodology.
