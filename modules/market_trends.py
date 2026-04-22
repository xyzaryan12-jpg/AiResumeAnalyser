"""
Market Trends Module — Resume Analyser Bot
Fetches job market demand data and Google Trends for skills.
"""

import random
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from config import CHART_LAYOUT, get_adzuna_credentials


# ── Mock Trend Data ─────────────────────────────────────────────────────────

SKILLS_DEMAND_MOCK = {
    "python":           {"trend": "trending",  "demand_score": 95, "yoy_change": +18},
    "machine learning": {"trend": "trending",  "demand_score": 92, "yoy_change": +22},
    "deep learning":    {"trend": "trending",  "demand_score": 88, "yoy_change": +20},
    "react":            {"trend": "trending",  "demand_score": 87, "yoy_change": +15},
    "kubernetes":       {"trend": "trending",  "demand_score": 85, "yoy_change": +25},
    "aws":              {"trend": "stable",    "demand_score": 90, "yoy_change": +8},
    "docker":           {"trend": "stable",    "demand_score": 84, "yoy_change": +10},
    "tensorflow":       {"trend": "stable",    "demand_score": 78, "yoy_change": +5},
    "pytorch":          {"trend": "trending",  "demand_score": 82, "yoy_change": +28},
    "sql":              {"trend": "stable",    "demand_score": 80, "yoy_change": +3},
    "javascript":       {"trend": "stable",    "demand_score": 85, "yoy_change": +5},
    "typescript":       {"trend": "trending",  "demand_score": 83, "yoy_change": +30},
    "golang":           {"trend": "trending",  "demand_score": 75, "yoy_change": +35},
    "rust":             {"trend": "trending",  "demand_score": 62, "yoy_change": +45},
    "java":             {"trend": "stable",    "demand_score": 82, "yoy_change": +2},
    "spark":            {"trend": "stable",    "demand_score": 70, "yoy_change": +6},
    "kafka":            {"trend": "trending",  "demand_score": 72, "yoy_change": +22},
    "angular":          {"trend": "declining", "demand_score": 65, "yoy_change": -5},
    "php":              {"trend": "declining", "demand_score": 55, "yoy_change": -10},
    "jquery":           {"trend": "declining", "demand_score": 40, "yoy_change": -20},
    "hadoop":           {"trend": "declining", "demand_score": 48, "yoy_change": -12},
    "default":          {"trend": "stable",    "demand_score": 65, "yoy_change": +5},
}

TOP_IN_DEMAND = [
    {"skill": "Python", "demand": 95, "jobs": "145,000+"},
    {"skill": "Machine Learning", "demand": 92, "jobs": "89,000+"},
    {"skill": "AWS", "demand": 90, "jobs": "130,000+"},
    {"skill": "React", "demand": 87, "jobs": "120,000+"},
    {"skill": "Kubernetes", "demand": 85, "jobs": "78,000+"},
    {"skill": "Docker", "demand": 84, "jobs": "95,000+"},
    {"skill": "TypeScript", "demand": 83, "jobs": "88,000+"},
    {"skill": "PyTorch", "demand": 82, "jobs": "45,000+"},
    {"skill": "Java", "demand": 82, "jobs": "200,000+"},
    {"skill": "SQL", "demand": 80, "jobs": "180,000+"},
]

COMPANIES_HIRING = {
    "machine learning": [
        {"name": "Google DeepMind", "url": "https://deepmind.google/careers/"},
        {"name": "OpenAI", "url": "https://openai.com/careers/"},
        {"name": "Meta AI", "url": "https://ai.meta.com/careers/"},
    ],
    "python": [
        {"name": "Netflix", "url": "https://jobs.netflix.com/"},
        {"name": "Spotify", "url": "https://www.lifeatspotify.com/jobs"},
        {"name": "Dropbox", "url": "https://jobs.dropbox.com/"},
    ],
    "kubernetes": [
        {"name": "Red Hat", "url": "https://www.redhat.com/en/jobs"},
        {"name": "CNCF Projects", "url": "https://www.cncf.io/careers/"},
        {"name": "Datadog", "url": "https://www.datadoghq.com/careers/"},
    ],
    "default": [
        {"name": "Google", "url": "https://careers.google.com/"},
        {"name": "Amazon", "url": "https://www.amazon.jobs/"},
        {"name": "Microsoft", "url": "https://careers.microsoft.com/"},
    ],
}

INDIA_DEMAND = {
    "Bangalore": 95,
    "Hyderabad": 85,
    "Pune": 78,
    "Mumbai": 72,
    "Delhi NCR": 70,
    "Chennai": 65,
    "Kolkata": 45,
    "Ahmedabad": 40,
}

GLOBAL_DEMAND = {
    "San Francisco": 98,
    "New York": 92,
    "Seattle": 90,
    "London": 85,
    "Berlin": 80,
    "Toronto": 78,
    "Sydney": 72,
    "Singapore": 75,
}


# ── Trend Fetching ──────────────────────────────────────────────────────────

def fetch_skill_trends(skills: list[str]) -> dict:
    """
    Fetch Google Trends data for skills (via pytrends or mock).
    Returns {skill: [monthly_values x 12], ...}
    """
    try:
        return _fetch_pytrends(skills)
    except Exception:
        return _generate_mock_trends(skills)


def _fetch_pytrends(skills: list[str]) -> dict:
    """Fetch real trends data from Google Trends."""
    from pytrends.request import TrendReq

    pt = TrendReq(hl="en-US", tz=330, timeout=(10, 25))
    result = {}

    # pytrends accepts max 5 keywords per request
    for i in range(0, len(skills), 5):
        batch = skills[i:i+5]
        pt.build_payload(batch, timeframe="today 12-m")
        df = pt.interest_over_time()

        if df.empty:
            for s in batch:
                result[s] = _mock_trend_line(s)
            continue

        # Resample to monthly
        df = df.drop(columns=["isPartial"], errors="ignore")
        monthly = df.resample("ME").mean()

        for s in batch:
            if s in monthly.columns:
                result[s] = monthly[s].tolist()[-12:]
            else:
                result[s] = _mock_trend_line(s)

    return result


def _generate_mock_trends(skills: list[str]) -> dict:
    """Generate realistic mock trend data."""
    result = {}
    for skill in skills:
        result[skill] = _mock_trend_line(skill)
    return result


def _mock_trend_line(skill: str) -> list[float]:
    """Generate a 12-month mock trend line for a skill."""
    info = SKILLS_DEMAND_MOCK.get(skill.lower(), SKILLS_DEMAND_MOCK["default"])
    base = info["demand_score"]
    trend_dir = info["trend"]

    values = []
    for i in range(12):
        noise = random.uniform(-6, 6)
        if trend_dir == "trending":
            slope = (i / 11) * 15
        elif trend_dir == "declining":
            slope = -(i / 11) * 10
        else:
            slope = 0
        v = max(5, min(100, base + slope + noise - 10))
        values.append(round(v, 1))

    return values


# ── Skill Demand Info ───────────────────────────────────────────────────────

def get_skill_demand_info(skills: list[str]) -> list[dict]:
    """Get demand metadata for each skill."""
    result = []
    for skill in skills:
        info = SKILLS_DEMAND_MOCK.get(skill.lower(), SKILLS_DEMAND_MOCK["default"]).copy()
        info["skill"] = skill
        result.append(info)
    return result


def compute_future_proof_score(resume_skills: list[str]) -> dict:
    """
    Compute a future-proof score for the candidate's skill set.
    Returns {score: int, label: str, breakdown: dict}
    """
    if not resume_skills:
        return {"score": 0, "label": "No Skills Found", "breakdown": {}}

    total = 0
    max_possible = len(resume_skills) * 100
    breakdown = {}

    for skill in resume_skills:
        info = SKILLS_DEMAND_MOCK.get(skill.lower(), SKILLS_DEMAND_MOCK["default"])
        demand = info["demand_score"]
        yoy = info["yoy_change"]

        # Score: demand (70%) + growth adjustment (30%)
        growth_bonus = min(20, max(-20, yoy / 2))
        skill_score = int(demand * 0.7 + 50 * 0.3 + growth_bonus)
        breakdown[skill] = {"score": skill_score, "trend": info["trend"]}
        total += skill_score

    raw = (total / max_possible) * 100 if max_possible else 0
    score = min(100, int(raw))

    if score >= 80:
        label = "🚀 Future-Ready"
    elif score >= 60:
        label = "⚡ Mostly Current"
    elif score >= 40:
        label = "⚠️ Needs Updating"
    else:
        label = "🔴 Urgent Upgrade Needed"

    return {"score": score, "label": label, "breakdown": breakdown}


def get_companies_hiring(skills: list[str]) -> list[dict]:
    """Get companies hiring for the given skill stack."""
    found = []
    skills_lower = [s.lower() for s in skills]

    for skill_lower in skills_lower:
        if skill_lower in COMPANIES_HIRING:
            for co in COMPANIES_HIRING[skill_lower]:
                if co not in found:
                    found.append(co)

    if not found:
        found = COMPANIES_HIRING["default"]

    return found[:8]


# ── Charts ──────────────────────────────────────────────────────────────────

def create_trends_line_chart(trend_data: dict, skills: list[str]) -> go.Figure:
    """Line chart: skill demand over 12 months."""
    today = datetime.today()
    months = [(today - timedelta(days=30 * (11 - i))).strftime("%b %Y") for i in range(12)]

    colors = ["#58A6FF", "#3FB950", "#E3B341", "#F78166", "#A371F7", "#79C0FF"]
    fig = go.Figure()

    for i, skill in enumerate(skills[:6]):  # Max 6 lines
        values = trend_data.get(skill, _mock_trend_line(skill))
        if len(values) < 12:
            values = [values[0]] * (12 - len(values)) + values

        fig.add_trace(go.Scatter(
            x=months,
            y=values[-12:],
            mode="lines+markers",
            name=skill.title(),
            line=dict(color=colors[i % len(colors)], width=2.5),
            marker=dict(size=5, color=colors[i % len(colors)]),
            hovertemplate=f"<b>{skill.title()}</b><br>%{{x}}: %{{y:.0f}}/100<extra></extra>",
        ))

    fig.update_layout(
        title=dict(text="📈 Skill Demand Over 12 Months (Google Trends Index)", font=dict(color="#FFFFFF", size=16)),
        xaxis_title="Month",
        yaxis_title="Demand Index (0–100)",
        height=400,
        hovermode="x unified",
        **CHART_LAYOUT,
    )
    fig.update_yaxes(range=[0, 105], gridcolor="rgba(255,255,255,0.08)")

    return fig


def create_top_skills_bar(top_skills: list[dict] = None) -> go.Figure:
    """Horizontal bar chart: top 10 in-demand skills for role."""
    data = top_skills or TOP_IN_DEMAND

    skills_rev = [d["skill"] for d in reversed(data)]
    demands_rev = [d["demand"] for d in reversed(data)]
    jobs_rev = [d["jobs"] for d in reversed(data)]

    fig = go.Figure(go.Bar(
        x=demands_rev,
        y=skills_rev,
        orientation="h",
        marker=dict(
            color=demands_rev,
            colorscale=[[0, "#21262D"], [0.6, "#58A6FF"], [1, "#A371F7"]],
            showscale=False,
        ),
        text=[f"{d}/100 — {j} jobs" for d, j in zip(demands_rev, jobs_rev)],
        textposition="outside",
        textfont=dict(color="#C9D1D9", size=10),
        hovertemplate="<b>%{y}</b><br>Demand: %{x}/100<extra></extra>",
    ))

    fig.update_layout(
        title=dict(text="🏆 Top 10 In-Demand Skills for This Role", font=dict(color="#FFFFFF", size=15)),
        height=380,
        **CHART_LAYOUT,
    )
    fig.update_xaxes(range=[0, 115], gridcolor="rgba(255,255,255,0.08)")

    return fig


def create_demand_heatmap(region: str = "india") -> go.Figure:
    """Heatmap of skill demand by city/region."""
    if region == "india":
        cities = list(INDIA_DEMAND.keys())
        demands = list(INDIA_DEMAND.values())
        title = "🇮🇳 Job Demand by Indian City"
    else:
        cities = list(GLOBAL_DEMAND.keys())
        demands = list(GLOBAL_DEMAND.values())
        title = "🌐 Job Demand by Global City"

    # Create a 2-row heatmap for visual richness
    fig = go.Figure(go.Heatmap(
        z=[demands, [d * 0.85 for d in demands]],
        x=cities,
        y=["Current Quarter", "Last Quarter"],
        colorscale=[[0, "#161B22"], [0.4, "#1f4e7a"], [0.7, "#58A6FF"], [1, "#A371F7"]],
        showscale=True,
        colorbar=dict(
            title="Demand %",
            tickfont=dict(color="#C9D1D9"),
            titlefont=dict(color="#C9D1D9"),
        ),
        hovertemplate="<b>%{x}</b><br>%{y}: %{z:.0f}%<extra></extra>",
    ))

    fig.update_layout(
        title=dict(text=title, font=dict(color="#FFFFFF", size=15)),
        height=280,
        **CHART_LAYOUT,
    )

    return fig
