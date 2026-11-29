import pandas as pd
import streamlit as st

from data_manager import (
    append_employee,
    read_assessments,
    read_actions,
    read_employees,
    replace_actions,
    replace_assessments,
    replace_employees,
    unique_employee_id,
    utc_now_string,
)


st.title("Employee management")
employees = read_employees()

tab_add, tab_view = st.tabs(["Add employee", "Employee records"])

with tab_add:
    with st.form("add_employee", clear_on_submit=True):
        left, right = st.columns(2)
        with left:
            employee_id = st.text_input("Employee ID", placeholder="Leave blank to generate")
            employee_name = st.text_input("Employee name")
            department = st.text_input("Department")
        with right:
            designation = st.text_input("Designation")
            email = st.text_input("Email (optional)")
        submitted = st.form_submit_button("Add employee", icon=":material/person_add:", type="primary")

    if submitted:
        employee_id = employee_id.strip() or unique_employee_id()
        employee_name = employee_name.strip()
        department = department.strip()
        designation = designation.strip()
        email = email.strip()

        if not employee_name or not department or not designation:
            st.error("Employee name, department and designation are required.")
        elif employee_id in set(employees["employee_id"].astype(str)):
            st.error("This employee ID already exists.")
        elif email and ("@" not in email or "." not in email):
            st.error("Enter a valid email address or leave the email blank.")
        else:
            append_employee(
                {
                    "employee_id": employee_id,
                    "employee_name": employee_name,
                    "department": department,
                    "designation": designation,
                    "email": email,
                    "date_added": utc_now_string(),
                }
            )
            st.success(f"Employee {employee_name} ({employee_id}) was added.")
            st.rerun()

with tab_view:
    employees = read_employees()
    if employees.empty:
        st.info("No employees have been registered yet.")
    else:
        search = st.text_input("Search by name or employee ID", key="employee_search")
        departments = ["All"] + sorted(
            employee for employee in employees["department"].dropna().unique().tolist()
            if str(employee).strip()
        )
        department_filter = st.selectbox("Department", departments)

        filtered = employees.copy()
        if department_filter != "All":
            filtered = filtered[filtered["department"] == department_filter]
        if search.strip():
            term = search.strip().lower()
            filtered = filtered[
                filtered["employee_name"].astype(str).str.lower().str.contains(term, na=False)
                | filtered["employee_id"].astype(str).str.lower().str.contains(term, na=False)
            ]

        st.dataframe(
            filtered,
            hide_index=True,
            column_config={
                "email": st.column_config.TextColumn("Email"),
                "date_added": st.column_config.TextColumn("Date added"),
            },
        )

        if filtered.empty:
            st.caption("No employees match the current filters.")
        else:
            selected_id = st.selectbox(
                "Select employee",
                filtered["employee_id"].astype(str).tolist(),
                format_func=lambda employee_id: (
                    f"{employee_id} — "
                    f"{filtered.loc[filtered['employee_id'].astype(str) == employee_id, 'employee_name'].iloc[0]}"
                ),
                key="selected_employee",
            )
            record = employees[employees["employee_id"].astype(str) == selected_id].iloc[0]

            with st.expander("Employee details and assessment history", expanded=True):
                detail_left, detail_right = st.columns(2)
                detail_left.write(f"**Name:** {record['employee_name']}")
                detail_left.write(f"**Department:** {record['department']}")
                detail_right.write(f"**Designation:** {record['designation']}")
                detail_right.write(f"**Email:** {record['email'] or 'Not provided'}")

                assessments = read_assessments()
                history = assessments[
                    assessments["employee_id"].astype(str) == selected_id
                ].copy()
                if history.empty:
                    st.caption("No assessment history for this employee.")
                else:
                    history["Assessment date"] = history["assessment_date"]
                    history["Risk score"] = pd.to_numeric(history["burnout_score"], errors="coerce")
                    history["Risk category"] = history["risk_category"]
                    st.dataframe(
                        history[["Assessment date", "Risk score", "Risk category"]],
                        hide_index=True,
                        column_config={"Risk score": st.column_config.NumberColumn(format="%d")},
                    )

            with st.expander("Edit employee"):
                with st.form("edit_employee"):
                    edit_name = st.text_input("Employee name", value=str(record["employee_name"]))
                    edit_department = st.text_input("Department", value=str(record["department"]))
                    edit_designation = st.text_input("Designation", value=str(record["designation"]))
                    edit_email = st.text_input("Email (optional)", value=str(record["email"]) if pd.notna(record["email"]) else "")
                    edit_submitted = st.form_submit_button("Save changes", icon=":material/save:")

                if edit_submitted:
                    if not edit_name.strip() or not edit_department.strip() or not edit_designation.strip():
                        st.error("Employee name, department and designation are required.")
                    elif edit_email.strip() and ("@" not in edit_email or "." not in edit_email):
                        st.error("Enter a valid email address or leave the email blank.")
                    else:
                        updated = read_employees()
                        mask = updated["employee_id"].astype(str) == selected_id
                        updated.loc[mask, "employee_name"] = edit_name.strip()
                        updated.loc[mask, "department"] = edit_department.strip()
                        updated.loc[mask, "designation"] = edit_designation.strip()
                        updated.loc[mask, "email"] = edit_email.strip()
                        replace_employees(updated)
                        st.success("Employee information was updated.")
                        st.rerun()

            with st.expander("Delete employee"):
                st.warning(
                    "This deletes the employee and also removes associated assessments and action records "
                    "to keep the CSV data consistent."
                )
                confirm = st.checkbox(
                    "I confirm deletion of this employee and associated records",
                    key="delete_employee_confirm",
                )
                if st.button("Delete employee", type="secondary", icon=":material/delete:", disabled=not confirm):
                    updated_employees = read_employees()
                    updated_assessments = read_assessments()
                    updated_actions = read_actions()

                    replace_employees(
                        updated_employees[
                            updated_employees["employee_id"].astype(str) != selected_id
                        ]
                    )
                    replace_assessments(
                        updated_assessments[
                            updated_assessments["employee_id"].astype(str) != selected_id
                        ]
                    )
                    replace_actions(
                        updated_actions[
                            updated_actions["employee_id"].astype(str) != selected_id
                        ]
                    )
                    st.success("Employee and associated records were deleted.")
                    st.rerun()
