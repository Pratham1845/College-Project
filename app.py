from pathlib import Path

import altair as alt
import joblib
import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Employee Burnout Detection",
    page_icon=":material/monitor_heart:",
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

FEATURE_LABELS = {
    "DistanceFromHome": "Distance from home",
    "EnvironmentSatisfaction": "Work environment",
    "JobInvolvement": "Job involvement",
    "JobSatisfaction": "Job satisfaction",
    "OverTime": "Overtime",
    "WorkLifeBalance": "Work-life balance",
    "BusinessTravel_Travel_Frequently": "Frequent business travel",
    "BusinessTravel_Travel_Rarely": "Occasional business travel",
    "JobRole_Management": "Management role",
    "JobRole_Operations": "Operations role",
    "JobRole_R&D / Science": "R&D / science role",
    "JobRole_Sales": "Sales role",
}


st.markdown(
    """
    <style>
    :root {
        color-scheme: light;
        --bg: #f3f7f4;
        --panel: #ffffff;
        --panel-strong: #ffffff;
        --border: #dce8e1;
        --text: #17352f;
        --muted: #657b73;
        --accent: #167c69;
        --accent-2: #23a58b;
        --accent-3: #e9b86a;
    }

    .stApp {
        background:
            radial-gradient(circle at 8% 0%, rgba(35, 165, 139, 0.10), transparent 26%),
            radial-gradient(circle at 96% 8%, rgba(233, 184, 106, 0.12), transparent 22%),
            linear-gradient(180deg, #f8faf8 0%, var(--bg) 100%);
        color: var(--text);
    }

    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stHeader"] {
        background-color: transparent;
        color: var(--text);
        border-bottom: none;
        box-shadow: none;
    }

    .block-container {
        max-width: 1320px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .hero {
        position: relative;
        overflow: hidden;
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-radius: 26px;
        background:
            radial-gradient(circle at 88% 18%, rgba(84, 193, 159, 0.22), transparent 26%),
            linear-gradient(120deg, #123f38 0%, #0e302d 58%, #194c41 100%);
        box-shadow: 0 22px 55px rgba(20, 67, 55, 0.18);
        padding: 2.1rem 2.2rem;
    }

    .hero h1 {
        margin: 0;
        font-size: clamp(2rem, 4vw, 2.8rem);
        line-height: 1.08;
        letter-spacing: -0.04em;
        color: #f5fbf7;
    }

    .hero p {
        margin: 0.7rem 0 0;
        color: #c3d9d0;
        max-width: 780px;
        line-height: 1.6;
    }

    .hero-kicker {
        margin-bottom: 0.75rem;
        color: #9de0c6;
        font-size: 0.76rem;
        font-weight: 800;
        letter-spacing: 0.16em;
        text-transform: uppercase;
    }

    .hero-tag {
        display: inline-flex;
        margin-top: 1.2rem;
        padding: 0.42rem 0.75rem;
        border: 1px solid rgba(190, 239, 218, 0.28);
        border-radius: 999px;
        background: rgba(190, 239, 218, 0.09);
        color: #d6f3e5;
        font-size: 0.82rem;
        font-weight: 650;
    }

    .panel {
        background: var(--panel);
        border: 1px solid var(--border);
        border-radius: 20px;
        padding: 1.25rem;
        box-shadow: 0 12px 32px rgba(25, 68, 54, 0.07);
    }

    .panel-strong {
        background: var(--panel-strong);
        border: 1px solid var(--border);
        border-radius: 20px;
        padding: 1.25rem;
        box-shadow: 0 14px 36px rgba(25, 68, 54, 0.08);
    }

    .section-title {
        margin: 0 0 0.85rem 0;
        font-size: 1.02rem;
        font-weight: 700;
        color: var(--text);
        letter-spacing: -0.01em;
    }

    .subtle {
        color: var(--muted);
        font-size: 0.94rem;
        line-height: 1.6;
    }

    .metric-card {
        padding: 1rem;
        border-radius: 16px;
        background: linear-gradient(145deg, #f7fbf8, #edf5f0);
        border: 1px solid #dcebe2;
    }

    .metric-label {
        font-size: 0.82rem;
        color: var(--muted);
        margin-bottom: 0.3rem;
        letter-spacing: 0.03em;
    }

    .metric-value {
        font-size: 1.95rem;
        font-weight: 800;
        line-height: 1;
        color: var(--text);
        letter-spacing: -0.04em;
    }

    .metric-note {
        margin-top: 0.32rem;
        color: #6b8177;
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
        border: 1px solid rgba(22, 124, 105, 0.2);
        background: #eaf5ef;
        color: #176650;
    }

    .summary-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
        gap: 0.8rem;
    }

    .summary-item {
        border-radius: 14px;
        background: #f7faf8;
        border: 1px solid #e3ece6;
        padding: 0.9rem 0.95rem;
    }

    .summary-label {
        font-size: 0.8rem;
        color: var(--muted);
        margin-bottom: 0.25rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }

    .summary-value {
        font-size: 0.98rem;
        font-weight: 600;
        color: var(--text);
        line-height: 1.4;
    }

    .stButton > button {
        min-height: 3.15rem;
        background: linear-gradient(115deg, #155f50, #187b66) !important;
        color: #ffffff !important;
        border: 1px solid #155f50 !important;
        padding: 0.85rem 1.2rem;
        border-radius: 13px;
        font-weight: 700;
        width: 100%;
        box-shadow: 0 10px 22px rgba(22, 124, 105, 0.2);
        transition: transform 160ms ease, box-shadow 160ms ease, filter 160ms ease;
    }

    .stButton > button p {
        color: #ffffff !important;
        font-weight: 700;
    }

    .stButton > button:hover,
    [data-testid="stFormSubmitButton"] button:hover {
        transform: translateY(-2px);
        filter: brightness(1.05);
        box-shadow: 0 14px 28px rgba(22, 124, 105, 0.25);
        color: #ffffff !important;
    }

    .stSelectbox div[data-baseweb="select"] > div,
    .stNumberInput input {
        background-color: #ffffff !important;
        border-color: #d6e4dc !important;
        border-radius: 11px !important;
        color: var(--text) !important;
    }

    .stSelectbox div[data-baseweb="select"] *,
    .stNumberInput input {
        color: var(--text) !important;
    }

    .stSelectbox div[data-baseweb="select"] > div:hover,
    .stNumberInput input:hover {
        border-color: #8ebba6 !important;
    }

    [data-baseweb="popover"],
    [data-baseweb="menu"],
    ul[role="listbox"],
    li[role="option"] {
        background-color: #ffffff !important;
        color: var(--text) !important;
    }

    li[role="option"]:hover,
    li[role="option"][aria-selected="true"] {
        background-color: #eaf5ef !important;
        color: #155f50 !important;
    }

    .stSlider [data-baseweb="slider"] div[role="slider"] {
        background-color: #ffffff;
        border: 2px solid var(--accent);
        box-shadow: 0 1px 5px rgba(22, 124, 105, 0.2);
    }

    .stMarkdown, .stCaption, .stRadio, .stSelectbox, .stSlider, .stNumberInput {
        color: var(--text);
    }

    [data-testid="stForm"] {
        border-color: var(--border);
        background-color: transparent;
    }

    [data-testid="stWidgetLabel"] p {
        color: #294c41;
        font-weight: 600;
    }

    div[data-testid="stAlert"] {
        border-radius: 13px;
        border: 1px solid #d7e9dd;
    }

    div[data-testid="stDataFrame"] {
        border-radius: 14px;
        overflow: hidden;
        border: 1px solid var(--border);
    }

    .stDataFrame, .stTable {
        background: transparent;
    }

    hr {
        border-color: var(--border);
    }

    @media (max-width: 700px) {
        .block-container {
            padding: 1rem 1rem 2rem;
        }

        .hero {
            border-radius: 20px;
            padding: 1.55rem 1.3rem;
        }

        .panel, .panel-strong {
            border-radius: 16px;
            padding: 1rem;
        }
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
    chart_data = pd.DataFrame(
        {
            "category": ["Burnout risk", "Lower risk"],
            "probability": [burnout_prob, 1 - burnout_prob],
        }
    )
    center_data = pd.DataFrame(
        {
            "x": [0, 0],
            "y": [-0.06, 0.2],
            "label": [f"{burnout_prob:.1%}", "burnout risk"],
            "size": [27, 12],
            "color": ["#17352f", "#657b73"],
        }
    )

    ring = (
        alt.Chart(chart_data)
        .mark_arc(innerRadius=76, outerRadius=112, cornerRadius=5, padAngle=0.025)
        .encode(
            theta=alt.Theta("probability:Q", stack=True),
            color=alt.Color(
                "category:N",
                scale=alt.Scale(
                    domain=["Burnout risk", "Lower risk"],
                    range=["#e6b35f", "#38a887"],
                ),
                legend=alt.Legend(
                    title=None,
                    orient="bottom",
                    labelColor="#526b60",
                    symbolType="circle",
                ),
            ),
            order=alt.Order("category:N", sort="ascending"),
            tooltip=[
                alt.Tooltip("category:N", title="Outcome"),
                alt.Tooltip("probability:Q", title="Probability", format=".1%"),
            ],
        )
    )
    center_labels = (
        alt.Chart(center_data)
        .mark_text(fontWeight="bold")
        .encode(
            x=alt.X("x:Q", axis=None, scale=alt.Scale(domain=[-1, 1])),
            y=alt.Y("y:Q", axis=None, scale=alt.Scale(domain=[-1, 1])),
            text="label:N",
            size=alt.Size("size:Q", legend=None),
            color=alt.Color("color:N", scale=None, legend=None),
        )
    )
    return (
        alt.layer(ring, center_labels)
        .resolve_scale(x="independent", y="independent")
        .properties(width=360, height=290)
        .configure_view(stroke=None)
    )


def plot_feature_importance(_model, feature_names):
    if not hasattr(_model, "feature_importances_"):
        return None
    importance = pd.DataFrame(
        {
            "feature": feature_names,
            "importance": _model.feature_importances_,
        }
    )
    importance["label"] = importance["feature"].map(FEATURE_LABELS).fillna(
        importance["feature"]
    )
    top = importance.nlargest(6, "importance").sort_values("importance")
    max_importance = float(top["importance"].max())

    return (
        alt.Chart(top)
        .mark_bar(color="#238a72", cornerRadiusEnd=5, size=18)
        .encode(
            x=alt.X(
                "importance:Q",
                title="Relative importance",
                scale=alt.Scale(domain=[0, max_importance * 1.12], nice=False),
                axis=alt.Axis(format=".0%", grid=True),
            ),
            y=alt.Y(
                "label:N",
                title=None,
                sort=alt.SortField(field="importance", order="ascending"),
                axis=alt.Axis(labelLimit=230, ticks=False, domain=False),
            ),
            tooltip=[
                alt.Tooltip("label:N", title="Factor"),
                alt.Tooltip("importance:Q", title="Relative importance", format=".1%"),
            ],
        )
        .properties(height=230)
        .configure_view(stroke=None)
        .configure_axis(
            labelColor="#526b60",
            titleColor="#526b60",
            gridColor="#e4ede7",
            domainColor="#dce8e1",
            tickColor="#dce8e1",
            labelFontSize=12,
            titleFontSize=12,
        )
    )


try:
    model, feature_names = load_model_bundle()
except Exception as error:
    st.error(f"Could not load the saved model from {MODEL_PATH}.")
    st.exception(error)
    st.stop()

st.markdown(
    """
    <div class="hero">
        <div class="hero-kicker">Workplace wellbeing · model-assisted insight</div>
        <h1>Employee Burnout Dashboard</h1>
        <p>Understand burnout risk earlier with a clear, supportive view of the factors that shape each prediction.</p>
        <div class="hero-tag">A thoughtful starting point for healthier work</div>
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

    submitted = st.form_submit_button(
        "Predict burnout",
        type="primary",
        icon=":material/analytics:",
        width="stretch",
    )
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
        st.altair_chart(
            plot_probability_chart(probability),
            width="stretch",
            theme=None,
        )
        st.markdown("</div>", unsafe_allow_html=True)

else:
    st.markdown(
        """
        <div class="panel-strong">
            <div class="section-title">Ready to check burnout risk?</div>
            <p class="subtle" style="margin:0;">
                Complete the employee details above, then select <strong>Predict burnout</strong> to view the result and supporting insights.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.write("")

importance_fig = plot_feature_importance(model, feature_names)
if importance_fig is not None:
    st.markdown("<div class=\"panel-strong\">", unsafe_allow_html=True)
    st.markdown('<div class="section-title">What influenced the model</div>', unsafe_allow_html=True)
    st.altair_chart(importance_fig, width="stretch", theme=None)
    st.caption(
        "These values show relative importance across the model, not causes or a personal explanation for an individual prediction."
    )
    st.markdown("</div>", unsafe_allow_html=True)
