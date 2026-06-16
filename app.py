import streamlit as st
import pandas as pd
import plotly.express as px
import time

# ── Theme config ──────────────────────────────────────────
st.set_page_config(page_title="Teen Mental Health Dashboard", layout="wide", page_icon="🧠")

st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #0f0f0f; color: #f0f0f0; }

    /* Sidebar */
    [data-testid="stSidebar"] { background-color: #1a1a1a; border-right: 2px solid #ff4500; }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #1f1f1f, #2a1a0f);
        border: 1px solid #ff4500;
        border-radius: 12px;
        padding: 16px;
    }
    [data-testid="stMetricValue"] { color: #ff6b35 !important; font-size: 2rem !important; }
    [data-testid="stMetricLabel"] { color: #ffaa80 !important; }

    /* Buttons */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #ff4500, #cc2200);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: bold;
        width: 100%;
    }
    .stDownloadButton > button:hover { background: #ff6600; }

    /* Headers */
    h1 { color: #ff4500 !important; }
    h2, h3 { color: #ff6b35 !important; }

    /* Divider */
    hr { border-color: #ff4500; }

    /* Insight box */
    .insight-box {
        background: linear-gradient(135deg, #1f0f00, #2a1500);
        border-left: 4px solid #ff4500;
        border-radius: 8px;
        padding: 14px 18px;
        margin: 8px 0;
        color: #ffccaa;
        font-size: 0.95rem;
    }

    /* Expander */
    [data-testid="stExpander"] { border: 1px solid #ff4500 !important; border-radius: 8px; }

    /* Multiselect tags */
    [data-baseweb="tag"] { background-color: #ff4500 !important; }

    /* Slider */
    [data-testid="stSlider"] .st-bo { background: #ff4500 !important; }
</style>
""", unsafe_allow_html=True)

# ── Load data ─────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("Teen_Mental_Health_Dataset.csv")
    return df

df = load_data()

# ── Plotly theme ──────────────────────────────────────────
CHART_THEME = {
    "paper_bgcolor": "#1a1a1a",
    "plot_bgcolor": "#1a1a1a",
    "font_color": "#f0f0f0",
    "colorway": ["#ff4500", "#ff6b35", "#ff8c42", "#ffa552", "#ffbb70", "#ffd199"]
}

def style_fig(fig):
    fig.update_layout(
        paper_bgcolor=CHART_THEME["paper_bgcolor"],
        plot_bgcolor=CHART_THEME["plot_bgcolor"],
        font_color=CHART_THEME["font_color"],
        legend=dict(bgcolor="#1a1a1a", bordercolor="#ff4500", borderwidth=1),
        margin=dict(t=40, b=20, l=20, r=20)
    )
    fig.update_xaxes(gridcolor="#2a2a2a", zerolinecolor="#2a2a2a")
    fig.update_yaxes(gridcolor="#2a2a2a", zerolinecolor="#2a2a2a")
    return fig

# ── Title ─────────────────────────────────────────────────
st.title("🧠 Teen Mental Health Dashboard")
st.markdown("**Explore** how social media, sleep, and screen time affect teen mental health.")
st.divider()

# ── Sidebar ───────────────────────────────────────────────
st.sidebar.image("https://img.icons8.com/emoji/96/brain-emoji.png", width=60)
st.sidebar.title("🔎 Filters")

gender_filter = st.sidebar.multiselect(
    "Gender", options=df["gender"].unique(), default=df["gender"].unique()
)
age_filter = st.sidebar.slider(
    "Age Range",
    min_value=int(df["age"].min()), max_value=int(df["age"].max()),
    value=(int(df["age"].min()), int(df["age"].max()))
)
platform_filter = st.sidebar.multiselect(
    "Platform", options=df["platform_usage"].unique(), default=df["platform_usage"].unique()
)
stress_filter = st.sidebar.slider("Max Stress Level", 1, 10, 10)

st.sidebar.divider()
st.sidebar.markdown("**📥 Export**")
csv = df.to_csv(index=False).encode("utf-8")
st.sidebar.download_button("⬇️ Download Full Dataset", csv, "teen_mental_health.csv", "text/csv")

# ── Apply filters ─────────────────────────────────────────
filtered = df[
    (df["gender"].isin(gender_filter)) &
    (df["age"].between(age_filter[0], age_filter[1])) &
    (df["platform_usage"].isin(platform_filter)) &
    (df["stress_level"] <= stress_filter)
]

# ── Animated KPI Cards ────────────────────────────────────
st.subheader("📊 Overview")

def animate_metric(label, final_value, suffix="", prefix=""):
    placeholder = st.empty()
    steps = 20
    for i in range(steps + 1):
        current = final_value * i / steps
        if isinstance(final_value, int):
            placeholder.metric(label, f"{prefix}{int(current)}{suffix}")
        else:
            placeholder.metric(label, f"{prefix}{current:.1f}{suffix}")
        time.sleep(0.02)

col1, col2, col3, col4 = st.columns(4)
with col1:
    animate_metric("👥 Total Teens", len(filtered))
with col2:
    animate_metric("😴 Avg Sleep", round(filtered["sleep_hours"].mean(), 1), suffix=" hrs")
with col3:
    animate_metric("📱 Avg Social Media", round(filtered["daily_social_media_hours"].mean(), 1), suffix=" hrs/day")
with col4:
    animate_metric("😰 Avg Stress", round(filtered["stress_level"].mean(), 1), suffix=" / 10")

st.divider()

# ── Insights ──────────────────────────────────────────────
st.subheader("💡 Smart Insights")

avg_sleep = filtered["sleep_hours"].mean()
avg_stress = filtered["stress_level"].mean()
avg_social = filtered["daily_social_media_hours"].mean()
avg_anxiety = filtered["anxiety_level"].mean()
dep_pct = (filtered["depression_label"].sum() / len(filtered)) * 100

insights = []

if avg_sleep < 7:
    insights.append(f"😴 Average sleep is only **{avg_sleep:.1f} hrs** — below the recommended 8 hrs for teens.")
else:
    insights.append(f"✅ Sleep looks healthy at **{avg_sleep:.1f} hrs** on average.")

if avg_social > 5:
    insights.append(f"📱 Teens spend **{avg_social:.1f} hrs/day** on social media — this is quite high and may affect mental health.")

if avg_stress > 6:
    insights.append(f"⚠️ Stress levels are elevated at **{avg_stress:.1f}/10** — this group may need support.")

if dep_pct > 30:
    insights.append(f"🔴 **{dep_pct:.1f}%** of teens in this selection show signs of depression.")
else:
    insights.append(f"🟢 Depression rate is **{dep_pct:.1f}%** in this selection.")

if avg_anxiety > 5:
    insights.append(f"😟 Anxiety levels average **{avg_anxiety:.1f}/10** — notably high in this group.")

for insight in insights:
    st.markdown(f'<div class="insight-box">🔥 {insight}</div>', unsafe_allow_html=True)

st.divider()

# ── Charts Row 1 ──────────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("📱 Social Media Hours by Platform")
    fig1 = px.box(filtered, x="platform_usage", y="daily_social_media_hours",
                  color="platform_usage",
                  color_discrete_sequence=CHART_THEME["colorway"],
                  labels={"platform_usage": "Platform", "daily_social_media_hours": "Hours/Day"})
    st.plotly_chart(style_fig(fig1), use_container_width=True)

with col_b:
    st.subheader("😴 Sleep Hours vs Stress Level")
    fig2 = px.scatter(filtered, x="sleep_hours", y="stress_level",
                      color="gender", opacity=0.7,
                      color_discrete_sequence=["#ff4500", "#ff8c42"],
                      hover_data=["age", "platform_usage"],
                      labels={"sleep_hours": "Sleep Hours", "stress_level": "Stress Level"})
    st.plotly_chart(style_fig(fig2), use_container_width=True)

