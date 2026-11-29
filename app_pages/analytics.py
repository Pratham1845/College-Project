import pandas as pd
import plotly.express as px
import streamlit as st

from data_manager import read_actions, read_assessments, read_employees


st.title("Analytics and reports")
employees = read_employees()
assessments = read_assessments()
actions = read_actions()

if employees.empty and assessments.empty:
    st.info("No data is available for analytics or exports.")
else:
    department_filter = st.selectbox(
        "Department",
        ["All"] + sorted(employees["department"].dropna().astype(str).unique().tolist()),
    )

    filtered_assessments = assessments.copy()
    if not filtered_assessments.empty:
        department_map = employees.set_index("employee_id")["department"].to_dict()
        filtered_assessments["Department"] = (
            filtered_assessments["employee_id"].map(department_map).fillna("Unknown")
        )
        if department_filter != "All":
            filtered_assessments = filtered_assessments[
                filtered_assessments["Department"] == department_filter
            ]

    chart_left, chart_right = st.columns(2)

    with chart_left:
        with st.container(border=True):
            st.subheader("Risk score trend")
            if filtered_assessments.empty:
                st.caption("No assessment records match the filter.")
            else:
                trend = filtered_assessments.copy()
                trend["Assessment date"] = pd.to_datetime(trend["assessment_date"], errors="coerce")
                trend["Burnout score"] = pd.to_numeric(trend["burnout_score"], errors="coerce")
                trend = trend.dropna(subset=["Assessment date", "Burnout score"])
                if trend.empty:
                    st.caption("Assessment dates are not available.")
                else:
                    chart = px.line(
                        trend.sort_values("Assessment date"),
                        x="Assessment date",
                        y="Burnout score",
                        color="risk_category",
                        markers=True,
                        color_discrete_map={"Low": "#198754", "Moderate": "#f0a34a", "High": "#d95c5c"},
                    )
                    chart.update_layout(yaxis_range=[0, 100])
                    st.plotly_chart(chart)

    with chart_right:
        with st.container(border=True):
            st.subheader("Survey completion")
            assessed_count = len(set(filtered_assessments["employee_id"].astype(str))) if not filtered_assessments.empty else 0
            if department_filter == "All":
                eligible_employees = set(employees["employee_id"].astype(str))
            else:
                eligible_employees = set(
                    employees[
                        employees["department"].astype(str) == department_filter
                    ]["employee_id"].astype(str)
                )
            pending_count = max(0, len(eligible_employees - set(filtered_assessments["employee_id"].astype(str))))
            completion = pd.DataFrame(
                {
                    "Status": ["Assessed", "Pending"],
                    "Employees": [assessed_count, pending_count],
                }
            )
            chart = px.pie(
                completion,
                names="Status",
                values="Employees",
                hole=0.55,
                color="Status",
                color_discrete_map={"Assessed": "#198754", "Pending": "#b9c8c0"},
            )
            st.plotly_chart(chart)

    with st.container(border=True):
        st.subheader("Action completion")
        if actions.empty:
            st.caption("No action records are available.")
        else:
            status_counts = actions["status"].value_counts().reindex(
                ["Pending", "In Progress", "Completed"],
                fill_value=0,
            )
            chart = px.bar(
                x=status_counts.index,
                y=status_counts.values,
                labels={"x": "Status", "y": "Actions"},
                color=status_counts.index,
                color_discrete_map={
                    "Pending": "#b9c8c0",
                    "In Progress": "#f0a34a",
                    "Completed": "#198754",
                },
            )
            st.plotly_chart(chart)

    st.subheader("CSV exports")
    assessment_export = assessments.copy()
    assessment_export = assessment_export[
        [
            "assessment_id",
            "employee_id",
            "assessment_date",
            "burnout_score",
            "risk_category",
        ]
    ].rename(columns={
        "assessment_id": "Assessment ID",
        "employee_id": "Employee ID",
        "assessment_date": "Assessment date",
        "burnout_score": "Experimental risk score",
        "risk_category": "Risk category",
    })

    department_export = assessments.copy()
    department_map = employees.set_index("employee_id")["department"].to_dict()
    department_export["Department"] = department_export["employee_id"].map(department_map).fillna("Unknown")
    department_export = department_export[
        ["employee_id", "Department", "assessment_date", "burnout_score", "risk_category"]
    ].rename(columns={
        "employee_id": "Employee ID",
        "assessment_date": "Assessment date",
        "burnout_score": "Experimental risk score",
        "risk_category": "Risk category",
    })

    action_export = actions.copy()
    action_export = action_export[
        [
            "action_id",
            "employee_id",
            "assessment_id",
            "action_description",
            "follow_up_date",
            "status",
            "follow_up_notes",
            "date_created",
        ]
    ]
    action_export = action_export.drop(columns=["assessment_id"])

    export_left, export_center, export_right = st.columns(3)
    export_left.download_button(
        "Download assessment summary",
        assessment_export.to_csv(index=False).encode("utf-8"),
        "assessment_summary.csv",
        "text/csv",
        icon=":material/download:",
    )
    export_center.download_button(
        "Download department report",
        department_export.to_csv(index=False).encode("utf-8"),
        "department_report.csv",
        "text/csv",
        icon=":material/download:",
    )
    export_right.download_button(
        "Download HR actions",
        action_export.to_csv(index=False).encode("utf-8"),
        "hr_actions.csv",
        "text/csv",
        icon=":material/download:",
    )
