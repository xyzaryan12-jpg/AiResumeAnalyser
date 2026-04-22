"""
Salary Insights Module — Resume Analyser Bot
Fetches salary data (RapidAPI or mock) and creates Plotly charts.
"""

import random
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from config import CHART_LAYOUT, SALARY_MOCK, SKILL_PREMIUM_MAP, get_rapidapi_key


# ── Data Fetching ───────────────────────────────────────────────────────────

def fetch_salary_data(job_title: str, skills: list[str], region: str = "global") -> dict:
    """
    Fetch salary data for a job title.
    Tries RapidAPI first, falls back to mock data.
    Returns normalized salary dict.
    """
    api_key = get_rapidapi_key()

    if api_key:
        try:
            return _fetch_from_rapidapi(job_title, api_key, region)
        except Exception:
            pass

    return _get_mock_salary(job_title, region)


def _fetch_from_rapidapi(job_title: str, api_key: str, region: str) -> dict:
    """Fetch from RapidAPI LinkedIn Salary endpoint."""
    import requests

    url = "https://linkedin-salary-insights.p.rapidapi.com/salary"
    headers = {
        "X-RapidAPI-Key": api_key,
        "X-RapidAPI-Host": "linkedin-salary-insights.p.rapidapi.com",
    }
    params = {"job_title": job_title, "location": "India" if region == "india" else "United States"}
    response = requests.get(url, headers=headers, params=params, timeout=8)
    response.raise_for_status()
    data = response.json()

    currency = "INR" if region == "india" else "USD"
    median = data.get("median_salary", 100000)

    return {
        "median": median,
        "min": data.get("p25_salary", median * 0.6),
        "max": data.get("p75_salary", median * 1.8),
        "currency": currency,
        "percentiles": {
            "p10": median * 0.5,
            "p25": median * 0.75,
            "median": median,
            "p75": median * 1.25,
            "p90": median * 1.7,
        },
        "by_experience": _generate_exp_levels(median, currency),
        "top_locations": _top_locations(region),
        "source": "RapidAPI",
    }


def _get_mock_salary(job_title: str, region: str) -> dict:
    """Return realistic mock salary data."""
    title_key = "Default"
    job_title_lower = job_title.lower()

    for key in SALARY_MOCK:
        if key.lower() in job_title_lower or any(w in job_title_lower for w in key.lower().split()):
            title_key = key
            break

    raw = SALARY_MOCK[title_key][region]
    median = raw["median"]
    currency = raw["currency"]

    # Add small random variation for realism
    jitter = random.uniform(0.93, 1.07)
    median = int(median * jitter)

    return {
        "median": median,
        "min": raw["min"],
        "max": raw["max"],
        "currency": currency,
        "percentiles": {
            "p10": int(raw["min"] * 0.85),
            "p25": int(raw["min"] * 1.1),
            "median": median,
            "p75": int(raw["max"] * 0.75),
            "p90": int(raw["max"] * 0.92),
        },
        "by_experience": _generate_exp_levels(median, currency),
        "top_locations": _top_locations(region),
        "source": "Mock Data",
    }


def _generate_exp_levels(median: float, currency: str) -> dict:
    return {
        "Entry (0-2 yrs)": int(median * 0.55),
        "Mid (3-5 yrs)":   int(median * 0.90),
        "Senior (6-9 yrs)": int(median),
        "Lead (10+ yrs)":  int(median * 1.5),
    }


def _top_locations(region: str) -> list[dict]:
    if region == "india":
        return [
            {"city": "Bangalore", "salary_idx": 1.25},
            {"city": "Mumbai",    "salary_idx": 1.20},
            {"city": "Hyderabad", "salary_idx": 1.10},
            {"city": "Pune",      "salary_idx": 1.00},
            {"city": "Delhi NCR", "salary_idx": 1.15},
        ]
    return [
        {"city": "San Francisco", "salary_idx": 1.45},
        {"city": "New York",      "salary_idx": 1.35},
        {"city": "Seattle",       "salary_idx": 1.30},
        {"city": "Austin",        "salary_idx": 1.10},
        {"city": "Chicago",       "salary_idx": 1.05},
    ]


# ── Skill Premium ───────────────────────────────────────────────────────────

def get_skill_premium(skills: list[str], region: str = "global") -> list[dict]:
    """
    Calculate salary premium per skill.
    Returns list of {skill, premium, currency}
    """
    results = []
    currency = "INR" if region == "india" else "USD"

    for skill in skills:
        skill_lower = skill.lower()
        if skill_lower in SKILL_PREMIUM_MAP:
            premium = SKILL_PREMIUM_MAP[skill_lower][region]
        else:
            premium = 30000 if region == "india" else 3000

        results.append({
            "skill": skill.title(),
            "premium": premium,
            "currency": currency,
        })

    return sorted(results, key=lambda x: x["premium"], reverse=True)


# ── Charts ──────────────────────────────────────────────────────────────────

def create_salary_boxplot(salary_data: dict, job_title: str) -> go.Figure:
    """Create a Plotly box plot showing salary distribution."""
    pct = salary_data["percentiles"]
    currency = salary_data["currency"]

    def fmt(v):
        if currency == "INR":
            return f"₹{v/100000:.1f}L"
        return f"${v/1000:.0f}K"

    fig = go.Figure()

    fig.add_trace(go.Box(
        name=job_title,
        q1=[pct["p25"]],
        median=[pct["median"]],
        q3=[pct["p75"]],
        lowerfence=[pct["p10"]],
        upperfence=[pct["p90"]],
        mean=[pct["median"]],
        notched=False,
        marker_color="#58A6FF",
        line_color="#58A6FF",
        fillcolor="rgba(88,166,255,0.15)",
        boxmean=True,
        hovertemplate=(
            f"<b>{job_title}</b><br>"
            "P10: " + fmt(pct["p10"]) + "<br>"
            "P25: " + fmt(pct["p25"]) + "<br>"
            "Median: " + fmt(pct["median"]) + "<br>"
            "P75: " + fmt(pct["p75"]) + "<br>"
            "P90: " + fmt(pct["p90"]) + "<extra></extra>"
        ),
    ))

    fig.update_layout(
        title=dict(text=f"Salary Distribution — {job_title}", font=dict(color="#FFFFFF", size=16)),
        yaxis_title=f"Salary ({currency})",
        height=380,
        **CHART_LAYOUT,
    )
    fig.update_yaxes(
        tickformat=",.0f",
        gridcolor="rgba(255,255,255,0.08)",
        tickfont=dict(color="#8B949E"),
    )

    return fig


def create_salary_bar_chart(salary_data: dict, region: str) -> go.Figure:
    """Grouped bar chart by experience level."""
    exp_data = salary_data["by_experience"]
    currency = salary_data["currency"]

    labels = list(exp_data.keys())
    values = list(exp_data.values())
    colors = ["#3FB950", "#58A6FF", "#A371F7", "#F78166"]

    fig = go.Figure(go.Bar(
        x=labels,
        y=values,
        marker=dict(
            color=colors,
            line=dict(color="rgba(0,0,0,0)", width=0),
        ),
        text=[f"₹{v/100000:.1f}L" if currency == "INR" else f"${v/1000:.0f}K" for v in values],
        textposition="outside",
        textfont=dict(color="#C9D1D9", size=11),
        hovertemplate="<b>%{x}</b><br>Salary: %{text}<extra></extra>",
    ))

    fig.update_layout(
        title=dict(text="Salary by Experience Level", font=dict(color="#FFFFFF", size=15)),
        xaxis_title="Experience Level",
        yaxis_title=f"Annual Salary ({currency})",
        height=350,
        **CHART_LAYOUT,
    )
    fig.update_yaxes(tickformat=",.0f", gridcolor="rgba(255,255,255,0.08)")

    return fig


def create_location_bar_chart(salary_data: dict, region: str) -> go.Figure:
    """Horizontal bar chart for top-paying locations."""
    median = salary_data["median"]
    locations = salary_data["top_locations"]
    currency = salary_data["currency"]

    cities = [loc["city"] for loc in reversed(locations)]
    salaries = [int(median * loc["salary_idx"]) for loc in reversed(locations)]

    fig = go.Figure(go.Bar(
        x=salaries,
        y=cities,
        orientation="h",
        marker=dict(
            color=salaries,
            colorscale=[[0, "#21262D"], [1, "#58A6FF"]],
            showscale=False,
        ),
        text=[f"₹{v/100000:.1f}L" if currency == "INR" else f"${v/1000:.0f}K" for v in salaries],
        textposition="outside",
        textfont=dict(color="#C9D1D9", size=11),
        hovertemplate="<b>%{y}</b><br>Est. Salary: %{text}<extra></extra>",
    ))

    fig.update_layout(
        title=dict(text="Top Paying Locations", font=dict(color="#FFFFFF", size=15)),
        height=300,
        **CHART_LAYOUT,
    )
    fig.update_xaxes(tickformat=",.0f", gridcolor="rgba(255,255,255,0.08)")

    return fig
