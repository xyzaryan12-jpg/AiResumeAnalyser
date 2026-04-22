"""
Learning Roadmap Module — Resume Analyser Bot
Builds personalized skill learning roadmaps with resources and timelines.
FIXED: Unicode PDF encoding, sanitized em-dashes.
"""

import io
import re
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
from config import CHART_LAYOUT, LEARNING_RESOURCES


def _safe_str(text: str) -> str:
    """Replace non-latin-1 characters so old FPDF doesn't crash."""
    return (text
            .replace('\u2013', '-')   # en-dash
            .replace('\u2014', '--')  # em-dash
            .replace('\u2019', "'")   # right single quote
            .replace('\u2018', "'")   # left single quote
            .replace('\u201c', '"')   # left double quote
            .replace('\u201d', '"')   # right double quote
            .replace('\u2022', '*')   # bullet
            .replace('\u00e9', 'e')   # accented e
            .encode('latin-1', errors='replace').decode('latin-1'))


# ── Roadmap Builder ─────────────────────────────────────────────────────────

def build_roadmap(
    missing_skills: list,
    partial_skills: list,
    jd_skills: list,
) -> dict:
    jd_set = {s.lower() for s in jd_skills}
    critical, important, nice = [], [], []

    for skill in missing_skills:
        entry = _build_skill_entry(skill)
        if skill.lower() in jd_set:
            critical.append(entry)
        else:
            important.append(entry)

    for skill in partial_skills:
        entry = _build_skill_entry(skill, partial=True)
        important.append(entry)

    return {"critical": critical, "important": important, "nice": nice}


def _build_skill_entry(skill: str, partial: bool = False) -> dict:
    skill_lower = skill.lower()
    res = LEARNING_RESOURCES.get(skill_lower, LEARNING_RESOURCES["default"])
    return {
        "skill": skill,
        "time": res["time"],
        "free_resource": res["free"],
        "paid_resource": res["paid"],
        "project": res["project"],
        "partial": partial,
    }


# ── 30/60/90 Day Plan ───────────────────────────────────────────────────────

def distribute_30_60_90(roadmap: dict) -> dict:
    return {
        "Phase 1 (Days 1-30)": {
            "focus": "Critical Skills (Must-Have for JD)",
            "skills": roadmap.get("critical", []),
            "color": "#F78166",
        },
        "Phase 2 (Days 31-60)": {
            "focus": "Important Skills (Strengthen Gaps)",
            "skills": roadmap.get("important", []),
            "color": "#E3B341",
        },
        "Phase 3 (Days 61-90)": {
            "focus": "Nice-to-Have Skills (Stand Out)",
            "skills": roadmap.get("nice", []),
            "color": "#3FB950",
        },
    }


# ── Plotly Timeline ─────────────────────────────────────────────────────────

def create_roadmap_timeline(roadmap: dict) -> go.Figure:
    today = datetime.today()
    rows = []

    phase_map = [
        ("critical",  "Critical",  "#F78166", 0,  30),
        ("important", "Important", "#E3B341", 31, 60),
        ("nice",      "Nice-to-Have", "#3FB950", 61, 90),
    ]

    for cat_key, cat_label, color, day_start, day_end in phase_map:
        skills = roadmap.get(cat_key, [])
        if not skills:
            continue
        phase_duration = day_end - day_start
        slot = max(1, phase_duration // max(len(skills), 1))

        for i, skill_entry in enumerate(skills):
            start_day = day_start + i * slot
            end_day   = min(start_day + slot, day_end)
            rows.append(dict(
                Task=skill_entry["skill"].title(),
                Start=(today + timedelta(days=start_day)).strftime("%Y-%m-%d"),
                Finish=(today + timedelta(days=end_day)).strftime("%Y-%m-%d"),
                Category=cat_label,
                Color=color,
                Resource=skill_entry.get("free_resource", {}).get("name", ""),
                Time=skill_entry.get("time", ""),
            ))

    if not rows:
        fig = go.Figure()
        fig.update_layout(
            title="No skills to display in roadmap",
            height=200, **CHART_LAYOUT,
        )
        return fig

    df = pd.DataFrame(rows)
    colors_map = {row["Category"]: row["Color"] for row in rows}

    fig = px.timeline(
        df,
        x_start="Start", x_end="Finish", y="Task",
        color="Category",
        color_discrete_map=colors_map,
        hover_data={"Resource": True, "Time": True, "Start": False, "Finish": False},
        title="Your 90-Day Learning Roadmap",
    )
    fig.update_yaxes(autorange="reversed")

    # Build layout without duplicate 'legend' key — CHART_LAYOUT already has legend
    timeline_layout = {k: v for k, v in CHART_LAYOUT.items() if k != "legend"}
    fig.update_layout(
        height=max(300, len(rows) * 45 + 100),
        legend=dict(
            orientation="h", y=-0.15, x=0.5, xanchor="center",
            bgcolor="rgba(22,27,34,0.8)", bordercolor="#21262D",
            font=dict(color="#C9D1D9"),
        ),
        **timeline_layout,
    )
    fig.update_traces(marker_line_width=0)
    return fig


# ── PDF Export (fpdf2 compatible, Unicode-safe) ─────────────────────────────

def export_roadmap_pdf(roadmap: dict, plan: dict) -> bytes:
    try:
        from fpdf import FPDF

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        # Title
        pdf.set_font("Helvetica", "B", 18)
        pdf.set_text_color(30, 50, 100)
        pdf.cell(0, 12, _safe_str("Resume Analyser Bot"), ln=True, align="C")
        pdf.set_font("Helvetica", "", 12)
        pdf.set_text_color(80, 80, 80)
        pdf.cell(0, 7, _safe_str("Personalized Learning Roadmap"), ln=True, align="C")
        pdf.set_text_color(120, 120, 120)
        pdf.cell(0, 5, _safe_str("Made by Aryan"), ln=True, align="C")
        pdf.ln(8)

        phase_colors = {
            "Phase 1 (Days 1-30)":  (200, 60, 40),
            "Phase 2 (Days 31-60)": (180, 140, 30),
            "Phase 3 (Days 61-90)": (40, 140, 60),
        }

        for phase_name, phase_data in plan.items():
            r, g, b = phase_colors.get(phase_name, (50, 80, 150))
            pdf.set_fill_color(r, g, b)
            pdf.set_text_color(255, 255, 255)
            pdf.set_font("Helvetica", "B", 13)
            label = _safe_str(f"  {phase_name} - {phase_data['focus']}")
            pdf.cell(0, 10, label, ln=True, fill=True)
            pdf.ln(4)

            for skill_entry in phase_data.get("skills", []):
                pdf.set_text_color(20, 20, 60)
                pdf.set_font("Helvetica", "B", 11)
                pdf.cell(0, 7, _safe_str(f"  {skill_entry['skill'].title()}"), ln=True)

                pdf.set_text_color(60, 60, 60)
                pdf.set_font("Helvetica", "", 10)
                pdf.cell(0, 6, _safe_str(f"    Time: {skill_entry['time']}"), ln=True)

                free = skill_entry.get("free_resource", {})
                paid = skill_entry.get("paid_resource", {})

                if free:
                    pdf.set_text_color(0, 100, 0)
                    text = _safe_str(f"    Free: {free.get('name','')} - {free.get('url','')}")
                    pdf.cell(0, 6, text, ln=True)

                if paid:
                    pdf.set_text_color(100, 60, 0)
                    text = _safe_str(f"    Paid: {paid.get('name','')} - {paid.get('url','')}")
                    pdf.cell(0, 6, text, ln=True)

                pdf.set_text_color(60, 0, 100)
                project_text = _safe_str(f"    Project: {skill_entry.get('project','')}")
                pdf.multi_cell(0, 6, project_text)
                pdf.ln(4)

        # Use bytes output compatible with both fpdf and fpdf2
        try:
            pdf_bytes = bytes(pdf.output())          # fpdf2 style
        except TypeError:
            pdf_bytes = pdf.output(dest="S").encode("latin-1")  # fpdf1 fallback

        return pdf_bytes

    except Exception as e:
        # Plain text fallback
        lines = [f"Resume Analyser Bot - Learning Roadmap\nMade by Aryan\nError generating PDF: {e}\n\n"]
        for phase_name, phase_data in plan.items():
            lines.append(f"\n{'='*50}\n{phase_name}: {phase_data['focus']}\n{'='*50}\n")
            for s in phase_data.get("skills", []):
                lines.append(f"\n* {s['skill'].title()} ({s['time']})\n")
                free = s.get("free_resource", {})
                paid = s.get("paid_resource", {})
                if free:
                    lines.append(f"  Free: {free.get('name')} -> {free.get('url')}\n")
                if paid:
                    lines.append(f"  Paid: {paid.get('name')} -> {paid.get('url')}\n")
                lines.append(f"  Project: {s.get('project','')}\n")
        return "".join(lines).encode("utf-8")
