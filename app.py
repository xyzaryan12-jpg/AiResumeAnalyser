"""
Resume Analyser Bot — Main Application
AI-Powered Resume vs Job Description Analyzer
Made by Aryan, Abhinav and Anush
"""

import os
import streamlit as st
import plotly.graph_objects as go
import numpy as np
import pandas as pd

# ── Page Config (MUST be first Streamlit call) ──────────────────────────────
st.set_page_config(
    page_title="Resume Analyser Bot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Load CSS Theme ──────────────────────────────────────────────────────────
def load_css():
    css_path = os.path.join(os.path.dirname(__file__), "styles", "theme.css")
    if os.path.exists(css_path):
        with open(css_path, "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# ── Imports ─────────────────────────────────────────────────────────────────
from modules import (
    extract_text, clean_text, extract_experience,
    extract_technical_skills, extract_soft_skills, categorize_skills,
    detect_github_in_resume, extract_github_username, fetch_github_repos,
    extract_github_skills, analyze_github_profile,
    create_donut_chart, create_category_heatmap, create_skill_distribution_chart,
    generate_csv_report, generate_word_report, generate_pdf_report,
    build_similarity_matrix, classify_skill_matches, compute_metrics, calculate_skill_match,
    generate_interview_questions, score_mock_answer, export_qa_pdf,
    fetch_salary_data, get_skill_premium, create_salary_boxplot,
    create_salary_bar_chart, create_location_bar_chart,
    build_roadmap, distribute_30_60_90, create_roadmap_timeline, export_roadmap_pdf,
    fetch_skill_trends, get_skill_demand_info, compute_future_proof_score,
    get_companies_hiring, create_trends_line_chart, create_top_skills_bar, create_demand_heatmap,
)
from data.skills_list import MASTER_TECHNICAL_SKILLS, MASTER_SOFT_SKILLS
from config import COLORS, CHART_LAYOUT
import matplotlib.pyplot as plt

# ── Session State ───────────────────────────────────────────────────────────
_state_defaults = {
    "resume_text": None, "jd_text": None,
    "analysis_complete": False, "analysis_data": {},
    "mock_q_index": 0, "mock_answers": {},
    "interview_qa_cache": {}, "gh_stats": None,
}
for k, v in _state_defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ═══════════════════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════════════════

def render_header():
    st.markdown("""
    <div class="rab-header">
      <div>
        <div class="rab-logo">🤖 Resume Analyser Bot</div>
        <div class="rab-tagline">Your AI-Powered Career Co-Pilot</div>
      </div>
      <a class="rab-github-link" href="https://github.com/xyzaryan12-jpg/AiResumeAnalyser.git" target="_blank">
        ⭐ GitHub
      </a>
    </div>
    """, unsafe_allow_html=True)


def render_sidebar():
    """Smart context-aware sidebar."""
    import datetime
    with st.sidebar:

        st.markdown("""
        <div style="padding:0.8rem 0 0.4rem;">
          <div style="font-size:1.1rem;font-weight:800;background:linear-gradient(90deg,#58A6FF,#A371F7);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;">
            🤖 Resume Analyser Bot
          </div>
          <div style="font-size:0.7rem;color:#8B949E;margin-top:2px;">Your AI Career Co-Pilot</div>
Made by <strong style="color:#C9D1D9;">Aryan, Abhinav and Anush</strong>
        </div>
        <hr style="border-color:#21262D;margin:6px 0;">
        """, unsafe_allow_html=True)

        # Analysis Status
        st.markdown("**📊 Analysis Status**")
        ad = st.session_state.get("analysis_data", {})
        is_done = bool(ad)

        if is_done:
            score   = ad.get("final_weighted_score", 0)
            matched = ad.get("match_counts", {}).get("matched", 0)
            missing = ad.get("match_counts", {}).get("missing", 0)
            partial = ad.get("match_counts", {}).get("partial", 0)
            sc = "#3FB950" if score >= 70 else "#E3B341" if score >= 40 else "#F78166"
            st.markdown(f"""
            <div style="background:#161B22;border:1px solid #21262D;border-radius:10px;padding:0.9rem;margin-bottom:0.5rem;">
              <div style="font-size:0.65rem;color:#8B949E;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:4px;">Match Score</div>
              <div style="font-size:2rem;font-weight:900;color:{sc};line-height:1;">{score}%</div>
              <div style="display:flex;gap:6px;margin-top:8px;">
                <div style="flex:1;background:rgba(63,185,80,0.1);border:1px solid rgba(63,185,80,0.3);border-radius:6px;padding:5px 3px;text-align:center;">
                  <div style="font-weight:700;color:#3FB950;font-size:0.9rem;">{matched}</div>
                  <div style="font-size:0.6rem;color:#8B949E;">Matched</div>
                </div>
                <div style="flex:1;background:rgba(227,179,65,0.1);border:1px solid rgba(227,179,65,0.3);border-radius:6px;padding:5px 3px;text-align:center;">
                  <div style="font-weight:700;color:#E3B341;font-size:0.9rem;">{partial}</div>
                  <div style="font-size:0.6rem;color:#8B949E;">Partial</div>
                </div>
                <div style="flex:1;background:rgba(247,129,102,0.1);border:1px solid rgba(247,129,102,0.3);border-radius:6px;padding:5px 3px;text-align:center;">
                  <div style="font-weight:700;color:#F78166;font-size:0.9rem;">{missing}</div>
                  <div style="font-size:0.6rem;color:#8B949E;">Missing</div>
                </div>
              </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="background:#161B22;border:2px dashed #21262D;border-radius:10px;padding:1rem;text-align:center;margin-bottom:0.5rem;">
              <div style="font-size:1.6rem;">📤</div>
              <div style="font-size:0.75rem;color:#8B949E;margin-top:5px;">Upload files &amp; click<br><strong style="color:#58A6FF;">Analyze Documents</strong></div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown('<hr style="border-color:#21262D;margin:5px 0;">', unsafe_allow_html=True)
        st.markdown("**⚙️ Settings**")
        show_github   = st.checkbox("🐙  GitHub Analysis", value=True, key="sb_github")
        num_questions = st.slider("🎤 Questions per Skill", 2, 8, 5, key="sb_num_q")

        st.markdown('<hr style="border-color:#21262D;margin:5px 0;">', unsafe_allow_html=True)
        st.markdown("**🔑 API Status**")
        from config import get_gemini_key, get_rapidapi_key, get_adzuna_credentials
        gemini_ok = bool(get_gemini_key())
        rapid_ok  = bool(get_rapidapi_key())
        az_id, _  = get_adzuna_credentials()
        adzuna_ok = bool(az_id)
        for label, ok in [("Gemini AI", gemini_ok), ("Salary API", rapid_ok), ("Job Market", adzuna_ok)]:
            dot = "🟢" if ok else "🔴"
            state = "Active" if ok else "Mock Data"
            col = "#3FB950" if ok else "#8B949E"
            st.markdown(f'<div style="display:flex;justify-content:space-between;margin:2px 0;"><span style="font-size:0.72rem;color:#C9D1D9;">{dot} {label}</span><span style="font-size:0.64rem;color:{col};">{state}</span></div>', unsafe_allow_html=True)

        st.markdown('<hr style="border-color:#21262D;margin:5px 0;">', unsafe_allow_html=True)
        with st.expander("📖 How to Use", expanded=False):
            st.markdown("1. **Upload Resume** - PDF, DOCX, TXT\n2. **Upload JD** - Job Description\n3. **Click Analyze**\n4. **Explore 6 Tabs**\n5. **Download Reports**")

        tips = [
            "💡 Aim for 70%+ match score for better odds.",
            "💡 Add GitHub URL for extra skill credit.",
            "💡 Use 30/60/90 Roadmap for structured learning.",
            "💡 Download PDF study sheet before your interview.",
            "💡 Toggle India/Global in Salary tab.",
            "💡 Missing skills = highest learning priority.",
            "💡 Future-Proof Score shows AI-readiness of skills.",
        ]
        tip = tips[datetime.date.today().day % len(tips)]
        st.markdown(f'<div style="background:rgba(88,166,255,0.07);border:1px solid rgba(88,166,255,0.2);border-radius:8px;padding:0.65rem 0.8rem;font-size:0.72rem;color:#C9D1D9;line-height:1.5;">{tip}</div>', unsafe_allow_html=True)
        st.markdown('<div style="text-align:center;padding:0.5rem 0 0.2rem;font-size:0.62rem;color:#8B949E;">v2.0 | MIT License</div>', unsafe_allow_html=True)

    return show_github, num_questions


def skill_badge(skill: str, badge_type: str = "matched") -> str:
    return f'<span class="skill-badge {badge_type}">{skill}</span>'


def render_metric_card(label: str, value, suffix: str = "", card_type: str = "accent",
                        delta: str = None, icon: str = ""):
    delta_html = f'<div class="metric-delta" style="color:#8B949E;">{delta}</div>' if delta else ""
    return f"""
    <div class="metric-card {card_type}">
      <div class="metric-label">{icon} {label}</div>
      <div class="metric-value">{value}{suffix}</div>
      {delta_html}
    </div>
    """


def render_progress_steps(current: int):
    steps = [
        ("📄", "Extracting Text"),
        ("🧠", "Running NLP"),
        ("🐙", "Fetching GitHub"),
        ("📊", "Generating Report"),
    ]
    html = '<div class="progress-steps">'
    for i, (icon, label) in enumerate(steps):
        if i < current:
            cls = "done"
            dot_content = "✓"
        elif i == current:
            cls = "active"
            dot_content = icon
        else:
            cls = ""
            dot_content = str(i + 1)
        html += f"""
        <div class="progress-step {cls}">
          <div class="step-dot">{dot_content}</div>
          <div class="step-label">{label}</div>
        </div>"""
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


def section_header(title: str, subtitle: str = ""):
    sub = f'<p>{subtitle}</p>' if subtitle else ""
    st.markdown(f"""
    <div class="section-header">
      <h2>{title}</h2>
      {sub}
    </div>
    """, unsafe_allow_html=True)


def dark_plotly(fig: go.Figure) -> go.Figure:
    """Apply dark theme to any Plotly figure."""
    fig.update_layout(**CHART_LAYOUT)
    return fig


def _detect_job_title(text: str) -> str:
    """Extract likely job title from JD text."""
    common_titles = [
        "Machine Learning Engineer", "Data Scientist", "Software Engineer",
        "Frontend Developer", "Backend Developer", "Full Stack Developer",
        "DevOps Engineer", "Data Engineer", "AI Engineer", "Cloud Engineer",
        "Python Developer", "Java Developer", "Product Manager",
    ]
    text_lower = text.lower()
    for title in common_titles:
        if title.lower() in text_lower:
            return title
    return "Software Engineer"


# ═══════════════════════════════════════════════════════════════════════════
# RENDER HEADER & SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════
render_header()
show_github, num_questions = render_sidebar()

# ═══════════════════════════════════════════════════════════════════════════
# UPLOAD SECTION (always visible)
# ═══════════════════════════════════════════════════════════════════════════
section_header("📤 Upload Documents", "Upload your Resume and Job Description to get started.")

left_col, right_col = st.columns(2)

ALLOWED_TYPES = ["pdf", "docx", "txt"]
ALLOWED_MIME = {
    "application/pdf": "PDF",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "DOCX",
    "text/plain": "TXT",
}


def upload_zone(col, zone_label: str, key: str, icon: str):
    with col:
        st.markdown(f"""
        <div class="upload-zone">
          <div class="upload-icon">{icon}</div>
          <div class="upload-label">{zone_label}</div>
          <div class="upload-hint">PDF · DOCX · TXT — multi-page supported</div>
        </div>
        """, unsafe_allow_html=True)

        uploaded = st.file_uploader(
            label=zone_label,
            type=ALLOWED_TYPES,
            key=key,
            label_visibility="collapsed",
        )
        return uploaded


resume_file = upload_zone(left_col,  "📄 Your Resume", "resume_uploader", "📋")
jd_file     = upload_zone(right_col, "💼 Job Description", "jd_uploader",     "📝")

# File preview cards
def file_preview(col, f, label):
    with col:
        if f:
            size_kb = round(f.size / 1024, 1)
            ext = f.name.split(".")[-1].upper()
            st.markdown(f"""
            <div class="file-preview-card">
              <div class="file-icon">{'📑' if ext=='PDF' else '📃' if ext=='DOCX' else '📄'}</div>
              <div class="file-info">
                <div class="file-name">{f.name}</div>
                <div class="file-meta">{ext} · {size_kb} KB · {label}</div>
              </div>
            </div>
            """, unsafe_allow_html=True)

file_preview(left_col, resume_file, "Resume")
file_preview(right_col, jd_file, "Job Description")

st.write("")
_, btn_col, _ = st.columns([2, 1, 2])
with btn_col:
    analyze_button = st.button("🚀 Analyze Documents", use_container_width=True, key="main_analyze_btn")

if analyze_button:
    if not resume_file or not jd_file:
        st.error("❌ Please upload **both** a Resume and a Job Description before analyzing.")
        st.stop()
    st.session_state.analysis_complete = True

st.markdown("---")

# ═══════════════════════════════════════════════════════════════════════════
# ANALYSIS PIPELINE
# ═══════════════════════════════════════════════════════════════════════════
if st.session_state.analysis_complete and resume_file and jd_file:

    prog_placeholder = st.empty()

    # ── Step 0: Extract Text ─────────────────────────────────────────────
    with prog_placeholder.container():
        render_progress_steps(0)

    with st.spinner("Extracting document text..."):
        resume_text = extract_text(resume_file)
        jd_text     = extract_text(jd_file)
        cleaned_resume = clean_text(resume_text) if resume_text else ""
        cleaned_jd     = clean_text(jd_text)     if jd_text     else ""
        resume_experience = extract_experience(resume_text) if resume_text else None
        jd_experience     = extract_experience(jd_text)     if jd_text     else None

    # ── Step 1: NLP ──────────────────────────────────────────────────────
    with prog_placeholder.container():
        render_progress_steps(1)

    with st.spinner("Running NLP skill extraction..."):
        resume_technical = extract_technical_skills(cleaned_resume, MASTER_TECHNICAL_SKILLS)
        resume_soft      = extract_soft_skills(cleaned_resume, MASTER_SOFT_SKILLS)
        jd_technical     = extract_technical_skills(cleaned_jd, MASTER_TECHNICAL_SKILLS)
        jd_soft          = extract_soft_skills(cleaned_jd, MASTER_SOFT_SKILLS)

    # ── Step 2: GitHub ───────────────────────────────────────────────────
    with prog_placeholder.container():
        render_progress_steps(2)

    github_skills = []
    github_analysis = None

    if show_github:
        detected_gh = detect_github_in_resume(resume_text or "")
        if detected_gh:
            uname = extract_github_username(detected_gh)
            if uname:
                with st.spinner(f"Analyzing GitHub profile @{uname}..."):
                    repos = fetch_github_repos(uname)
                    if repos:
                        github_skills   = extract_github_skills(repos, MASTER_TECHNICAL_SKILLS)
                        github_analysis = analyze_github_profile(repos)
                        st.session_state.gh_stats = analyze_github_profile(uname)

    combined_technical = sorted(set(resume_technical) | set(github_skills))
    resume_skills = {"technical": combined_technical, "soft": resume_soft}
    jd_skills     = {"technical": jd_technical, "soft": jd_soft}

    resume_all_skills = resume_skills["technical"] + resume_skills["soft"]
    jd_all_skills     = jd_skills["technical"]     + jd_skills["soft"]

    # ── Step 3: Metrics ──────────────────────────────────────────────────
    with prog_placeholder.container():
        render_progress_steps(3)

    metrics           = compute_metrics(resume_skills, jd_skills, resume_text or "", jd_text or "")
    all_resume_set    = set(resume_skills["technical"]) | set(resume_skills["soft"])
    all_jd_set        = set(jd_skills["technical"])     | set(jd_skills["soft"])
    match_counts      = calculate_skill_match(all_resume_set, all_jd_set)

    similarity_matrix = None
    if resume_all_skills and jd_all_skills:
        similarity_matrix = build_similarity_matrix(resume_all_skills, jd_all_skills)

    skill_match_result = (
        classify_skill_matches(similarity_matrix, resume_all_skills, jd_all_skills)
        if similarity_matrix is not None
        else {"matched": [], "partial": [], "missing": list(all_jd_set - all_resume_set)}
    )

    final_weighted_score  = metrics["final_score"]
    matched_skills_count  = match_counts["matched"]

    # Save to session
    st.session_state.analysis_data = {
        "resume_skills": resume_skills,
        "jd_skills": jd_skills,
        "skill_match_result": skill_match_result,
        "match_counts": match_counts,
        "metrics": metrics,
        "final_weighted_score": final_weighted_score,
        "matched_skills_count": matched_skills_count,
        "resume_text": resume_text,
        "jd_text": jd_text,
        "github_analysis": github_analysis,
    }

    prog_placeholder.empty()
    st.success("✅ Analysis complete! Explore all tabs below.")

    # ═══════════════════════════════════════════════════════════════════════
    # DASHBOARD METRIC CARDS
    # ═══════════════════════════════════════════════════════════════════════
    section_header("📊 Your Match Score Dashboard")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown(render_metric_card(
            "Match Score", final_weighted_score, "%",
            card_type="accent", icon="🎯",
            delta="Skill + Experience weighted",
        ), unsafe_allow_html=True)

    with c2:
        st.markdown(render_metric_card(
            "Skills Matched", match_counts["matched"], "",
            card_type="success", icon="✅",
            delta=f"+{len(github_skills)} from GitHub" if github_skills else None,
        ), unsafe_allow_html=True)

    with c3:
        st.markdown(render_metric_card(
            "Skills Missing", match_counts["missing"], "",
            card_type="danger", icon="⚠️",
            delta="Click 'Roadmap' tab to upskill",
        ), unsafe_allow_html=True)

    st.write("")

    # Animated match ring chart
    ring_fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=final_weighted_score,
        delta={"reference": 70, "valueformat": ".0f",
               "increasing": {"color": "#3FB950"}, "decreasing": {"color": "#F78166"}},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 1,
                     "tickcolor": "#8B949E", "tickfont": {"color": "#8B949E"}},
            "bar": {"color": "#58A6FF", "thickness": 0.25},
            "bgcolor": "rgba(0,0,0,0)",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 40],  "color": "rgba(247,129,102,0.15)"},
                {"range": [40, 70], "color": "rgba(227,179,65,0.12)"},
                {"range": [70, 100],"color": "rgba(63,185,80,0.12)"},
            ],
            "threshold": {
                "line": {"color": "#3FB950", "width": 3},
                "thickness": 0.8,
                "value": 70,
            },
        },
        number={"suffix": "%", "font": {"size": 48, "color": "#FFFFFF"}},
    ))
    ring_fig.update_layout(
        height=280,
        paper_bgcolor="rgba(0,0,0,0)",
        font={"color": "#C9D1D9"},
        margin={"l": 40, "r": 40, "t": 20, "b": 20},
    )
    st.plotly_chart(ring_fig, use_container_width=True)

    # ── Skill Badge Grid ─────────────────────────────────────────────────
    st.markdown("---")
    section_header("🏷️ Skill Analysis")

    b1, b2, b3 = st.columns(3)
    with b1:
        badges = "".join(skill_badge(s, "matched") for s in skill_match_result["matched"][:20])
        st.markdown(f"""
        <div class="skill-badges-container">
          <div class="skill-badges-title matched">✅ Matched Skills ({len(skill_match_result['matched'])})</div>
          {badges or '<span style="color:#8B949E;font-size:0.85rem;">None found</span>'}
        </div>""", unsafe_allow_html=True)

    with b2:
        badges = "".join(skill_badge(s, "partial") for s in skill_match_result["partial"][:20])
        st.markdown(f"""
        <div class="skill-badges-container">
          <div class="skill-badges-title partial">≈ Partial Match ({len(skill_match_result['partial'])})</div>
          {badges or '<span style="color:#8B949E;font-size:0.85rem;">None found</span>'}
        </div>""", unsafe_allow_html=True)

    with b3:
        badges = "".join(skill_badge(s, "missing") for s in skill_match_result["missing"][:20])
        st.markdown(f"""
        <div class="skill-badges-container">
          <div class="skill-badges-title missing">❌ Missing Skills ({len(skill_match_result['missing'])})</div>
          {badges or '<span style="color:#8B949E;font-size:0.85rem;">🎉 None missing!</span>'}
        </div>""", unsafe_allow_html=True)

    st.write("")

    # ═══════════════════════════════════════════════════════════════════════
    # MAIN TABS
    # ═══════════════════════════════════════════════════════════════════════
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📊 Analysis",
        "🎤 Interview Prep",
        "💰 Salary Insights",
        "🗺️ Learning Roadmap",
        "📈 Market Trends",
        "⬇️ Reports",
    ])

    # =========================================================================
    # TAB 1 — ANALYSIS
    # =========================================================================
    with tab1:
        section_header("📊 Skill Gap Analysis", "Detailed resume vs job description comparison")

        # Category Heatmap
        if resume_all_skills and jd_all_skills:
            fig_heatmap = create_category_heatmap(resume_all_skills, jd_all_skills, categorize_skills)
            if fig_heatmap:
                dark_plotly(fig_heatmap)
                st.plotly_chart(fig_heatmap, use_container_width=True)

        # Category bar chart
        jd_categorized = categorize_skills(jd_all_skills)
        categories_to_plot, resume_cat_scores, jd_cat_scores = [], [], []

        for cat, cat_skills in jd_categorized.items():
            matched_in_cat = sum(1 for s in cat_skills if s in resume_all_skills)
            total_in_cat   = len(cat_skills)
            if total_in_cat > 0:
                categories_to_plot.append(cat)
                resume_cat_scores.append((matched_in_cat / total_in_cat) * 100)
                jd_cat_scores.append(100)

        bar_fig = go.Figure()
        bar_fig.add_trace(go.Bar(
            name="Your Skills", x=categories_to_plot, y=resume_cat_scores,
            marker_color="#58A6FF",
            text=[f"{v:.0f}%" for v in resume_cat_scores], textposition="outside",
            textfont=dict(color="#C9D1D9"),
        ))
        bar_fig.add_trace(go.Bar(
            name="Required", x=categories_to_plot, y=jd_cat_scores,
            marker_color="rgba(63,185,80,0.3)",
            text=["100%"] * len(jd_cat_scores), textposition="outside",
            textfont=dict(color="#C9D1D9"),
        ))
        bar_fig.update_layout(
            barmode="group", height=400,
            title=dict(text="Category-wise Skill Match", font=dict(color="#FFFFFF", size=15)),
            **CHART_LAYOUT,
        )
        st.plotly_chart(bar_fig, use_container_width=True)

        # Radar Chart
        if categories_to_plot:
            radar_cats   = categories_to_plot[:6]
            radar_resume = resume_cat_scores[:6]
            radar_jd     = [100] * len(radar_cats)

            radar_fig = go.Figure()
            radar_fig.add_trace(go.Scatterpolar(
                r=radar_resume, theta=radar_cats, fill="toself",
                name="Your Profile",
                line_color="#58A6FF", fillcolor="rgba(88,166,255,0.2)",
            ))
            radar_fig.add_trace(go.Scatterpolar(
                r=radar_jd, theta=radar_cats, fill="toself",
                name="Job Requirement",
                line_color="#3FB950", fillcolor="rgba(63,185,80,0.1)",
            ))
            radar_fig.update_layout(
                polar=dict(
                    bgcolor="rgba(0,0,0,0)",
                    radialaxis=dict(visible=True, range=[0, 100], ticksuffix="%",
                                   gridcolor="rgba(255,255,255,0.1)",
                                   tickfont=dict(color="#8B949E")),
                    angularaxis=dict(gridcolor="rgba(255,255,255,0.08)",
                                     tickfont=dict(color="#C9D1D9")),
                ),
                height=480,
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#C9D1D9"),
                showlegend=True,
                title=dict(text="🎯 Skill Category Radar", font=dict(color="#FFFFFF", size=15)),
                legend=dict(bgcolor="rgba(22,27,34,0.8)", bordercolor="#21262D",
                            font=dict(color="#C9D1D9")),
            )
            st.plotly_chart(radar_fig, use_container_width=True)

        # Experience
        with st.expander("📅 Experience Analysis", expanded=False):
            ex1, ex2 = st.columns(2)
            with ex1:
                if resume_experience:
                    exp_txt = f"{resume_experience['min_exp']}–{resume_experience.get('max_exp','?')} years"
                    st.info(f"**Your Experience:** {exp_txt}")
                else:
                    st.warning("No experience info found in resume")
            with ex2:
                if jd_experience:
                    exp_txt = f"{jd_experience['min_exp']}–{jd_experience.get('max_exp','?')} years"
                    st.info(f"**Required Experience:** {exp_txt}")
                else:
                    st.warning("No experience requirement found in JD")

        # GitHub Impact
        if github_analysis or (hasattr(st.session_state, "gh_stats") and st.session_state.gh_stats):
            with st.expander("🐙 GitHub Profile Impact", expanded=True):
                gh = st.session_state.gh_stats or {}
                if isinstance(gh, dict) and "insights" in gh:
                    ins = gh["insights"]
                    g1, g2, g3, g4 = st.columns(4)
                    g1.metric("Total Repos", ins.get("total_repos", 0))
                    g2.metric("Languages", len(ins.get("languages", {})))
                    g3.metric("Documented", f"{ins.get('documented_projects',0)}/{ins.get('total_repos',0)}")
                    g4.metric("Activity Rate", f"{ins.get('activity_rate',0)}%")

    # =========================================================================
    # TAB 2 — INTERVIEW PREP
    # =========================================================================
    with tab2:
        section_header("🎤 AI Interview Prep",
                        "Targeted Q&A for your missing skills — powered by Gemini AI")

        missing_skills = skill_match_result["missing"]

        if not missing_skills:
            st.success("🎉 No missing skills! You're well-prepared for this role.")
        else:
            mode = st.radio(
                "Choose Mode",
                ["📚 Study Mode (All Q&A)", "🎯 Mock Interview (One at a time)"],
                horizontal=True,
            )

            # ── Study Mode ───────────────────────────────────────────────
            if "Study" in mode:
                st.markdown(f"Generating questions for **{len(missing_skills[:5])} skills**...")

                all_qa_data = {}

                for skill in missing_skills[:5]:
                    with st.expander(f"🔍 {skill.title()}", expanded=False):
                        if skill not in st.session_state.interview_qa_cache:
                            with st.spinner(f"Generating Q&A for {skill}..."):
                                qa_list = generate_interview_questions(skill, num_questions=5)
                            st.session_state.interview_qa_cache[skill] = qa_list
                        else:
                            qa_list = st.session_state.interview_qa_cache[skill]

                        all_qa_data[skill] = qa_list

                        for i, qa in enumerate(qa_list, 1):
                            st.markdown(f"""
                            <div class="interview-question">
                              <div class="q-label">Question {i}</div>
                              <div class="q-text">{qa.get('question','')}</div>
                            </div>
                            """, unsafe_allow_html=True)

                            # Use toggle instead of nested expander (Streamlit doesn't allow nested expanders)
                            show_key = f"show_ans_{skill}_{i}"
                            if show_key not in st.session_state:
                                st.session_state[show_key] = False

                            if st.button(f"💡 Show Ideal Answer & Tip #{i}", key=f"btn_ans_{skill}_{i}"):
                                st.session_state[show_key] = not st.session_state[show_key]

                            if st.session_state[show_key]:
                                st.markdown(f"""
                                <div style="background:rgba(88,166,255,0.06);border-left:3px solid #58A6FF;
                                            border-radius:0 8px 8px 0;padding:0.8rem 1rem;margin:0.3rem 0 0.8rem;">
                                  <div style="font-weight:700;color:#58A6FF;margin-bottom:6px;">📝 Ideal Answer</div>
                                  <div style="color:#C9D1D9;line-height:1.6;">{qa.get('answer','')}</div>
                                  <div style="margin-top:10px;padding:6px 10px;background:rgba(227,179,65,0.1);
                                              border-radius:6px;border:1px solid rgba(227,179,65,0.25);">
                                    <span style="color:#E3B341;font-weight:700;">🔑 Tip: </span>
                                    <span style="color:#C9D1D9;">{qa.get('tip','')}</span>
                                  </div>
                                </div>
                                """, unsafe_allow_html=True)


                # PDF export
                if all_qa_data:
                    st.markdown("---")
                    pdf_bytes = export_qa_pdf(all_qa_data)
                    st.download_button(
                        "⬇️ Download Study Sheet (PDF)",
                        data=pdf_bytes,
                        file_name="interview_prep_study_sheet.pdf",
                        mime="application/pdf",
                    )

            # ── Mock Interview Mode ───────────────────────────────────────
            else:
                total_skills  = missing_skills[:5]
                q_idx         = st.session_state.mock_q_index
                skill_idx     = q_idx // 5
                question_idx  = q_idx % 5

                if skill_idx >= len(total_skills):
                    st.success("🎉 Mock Interview complete! Great practice session.")
                    total_score = sum(st.session_state.mock_answers.values())
                    count       = len(st.session_state.mock_answers)
                    if count:
                        avg = round(total_score / count, 1)
                        st.balloons()
                        st.markdown(f"""
                        <div class="future-proof-card">
                          <div class="metric-label">Your Average Score</div>
                          <div class="future-proof-score">{avg}/10</div>
                        </div>
                        """, unsafe_allow_html=True)
                    if st.button("🔄 Restart Mock Interview"):
                        st.session_state.mock_q_index = 0
                        st.session_state.mock_answers = {}
                        st.rerun()
                else:
                    current_skill = total_skills[skill_idx]

                    if current_skill not in st.session_state.interview_qa_cache:
                        with st.spinner(f"Generating questions for {current_skill}..."):
                            qa_list = generate_interview_questions(current_skill, num_questions=5)
                        st.session_state.interview_qa_cache[current_skill] = qa_list
                    else:
                        qa_list = st.session_state.interview_qa_cache[current_skill]

                    current_q = qa_list[question_idx] if question_idx < len(qa_list) else qa_list[0]

                    # Progress
                    st.progress(q_idx / (len(total_skills) * 5))
                    st.caption(f"Question {q_idx + 1} of {len(total_skills) * 5}  |  Skill: **{current_skill.title()}**")

                    st.markdown(f"""
                    <div class="interview-question">
                      <div class="q-label">Interview Question</div>
                      <div class="q-text">{current_q.get('question','')}</div>
                    </div>
                    """, unsafe_allow_html=True)

                    user_ans = st.text_area("Your Answer", height=120,
                                            placeholder="Type your answer here...",
                                            key=f"mock_ans_{q_idx}")

                    c_sub, c_skip = st.columns([1, 1])
                    with c_sub:
                        if st.button("✅ Submit & Score", key=f"submit_{q_idx}"):
                            with st.spinner("AI is evaluating your answer..."):
                                result = score_mock_answer(
                                    current_q["question"], user_ans, current_skill
                                )
                            score = result["score"]
                            color = "#3FB950" if score >= 7 else "#E3B341" if score >= 4 else "#F78166"
                            st.markdown(f"""
                            <div style="background:rgba(22,27,34,0.9);border:1px solid #21262D;
                                        border-radius:12px;padding:1.2rem;margin:0.5rem 0;">
                              <div style="font-size:2rem;font-weight:900;color:{color};">
                                {score}/10
                              </div>
                              <div style="color:#C9D1D9;margin-top:8px;">{result['feedback']}</div>
                              <div style="margin-top:8px;">
                                {''.join(f'<span class="skill-badge matched">✓ {s}</span>' for s in result.get('strengths',[]))}
                                {''.join(f'<span class="skill-badge missing">↑ {s}</span>' for s in result.get('improvements',[]))}
                              </div>
                            </div>
                            """, unsafe_allow_html=True)
                            st.session_state.mock_answers[q_idx] = score

                            if st.button("▶ Next Question", key=f"next_{q_idx}"):
                                st.session_state.mock_q_index += 1
                                st.rerun()
                    with c_skip:
                        if st.button("⏭ Skip", key=f"skip_{q_idx}"):
                            st.session_state.mock_q_index += 1
                            st.rerun()

    # =========================================================================
    # TAB 3 — SALARY INSIGHTS
    # =========================================================================
    with tab3:
        section_header("💰 Salary Insights",
                        "Estimated compensation data for your target role")

        # Detect job title from JD text
        job_title_input = st.text_input(
            "Job Title (auto-detected or edit)",
            value=_detect_job_title(jd_text or ""),
            placeholder="e.g. Software Engineer, Data Scientist",
            key="salary_job_title",
        )

        region_toggle = st.radio(
            "Salary Region",
            ["🌐 Global (USD)", "🇮🇳 India (INR)"],
            horizontal=True,
        )
        region = "india" if "India" in region_toggle else "global"

        with st.spinner("Fetching salary data..."):
            salary_data = fetch_salary_data(job_title_input, resume_skills["technical"], region)

        currency = salary_data["currency"]
        median   = salary_data["median"]

        def fmt_salary(v):
            if currency == "INR":
                return f"₹{v/100000:.1f}L/yr"
            return f"${v/1000:.0f}K/yr"

        # Highlight cards
        sh1, sh2, sh3 = st.columns(3)
        with sh1:
            st.markdown(f"""
            <div class="salary-highlight">
              <div class="label">Median Salary</div>
              <div class="amount">{fmt_salary(median)}</div>
              <div class="range">Source: {salary_data.get('source','Estimate')}</div>
            </div>""", unsafe_allow_html=True)
        with sh2:
            st.markdown(f"""
            <div class="salary-highlight">
              <div class="label">Min (P10)</div>
              <div class="amount" style="color:#E3B341;">{fmt_salary(salary_data['percentiles']['p10'])}</div>
              <div class="range">Entry level</div>
            </div>""", unsafe_allow_html=True)
        with sh3:
            st.markdown(f"""
            <div class="salary-highlight">
              <div class="label">Max (P90)</div>
              <div class="amount" style="color:#A371F7;">{fmt_salary(salary_data['percentiles']['p90'])}</div>
              <div class="range">Top earner</div>
            </div>""", unsafe_allow_html=True)

        st.write("")

        # Charts
        ch1, ch2 = st.columns(2)
        with ch1:
            box_fig = create_salary_boxplot(salary_data, job_title_input)
            st.plotly_chart(box_fig, use_container_width=True)
        with ch2:
            bar_fig = create_salary_bar_chart(salary_data, region)
            st.plotly_chart(bar_fig, use_container_width=True)

        loc_fig = create_location_bar_chart(salary_data, region)
        st.plotly_chart(loc_fig, use_container_width=True)

        # Skill Premium
        st.markdown("---")
        section_header("💎 Skill Premium — How much each skill adds to your salary")

        premiums = get_skill_premium(resume_skills["technical"][:12], region)
        for p in premiums:
            plus = f"+{'₹' if currency=='INR' else '$'}{p['premium']/1000:.0f}{'K' if currency=='USD' else ',000'}/yr"
            st.markdown(f"""
            <div class="premium-card">
              <span class="skill-name">🔷 {p['skill']}</span>
              <span class="premium-value">{plus}</span>
            </div>""", unsafe_allow_html=True)

    # =========================================================================
    # TAB 4 — LEARNING ROADMAP
    # =========================================================================
    with tab4:
        section_header("🗺️ Personalized Learning Roadmap",
                        "Your custom upskilling plan based on missing & partial skills")

        roadmap = build_roadmap(
            skill_match_result["missing"],
            skill_match_result["partial"],
            jd_all_skills,
        )

        # 30/60/90 toggle
        plan_mode = st.radio(
            "View Mode",
            ["🗓️ 30/60/90 Day Plan", "📋 Full Roadmap Details"],
            horizontal=True,
        )
        st.write("")

        if "30/60/90" in plan_mode:
            plan = distribute_30_60_90(roadmap)

            for phase_name, phase_data in plan.items():
                color = phase_data["color"]
                skills_in_phase = phase_data["skills"]

                st.markdown(f"""
                <div style="border-left:4px solid {color};padding:0.5rem 1rem;
                            background:rgba(22,27,34,0.6);border-radius:0 8px 8px 0;margin-bottom:8px;">
                  <strong style="color:{color};">{phase_name}</strong>
                  <div style="font-size:0.82rem;color:#8B949E;">{phase_data['focus']}</div>
                </div>""", unsafe_allow_html=True)

                if not skills_in_phase:
                    st.caption("No skills assigned to this phase.")
                else:
                    for s in skills_in_phase:
                        cat_cls = "critical" if phase_name.startswith("Phase 1") else \
                                  "important" if phase_name.startswith("Phase 2") else "nice"
                        free = s.get("free_resource", {})
                        paid = s.get("paid_resource", {})
                        st.markdown(f"""
                        <div class="roadmap-card {cat_cls}">
                          <div class="skill-title">{'⚡ ' if s.get('partial') else ''}{s['skill'].title()}</div>
                          <div style="color:#8B949E;font-size:0.82rem;margin:4px 0;">
                            🕐 Estimated Time: <strong style="color:#C9D1D9;">{s['time']}</strong>
                          </div>
                          <div class="skill-meta">
                            {f'<span>🆓 <a href="{free["url"]}" target="_blank" style="color:#58A6FF;">{free["name"]}</a></span>' if free else ''}
                            {f'<span>💳 <a href="{paid["url"]}" target="_blank" style="color:#A371F7;">{paid["name"]}</a></span>' if paid else ''}
                          </div>
                          <div style="color:#8B949E;font-size:0.8rem;margin-top:8px;">
                            🔧 Mini Project: <em style="color:#C9D1D9;">{s.get('project','')}</em>
                          </div>
                        </div>""", unsafe_allow_html=True)

            # Timeline
            st.write("")
            timeline_fig = create_roadmap_timeline(roadmap)
            st.plotly_chart(timeline_fig, use_container_width=True)

            # Export
            plan = distribute_30_60_90(roadmap)
            pdf_bytes = export_roadmap_pdf(roadmap, plan)
            st.download_button(
                "⬇️ Download Roadmap PDF",
                data=pdf_bytes,
                file_name="learning_roadmap.pdf",
                mime="application/pdf",
            )

        else:
            # Full roadmap detail view
            for cat_key, cat_label, cat_color, cat_cls in [
                ("critical",  "🔴 Critical Skills",    "#F78166", "critical"),
                ("important", "🟡 Important Skills",   "#E3B341", "important"),
                ("nice",      "🟢 Nice-to-Have Skills","#3FB950", "nice"),
            ]:
                skills_list = roadmap.get(cat_key, [])
                if not skills_list:
                    continue

                st.markdown(f"### {cat_label}")
                for s in skills_list:
                    free = s.get("free_resource", {})
                    paid = s.get("paid_resource", {})
                    with st.expander(f"📖 {s['skill'].title()} — {s['time']}", expanded=False):
                        col_r1, col_r2 = st.columns(2)
                        with col_r1:
                            if free:
                                st.markdown(f"**🆓 Free Resource:**\n[{free['name']}]({free['url']})")
                        with col_r2:
                            if paid:
                                st.markdown(f"**💳 Paid Resource:**\n[{paid['name']}]({paid['url']})")
                        st.markdown(f"**🔧 Mini Project Idea:**\n_{s.get('project', '')}_")

    # =========================================================================
    # TAB 5 — MARKET TRENDS
    # =========================================================================
    with tab5:
        section_header("📈 Job Market Trends",
                        "Real-time demand data and future-proof analysis for your skills")

        # Future-Proof Score
        fp = compute_future_proof_score(resume_skills["technical"])
        fp_score = fp["score"]
        fp_label = fp["label"]

        st.markdown(f"""
        <div class="future-proof-card">
          <div class="metric-label" style="font-size:0.85rem;color:#8B949E;text-transform:uppercase;letter-spacing:0.1em;">
            Future-Proof Score
          </div>
          <div class="future-proof-score">{fp_score}<span style="font-size:2rem;">%</span></div>
          <div style="font-size:1.1rem;font-weight:700;color:#C9D1D9;margin-top:8px;">{fp_label}</div>
          <div style="font-size:0.8rem;color:#8B949E;margin-top:6px;">
            Based on current industry demand trends for your skill set
          </div>
        </div>
        """, unsafe_allow_html=True)

        st.write("")

        # Skill demand info with trend badges
        if resume_skills["technical"]:
            section_header("🏷️ Skill Demand Snapshot")

            demand_info = get_skill_demand_info(resume_skills["technical"][:15])
            cols = st.columns(3)
            for i, info in enumerate(demand_info):
                trend = info["trend"]
                badge_cls = "trending" if trend == "trending" else "declining" if trend == "declining" else "stable"
                badge_icon = "📈" if trend == "trending" else "📉" if trend == "declining" else "➡️"

                with cols[i % 3]:
                    yoy = info["yoy_change"]
                    yoy_str = f"+{yoy}% YoY" if yoy > 0 else f"{yoy}% YoY"
                    st.markdown(f"""
                    <div class="info-card">
                      <div class="card-title">
                        {info['skill'].title()}
                        <span class="trend-badge {badge_cls}">{badge_icon} {trend.title()}</span>
                      </div>
                      <div class="card-body">
                        Demand Score: <strong style="color:#58A6FF;">{info['demand_score']}/100</strong><br>
                        <span style="color:{'#3FB950' if yoy>0 else '#F78166'};">{yoy_str}</span>
                      </div>
                    </div>""", unsafe_allow_html=True)

        # Google Trends Line Chart
        st.write("")
        with st.spinner("Fetching Google Trends data..."):
            trend_skills = resume_skills["technical"][:6]
            trend_data   = fetch_skill_trends(trend_skills)

        if trend_data:
            trends_fig = create_trends_line_chart(trend_data, trend_skills)
            st.plotly_chart(trends_fig, use_container_width=True)

        # Top in-demand skills
        top_fig = create_top_skills_bar()
        st.plotly_chart(top_fig, use_container_width=True)

        # Demand heatmap
        region_map = st.radio("Heatmap Region", ["🇮🇳 India", "🌐 Global"], horizontal=True, key="heatmap_region")
        hmap_region = "india" if "India" in region_map else "global"
        heatmap_fig = create_demand_heatmap(hmap_region)
        st.plotly_chart(heatmap_fig, use_container_width=True)

        # Companies hiring
        st.markdown("---")
        section_header("🏢 Companies Actively Hiring")

        companies = get_companies_hiring(resume_skills["technical"])
        co_cols = st.columns(4)
        for i, co in enumerate(companies):
            with co_cols[i % 4]:
                st.markdown(f"""
                <div class="info-card" style="text-align:center;">
                  <div class="card-title" style="justify-content:center;">🏢</div>
                  <div style="font-weight:700;color:#C9D1D9;">{co['name']}</div>
                  <div style="margin-top:6px;">
                    <a href="{co['url']}" target="_blank" style="color:#58A6FF;font-size:0.82rem;">View Jobs →</a>
                  </div>
                </div>""", unsafe_allow_html=True)

    # =========================================================================
    # TAB 6 — REPORTS
    # =========================================================================
    with tab6:
        section_header("⬇️ Download Reports", "Export your full analysis in multiple formats")

        st.write("")
        r1, r2, r3 = st.columns(3)

        with r1:
            st.markdown("""
            <div class="info-card" style="text-align:center;">
              <div class="card-title" style="justify-content:center;font-size:2rem;">📊</div>
              <div style="font-weight:700;color:#C9D1D9;margin-bottom:8px;">CSV Report</div>
              <div class="card-body">Full skill comparison table</div>
            </div>""", unsafe_allow_html=True)

            csv_out = generate_csv_report(skill_match_result, jd_skills)
            st.download_button(
                "⬇️ Download CSV",
                csv_out.encode("utf-8"),
                "resume_analyser_bot_report.csv",
                "text/csv",
                use_container_width=True,
            )

        with r2:
            st.markdown("""
            <div class="info-card" style="text-align:center;">
              <div class="card-title" style="justify-content:center;font-size:2rem;">📝</div>
              <div style="font-weight:700;color:#C9D1D9;margin-bottom:8px;">DOCX Report</div>
              <div class="card-body">Formatted Word document</div>
            </div>""", unsafe_allow_html=True)

            doc_file = generate_word_report(
                skill_match_result, jd_skills,
                final_weighted_score, matched_skills_count, match_counts,
            )
            st.download_button(
                "⬇️ Download DOCX",
                doc_file,
                "resume_analyser_bot_report.docx",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )

        with r3:
            st.markdown("""
            <div class="info-card" style="text-align:center;">
              <div class="card-title" style="justify-content:center;font-size:2rem;">📄</div>
              <div style="font-weight:700;color:#C9D1D9;margin-bottom:8px;">PDF Report</div>
              <div class="card-body">Polished PDF with full analysis</div>
            </div>""", unsafe_allow_html=True)

            try:
                pdf_bytes = generate_pdf_report(
                    skill_match_result, jd_skills,
                    final_weighted_score, matched_skills_count, match_counts,
                )
                st.download_button(
                    "⬇️ Download PDF",
                    pdf_bytes,
                    "resume_analyser_bot_report.pdf",
                    "application/pdf",
                    use_container_width=True,
                )
            except Exception as e:
                st.error(f"PDF generation error: {e}")

    # ── Footer ────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="app-footer">
      Made with ❤️ by <strong>Aryan</strong> &nbsp;|&nbsp; 
      <a href="https://github.com/aryan">GitHub</a> &nbsp;|&nbsp;
      Resume Analyser Bot v2.0
    </div>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════
# EMPTY STATE (shown when no analysis has been run yet)
# ═══════════════════════════════════════════════════════════════════════════
else:
    st.markdown("""
    <div style="text-align:center;padding:3rem 1rem;">
      <div style="font-size:4rem;">🤖</div>
      <h2 style="color:#FFFFFF;margin:1rem 0 0.5rem;">Resume Analyser Bot</h2>
      <p style="color:#8B949E;font-size:1rem;max-width:480px;margin:0 auto 2rem;">
        Upload your resume and a job description above, then click
        <strong style="color:#58A6FF;">Analyze Documents</strong> to get your personalized analysis.
      </p>
    </div>
    """, unsafe_allow_html=True)

    f1, f2, f3, f4 = st.columns(4)
    features = [
        ("📊", "Skill Gap Analysis", "See exactly which skills are matched, partial, or missing"),
        ("🎤", "AI Interview Prep", "Get AI-generated interview Q&A for your missing skills"),
        ("💰", "Salary Insights",   "Discover market rates and pay premiums for your skills"),
        ("🗺️", "Learning Roadmap",  "Get a personalised 90-day upskilling plan with resources"),
    ]
    for col, (icon, title, desc) in zip([f1, f2, f3, f4], features):
        with col:
            st.markdown(f"""
            <div class="info-card" style="text-align:center;height:160px;">
              <div style="font-size:1.8rem;margin-bottom:6px;">{icon}</div>
              <div style="font-weight:700;color:#FFFFFF;font-size:0.9rem;">{title}</div>
              <div style="color:#8B949E;font-size:0.78rem;margin-top:6px;">{desc}</div>
            </div>""", unsafe_allow_html=True)

    # Footer on empty state too
    st.markdown("""
    <div class="app-footer">
      Made with ❤️ by <strong>Aryan | Abhinav | Anush</strong> &nbsp;|&nbsp; 
      <a href="https://github.com/xyzaryan12-jpg/AiResumeAnalyser.git">GitHub</a> &nbsp;|&nbsp;
      Resume Analyser Bot v2.0
    </div>
    """, unsafe_allow_html=True)



