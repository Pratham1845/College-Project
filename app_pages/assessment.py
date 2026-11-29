import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data_manager import read_assessments, read_employees
from recommendations import get_recommendations


st.title("Assessment report")
latest = st.session_state.get("latest_assessment")

if latest:
    employees = read_employees()
    employee_rows = employees[
        employees["employee_id"].astype(str) == str(latest["employee_id"])
    ]
    if employee_rows.empty:
        employee_name = "Unknown employee"
        department = "Unknown"
    else:
        employee = employee_rows.iloc[0]
        employee_name = employee["employee_name"]
        department = employee["department"]

    score = int(latest["score"])
    category = latest["risk_category"]
    color = "#198754" if category == "Low" else "#f0a34a" if category == "Moderate" else "#d95c5c"

    first, second = st.columns([1.1, 0.9])
    with first:
        with st.container(border=True):
            st.subheader("Employee")
            st.write(f"**Name:** {employee_name}")
            st.write(f"**Employee ID:** {latest['employee_id']}")
            st.write(f"**Department:** {department}")
            st.write(f"**Assessment date:** {latest['assessment_date']}")
            st.write(f"**Assessment ID:** {latest['assessment_id']}")

            badge_color = "green" if category == "Low" else "orange" if category == "Moderate" else "red"
            st.markdown(f":{badge_color}-badge[{category} risk]")
            st.progress(score / 100, text=f"Experimental burnout risk score: {score}/100")

    with second:
        gauge = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=score,
                number={"suffix": "/100"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": color},
                    "steps": [
                        {"range": [0, 39], "color": "#dff1e7"},
                        {"range": [40, 69], "color": "#fff1d6"},
                        {"range": [70, 100], "color": "#f8dddd"},
                    ],
                },
            )
        )
        gauge.update_layout(height=260, margin=dict(l=20, r=20, t=30, b=10))
        st.plotly_chart(gauge)

    with st.container(border=True):
        st.subheader("Major contributing factors")
        factors = latest.get("contributing_factors", [])
        if factors:
            st.write(", ".join(factors))
        else:
            st.caption("No concern factor reached the report's major-concern threshold.")

    with st.container(border=True):
        st.subheader("Result explanation")
        st.write(latest["explanation"])
        st.caption(
            "This is an experimental survey-based indicator. It is not a clinically validated "
            "probability, medical diagnosis or confirmed burnout determination."
        )

    with st.container(border=True):
        st.subheader("Recommended HR actions")
        recommendations = get_recommendations(factors)
        if recommendations:
            for recommendation in recommendations:
                st.write(f"- {recommendation}")
        else:
            st.write("- Continue supportive check-ins and monitor future survey responses.")
        st.caption("Recommendations are supportive and non-punitive.")

    assessments = read_assessments()
    previous = assessments[
        assessments["employee_id"].astype(str) == str(latest["employee_id"])
    ].copy()
    if not previous.empty:
        previous["Burnout score"] = pd.to_numeric(previous["burnout_score"], errors="coerce")
        previous["Assessment date"] = previous["assessment_date"]
        previous = previous.sort_values("Assessment date")
        with st.container(border=True):
            st.subheader("Previous assessment comparison")
            st.dataframe(
                previous[["assessment_id", "Assessment date", "Burnout score", "risk_category"]]
                .rename(columns={"assessment_id": "Assessment ID", "risk_category": "Risk category"}),
                hide_index=True,
            )
else:
    assessments = read_assessments()
    if assessments.empty:
        st.info("Submit a wellbeing survey to generate an assessment report.")
    else:
        employee_options = read_employees()
        options = assessments["employee_id"].dropna().astype(str).unique().tolist()
        selected_id = st.selectbox(
            "Employee",
            options,
            format_func=lambda employee_id: (
                f"{employee_id} — "
                f"{employee_options.loc[employee_options['employee_id'].astype(str) == employee_id, 'employee_name'].iloc[0]}"
                if not employee_options[employee_options["employee_id"].astype(str) == employee_id].empty
                else employee_id
            ),
        )
        history = assessments[
            assessments["employee_id"].astype(str) == selected_id
        ].sort_values("assessment_date", ascending=False)
        st.dataframe(
            history[["assessment_id", "assessment_date", "burnout_score", "risk_category"]]
            .rename(columns={
                "assessment_id": "Assessment ID",
                "assessment_date": "Assessment date",
                "burnout_score": "Risk score",
                "risk_category": "Risk category",
            }),
            hide_index=True,
        )
