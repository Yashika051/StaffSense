import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


# ---------------------------------------------------------
# Page setup
# ---------------------------------------------------------

st.set_page_config(
    page_title="StaffSense",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------------------------------------------------
# Load data
# ---------------------------------------------------------

@st.cache_data
def load_data():
    forecasts = pd.read_csv(
        "data/forecast_results.csv",
        parse_dates=["date"]
    )

    gaps = pd.read_csv(
        "data/staffing_gaps.csv",
        parse_dates=["date"]
    )

    recommendations = pd.read_csv(
        "data/staff_recommendations.csv",
        parse_dates=["date"]
    )

    roster = pd.read_csv("data/staff_roster.csv")

    recommendations = recommendations.merge(
        roster[
            [
                "staff_id",
                "skill",
                "overtime_risk"
            ]
        ],
        on="staff_id",
        how="left"
    )

    return forecasts, gaps, recommendations, roster


forecasts, gaps, recommendations, roster = load_data()


# ---------------------------------------------------------
# Styling
# ---------------------------------------------------------

st.markdown(
    """
    <style>
        :root {
            --background: #F4F7F9;
            --surface: #FFFFFF;
            --text: #17212B;
            --secondary: #667085;
            --teal: #0D9488;
            --teal-dark: #0F766E;
            --blue: #2563EB;
            --red: #DC2626;
            --amber: #D97706;
            --green: #16A34A;
            --purple: #7C3AED;
            --border: #E4E9EE;
        }

        .stApp {
            background:
                radial-gradient(
                    circle at 80% 0%,
                    rgba(13, 148, 136, 0.07),
                    transparent 25%
                ),
                var(--background);
        }

        .block-container {
            max-width: 1450px;
            padding-top: 1.5rem;
            padding-bottom: 4rem;
        }

        #MainMenu {
            visibility: hidden;
        }

        footer {
            visibility: hidden;
        }

        [data-testid="stSidebar"] {
            background: #FFFFFF;
            border-right: 1px solid var(--border);
        }

        [data-testid="stSidebar"] > div:first-child {
            padding-top: 1.5rem;
        }

        [data-testid="stSidebar"] label {
            color: var(--text);
            font-weight: 600;
        }

        div[data-baseweb="select"] > div {
            background: #F8FAFB;
            border: 1px solid var(--border);
            border-radius: 10px;
            min-height: 48px;
        }

        .sidebar-brand {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 2rem;
        }

        .sidebar-logo {
            height: 42px;
            width: 42px;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 12px;
            background: linear-gradient(
                135deg,
                var(--teal),
                var(--teal-dark)
            );
            color: white;
            font-weight: 800;
            font-size: 17px;
            box-shadow: 0 7px 18px rgba(13, 148, 136, 0.25);
        }

        .sidebar-name {
            font-size: 1.25rem;
            font-weight: 800;
            color: var(--text);
            line-height: 1.1;
        }

        .sidebar-caption {
            color: var(--secondary);
            font-size: 0.76rem;
            margin-top: 3px;
        }

        .sidebar-heading {
            font-size: 0.72rem;
            letter-spacing: 0.11em;
            font-weight: 800;
            color: var(--secondary);
            margin-top: 1.3rem;
            margin-bottom: 0.8rem;
        }

        .model-status {
            background: #ECFDF5;
            border: 1px solid #BBF7D0;
            border-radius: 11px;
            padding: 12px 14px;
            margin-top: 2rem;
            color: #166534;
            font-size: 0.84rem;
            font-weight: 600;
        }

        .status-dot {
            display: inline-block;
            width: 8px;
            height: 8px;
            margin-right: 7px;
            border-radius: 50%;
            background: var(--green);
            box-shadow: 0 0 0 4px rgba(22, 163, 74, 0.12);
        }

        .hero {
            background:
                linear-gradient(
                    115deg,
                    #123A3A 0%,
                    #0F766E 55%,
                    #0D9488 100%
                );
            border-radius: 22px;
            padding: 29px 32px;
            color: white;
            margin-bottom: 1.4rem;
            box-shadow: 0 16px 38px rgba(15, 118, 110, 0.18);
            position: relative;
            overflow: hidden;
        }

        .hero::after {
            content: "";
            position: absolute;
            width: 280px;
            height: 280px;
            border-radius: 50%;
            right: -90px;
            top: -150px;
            background: rgba(255, 255, 255, 0.08);
        }

        .hero-eyebrow {
            color: #CCFBF1;
            font-size: 0.76rem;
            letter-spacing: 0.12em;
            font-weight: 800;
            text-transform: uppercase;
            margin-bottom: 7px;
        }

        .hero-title {
            font-size: 2.25rem;
            font-weight: 800;
            line-height: 1.2;
            margin: 0;
            color: white;
        }

        .hero-subtitle {
            color: #D9F7F3;
            font-size: 1rem;
            margin-top: 7px;
            max-width: 720px;
        }

        .hero-context {
            display: inline-block;
            margin-top: 17px;
            background: rgba(255, 255, 255, 0.13);
            border: 1px solid rgba(255, 255, 255, 0.19);
            border-radius: 9px;
            padding: 8px 12px;
            color: white;
            font-size: 0.84rem;
            font-weight: 600;
        }

        .kpi-card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 18px 18px 17px 18px;
            min-height: 145px;
            box-shadow: 0 6px 20px rgba(23, 33, 43, 0.045);
            position: relative;
            overflow: hidden;
        }

        .kpi-card::before {
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: var(--accent);
        }

        .kpi-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .kpi-icon {
            width: 38px;
            height: 38px;
            display: flex;
            justify-content: center;
            align-items: center;
            background: var(--icon-background);
            border-radius: 11px;
            font-size: 19px;
        }

        .kpi-label {
            color: var(--secondary);
            font-size: 0.82rem;
            font-weight: 700;
        }

        .kpi-value {
            color: var(--text);
            font-size: 2rem;
            font-weight: 800;
            line-height: 1;
            margin-top: 16px;
        }

        .kpi-caption {
            color: var(--secondary);
            font-size: 0.76rem;
            margin-top: 8px;
        }

        .alert-box {
            border-radius: 14px;
            padding: 15px 18px;
            margin-top: 1.15rem;
            margin-bottom: 1.35rem;
            display: flex;
            align-items: center;
            gap: 12px;
            font-weight: 650;
            font-size: 0.92rem;
        }

        .alert-success {
            background: #ECFDF5;
            color: #166534;
            border: 1px solid #BBF7D0;
        }

        .alert-warning {
            background: #FFFBEB;
            color: #92400E;
            border: 1px solid #FDE68A;
        }

        .alert-critical {
            background: #FEF2F2;
            color: #991B1B;
            border: 1px solid #FECACA;
        }

        .section-heading {
            color: var(--text);
            font-size: 1.18rem;
            font-weight: 800;
            margin-bottom: 2px;
        }

        .section-caption {
            color: var(--secondary);
            font-size: 0.82rem;
            margin-bottom: 12px;
        }

        [data-testid="stVerticalBlockBorderWrapper"] {
            background: var(--surface);
            border-color: var(--border);
            border-radius: 17px;
            box-shadow: 0 5px 18px rgba(23, 33, 43, 0.04);
        }

        .snapshot-label {
            color: var(--secondary);
            font-size: 0.76rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.07em;
            margin-top: 14px;
        }

        .snapshot-value {
            color: var(--text);
            font-size: 1.1rem;
            font-weight: 750;
            margin-top: 3px;
        }

        .status-pill {
            display: inline-block;
            border-radius: 100px;
            padding: 7px 12px;
            font-size: 0.76rem;
            font-weight: 750;
            margin-top: 10px;
        }

        .pill-good {
            background: #DCFCE7;
            color: #166534;
        }

        .pill-warning {
            background: #FEF3C7;
            color: #92400E;
        }

        .pill-critical {
            background: #FEE2E2;
            color: #991B1B;
        }

        .recommendation-card {
            background: #FFFFFF;
            border: 1px solid var(--border);
            border-radius: 15px;
            padding: 17px;
            min-height: 215px;
            box-shadow: 0 5px 16px rgba(23, 33, 43, 0.04);
        }

        .recommendation-rank {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 31px;
            height: 31px;
            border-radius: 9px;
            background: #CCFBF1;
            color: var(--teal-dark);
            font-weight: 850;
            font-size: 0.8rem;
        }

        .recommendation-name {
            color: var(--text);
            font-size: 1.02rem;
            font-weight: 800;
            margin-top: 14px;
        }

        .recommendation-skill {
            color: var(--secondary);
            font-size: 0.79rem;
            margin-top: 3px;
        }

        .score-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-top: 16px;
            padding-top: 13px;
            border-top: 1px solid var(--border);
        }

        .score-number {
            color: var(--teal-dark);
            font-size: 1.25rem;
            font-weight: 850;
        }

        .score-label {
            color: var(--secondary);
            font-size: 0.72rem;
        }

        .recommendation-reason {
            color: var(--secondary);
            font-size: 0.76rem;
            margin-top: 12px;
            line-height: 1.45;
        }

        .empty-state {
            text-align: center;
            background: white;
            border: 1px dashed #CBD5E1;
            border-radius: 15px;
            padding: 35px;
            color: var(--secondary);
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background: #EAF0F2;
            padding: 5px;
            border-radius: 12px;
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 9px;
            padding: 8px 17px;
            font-weight: 700;
        }

        .stTabs [aria-selected="true"] {
            background: white;
            color: var(--teal-dark);
            box-shadow: 0 2px 7px rgba(23, 33, 43, 0.08);
        }

        [data-testid="stDataFrame"] {
            border: 1px solid var(--border);
            border-radius: 13px;
            overflow: hidden;
        }
    </style>
    """,
    unsafe_allow_html=True
)


# ---------------------------------------------------------
# Sidebar
# ---------------------------------------------------------

st.sidebar.markdown(
    """
    <div class="sidebar-brand">
        <div class="sidebar-logo">SS</div>
        <div>
            <div class="sidebar-name">StaffSense</div>
            <div class="sidebar-caption">Workforce Intelligence</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.markdown(
    '<div class="sidebar-heading">SHIFT CONTROLS</div>',
    unsafe_allow_html=True
)

selected_ward = st.sidebar.selectbox(
    "Ward",
    sorted(forecasts["ward"].unique())
)

selected_shift = st.sidebar.selectbox(
    "Shift",
    ["Morning", "Evening", "Night"]
)

available_dates = sorted(
    forecasts["date"].dt.date.unique()
)

selected_date = st.sidebar.selectbox(
    "Forecast date",
    available_dates,
    index=len(available_dates) - 1
)

surge_percentage = st.sidebar.slider(
    "Simulated demand surge",
    min_value=0,
    max_value=60,
    value=0,
    step=5,
    help="Temporarily increase predicted patient demand to test staffing readiness."
)
selected_timestamp = pd.Timestamp(selected_date)

st.sidebar.markdown(
    """
    <div class="model-status">
        <span class="status-dot"></span>
        Forecasting model active
    </div>
    """,
    unsafe_allow_html=True
)


# ---------------------------------------------------------
# Selected shift data
# ---------------------------------------------------------

selected_forecast = forecasts[
    (forecasts["date"] == selected_timestamp)
    & (forecasts["ward"] == selected_ward)
    & (forecasts["shift"] == selected_shift)
]

selected_gap = gaps[
    (gaps["date"] == selected_timestamp)
    & (gaps["ward"] == selected_ward)
    & (gaps["shift"] == selected_shift)
]




if not selected_forecast.empty:
    forecast_row = selected_forecast.iloc[0]

    base_predicted_patients = int(
        round(forecast_row["predicted_patient_count"])
    )

    predicted_patients = math.ceil(
        base_predicted_patients
        * (1 + surge_percentage / 100)
    )

    actual_patients = int(forecast_row["patient_count"])

else:
    base_predicted_patients = 0
    predicted_patients = 0
    actual_patients = 0

ratio_lookup = {
    "Emergency": 4,
    "ICU": 2,
    "General": 6,
    "Maternity": 4
}

scheduled_lookup = {
    "Emergency": 10,
    "ICU": 6,
    "General": 8,
    "Maternity": 5
}

required_staff = max(
    1,
    math.ceil(
        predicted_patients / ratio_lookup[selected_ward]
    )
)

scheduled_staff = scheduled_lookup[selected_ward]

staffing_gap = max(
    0,
    required_staff - scheduled_staff
)

def generate_live_recommendations(ward, gap, staff_roster):
    columns = [
        "recommendation_rank",
        "staff_name",
        "skill",
        "weekly_hours_before",
        "consecutive_shifts_before",
        "days_since_last_call_in",
        "recommendation_score",
        "reason"
    ]

    if gap <= 0:
        return pd.DataFrame(columns=columns)

    eligible_staff = staff_roster[
        (staff_roster["primary_ward"] == ward)
        & (staff_roster["available"] == 1)
    ].copy()

    def calculate_score(staff):
        score = 40
        reasons = ["matching ward skill"]

        workload_score = max(
            0,
            40 - staff["weekly_hours"]
        )
        score += workload_score

        if staff["weekly_hours"] <= 32:
            reasons.append("low weekly workload")
        elif staff["weekly_hours"] <= 40:
            reasons.append("manageable workload")

        call_in_score = min(
            staff["days_since_last_call_in"],
            30
        )
        score += call_in_score

        if staff["days_since_last_call_in"] >= 20:
            reasons.append("not recently called in")

        score -= staff["consecutive_shifts"] * 7

        if staff["consecutive_shifts"] >= 3:
            reasons.append("fatigue risk")

        if staff["weekly_hours"] + 8 > 40:
            score -= 25
            reasons.append("overtime risk")

        return pd.Series([
            round(score, 2),
            ", ".join(reasons)
        ])

    eligible_staff[
        ["recommendation_score", "reason"]
    ] = eligible_staff.apply(
        calculate_score,
        axis=1
    )

    eligible_staff = eligible_staff.sort_values(
        "recommendation_score",
        ascending=False
    ).head(gap)

    eligible_staff["recommendation_rank"] = range(
        1,
        len(eligible_staff) + 1
    )

    eligible_staff["weekly_hours_before"] = eligible_staff[
        "weekly_hours"
    ]

    eligible_staff["consecutive_shifts_before"] = eligible_staff[
        "consecutive_shifts"
    ]

    return eligible_staff[columns]


selected_recommendations = generate_live_recommendations(
    selected_ward,
    staffing_gap,
    roster
)

forecast_difference = predicted_patients - actual_patients


if staffing_gap >= 3:
    status_name = "Critical shortage"
    status_class = "pill-critical"
    alert_class = "alert-critical"
    alert_icon = "●"
elif staffing_gap > 0:
    status_name = "Staffing warning"
    status_class = "pill-warning"
    alert_class = "alert-warning"
    alert_icon = "●"
else:
    status_name = "Adequately staffed"
    status_class = "pill-good"
    alert_class = "alert-success"
    alert_icon = "✓"


# ---------------------------------------------------------
# Hero header
# ---------------------------------------------------------

st.html(
    f"""
<div class="hero">
    <div class="hero-eyebrow">
        AI-powered workforce command centre
    </div>

    <div class="hero-title">
        StaffSense
    </div>

    <div class="hero-subtitle">
        Anticipate patient demand, identify staffing pressure
        and make fair, explainable workforce decisions.
    </div>

    <div class="hero-context">
        {selected_ward} &nbsp;•&nbsp;
        {selected_shift} shift &nbsp;•&nbsp;
        {selected_date.strftime("%d %B %Y")}
    </div>
</div>
    """
)


# ---------------------------------------------------------
# KPI cards
# ---------------------------------------------------------

kpi_1, kpi_2, kpi_3, kpi_4 = st.columns(4)


with kpi_1:
    st.html(
        f"""
<div class="kpi-card"
     style="--accent:#2563EB;
            --icon-background:#EFF6FF;">
    <div class="kpi-top">
        <div class="kpi-label">Predicted patients</div>
        <div class="kpi-icon">👥</div>
    </div>

    <div class="kpi-value">{predicted_patients}</div>

    <div class="kpi-caption">
        {forecast_difference:+d} compared with actual census
    </div>
</div>
        """
    )


with kpi_2:
    st.html(
        f"""
<div class="kpi-card"
     style="--accent:#7C3AED;
            --icon-background:#F5F3FF;">
    <div class="kpi-top">
        <div class="kpi-label">Required staff</div>
        <div class="kpi-icon">🩺</div>
    </div>

    <div class="kpi-value">{required_staff}</div>

    <div class="kpi-caption">
        Based on a 1:{ratio_lookup[selected_ward]} staffing ratio
    </div>
</div>
        """
    )


with kpi_3:
    st.html(
        f"""
<div class="kpi-card"
     style="--accent:#0D9488;
            --icon-background:#F0FDFA;">
    <div class="kpi-top">
        <div class="kpi-label">Scheduled staff</div>
        <div class="kpi-icon">📋</div>
    </div>

    <div class="kpi-value">{scheduled_staff}</div>

    <div class="kpi-caption">
        Currently assigned to this shift
    </div>
</div>
        """
    )

gap_accent = "#DC2626" if staffing_gap else "#16A34A"
gap_background = "#FEF2F2" if staffing_gap else "#F0FDF4"

gap_caption = (
    f"{staffing_gap} additional staff required"
    if staffing_gap
    else "No additional staff required"
)

with kpi_4:
    st.html(
        f"""
<div class="kpi-card"
     style="--accent:{gap_accent};
            --icon-background:{gap_background};">
    <div class="kpi-top">
        <div class="kpi-label">Staffing gap</div>
        <div class="kpi-icon">⚠️</div>
    </div>

    <div class="kpi-value">{staffing_gap}</div>

    <div class="kpi-caption">
        {gap_caption}
    </div>
</div>
        """
    )


# ---------------------------------------------------------
# Alert
# ---------------------------------------------------------

if staffing_gap > 0:
    alert_message = (
        f"{staffing_gap} additional staff member(s) should be "
        f"assigned to {selected_ward} for the {selected_shift} shift."
    )
else:
    alert_message = (
        f"{selected_ward} has sufficient scheduled coverage "
        f"for the {selected_shift} shift."
    )

st.markdown(
    f"""
    <div class="alert-box {alert_class}">
        <span>{alert_icon}</span>
        <span>{alert_message}</span>
    </div>
    """,
    unsafe_allow_html=True
)


# ---------------------------------------------------------
# Forecast chart and shift snapshot
# ---------------------------------------------------------

chart_column, snapshot_column = st.columns([2.25, 1])


chart_data = forecasts[
    (forecasts["ward"] == selected_ward)
    & (forecasts["shift"] == selected_shift)
].sort_values("date").tail(35)


figure = go.Figure()

figure.add_trace(
    go.Scatter(
        x=chart_data["date"],
        y=chart_data["patient_count"],
        name="Actual patients",
        mode="lines",
        line=dict(
            color="#2563EB",
            width=2.4
        ),
        hovertemplate=(
            "<b>Actual census</b><br>"
            "%{x|%d %b %Y}<br>"
            "%{y} patients<extra></extra>"
        )
    )
)

figure.add_trace(
    go.Scatter(
        x=chart_data["date"],
        y=chart_data["predicted_patient_count"],
        name="Predicted patients",
        mode="lines",
        line=dict(
            color="#0D9488",
            width=3
        ),
        fill="tonexty",
        fillcolor="rgba(13, 148, 136, 0.07)",
        hovertemplate=(
            "<b>AI forecast</b><br>"
            "%{x|%d %b %Y}<br>"
            "%{y:.1f} patients<extra></extra>"
        )
    )
)

figure.add_vline(
    x=selected_timestamp.timestamp() * 1000,
    line_width=1,
    line_dash="dot",
    line_color="#98A2B3"
)

figure.update_layout(
    height=390,
    margin=dict(l=15, r=15, t=25, b=10),
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    hovermode="x unified",
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    ),
    xaxis=dict(
        showgrid=False,
        title=None,
        tickformat="%d %b"
    ),
    yaxis=dict(
        title="Patient census",
        gridcolor="#EDF1F4",
        zeroline=False
    ),
    font=dict(
        color="#475467"
    )
)


with chart_column:
    with st.container(border=True):
        st.markdown(
            '<div class="section-heading">Patient demand forecast</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <div class="section-caption">
                Actual census compared with AI-predicted demand
            </div>
            """,
            unsafe_allow_html=True
        )

        st.plotly_chart(
            figure,
            use_container_width=True,
            config={"displayModeBar": False}
        )


with snapshot_column:
    with st.container(border=True):
        st.markdown(
            '<div class="section-heading">Shift snapshot</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <div class="section-caption">
                Current operational assessment
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            f"""
            <div class="snapshot-label">Status</div>
            <div class="status-pill {status_class}">
                {status_name}
            </div>

            <div class="snapshot-label">Ward</div>
            <div class="snapshot-value">{selected_ward}</div>

            <div class="snapshot-label">Shift</div>
            <div class="snapshot-value">{selected_shift}</div>

            <div class="snapshot-label">Forecast date</div>
            <div class="snapshot-value">
                {selected_date.strftime("%d %B %Y")}
            </div>

            <div class="snapshot-label">Patient-to-staff ratio</div>
            <div class="snapshot-value">
                1 staff member per {ratio_lookup[selected_ward]} patients
            </div>
            """,
            unsafe_allow_html=True
        )


# ---------------------------------------------------------
# Tabs
# ---------------------------------------------------------

recommendation_tab, overview_tab, shortage_tab = st.tabs(
    [
        "✦ Recommendations",
        "▦ Hospital overview",
        "⚠ Shortage log"
    ]
)


# ---------------------------------------------------------
# Recommendation tab
# ---------------------------------------------------------

with recommendation_tab:

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Recommended staffing actions</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="section-caption">
            Ranked using skill match, workload, call-in fairness
            and fatigue risk
        </div>
        """,
        unsafe_allow_html=True
    )

    if selected_recommendations.empty:
        st.html(
        """
<div class="empty-state">
    <div style="font-size: 2rem;">✓</div>

    <div style="
        font-weight: 750;
        color: #17212B;
        margin-top: 8px;
    ">
        No reassignment required
    </div>

    <div style="margin-top: 5px;">
        This shift currently has adequate staffing coverage.
    </div>
</div>
        """
    )

    else:

        top_recommendations = selected_recommendations.head(3)

        recommendation_columns = st.columns(
            len(top_recommendations)
        )

        for column, (_, employee) in zip(
            recommendation_columns,
            top_recommendations.iterrows()
        ):

            with column:
                st.html(
                    f"""
<div class="recommendation-card">
    <div class="recommendation-rank">
        #{int(employee["recommendation_rank"])}
    </div>

    <div class="recommendation-name">
        {employee["staff_name"]}
    </div>

    <div class="recommendation-skill">
        {employee["skill"]}
    </div>

    <div class="score-row">
        <div>
            <div class="score-number">
                {int(employee["recommendation_score"])}
            </div>

            <div class="score-label">
                Suitability score
            </div>
        </div>

        <div style="text-align: right;">
            <div style="font-weight: 750; color: #17212B;">
                {int(employee["weekly_hours_before"])} hrs
            </div>

            <div class="score-label">
                Weekly workload
            </div>
        </div>
    </div>

    <div class="recommendation-reason">
        {employee["reason"]}
    </div>
</div>
        """
    )

        st.markdown("<br>", unsafe_allow_html=True)

        recommendation_table = selected_recommendations[
            [
                "recommendation_rank",
                "staff_name",
                "skill",
                "weekly_hours_before",
                "consecutive_shifts_before",
                "days_since_last_call_in",
                "recommendation_score",
                "reason"
            ]
        ].copy()

        recommendation_table.columns = [
            "Rank",
            "Employee",
            "Clinical Skill",
            "Weekly Hours",
            "Consecutive Shifts",
            "Days Since Call-In",
            "Score",
            "Recommendation Explanation"
        ]

        st.dataframe(
            recommendation_table,
            use_container_width=True,
            hide_index=True
        )


# ---------------------------------------------------------
# Hospital overview tab
# ---------------------------------------------------------

with overview_tab:

    st.markdown("<br>", unsafe_allow_html=True)

    overview_column_1, overview_column_2 = st.columns(2)

    shortage_counts = (
        gaps.groupby("ward")
        .size()
        .reindex(
            ["Emergency", "ICU", "General", "Maternity"],
            fill_value=0
        )
    )

    shortage_figure = go.Figure(
        go.Bar(
            x=shortage_counts.index,
            y=shortage_counts.values,
            marker_color=[
                "#DC2626",
                "#0D9488",
                "#2563EB",
                "#D97706"
            ],
            text=shortage_counts.values,
            textposition="outside"
        )
    )

    shortage_figure.update_layout(
        height=350,
        margin=dict(l=15, r=15, t=25, b=10),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        showlegend=False,
        xaxis=dict(showgrid=False, title=None),
        yaxis=dict(
            gridcolor="#EDF1F4",
            title="Shortage cases",
            zeroline=False
        )
    )

    assignments_by_ward = (
        recommendations.groupby("ward")
        .size()
        .reindex(
            ["Emergency", "ICU", "General", "Maternity"],
            fill_value=0
        )
    )

    assignment_figure = go.Figure(
        go.Bar(
            x=assignments_by_ward.index,
            y=assignments_by_ward.values,
            marker_color="#0D9488",
            text=assignments_by_ward.values,
            textposition="outside"
        )
    )

    assignment_figure.update_layout(
        height=350,
        margin=dict(l=15, r=15, t=25, b=10),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        showlegend=False,
        xaxis=dict(showgrid=False, title=None),
        yaxis=dict(
            gridcolor="#EDF1F4",
            title="Recommended assignments",
            zeroline=False
        )
    )

    with overview_column_1:
        with st.container(border=True):
            st.markdown(
                '<div class="section-heading">Shortages by ward</div>',
                unsafe_allow_html=True
            )

            st.plotly_chart(
                shortage_figure,
                use_container_width=True,
                config={"displayModeBar": False}
            )

    with overview_column_2:
        with st.container(border=True):
            st.markdown(
                '<div class="section-heading">Assignments by ward</div>',
                unsafe_allow_html=True
            )

            st.plotly_chart(
                assignment_figure,
                use_container_width=True,
                config={"displayModeBar": False}
            )


# ---------------------------------------------------------
# Shortage log tab
# ---------------------------------------------------------

with shortage_tab:

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Detected staffing shortages</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="section-caption">
            Complete record of forecasted workforce gaps
        </div>
        """,
        unsafe_allow_html=True
    )

    shortage_table = gaps[
        [
            "date",
            "ward",
            "shift",
            "predicted_patient_count",
            "required_staff",
            "scheduled_staff",
            "staffing_gap"
        ]
    ].copy()

    shortage_table.columns = [
        "Date",
        "Ward",
        "Shift",
        "Predicted Patients",
        "Required Staff",
        "Scheduled Staff",
        "Staffing Gap"
    ]

    shortage_table["Date"] = shortage_table[
        "Date"
    ].dt.strftime("%d %b %Y")

    st.dataframe(
        shortage_table,
        use_container_width=True,
        hide_index=True
    )


st.markdown("<br>", unsafe_allow_html=True)

st.caption(
    "StaffSense provides decision support. "
    "Final workforce assignments remain under human supervision."
)