"""Patch script - line-based replacement of render_sidebar function."""

with open("app.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

# Find start and end of render_sidebar function
start_idx = None
end_idx   = None

for i, line in enumerate(lines):
    if line.strip().startswith("def render_sidebar():"):
        start_idx = i
    if start_idx is not None and i > start_idx:
        # End when we hit the next top-level def
        if line.startswith("def ") and i > start_idx + 2:
            end_idx = i
            break

print(f"Sidebar: lines {start_idx} to {end_idx}")

NEW_SIDEBAR_LINES = [
'def render_sidebar():\n',
'    """Smart context-aware sidebar."""\n',
'    import datetime\n',
'    with st.sidebar:\n',
'\n',
'        st.markdown("""\n',
'        <div style="padding:0.8rem 0 0.4rem;">\n',
'          <div style="font-size:1.1rem;font-weight:800;background:linear-gradient(90deg,#58A6FF,#A371F7);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;">\n',
'            \U0001f916 Resume Analyser Bot\n',
'          </div>\n',
'          <div style="font-size:0.7rem;color:#8B949E;margin-top:2px;">Your AI Career Co-Pilot</div>\n',
'          <div style="font-size:0.68rem;margin-top:1px;">Made by <strong style="color:#C9D1D9;">Aryan</strong></div>\n',
'        </div>\n',
'        <hr style="border-color:#21262D;margin:6px 0;">\n',
'        """, unsafe_allow_html=True)\n',
'\n',
'        # Analysis Status\n',
'        st.markdown("**\U0001f4ca Analysis Status**")\n',
'        ad = st.session_state.get("analysis_data", {})\n',
'        is_done = bool(ad)\n',
'\n',
'        if is_done:\n',
'            score   = ad.get("final_weighted_score", 0)\n',
'            matched = ad.get("match_counts", {}).get("matched", 0)\n',
'            missing = ad.get("match_counts", {}).get("missing", 0)\n',
'            partial = ad.get("match_counts", {}).get("partial", 0)\n',
'            sc = "#3FB950" if score >= 70 else "#E3B341" if score >= 40 else "#F78166"\n',
'            st.markdown(f"""\n',
'            <div style="background:#161B22;border:1px solid #21262D;border-radius:10px;padding:0.9rem;margin-bottom:0.5rem;">\n',
'              <div style="font-size:0.65rem;color:#8B949E;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:4px;">Match Score</div>\n',
'              <div style="font-size:2rem;font-weight:900;color:{sc};line-height:1;">{score}%</div>\n',
'              <div style="display:flex;gap:6px;margin-top:8px;">\n',
'                <div style="flex:1;background:rgba(63,185,80,0.1);border:1px solid rgba(63,185,80,0.3);border-radius:6px;padding:5px 3px;text-align:center;">\n',
'                  <div style="font-weight:700;color:#3FB950;font-size:0.9rem;">{matched}</div>\n',
'                  <div style="font-size:0.6rem;color:#8B949E;">Matched</div>\n',
'                </div>\n',
'                <div style="flex:1;background:rgba(227,179,65,0.1);border:1px solid rgba(227,179,65,0.3);border-radius:6px;padding:5px 3px;text-align:center;">\n',
'                  <div style="font-weight:700;color:#E3B341;font-size:0.9rem;">{partial}</div>\n',
'                  <div style="font-size:0.6rem;color:#8B949E;">Partial</div>\n',
'                </div>\n',
'                <div style="flex:1;background:rgba(247,129,102,0.1);border:1px solid rgba(247,129,102,0.3);border-radius:6px;padding:5px 3px;text-align:center;">\n',
'                  <div style="font-weight:700;color:#F78166;font-size:0.9rem;">{missing}</div>\n',
'                  <div style="font-size:0.6rem;color:#8B949E;">Missing</div>\n',
'                </div>\n',
'              </div>\n',
'            </div>\n',
'            """, unsafe_allow_html=True)\n',
'        else:\n',
'            st.markdown("""\n',
'            <div style="background:#161B22;border:2px dashed #21262D;border-radius:10px;padding:1rem;text-align:center;margin-bottom:0.5rem;">\n',
'              <div style="font-size:1.6rem;">\U0001f4e4</div>\n',
'              <div style="font-size:0.75rem;color:#8B949E;margin-top:5px;">Upload files &amp; click<br><strong style="color:#58A6FF;">Analyze Documents</strong></div>\n',
'            </div>\n',
'            """, unsafe_allow_html=True)\n',
'\n',
'        st.markdown(\'<hr style="border-color:#21262D;margin:5px 0;">\', unsafe_allow_html=True)\n',
'        st.markdown("**\u2699\ufe0f Settings**")\n',
'        show_github   = st.checkbox("\U0001f419  GitHub Analysis", value=True, key="sb_github")\n',
'        num_questions = st.slider("\U0001f3a4 Questions per Skill", 2, 8, 5, key="sb_num_q")\n',
'\n',
'        st.markdown(\'<hr style="border-color:#21262D;margin:5px 0;">\', unsafe_allow_html=True)\n',
'        st.markdown("**\U0001f511 API Status**")\n',
'        from config import get_gemini_key, get_rapidapi_key, get_adzuna_credentials\n',
'        gemini_ok = bool(get_gemini_key())\n',
'        rapid_ok  = bool(get_rapidapi_key())\n',
'        az_id, _  = get_adzuna_credentials()\n',
'        adzuna_ok = bool(az_id)\n',
'        for label, ok in [("Gemini AI", gemini_ok), ("Salary API", rapid_ok), ("Job Market", adzuna_ok)]:\n',
'            dot = "\U0001f7e2" if ok else "\U0001f534"\n',
'            state = "Active" if ok else "Mock Data"\n',
'            col = "#3FB950" if ok else "#8B949E"\n',
'            st.markdown(f\'<div style="display:flex;justify-content:space-between;margin:2px 0;"><span style="font-size:0.72rem;color:#C9D1D9;">{dot} {label}</span><span style="font-size:0.64rem;color:{col};">{state}</span></div>\', unsafe_allow_html=True)\n',
'\n',
'        st.markdown(\'<hr style="border-color:#21262D;margin:5px 0;">\', unsafe_allow_html=True)\n',
'        with st.expander("\U0001f4d6 How to Use", expanded=False):\n',
'            st.markdown("1. **Upload Resume** - PDF, DOCX, TXT\\n2. **Upload JD** - Job Description\\n3. **Click Analyze**\\n4. **Explore 6 Tabs**\\n5. **Download Reports**")\n',
'\n',
'        tips = [\n',
'            "\U0001f4a1 Aim for 70%+ match score for better odds.",\n',
'            "\U0001f4a1 Add GitHub URL for extra skill credit.",\n',
'            "\U0001f4a1 Use 30/60/90 Roadmap for structured learning.",\n',
'            "\U0001f4a1 Download PDF study sheet before your interview.",\n',
'            "\U0001f4a1 Toggle India/Global in Salary tab.",\n',
'            "\U0001f4a1 Missing skills = highest learning priority.",\n',
'            "\U0001f4a1 Future-Proof Score shows AI-readiness of skills.",\n',
'        ]\n',
'        tip = tips[datetime.date.today().day % len(tips)]\n',
'        st.markdown(f\'<div style="background:rgba(88,166,255,0.07);border:1px solid rgba(88,166,255,0.2);border-radius:8px;padding:0.65rem 0.8rem;font-size:0.72rem;color:#C9D1D9;line-height:1.5;">{tip}</div>\', unsafe_allow_html=True)\n',
'        st.markdown(\'<div style="text-align:center;padding:0.5rem 0 0.2rem;font-size:0.62rem;color:#8B949E;">v2.0 | MIT License</div>\', unsafe_allow_html=True)\n',
'\n',
'    return show_github, num_questions\n',
'\n',
'\n',
]

if start_idx is not None and end_idx is not None:
    new_lines = lines[:start_idx] + NEW_SIDEBAR_LINES + lines[end_idx:]
    with open("app.py", "w", encoding="utf-8") as f:
        f.writelines(new_lines)
    print(f"SUCCESS: replaced lines {start_idx}-{end_idx}, total={len(new_lines)}")
else:
    print("ERROR: could not find sidebar bounds")
