from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Employee Burnout Detection",
    page_icon="??",
    layout="wide",
    initial_sidebar_state="collapsed",
)


BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model" / "burnout_model.pkl"
EXPECTED_FEATURES = [
    "Age",
    "DistanceFromHome",
    "EnvironmentSatisfaction",
    "JobInvolvement",
    "JobSatisfaction",
    "OverTime",
    "WorkLifeBalance",
    "BusinessTravel_Travel_Frequently",
    "BusinessTravel_Travel_Rarely",
    "JobRole_Management",
    "JobRole_Operations",
    "JobRole_R&D / Science",
    "JobRole_Sales",
]

LEVEL_LABELS = {
    1: "Very Low",
    2: "Low",
    3: "Moderate",
    4: "High",
}


st.markdown(
    """
    <style>
    :root {
        --bg: #07111f;
        --panel: rgba(11, 18, 32, 0.86);
        --panel-strong: rgba(14, 24, 44, 0.96);
        --border: rgba(148, 163, 184, 0.18);
        --text: #e5eefb;
        --muted: #94a3b8;
        --accent: #38bdf8;
        --accent-2: #6366f1;
        --accent-3: #14b8a6;
    }

    .stApp {
        background:
            radial-gradient(circle at top left, rgba(56, 189, 248, 0.12), transparent 28%),
            radial-gradient(circle at top right, rgba(99, 102, 241, 0.14), transparent 24%),
            linear-gradient(180deg, #09111f 0%, #060c17 100%);
        color: var(--text);
    }

    .block-container {
        max-width: 1260px;
        padding-top: 1.3rem;
        padding-bottom: 2rem;
    }

    .hero {
        border: 1px solid var(--border);
        border-radius: 26px;
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.96), rgba(8, 15, 28, 0.92));
        box-shadow: 0 24px 70px rgba(0, 0, 0, 0.3);
        padding: 1.7rem 1.8rem;
    }

    .hero h1 {
        margin: 0;
        font-size: 2.15rem;
        line-height: 1.08;
        color: var(--text);
    }

    .hero p {
        margin: 0.65rem 0 0;
        color: #b7c5d8;
        max-width: 780px;
        line-height: 1.6;
    }


    .panel {
        background: var(--panel);
        border: 1px solid var(--border);
        border-radius: 22px;
        padding: 1.1rem;
        box-shadow: 0 16px 44px rgba(0, 0, 0, 0.22);
    }

    .panel-strong {
        background: var(--panel-strong);
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 22px;
        padding: 1.1rem;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.24);
    }

    .section-title {
        margin: 0 0 0.85rem 0;
        font-size: 1.02rem;
        font-weight: 700;
        color: var(--text);
        letter-spacing: 0.2px;
    }

    .subtle {
        color: var(--muted);
        font-size: 0.94rem;
        line-height: 1.6;
    }

    .metric-card {
        padding: 1rem;
        border-radius: 18px;
        background: linear-gradient(180deg, rgba(15, 23, 42, 0.96), rgba(9, 16, 29, 0.96));
        border: 1px solid rgba(148, 163, 184, 0.18);
        box-shadow: inset 0 1px 0 rgba(255,255,255,0.03);
    }

    .metric-label {
        font-size: 0.82rem;
        color: var(--muted);
        margin-bottom: 0.3rem;
        letter-spacing: 0.2px;
    }

    .metric-value {
        font-size: 1.95rem;
        font-weight: 800;
        line-height: 1;
        color: var(--text);
    }

    .metric-note {
        margin-top: 0.32rem;
        color: #bfd0e8;
        font-size: 0.82rem;
    }

    .status-chip {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        padding: 0.45rem 0.72rem;
        border-radius: 999px;
        font-size: 0.84rem;
        font-weight: 700;
        border: 1px solid rgba(56, 189, 248, 0.2);
        background: rgba(56, 189, 248, 0.08);
        color: #c8ebff;
    }

    .summary-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 0.8rem;
    }

    .summary-item {
        border-radius: 16px;
        background: rgba(15, 23, 42, 0.94);
        border: 1px solid rgba(148, 163, 184, 0.16);
        padding: 0.9rem 0.95rem;
    }

    .summary-label {
        font-size: 0.8rem;
        color: var(--muted);
        margin-bottom: 0.25rem;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }

    .summary-value {
        font-size: 0.98rem;
        font-weight: 600;
        color: var(--text);
        line-height: 1.4;
    }

    .stButton > button {
        background: linear-gradient(135deg, var(--accent), var(--accent-2));
        color: white;
        border: 0;
        padding: 0.85rem 1.15rem;
        border-radius: 14px;
        font-weight: 700;
        width: 100%;
        box-shadow: 0 14px 30px rgba(56, 189, 248, 0.22);
    }

    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 18px 34px rgba(99, 102, 241, 0.28);
    }

    .stSelectbox div[data-baseweb="select"],
    .stNumberInput input,
    .stSlider [data-baseweb="slider"] {
        background-color: rgba(15, 23, 42, 0.86) !important;
    }

    .stTextInput input,
    .stNumberInput input {
        color: var(--text) !important;
    }

    .stMarkdown, .stCaption, .stRadio, .stSelectbox, .stSlider {
        color: var(--text);
    }

    div[data-testid="stDataFrame"] {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid rgba(148, 163, 184, 0.14);
    }

    .stDataFrame, .stTable {
        background: transparent;
    }

    hr {
        border-color: rgba(148, 163, 184, 0.18);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def load_model_bundle():
    bundle = joblib.load(MODEL_PATH)
    if isinstance(bundle, dict):
        model = bundle["model"]
        features = bundle.get("features", EXPECTED_FEATURES)
    else:
        model = bundle
        features = EXPECTED_FEATURES
    return model, list(features)


def make_input_row(
    age: int,
    distance_from_home: int,
    environment_satisfaction: int,
    job_involvement: int,
    job_satisfaction: int,
    overtime: str,
    work_life_balance: int,
    business_travel: str,
    job_role: str,
):
    row = {feature: 0 for feature in EXPECTED_FEATURES}
    row["Age"] = age
    row["DistanceFromHome"] = distance_from_home
    row["EnvironmentSatisfaction"] = environment_satisfaction
    row["JobInvolvement"] = job_involvement
    row["JobSatisfaction"] = job_satisfaction
    row["OverTime"] = 1 if overtime == "Yes" else 0
    row["WorkLifeBalance"] = work_life_balance

    if business_travel == "Travel Frequently":
        row["BusinessTravel_Travel_Frequently"] = 1
    elif business_travel == "Travel Rarely":
        row["BusinessTravel_Travel_Rarely"] = 1

    if job_role == "Management":
        row["JobRole_Management"] = 1
    elif job_role == "Operations":
        row["JobRole_Operations"] = 1
    elif job_role == "R&D / Science":
        row["JobRole_R&D / Science"] = 1
    elif job_role == "Sales":
        row["JobRole_Sales"] = 1

    return pd.DataFrame([row], columns=EXPECTED_FEATURES)


def humanize_scale(value):
    return f"{value} / 4 ({LEVEL_LABELS.get(value, 'Unknown')})"


def build_summary_items(
    age,
    distance_from_home,
    environment_satisfaction,
    job_involvement,
    job_satisfaction,
    overtime,
    work_life_balance,
    business_travel,
    job_role,
):
    return [
        ("Age", f"{age} years"),
        ("Distance from Home", f"{distance_from_home} km"),
        ("Environment Satisfaction", humanize_scale(environment_satisfaction)),
        ("Job Involvement", humanize_scale(job_involvement)),
        ("Job Satisfaction", humanize_scale(job_satisfaction)),
        ("Overtime", overtime),
        ("Work-Life Balance", humanize_scale(work_life_balance)),
        ("Business Travel", business_travel),
        ("Job Role", job_role),
    ]


def render_summary_grid(items):
    cards = []
    for label, value in items:
        cards.append(
            f'<div class="summary-item"><div class="summary-label">{label}</div><div class="summary-value">{value}</div></div>'
        )
    st.markdown(f'<div class="summary-grid">{"".join(cards)}</div>', unsafe_allow_html=True)


def plot_probability_chart(burnout_prob: float):
    healthy_prob = 1 - burnout_prob
    fig, ax = plt.subplots(figsize=(4.8, 4.8), facecolor="none")
    ax.set_facecolor("none")
    colors = ["#14b8a6", "#38bdf8"]
    ax.pie(
        [burnout_prob, healthy_prob],
        startangle=90,
        counterclock=False,
        colors=colors,
        wedgeprops={"width": 0.28, "edgecolor": "#0b1220"},
    )
    ax.text(0, 0.05, f"{burnout_prob * 100:.1f}%", ha="center", va="center", fontsize=24, fontweight="bold", color="#e5eefb")
    ax.text(0, -0.2, "Burnout Probability", ha="center", va="center", fontsize=11, color="#9fb3cc")
    ax.set_aspect("equal")
    return fig


def plot_feature_importance(_model, feature_names):
    if not hasattr(_model, "feature_importances_"):
        return None
    importance = pd.Series(_model.feature_importances_, index=feature_names).sort_values(ascending=True)
    top = importance.tail(6)
    fig, ax = plt.subplots(figsize=(6.2, 3.8), facecolor="none")
    ax.set_facecolor("none")
    ax.barh(top.index, top.values, color="#38bdf8")
    ax.set_xlim(0, max(top.values) * 1.2 if len(top.values) else 1)
    ax.set_title("Top Feature Importance", color="#e5eefb", pad=12, fontsize=13, fontweight="bold")
    ax.tick_params(colors="#c7d2e2")
    for spine in ax.spines.values():
        spine.set_color("#49617f")
    ax.grid(axis="x", color="#314158", linestyle="--", alpha=0.5)
    plt.tight_layout()
    return fig


try:
    model, feature_names = load_model_bundle()
except Exception as error:
    st.error(f"Could not load the saved model from {MODEL_PATH}.")
    st.exception(error)
    st.stop()

st.markdown(
    """
    <div class="hero">
        <h1>Employee Burnout Dashboard</h1>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div style="margin-top:0.55rem; color:#94a3b8; font-size:0.94rem; line-height:1.6;">
        Predict burnout probability from employee inputs with a clean, professional interface.
    </div>
    """,
    unsafe_allow_html=True,
)

st.write("")

with st.form("burnout_form"):
    st.markdown(
        """
        <div class="panel">
            <div class="section-title">Employee Details</div>
            <div class="subtle">Enter the employee information below and run the model to view the result.</div>
        """,
        unsafe_allow_html=True,
    )
    form_left, form_right = st.columns([1, 1], gap="large")

    with form_left:
        age = st.slider("Age", 18, 60, 30)
        distance_from_home = st.slider("Distance From Home", 0, 30, 8)
        environment_satisfaction = st.slider("Environment Satisfaction", 1, 4, 3)
        job_involvement = st.slider("Job Involvement", 1, 4, 3)
        job_satisfaction = st.slider("Job Satisfaction", 1, 4, 3)

    with form_right:
        overtime = st.selectbox("Overtime", ["No", "Yes"])
        work_life_balance = st.slider("Work-Life Balance", 1, 4, 3)
        business_travel = st.selectbox(
            "Business Travel",
            ["Non-Travel", "Travel Frequently", "Travel Rarely"],
        )
        job_role = st.selectbox(
            "Job Role",
            ["Other / Not listed", "Management", "Operations", "R&D / Science", "Sales"],
        )

    submitted = st.form_submit_button("Predict Burnout")
    st.markdown("</div>", unsafe_allow_html=True)

st.write("")

if submitted:
    input_df = make_input_row(
        age=age,
        distance_from_home=distance_from_home,
        environment_satisfaction=environment_satisfaction,
        job_involvement=job_involvement,
        job_satisfaction=job_satisfaction,
        overtime=overtime,
        work_life_balance=work_life_balance,
        business_travel=business_travel,
        job_role=job_role,
    )

    summary_items = build_summary_items(
        age,
        distance_from_home,
        environment_satisfaction,
        job_involvement,
        job_satisfaction,
        overtime,
        work_life_balance,
        business_travel,
        job_role,
    )

    probability = float(model.predict_proba(input_df)[0][1])
    risk_level = "High" if probability >= 0.7 else "Medium" if probability >= 0.4 else "Low"
    status_color = "#ef4444" if risk_level == "High" else "#f59e0b" if risk_level == "Medium" else "#14b8a6"
    recommendation = (
        "High risk: review workload, overtime, and support needs."
        if risk_level == "High"
        else "Medium risk: monitor workload balance and stress patterns."
        if risk_level == "Medium"
        else "Lower risk: current inputs suggest a more stable pattern."
    )

    result_left, result_right = st.columns([1.05, 0.95], gap="large")

    with result_left:
        st.markdown("<div class=\"panel-strong\">", unsafe_allow_html=True)
        st.markdown(
            f'<span class="status-chip" style="background:{status_color}20;border-color:{status_color}44;color:{status_color};">{risk_level} Burnout Risk</span>',
            unsafe_allow_html=True,
        )
        st.write("")

        metric_col_1, metric_col_2 = st.columns(2)
        metric_col_1.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Burnout Probability</div>
                <div class="metric-value">{probability * 100:.1f}%</div>
                <div class="metric-note">Probability output from the model</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        metric_col_2.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Risk Category</div>
                <div class="metric-value">{risk_level}</div>
                <div class="metric-note">Based on the predicted probability</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.write("")
        st.info(recommendation)
        st.markdown('<div class="section-title">Employee Summary</div>', unsafe_allow_html=True)
        render_summary_grid(summary_items)
        st.markdown("</div>", unsafe_allow_html=True)

    with result_right:
        st.markdown("<div class=\"panel-strong\">", unsafe_allow_html=True)
        st.markdown('<div class="section-title">Burnout Probability</div>', unsafe_allow_html=True)
        st.pyplot(plot_probability_chart(probability), clear_figure=True)
        st.markdown("</div>", unsafe_allow_html=True)

else:
    main_left, main_right = st.columns([1.05, 0.95], gap="large")

    with main_left:
        st.markdown(
            """
            <div class="panel-strong">
                <div class="section-title">Prediction Workspace</div>
                <p class="subtle" style="margin:0;">
                    Fill in the employee details above and click Predict Burnout to see a professional summary, probability result, and model insight.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with main_right:
        st.markdown(
            """
            <div class="panel-strong">
                <div class="section-title">Model Summary</div>
                <p class="subtle" style="margin:0;">
                    The app uses the saved classifier in the model folder and displays burnout probability instead of a simple yes/no result.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.write("")

importance_fig = plot_feature_importance(model, feature_names)
if importance_fig is not None:
    st.markdown("<div class=\"panel-strong\">", unsafe_allow_html=True)
    st.markdown('<div class="section-title">Model Insight</div>', unsafe_allow_html=True)
    st.pyplot(importance_fig, clear_figure=True)
    st.markdown("</div>", unsafe_allow_html=True)
