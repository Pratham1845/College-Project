import pandas as pd
import plotly.express as px
import streamlit as st

from data_manager import read_assessments, read_employees


RISK_COLORS = {"Low": "#198754", "Moderate": "#e6a23c", "High": "#d95c5c"}


def latest_assessment_per_employee(frame):
    if frame.empty:
        return frame
    frame = frame.copy()
    frame["_date"] = pd.to_datetime(frame["assessment_date"], errors="coerce")
    return (
        frame.sort_values("_date")
        .drop_duplicates("employee_id", keep="last")
        .drop(columns="_date")
    )


def style_chart(chart, height=330):
    chart.update_layout(
        height=height,
        margin=dict(l=12, r=12, t=18, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#52647d", family="sans-serif"),
        legend_title_text="",
    )
    return chart


employees = read_employees()
assessments = read_assessments()
if not assessments.empty:
    assessments["burnout_score"] = pd.to_numeric(
        assessments["burnout_score"], errors="coerce"
    )

latest = latest_assessment_per_employee(assessments)
employee_ids = set(employees["employee_id"].dropna().astype(str))
assessed_ids = set(latest["employee_id"].dropna().astype(str))

low_count = int((latest["risk_category"] == "Low").sum()) if not latest.empty else 0
moderate_count = int((latest["risk_category"] == "Moderate").sum()) if not latest.empty else 0
high_count = int((latest["risk_category"] == "High").sum()) if not latest.empty else 0
pending_count = max(0, len(employee_ids - assessed_ids))
average_score = (
    round(float(latest["burnout_score"].mean()), 1)
    if not latest.empty and latest["burnout_score"].notna().any()
    else None
)
completion_rate = len(assessed_ids) / len(employee_ids) if employee_ids else 0

st.markdown(
    """
    <div class="dashboard-hero">
        <div class="dashboard-eyebrow">EMPLOYEE WELLBEING OVERVIEW</div>
        <h1>HR dashboard</h1>
        <p>Understand current survey coverage, review reported risk patterns, and plan supportive follow-up.</p>
        <span class="dashboard-tag">Live CSV summary · Experimental indicators</span>
    </div>
    """,
    unsafe_allow_html=True,
)

st.write("")
st.subheader("Workforce snapshot")
with st.container(horizontal=True):
    st.metric("Registered employees", len(employee_ids), border=True)
    st.metric("Employees assessed", len(assessed_ids), border=True)
    st.metric("High risk", high_count, border=True)
    st.metric("Moderate risk", moderate_count, border=True)

with st.container(horizontal=True):
    st.metric("Low risk", low_count, border=True)
    st.metric("Pending survey", pending_count, border=True)
    st.metric("Average score", f"{average_score}/100" if average_score is not None else "—", border=True)

if employees.empty and assessments.empty:
    st.info(
        "No employee or assessment records yet. Add employees and complete surveys to populate this dashboard."
    )
else:
    summary_left, summary_right = st.columns(2)
    with summary_left, st.container(border=True):
        st.subheader("Survey completion")
        st.progress(
            completion_rate,
            text=f"{len(assessed_ids)} of {len(employee_ids)} employees assessed",
        )
        st.caption(
            "Employees without an assessment remain pending and are not counted as low risk."
        )

    with summary_right, st.container(border=True):
        st.subheader("Average experimental score")
        if average_score is None:
            st.caption("No valid assessment scores are available.")
        else:
            st.progress(average_score / 100, text=f"{average_score} / 100")
            st.caption(
                "A survey-based indicator for supportive follow-up, not a diagnosis or probability."
            )

    chart_left, chart_right = st.columns(2)

    with chart_left:
        with st.container(border=True):
            st.subheader("Latest risk distribution")
            st.caption("One most recent assessment per employee.")
            if latest.empty:
                st.caption("No assessments are available yet.")
            else:
                counts = latest["risk_category"].value_counts().reindex(
                    ["Low", "Moderate", "High"], fill_value=0
                )
                chart = px.pie(
                    names=counts.index,
                    values=counts.values,
                    hole=0.64,
                    color=counts.index,
                    color_discrete_map=RISK_COLORS,
                )
                chart.update_traces(
                    textposition="inside",
                    textinfo="label+value",
                    hovertemplate="%{label}: %{value} employees<extra></extra>",
                )
                st.plotly_chart(style_chart(chart))

    with chart_right:
        with st.container(border=True):
            st.subheader("Department risk comparison")
            st.caption("Latest employee assessment, grouped by department.")
            if latest.empty:
                st.caption("No assessments are available yet.")
            else:
                department_map = employees.set_index("employee_id")["department"].to_dict()
                department_risk = latest.copy()
                department_risk["Department"] = (
                    department_risk["employee_id"].map(department_map).fillna("Unknown")
                )
                department_risk = (
                    department_risk.groupby(["Department", "risk_category"])
                    .size()
                    .reset_index(name="Employees")
                )
                chart = px.bar(
                    department_risk,
                    x="Employees",
                    y="Department",
                    color="risk_category",
                    barmode="stack",
                    orientation="h",
                    color_discrete_map=RISK_COLORS,
                    category_orders={"risk_category": ["Low", "Moderate", "High"]},
                )
                chart.update_xaxes(
                    showgrid=True,
                    gridcolor="#e8edf5",
                    title=None,
                    dtick=1,
                )
                chart.update_yaxes(showgrid=False, title=None, automargin=True)
                st.plotly_chart(style_chart(chart))

    with st.container(border=True):
        st.subheader("Recent employee assessments")
        st.caption("Most recent saved assessment for each employee.")
        if latest.empty:
            st.caption("No assessment history exists.")
        else:
            names = employees.set_index("employee_id")["employee_name"].to_dict()
            departments = employees.set_index("employee_id")["department"].to_dict()
            recent = latest.copy()
            recent["Employee"] = recent["employee_id"].map(names).fillna("Unknown")
            recent["Department"] = recent["employee_id"].map(departments).fillna("Unknown")
            recent["Assessment date"] = recent["assessment_date"]
            recent["Risk score"] = recent["burnout_score"]
            recent["Risk category"] = recent["risk_category"]
            st.dataframe(
                recent[
                    [
                        "Employee",
                        "employee_id",
                        "Department",
                        "Assessment date",
                        "Risk score",
                        "Risk category",
                    ]
                ]
                .rename(columns={"employee_id": "Employee ID"})
                .sort_values("Assessment date", ascending=False),
                hide_index=True,
                column_config={
                    "Risk score": st.column_config.ProgressColumn(
                        min_value=0,
                        max_value=100,
                        format="%d",
                    ),
                    "Risk category": st.column_config.TextColumn(),
                },
            )
