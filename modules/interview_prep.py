"""
Interview Prep Module — Resume Analyser Bot
Generates AI-powered interview Q&A for missing skills.
Falls back to curated mock data when no API key is configured.
"""

import json
import io
from config import get_gemini_key, MOCK_INTERVIEW_QA


# ── Gemini API Call ─────────────────────────────────────────────────────────

def generate_interview_questions(skill: str, num_questions: int = 5) -> list[dict]:
    """
    Generate interview questions for a given skill.
    Returns a list of dicts: {question, answer, tip}
    Uses Gemini API if key present, else returns mock Q&A.
    """
    api_key = get_gemini_key()

    if api_key:
        try:
            return _call_gemini(skill, api_key, num_questions)
        except Exception:
            pass  # Fall through to mock

    return _get_mock_qa(skill, num_questions)


def _call_gemini(skill: str, api_key: str, num_questions: int) -> list[dict]:
    """Call Google Gemini to generate interview Q&A."""
    try:
        import google.generativeai as genai
    except ImportError:
        raise RuntimeError("google-generativeai not installed")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")

    prompt = f"""
You are a senior technical interviewer. Generate exactly {num_questions} interview questions
for a candidate who needs to improve their knowledge of **{skill}**.

Return ONLY a valid JSON array. Each item must have:
- "question": string (the interview question)
- "answer": string (ideal/expected answer in 2-4 sentences)
- "tip": string (a confidence or delivery tip for the candidate)

Example format:
[
  {{
    "question": "...",
    "answer": "...",
    "tip": "..."
  }}
]

Start the JSON array immediately with "[" — no preamble, no markdown.
"""

    response = model.generate_content(prompt)
    text = response.text.strip()

    # Extract JSON if wrapped in markdown code blocks
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    
    qa_list = json.loads(text.strip())
    return qa_list[:num_questions]


def _get_mock_qa(skill: str, num_questions: int) -> list[dict]:
    """Return curated mock Q&A for a skill."""
    skill_lower = skill.lower()

    if skill_lower in MOCK_INTERVIEW_QA:
        base = MOCK_INTERVIEW_QA[skill_lower]
    else:
        base = MOCK_INTERVIEW_QA["default"]

    # Replace {skill} placeholders
    result = []
    for qa in base:
        result.append({
            "question": qa["question"].replace("{skill}", skill),
            "answer": qa["answer"].replace("{skill}", skill),
            "tip": qa["tip"].replace("{skill}", skill),
        })

    # If we need more questions than available in mock, duplicate with slight variation
    while len(result) < num_questions:
        idx = len(result) % len(base)
        qa = base[idx]
        result.append({
            "question": f"(Practice) {qa['question'].replace('{skill}', skill)}",
            "answer": qa["answer"].replace("{skill}", skill),
            "tip": qa["tip"].replace("{skill}", skill),
        })

    return result[:num_questions]


# ── Mock Interview Scoring ──────────────────────────────────────────────────

def score_mock_answer(question: str, user_answer: str, skill: str) -> dict:
    """
    Score a user's mock interview answer.
    Returns: {score: int, feedback: str, strengths: list, improvements: list}
    """
    api_key = get_gemini_key()

    if api_key and user_answer.strip():
        try:
            return _score_with_gemini(question, user_answer, skill, api_key)
        except Exception:
            pass

    return _score_mock(user_answer)


def _score_with_gemini(question: str, user_answer: str, skill: str, api_key: str) -> dict:
    """Use Gemini to score the answer."""
    import google.generativeai as genai

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")

    prompt = f"""
You are an expert technical interviewer evaluating a candidate's answer.

Skill being assessed: {skill}
Interview Question: {question}
Candidate's Answer: {user_answer}

Score this answer from 1 to 10 and provide structured feedback.
Return ONLY valid JSON with this exact structure:
{{
  "score": <integer 1-10>,
  "feedback": "<overall 2-sentence feedback>",
  "strengths": ["<strength 1>", "<strength 2>"],
  "improvements": ["<improvement 1>", "<improvement 2>"]
}}
"""
    response = model.generate_content(prompt)
    text = response.text.strip()

    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]

    return json.loads(text.strip())


def _score_mock(user_answer: str) -> dict:
    """Simple heuristic scoring when no API key."""
    word_count = len(user_answer.split())
    
    if word_count < 10:
        score = 2
        feedback = "Your answer is too short. Try to elaborate with examples and details."
    elif word_count < 30:
        score = 4
        feedback = "Good start! Add technical depth and specific examples to strengthen your response."
    elif word_count < 80:
        score = 6
        feedback = "Solid answer. Consider adding quantifiable results and real-world project examples."
    else:
        score = 8
        feedback = "Excellent detailed answer! Practice delivering this concisely within 2 minutes."

    return {
        "score": score,
        "feedback": feedback,
        "strengths": ["Attempted to answer the question"],
        "improvements": ["Add specific project examples", "Quantify your achievements where possible"],
    }


# ── PDF Export ──────────────────────────────────────────────────────────────

def _safe_pdf(text: str) -> str:
    """Strip characters that crash old FPDF (latin-1 only)."""
    return (str(text)
            .replace('\u2013', '-').replace('\u2014', '--')
            .replace('\u2019', "'").replace('\u2018', "'")
            .replace('\u201c', '"').replace('\u201d', '"')
            .replace('\u2022', '*').replace('\u00b7', '*')
            .encode('latin-1', errors='replace').decode('latin-1'))


def export_qa_pdf(qa_data: dict) -> bytes:
    """
    Export all Q&A data as a formatted PDF study sheet.
    qa_data: {skill_name: [{question, answer, tip}, ...]}
    Returns: bytes of PDF
    """
    try:
        from fpdf import FPDF

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        # Title
        pdf.set_font("Helvetica", "B", 20)
        pdf.set_text_color(30, 50, 100)
        pdf.cell(0, 12, "Resume Analyser Bot", ln=True, align="C")
        pdf.set_font("Helvetica", "", 12)
        pdf.set_text_color(80, 80, 80)
        pdf.cell(0, 8, "AI Interview Prep Study Sheet", ln=True, align="C")
        pdf.set_text_color(120, 120, 120)
        pdf.cell(0, 6, "Made by Aryan", ln=True, align="C")
        pdf.ln(8)

        for skill, questions in qa_data.items():
            # Skill header
            pdf.set_fill_color(20, 40, 80)
            pdf.set_text_color(255, 255, 255)
            pdf.set_font("Helvetica", "B", 13)
            pdf.cell(0, 10, _safe_pdf(f"  Skill: {skill.title()}"), ln=True, fill=True)
            pdf.ln(4)

            for i, qa in enumerate(questions, 1):
                # Question
                pdf.set_text_color(30, 50, 120)
                pdf.set_font("Helvetica", "B", 11)
                pdf.multi_cell(0, 7, _safe_pdf(f"Q{i}. {qa.get('question', '')}"))
                pdf.ln(2)

                # Answer
                pdf.set_text_color(40, 40, 40)
                pdf.set_font("Helvetica", "", 10)
                pdf.multi_cell(0, 6, _safe_pdf(f"Answer: {qa.get('answer', '')}"))
                pdf.ln(2)

                # Tip
                pdf.set_text_color(100, 60, 0)
                pdf.set_font("Helvetica", "I", 10)
                pdf.multi_cell(0, 6, _safe_pdf(f"Tip: {qa.get('tip', '')}"))
                pdf.ln(6)

        try:
            return bytes(pdf.output())          # fpdf2
        except TypeError:
            return pdf.output(dest="S").encode("latin-1")  # fpdf1

    except Exception:
        # Fallback: plain text
        lines = ["Resume Analyser Bot — Interview Prep Study Sheet\nMade by Aryan\n\n"]
        for skill, questions in qa_data.items():
            lines.append(f"=== {skill.upper()} ===\n\n")
            for i, qa in enumerate(questions, 1):
                lines.append(f"Q{i}. {qa.get('question', '')}\n")
                lines.append(f"Answer: {qa.get('answer', '')}\n")
                lines.append(f"Tip: {qa.get('tip', '')}\n\n")
        return "\n".join(lines).encode("utf-8")
