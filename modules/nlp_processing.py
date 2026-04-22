"""
NLP Processing Module — Resume Analyser Bot
Handles skill extraction using spaCy and PhraseMatcher.
FIXED: Suppressed warnings, cleaner error messages.
"""

import warnings
import logging
import streamlit as st
from data.skills_list import SKILL_CATEGORIES

# Suppress spaCy and transformer warnings
warnings.filterwarnings("ignore")
logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("spacy").setLevel(logging.ERROR)


@st.cache_resource(show_spinner=False)
def load_nlp_resources(technical_skills_tuple, soft_skills_tuple):
    """
    Load spaCy model and build PhraseMatcher ONCE (cached).
    Accepts tuples so Streamlit can hash them.
    """
    import spacy
    from spacy.matcher import PhraseMatcher

    nlp = None

    # Try models in order of preference
    for model_name in ["en_core_web_trf", "en_core_web_lg", "en_core_web_md", "en_core_web_sm"]:
        try:
            nlp = spacy.load(model_name)
            break
        except OSError:
            continue

    if nlp is None:
        return None, None, None

    tech_matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    tech_patterns = [nlp.make_doc(str(t)) for t in technical_skills_tuple]
    tech_matcher.add("TECH_SKILLS", tech_patterns)

    soft_matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    soft_patterns = [nlp.make_doc(str(t)) for t in soft_skills_tuple]
    soft_matcher.add("SOFT_SKILLS", soft_patterns)

    return nlp, tech_matcher, soft_matcher


def _extract(text: str, skill_type: str, tech_set: set, soft_set: set) -> list:
    """Core extraction using cached spaCy matchers."""
    if not text:
        return []

    tech_tuple = tuple(sorted(tech_set))
    soft_tuple = tuple(sorted(soft_set))

    nlp, tech_matcher, soft_matcher = load_nlp_resources(tech_tuple, soft_tuple)

    if not nlp:
        # Fallback: simple keyword matching
        return _fallback_extract(text, tech_set if skill_type == "technical" else soft_set)

    try:
        doc = nlp(text[:50000])  # limit to prevent OOM on huge docs
        matcher = tech_matcher if skill_type == "technical" else soft_matcher
        found = set()
        for _, start, end in matcher(doc):
            found.add(doc[start:end].text.lower())
        return sorted(found)
    except Exception:
        return _fallback_extract(text, tech_set if skill_type == "technical" else soft_set)


def _fallback_extract(text: str, skill_set: set) -> list:
    """Simple substring matching fallback when spaCy is unavailable."""
    text_lower = text.lower()
    return sorted(s for s in skill_set if str(s).lower() in text_lower)


def extract_technical_skills(text: str, skill_set) -> list:
    return _extract(text, "technical", set(skill_set), set())


def extract_soft_skills(text: str, skill_set) -> list:
    return _extract(text, "soft", set(), set(skill_set))


def categorize_skills(skills: list) -> dict:
    """Categorize skills into meaningful groups."""
    categorized = {}
    uncategorized = []

    for skill in skills:
        skill_lower = skill.lower()
        placed = False
        for category, cat_skills in SKILL_CATEGORIES.items():
            if skill_lower in [s.lower() for s in cat_skills]:
                categorized.setdefault(category, []).append(skill)
                placed = True
                break
        if not placed:
            uncategorized.append(skill)

    if uncategorized:
        categorized["Other Skills"] = uncategorized

    return categorized