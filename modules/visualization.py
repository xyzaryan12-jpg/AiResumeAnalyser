"""
Visualization Module — Resume Analyser Bot
Dark-themed charts using Matplotlib and Plotly.
"""

import matplotlib
matplotlib.use("Agg")   # non-interactive backend — prevents tkinter warnings
import matplotlib.pyplot as plt
import matplotlib.style as mstyle
import plotly.graph_objects as go
import numpy as np


# ── Dark Matplotlib style ────────────────────────────────────────────────────
_DARK_RC = {
    "figure.facecolor":  "#0D1117",
    "axes.facecolor":    "#161B22",
    "axes.edgecolor":    "#21262D",
    "axes.labelcolor":   "#C9D1D9",
    "text.color":        "#C9D1D9",
    "xtick.color":       "#8B949E",
    "ytick.color":       "#8B949E",
    "grid.color":        "#21262D",
    "grid.linestyle":    "--",
    "grid.alpha":        0.5,
    "figure.dpi":        110,
    "savefig.facecolor": "#0D1117",
    "legend.facecolor":  "#161B22",
    "legend.edgecolor":  "#21262D",
    "legend.labelcolor": "#C9D1D9",
    "font.family":       "DejaVu Sans",
}


def _apply_dark(fig, ax=None):
    """Apply dark styling to a matplotlib figure/axes."""
    with plt.rc_context(_DARK_RC):
        fig.patch.set_facecolor("#0D1117")
        if ax:
            if isinstance(ax, (list, tuple, np.ndarray)):
                for a in np.array(ax).flat:
                    a.set_facecolor("#161B22")
            else:
                ax.set_facecolor("#161B22")
    return fig


# ── Donut Chart ──────────────────────────────────────────────────────────────

def create_donut_chart(tech_count: int, soft_count: int, title: str):
    """Dark-themed donut chart for skill distribution."""
    with plt.rc_context(_DARK_RC):
        labels = ["Technical Skills", "Soft Skills"]
        sizes  = [tech_count, soft_count]
        if sum(sizes) == 0:
            sizes = [1, 1]

        fig, ax = plt.subplots(figsize=(4, 4), facecolor="#0D1117")
        ax.set_facecolor("#0D1117")

        wedge_colors = ["#58A6FF", "#A371F7"]
        wedges, texts, autotexts = ax.pie(
            sizes,
            startangle=90,
            autopct="%1.0f%%",
            radius=1,
            wedgeprops=dict(width=0.45, edgecolor="#0D1117", linewidth=2),
            colors=wedge_colors,
        )
        for at in autotexts:
            at.set_color("#FFFFFF")
            at.set_fontsize(11)
            at.set_fontweight("bold")

        ax.set(aspect="equal")
        ax.set_title(title, pad=10, fontsize=12, fontweight="bold", color="#FFFFFF")
        ax.legend(
            wedges, labels,
            loc="lower center",
            bbox_to_anchor=(0.5, -0.18),
            ncol=2, frameon=False,
            fontsize=9,
            labelcolor="#C9D1D9",
        )
        plt.tight_layout()
    return fig


# ── Category Heatmap (Plotly) ────────────────────────────────────────────────

def create_category_heatmap(resume_skills, jd_skills, categorize_func):
    """Dark Plotly stacked bar for category-wise skill match."""
    jd_categorized     = categorize_func(jd_skills)
    resume_categorized = categorize_func(resume_skills)

    common_cats = set(jd_categorized.keys()) & set(resume_categorized.keys())
    if not common_cats:
        return None

    categories  = sorted(common_cats)
    match_data  = []

    for cat in categories:
        jd_cat_skills  = jd_categorized[cat]
        res_cat_skills = set(resume_categorized[cat])
        matched = partial = missing = 0

        for sk in jd_cat_skills:
            if sk in res_cat_skills:
                matched += 1
            else:
                found = any(sk in rs or rs in sk for rs in res_cat_skills)
                partial += found
                missing += not found

        match_data.append({
            "Category": cat,
            "Matched":  matched,
            "Partial":  partial,
            "Missing":  missing,
        })

    cats = [d["Category"] for d in match_data]
    fig  = go.Figure()

    common = dict(textposition="inside", textfont=dict(color="#fff", size=11))
    fig.add_trace(go.Bar(
        name="Matched", x=cats, y=[d["Matched"] for d in match_data],
        marker_color="#3FB950",
        text=[d["Matched"] for d in match_data],
        hovertemplate="<b>%{x}</b><br>Matched: %{y}<extra></extra>",
        **common,
    ))
    fig.add_trace(go.Bar(
        name="Partial Match", x=cats, y=[d["Partial"] for d in match_data],
        marker_color="#E3B341",
        text=[d["Partial"] for d in match_data],
        hovertemplate="<b>%{x}</b><br>Partial: %{y}<extra></extra>",
        **common,
    ))
    fig.add_trace(go.Bar(
        name="Missing", x=cats, y=[d["Missing"] for d in match_data],
        marker_color="#F78166",
        text=[d["Missing"] for d in match_data],
        hovertemplate="<b>%{x}</b><br>Missing: %{y}<extra></extra>",
        **common,
    ))

    fig.update_layout(
        title=dict(text="Category-wise Skill Match Analysis", font=dict(color="#FFFFFF", size=15)),
        barmode="stack",
        height=420,
        xaxis_title="Skill Categories",
        yaxis_title="Number of Skills",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#C9D1D9", family="Inter, sans-serif"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.07)", tickfont=dict(color="#8B949E")),
        yaxis=dict(gridcolor="rgba(255,255,255,0.07)", tickfont=dict(color="#8B949E")),
        legend=dict(
            orientation="h", y=1.08, x=0.5, xanchor="center",
            bgcolor="rgba(22,27,34,0.8)", bordercolor="#21262D",
            font=dict(color="#C9D1D9"),
        ),
        margin=dict(l=40, r=20, t=60, b=40),
        hovermode="x unified",
    )
    return fig


# ── Skill Distribution Pie Chart ─────────────────────────────────────────────

def create_skill_distribution_chart(matched: int, partial: int, missing: int):
    """Dark-themed donut chart for match distribution."""
    with plt.rc_context(_DARK_RC):
        labels = ["Matched", "Partial", "Missing"]
        sizes  = [matched, partial, missing]
        colors = ["#3FB950", "#E3B341", "#F78166"]
        if sum(sizes) == 0:
            sizes = [1, 1, 1]

        fig, ax = plt.subplots(figsize=(3.8, 3.8), facecolor="#0D1117")
        ax.set_facecolor("#0D1117")

        wedges, _, autotexts = ax.pie(
            sizes,
            startangle=90,
            autopct="%1.0f%%",
            radius=1,
            colors=colors,
            wedgeprops=dict(width=0.45, edgecolor="#0D1117", linewidth=2),
        )
        for at in autotexts:
            at.set_color("#FFFFFF")
            at.set_fontweight("bold")
            at.set_fontsize(11)

        ax.set(aspect="equal")
        ax.set_title("Skill Match Distribution", pad=8, fontsize=12,
                     fontweight="bold", color="#FFFFFF")
        ax.legend(
            wedges, labels,
            loc="lower center",
            bbox_to_anchor=(0.5, -0.18),
            ncol=3, frameon=False,
            fontsize=9,
            labelcolor="#C9D1D9",
        )
        plt.tight_layout()
    return fig