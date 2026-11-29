"""Create clearly labelled demo CSV records for viva demonstration.

This script intentionally populates only the application CSV files. It does not
change or use the existing attrition model.
"""

from data_manager import (
    append_action,
    append_assessment,
    append_employee,
    read_actions,
    read_assessments,
    read_employees,
    utc_now_string,
)


DEMO_EMPLOYEES = [
    ("DEMO-001", "Demo Employee A", "Engineering", "Software Associate", "demo.a@example.com"),
    ("DEMO-002", "Demo Employee B", "Human Resources", "HR Executive", "demo.b@example.com"),
    ("DEMO-003", "Demo Employee C", "Operations", "Operations Analyst", "demo.c@example.com"),
]


def employee_id_exists(employee_id):
    return employee_id in set(read_employees()["employee_id"].astype(str))


def generate():
    for employee_id, name, department, designation, email in DEMO_EMPLOYEES:
        if not employee_id_exists(employee_id):
            append_employee(
                {
                    "employee_id": employee_id,
                    "employee_name": name,
                    "department": department,
                    "designation": designation,
                    "email": email,
                    "date_added": utc_now_string(),
                }
            )

    demo_assessments = [
        ("DEMO-001", "DEMO-ASS-001", [1, 1, 2, 1, 2, 1, 1, 5, 5, 5], 14, "Low"),
        ("DEMO-002", "DEMO-ASS-002", [3, 3, 3, 3, 3, 3, 3, 3, 3, 3], 50, "Moderate"),
        ("DEMO-003", "DEMO-ASS-003", [5, 5, 5, 5, 5, 5, 5, 1, 1, 1], 86, "High"),
    ]

    existing_assessment_ids = set(read_assessments()["assessment_id"].astype(str))
    for employee_id, assessment_id, answers, score, category in demo_assessments:
        if assessment_id not in existing_assessment_ids:
            append_assessment(
                {
                    "assessment_id": assessment_id,
                    "employee_id": employee_id,
                    "assessment_date": utc_now_string(),
                    "q1": answers[0],
                    "q2": answers[1],
                    "q3": answers[2],
                    "q4": answers[3],
                    "q5": answers[4],
                    "q6": answers[5],
                    "q7": answers[6],
                    "q8": answers[7],
                    "q9": answers[8],
                    "q10": answers[9],
                    "burnout_score": score,
                    "risk_category": category,
                }
            )

    existing_action_ids = set(read_actions()["action_id"].astype(str))
    if "DEMO-ACTION-001" not in existing_action_ids:
        append_action(
            {
                "action_id": "DEMO-ACTION-001",
                "employee_id": "DEMO-003",
                "assessment_id": "DEMO-ASS-003",
                "action_description": "DEMO: Arrange a confidential wellbeing discussion and review current workload.",
                "follow_up_date": "2026-12-15",
                "status": "In Progress",
                "follow_up_notes": "Demo follow-up note for viva demonstration.",
                "date_created": utc_now_string(),
            }
        )

    print("Demo records were added to the application CSV files.")


if __name__ == "__main__":
    generate()
