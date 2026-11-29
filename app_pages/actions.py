import pandas as pd
import streamlit as st

from data_manager import (
    append_action,
    read_actions,
    read_assessments,
    read_employees,
    replace_actions,
    unique_action_id,
    utc_now_string,
)


st.title("Prevention and action centre")
employees = read_employees()

if employees.empty:
    st.info("Add employees before creating action plans.")
else:
    tab_create, tab_history = st.tabs(["Create action", "Action history"])

    with tab_create:
        employee_id = st.selectbox(
            "Employee",
            employees["employee_id"].astype(str).tolist(),
            format_func=lambda value: (
                f"{value} — "
                f"{employees.loc[employees['employee_id'].astype(str) == value, 'employee_name'].iloc[0]}"
            ),
        )
        assessments = read_assessments()
        employee_assessments = assessments[
            assessments["employee_id"].astype(str) == employee_id
        ]
        assessment_id = ""
        if not employee_assessments.empty:
            assessment_id = st.selectbox(
                "Related assessment",
                ["None"] + employee_assessments["assessment_id"].astype(str).tolist(),
            )
            if assessment_id == "None":
                assessment_id = ""

        with st.form("create_action"):
            description = st.text_area(
                "Action description",
                placeholder="Example: Arrange a confidential wellbeing check-in and review workload.",
            )
            follow_up_date = st.date_input("Follow-up date")
            status = st.selectbox("Status", ["Pending", "In Progress", "Completed"])
            notes = st.text_area("Follow-up notes (optional)")
            submitted = st.form_submit_button("Create action plan", icon=":material/add_task:")

        if submitted:
            if not description.strip():
                st.error("Action description is required.")
            else:
                append_action(
                    {
                        "action_id": unique_action_id(),
                        "employee_id": employee_id,
                        "assessment_id": assessment_id,
                        "action_description": description.strip(),
                        "follow_up_date": str(follow_up_date),
                        "status": status,
                        "follow_up_notes": notes.strip(),
                        "date_created": utc_now_string(),
                    }
                )
                st.success("The supportive action plan was created.")
                st.rerun()

    with tab_history:
        actions = read_actions()
        if actions.empty:
            st.info("No action plans have been created yet.")
        else:
            names = employees.set_index("employee_id")["employee_name"].to_dict()
            departments = employees.set_index("employee_id")["department"].to_dict()
            display = actions.copy()
            display["Employee"] = display["employee_id"].map(names).fillna("Unknown")
            display["Department"] = display["employee_id"].map(departments).fillna("Unknown")
            display["Description"] = display["action_description"]
            display["Follow-up date"] = display["follow_up_date"]
            display["Status"] = display["status"]
            display["Notes"] = display["follow_up_notes"]

            status_filter = st.selectbox("Filter by status", ["All", "Pending", "In Progress", "Completed"])
            if status_filter != "All":
                display = display[display["Status"] == status_filter]

            if display.empty:
                st.caption("No action records match this filter.")
            else:
                st.dataframe(
                    display[
                        [
                            "action_id",
                            "Employee",
                            "Department",
                            "Description",
                            "Follow-up date",
                            "Status",
                            "Notes",
                            "date_created",
                        ]
                    ].rename(columns={
                        "action_id": "Action ID",
                        "date_created": "Date created",
                    }),
                    hide_index=True,
                )

                action_ids = display["action_id"].astype(str).tolist()
                selected_action = st.selectbox("Select action to update", action_ids)
                action_row = actions[
                    actions["action_id"].astype(str) == selected_action
                ].iloc[0]

                with st.expander("Update action", expanded=True):
                    with st.form("update_action"):
                        updated_status = st.selectbox(
                            "Status",
                            ["Pending", "In Progress", "Completed"],
                            index=["Pending", "In Progress", "Completed"].index(
                                str(action_row["status"])
                            ),
                        )
                        updated_notes = st.text_area(
                            "Follow-up notes",
                            value=str(action_row["follow_up_notes"])
                            if pd.notna(action_row["follow_up_notes"])
                            else "",
                        )
                        updated = st.form_submit_button("Save update", icon=":material/save:")

                    if updated:
                        all_actions = read_actions()
                        mask = all_actions["action_id"].astype(str) == selected_action
                        all_actions.loc[mask, "status"] = updated_status
                        all_actions.loc[mask, "follow_up_notes"] = updated_notes.strip()
                        replace_actions(all_actions)
                        st.success("Action status and follow-up notes were updated.")
                        st.rerun()
