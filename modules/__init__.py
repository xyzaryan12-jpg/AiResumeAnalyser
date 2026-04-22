"""
Resume Analyser Bot — Modules Package
"""

from .document_processing import extract_text, clean_text, extract_experience
from .nlp_processing import (
    extract_technical_skills,
    extract_soft_skills,
    categorize_skills,
    load_nlp_resources,
)
from .github_analyzer import (
    detect_github_in_resume,
    extract_github_username,
    fetch_github_repos,
    extract_github_skills,
    analyze_github_profile,
)
from .visualization import (
    create_donut_chart,
    create_category_heatmap,
    create_skill_distribution_chart,
)
from .report_generator import (
    generate_csv_report,
    generate_word_report,
    generate_pdf_report,
)
from .utils import (
    build_similarity_matrix,
    classify_skill_matches,
    compute_metrics,
    calculate_skill_match,
)
from .interview_prep import (
    generate_interview_questions,
    score_mock_answer,
    export_qa_pdf,
)
from .salary_insights import (
    fetch_salary_data,
    get_skill_premium,
    create_salary_boxplot,
    create_salary_bar_chart,
    create_location_bar_chart,
)
from .learning_roadmap import (
    build_roadmap,
    distribute_30_60_90,
    create_roadmap_timeline,
    export_roadmap_pdf,
)
from .market_trends import (
    fetch_skill_trends,
    get_skill_demand_info,
    compute_future_proof_score,
    get_companies_hiring,
    create_trends_line_chart,
    create_top_skills_bar,
    create_demand_heatmap,
)