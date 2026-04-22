"""
Document Processing Module — Resume Analyser Bot
Handles file extraction, text cleaning, and experience extraction.
FIXED: Removed st.info() noise during analysis pipeline.
"""

import re
import streamlit as st


def extract_text(file) -> str:
    """Extract text from PDF, DOCX, or TXT files — multi-page supported."""
    try:
        if file.type == "application/pdf":
            return _extract_pdf(file)
        elif "wordprocessingml" in file.type:
            return _extract_docx(file)
        elif file.type == "text/plain":
            return _extract_txt(file)
        else:
            st.error(f"Unsupported file type: {file.type}")
            return ""
    except Exception as e:
        st.error(f"Error processing {file.name}: {e}")
        return ""


def _extract_pdf(file) -> str:
    import pdfplumber
    try:
        file.seek(0)
        text = ""
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n\n"
        if not text.strip():
            st.error("No text extracted from PDF. It may contain only images or be password-protected.")
        return text.strip()
    except Exception as e:
        st.error(f"PDF error: {e}")
        st.info("Try converting the PDF to DOCX or TXT format.")
        return ""


def _extract_docx(file) -> str:
    import docx
    try:
        file.seek(0)
        document = docx.Document(file)
        paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
        table_text = []
        for table in document.tables:
            for row in table.rows:
                row_text = [c.text.strip() for c in row.cells if c.text.strip()]
                if row_text:
                    table_text.append(" | ".join(row_text))
        all_text = "\n".join(paragraphs)
        if table_text:
            all_text += "\n" + "\n".join(table_text)
        if not all_text.strip():
            st.error("No text extracted from DOCX file.")
        return all_text.strip()
    except Exception as e:
        st.error(f"DOCX error: {e}")
        return ""


def _extract_txt(file) -> str:
    try:
        file.seek(0)
        try:
            text = file.read().decode("utf-8")
        except UnicodeDecodeError:
            file.seek(0)
            text = file.read().decode("latin-1")
        if not text.strip():
            st.error("Text file appears to be empty.")
        return text.strip()
    except Exception as e:
        st.error(f"TXT error: {e}")
        return ""


def clean_text(text: str) -> str:
    """Clean and normalize text for NLP processing."""
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'(\d+)\s*(?:-|–|to)\s*(\d+)', r'\1_\2', text)
    text = re.sub(r'(\d+)\s*\+', r'\1_plus', text)
    text = re.sub(r'\n+', ' ', text)
    text = re.sub(r'\t+', ' ', text)
    text = re.sub(r'[^a-z0-9_\s\+\#\.]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def extract_experience(text: str):
    """Extract years of experience from text."""
    if not text:
        return None
    t = text.lower()

    # Range: "3-5 years of experience"
    m = re.search(r'(\d+)\s*(?:-|–|to)\s*(\d+)\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience|exp)', t)
    if m:
        return {"min_exp": int(m.group(1)), "max_exp": int(m.group(2))}

    # Plus: "5+ years"
    m = re.search(r'(\d+)\s*\+\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience|exp)', t)
    if m:
        return {"min_exp": int(m.group(1)), "max_exp": None}

    # "with X years"
    m = re.search(
        r'(?:with|over|around|approximately|minimum|atleast|at least)\s+(\d+)\s+(?:years?|yrs?)', t
    )
    if m:
        y = int(m.group(1))
        return {"min_exp": y, "max_exp": y}

    # "X years of experience"
    m = re.search(r'(\d+)\s+(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp|working|professional|relevant)', t)
    if m:
        y = int(m.group(1))
        return {"min_exp": y, "max_exp": y}

    # "experience: X years"
    m = re.search(r'(?:experience|exp)[\s:]+(\d+)\s+(?:years?|yrs?)', t)
    if m:
        y = int(m.group(1))
        return {"min_exp": y, "max_exp": y}

    return None