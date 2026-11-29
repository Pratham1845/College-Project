import streamlit as st

from burnout_engine import SURVEY_QUESTIONS, assess_burnout
from data_manager import (
    append_assessment,
    read_employees,
    unique_assessment_id,
    utc_now_string,
)


st.title("Employee wellbeing survey")
st.caption("Record responses already collected from the employee. Do not invent or assume answers.")

employees = read_employees()
if employees.empty:
    st.info("Add at least one employee before recording a wellbeing survey.")
else:
    employee_options = employees["employee_id"].astype(str).tolist()
    selected_id = st.selectbox(
        "Employee",
        employee_options,
        format_func=lambda employee_id: (
            f"{employee_id} — "
            f"{employees.loc[employees['employee_id'].astype(str) == employee_id, 'employee_name'].iloc[0]}"
        ),
        key="survey_employee",
    )
    employee = employees[employees["employee_id"].astype(str) == selected_id].iloc[0]

    left, right = st.columns(2)
    left.write(f"**Department:** {employee['department']}")
    left.write(f"**Designation:** {employee['designation']}")
    right.write(f"**Employee:** {employee['employee_name']}")
    right.write(f"**Employee ID:** {selected_id}")

    scale = {
        1: "1 — Never",
        2: "2 — Rarely",
        3: "3 — Sometimes",
        4: "4 — Often",
        5: "5 — Very Often",
    }

    with st.form("wellbeing_survey"):
        responses = {}
        for key, (question, _factor, positively_worded) in SURVEY_QUESTIONS.items():
            label = question
            if positively_worded:
                label += " — please answer honestly"
            response = st.radio(
                f"{key.upper()}. {label}",
                options=[1, 2, 3, 4, 5],
                format_func=lambda value: scale[value],
                horizontal=True,
                key=f"survey_{key}",
            )
            responses[key] = response

        submitted = st.form_submit_button(
            "Submit assessment",
            icon=":material/assignment_turned_in:",
            type="primary",
        )

    if submitted:
        result = assess_burnout(responses)
        assessment_id = unique_assessment_id()
        record = {
            "assessment_id": assessment_id,
            "employee_id": selected_id,
            "assessment_date": utc_now_string(),
            **responses,
            "burnout_score": result["score"],
            "risk_category": result["risk_category"],
        }
        append_assessment(record)
        st.session_state["latest_assessment"] = {
            "assessment_id": assessment_id,
            "employee_id": selected_id,
            **record,
            **result,
        }
        st.session_state["page"] = "Assessment Report"
        st.success("The survey assessment was saved.")
        st.rerun()
