# Viva guide

## Short project presentation

"This project is an HR-focused Employee Burnout Prediction and Prevention System. HR can register employees, record responses from a 10-question wellbeing survey and receive an experimental 0-to-100 risk score. The system explains major concern factors and creates supportive, non-punitive action plans. Pandas and CSV files provide persistent storage, while Streamlit provides the interface. The old attrition model is not used because it was trained for employee attrition, not genuine burnout. The survey score is transparent and configurable, and it must not be presented as a clinical diagnosis."

## Scoring methodology

1. HR enters one of five answers for every survey question.
2. The scale is 1 (Never) to 5 (Very Often).
3. Questions 8, 9 and 10 are positively worded and are reverse-scored with `6 - answer`.
4. Each concern score is normalized from 0 to 1.
5. Configurable factor weights are applied.
6. The weighted average is converted to a 0-100 score.
7. 0-39 is Low, 40-69 is Moderate and 70-100 is High.

These thresholds are demonstration assumptions, not clinically validated cut-offs.

## Architecture

- `app.py`: authentication and Streamlit navigation.
- `auth.py`: bcrypt password hashing and environment-based demo credentials.
- `data_manager.py`: safe CSV reads and atomic writes.
- `burnout_engine.py`: transparent scoring, reverse scoring and factor ranking.
- `recommendations.py`: supportive action recommendations.
- `app_pages/`: dashboard, employees, survey, assessment, actions and analytics.
- `data/`: persistent CSV records.
- `assets/styles.css`: shared green-and-white design.
- `generate_demo_data.py`: optional clearly labelled demo records.

## Test cases

| Test | Result |
|---|---|
| Password hash verifies | Passed |
| Incorrect password rejected | Passed |
| Empty CSV can be written | Passed |
| Missing CSV columns restored | Passed |
| Low risk calculation | Passed |
| Moderate risk calculation | Passed |
| High risk calculation | Passed |
| Reverse scoring | Passed |
| Incomplete survey rejected | Passed |
| Application syntax compilation | Passed |
| Application HTTP availability | Passed |

## Likely viva questions

1. **What does this project do?** It helps HR record wellbeing surveys, calculate an experimental score and plan supportive follow-up actions.

2. **Why is it HR-only?** The project has no employee login because survey responses are entered and managed by HR in this college workflow.

3. **Does the score diagnose burnout?** No. It is an experimental decision-support indicator, not a medical diagnosis.

4. **Why did you not use the existing model?** It was trained with an `Attrition` label and is an attrition model, not a burnout-labelled model.

5. **What is the 0-100 score based on?** Ten survey answers, reverse scoring, normalization and configurable factor weights.

6. **What does 1 mean on the survey?** It means Never.

7. **What does 5 mean?** It means Very Often.

8. **Why reverse-score questions 8, 9 and 10?** They are positive statements, so lower concern requires reversing the original answer.

9. **What reverse scoring formula is used?** `6 - original answer`.

10. **How are risk categories assigned?** 0-39 Low, 40-69 Moderate and 70-100 High.

11. **Are these thresholds clinically validated?** No. They are configurable demonstration assumptions.

12. **How are major factors identified?** Factors are ranked from highest concern score to lowest and the top factors at concern level 3 or above are reported.

13. **How can HR prevent punitive misuse?** The interface emphasizes supportive interventions and no termination or disciplinary recommendations are generated.

14. **Why use CSV instead of a database?** It satisfies the project requirement, is easy to inspect and requires no database server.

15. **How are CSV writes protected?** Records are written to a temporary file and atomically replaced.

16. **How are passwords protected?** Passwords are bcrypt-hashed; plaintext passwords are never written to CSV.

17. **How is authentication configured?** Through `HR_USERNAME` and `HR_PASSWORD_HASH` environment variables.

18. **What happens when an employee is deleted?** Associated assessments and action records are removed so no orphan records remain.

19. **Can an employee have multiple assessments?** Yes. Each assessment receives a unique ID and the complete history is retained.

20. **Why does Streamlit session state exist?** It stores temporary authentication and navigation state, not permanent application data.

21. **What does `pandas` do in the project?** It reads, validates, filters and writes CSV records.

22. **What does `plotly` do?** It creates interactive charts for risk distribution, trends and action status.

23. **What is the dashboard pending count?** Registered employees who do not yet have an assessment.

24. **Can reports be exported?** Yes. Assessment, department and HR action CSV exports are provided.

25. **What are limitations of this project?** It is a college demonstration with small survey data, configurable thresholds and no clinical validation.
