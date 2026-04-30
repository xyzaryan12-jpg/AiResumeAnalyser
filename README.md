# 🤖 Resume Analyser Bot

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.33-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![spaCy](https://img.shields.io/badge/spaCy-3.7-09A3D5?style=for-the-badge&logo=spacy&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-3FB950?style=for-the-badge)

**Resume Analyser Bot — Your AI-Powered Career Co-Pilot | Built by Aryan, Abhinav and Anush**

*Upload your resume and job description. Get instant skill gap analysis, AI interview prep, salary insights, a learning roadmap, and job market trends — all in one dark, professional dashboard.*

</div>

---

## ✨ Features

### 🔍 Core Analysis
- **Multi-format Support** — PDF, DOCX, and TXT (multi-page documents fully supported)
- **NLP Skill Extraction** — spaCy-powered technical and soft skill identification
- **GitHub Profile Integration** — Automatically detects and analyzes your GitHub repos for additional skills
- **Similarity Matching** — Advanced skill gap classification (Matched / Partial / Missing)
- **Experience Analysis** — Detects and compares experience levels from both documents

### 📊 Dark Professional Dashboard
- Glassmorphism metric cards with animated gauge ring
- Skill tags as colored pill badges (green = matched, yellow = partial, red = missing)
- Radar/spider chart comparing resume vs JD skill categories
- Category-wise horizontal bar chart and stacked heatmap (all dark-themed Plotly)

---

## 🚀 New Features (v2.0)

### 🎤 Tab 1 — AI Interview Prep
- Generates 5 targeted interview questions **per missing skill** using Google Gemini AI
- Each question comes with an ideal answer and confidence tip
- **Mock Interview Mode** — one question at a time, type your answer, get AI scoring (1–10) with feedback on strengths and improvements
- Export all Q&A as a **downloadable PDF study sheet**
- Works without an API key using curated mock Q&A

### 💰 Tab 2 — Salary Insights
- Salary data for detected job title via RapidAPI (with realistic mock fallback)
- **India 🇮🇳 + Global 🌐 toggle** — shows INR and USD ranges side by side
- Displays: Median salary, Min–Max range (P10–P90), Top-paying locations
- **Skill Premium card** — how much each matched skill adds to your base salary
- Interactive Plotly box plot + grouped bar chart by experience level

### 🗺️ Tab 3 — Personalized Learning Roadmap
- Categorizes missing/partial skills as: **Critical** (explicitly in JD) | **Important** | **Nice-to-have**
- Per skill: estimated learning time, best free resource (with URL), best paid resource (with URL), mini hands-on project idea
- **30 / 60 / 90 Day Plan toggle** — automatically distributes skills into learning phases
- Interactive Plotly Gantt-style timeline visualization
- Export as a **styled PDF or plain text** roadmap document

### 📈 Tab 4 — Job Market Trends
- Google Trends data via `pytrends` showing skill popularity over the **last 12 months**
- **Trending 📈 / Declining 📉 / Stable ➡️ badges** on each skill
- Top 10 in-demand skills for the detected job role
- Companies actively hiring for the matched skill stack (with links)
- **Future-Proof Score** — rates how current your skill set is against industry demand
- Skill demand heatmap by city/region with India + Global toggle

---

## 📁 Project Structure

```
AiResumeAnalyser/
├── app.py                        # Main app (entry point) — all tabs
├── config.py                     # API keys, theme constants, color palette
├── requirements.txt              # Python dependencies
├── styles/
│   └── theme.css                 # Full dark theme CSS
├── assets/
│   └── logo.svg                  # Resume Analyser Bot branding
├── data/
│   └── skills_list.py            # Master skill database (technical + soft)
├── modules/
│   ├── __init__.py               # Package exports
│   ├── document_processing.py    # File extraction and text cleaning
│   ├── nlp_processing.py         # spaCy skill extraction
│   ├── github_analyzer.py        # GitHub profile analyzer
│   ├── visualization.py          # Chart generation (donut, heatmap, etc.)
│   ├── report_generator.py       # CSV / DOCX / PDF export
│   ├── utils.py                  # Similarity matrix, skill classification
│   ├── interview_prep.py         # AI interview Q&A generator + mock interview
│   ├── salary_insights.py        # Salary data fetcher + Plotly charts
│   ├── learning_roadmap.py       # Roadmap builder + Plotly timeline + PDF export
│   └── market_trends.py          # Job market trend analyzer + heatmap
└── notebooks/
    └── analysis_test.ipynb
```

---

## ⚙️ Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/aryan/resume-analyser-bot.git
cd resume-analyser-bot
```

### 2. Create & Activate Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Install spaCy Model
```bash
python -m spacy download en_core_web_sm
# Or for better accuracy (larger download):
python -m spacy download en_core_web_trf
```

### 5. Configure API Keys (Optional)
Create `.streamlit/secrets.toml`:
```toml
GITHUB_TOKEN = "your_github_token"       # For GitHub analysis
GEMINI_API_KEY = "your_gemini_key"       # For AI Interview Prep
RAPIDAPI_KEY = "your_rapidapi_key"       # For Salary Insights
ADZUNA_APP_ID = "your_adzuna_id"         # For Job Market Trends
ADZUNA_APP_KEY = "your_adzuna_key"
```
> **All features work without API keys** using realistic built-in mock data.

### 6. Run the App
```bash
streamlit run app.py
```

---

## 🎨 Theme & Design

The app uses a **dark, professional GitHub-inspired dark mode**:

| Element | Color |
|---|---|
| Background | `#0D1117` |
| Card surfaces | `#161B22` |
| Primary accent | `#58A6FF` (electric blue) |
| Success / matched | `#3FB950` (green) |
| Warning / partial | `#E3B341` (amber) |
| Missing / danger | `#F78166` (red-orange) |
| Body text | `#C9D1D9` |
| Headings | `#FFFFFF` |

---

## 📊 Supported File Formats

| Format | Extension | Multi-page |
|---|---|---|
| PDF | `.pdf` | ✅ Yes |
| Word Document | `.docx` | ✅ Yes |
| Plain Text | `.txt` | ✅ Yes |

---

## 🗺️ Features Roadmap

- [x] NLP skill extraction (spaCy)
- [x] GitHub profile analysis
- [x] Skill similarity matrix
- [x] Category-wise skill gap heatmap
- [x] Radar/spider chart
- [x] CSV / DOCX / PDF report export
- [x] Dark professional UI theme
- [x] Glassmorphism metric cards
- [x] Skill pill badges (matched / partial / missing)
- [x] AI Interview Prep (Gemini + mock fallback)
- [x] Mock Interview Mode with AI scoring
- [x] Salary Insights (India + Global)
- [x] Skill Premium analysis
- [x] 30/60/90 Day Learning Roadmap
- [x] Plotly Gantt timeline
- [x] Job Market Trends (pytrends)
- [x] Future-Proof Score
- [x] Demand heatmap by city/region
- [ ] Resume builder / optimizer
- [ ] LinkedIn profile comparison
- [ ] ATS score simulation
- [ ] Multi-language resume support

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Streamlit | Web application framework |
| spaCy | NLP skill extraction |
| Plotly | Interactive dark-themed charts |
| PDFPlumber | PDF text extraction |
| python-docx | DOCX generation & parsing |
| Google Gemini | AI interview Q&A generation |
| pytrends | Google Trends data |
| scikit-learn | Skill similarity matrix |
| FPDF | PDF report generation |

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">

Made with ❤️ by **Aryan, Abhinav and Anush**

© 2025 Aryan, Abhinav and Anush. All rights reserved.

</div>