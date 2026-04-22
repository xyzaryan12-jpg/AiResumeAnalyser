"""
Resume Analyser Bot — Configuration
Central config for API keys, branding, and theme constants.
"""

import os

# =============================================================================
# BRANDING
# =============================================================================
APP_NAME = "Resume Analyser Bot"
APP_TAGLINE = "Your AI-Powered Career Co-Pilot"
APP_AUTHOR = "Aryan"
APP_GITHUB = "https://github.com/aryan"  # Update with real link
APP_VERSION = "2.0.0"

# =============================================================================
# API KEYS (set in .streamlit/secrets.toml or .env)
# =============================================================================

def get_gemini_key():
    try:
        import streamlit as st
        return st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY", ""))
    except Exception:
        return os.getenv("GEMINI_API_KEY", "")


def get_openai_key():
    try:
        import streamlit as st
        return st.secrets.get("OPENAI_API_KEY", os.getenv("OPENAI_API_KEY", ""))
    except Exception:
        return os.getenv("OPENAI_API_KEY", "")


def get_rapidapi_key():
    try:
        import streamlit as st
        return st.secrets.get("RAPIDAPI_KEY", os.getenv("RAPIDAPI_KEY", ""))
    except Exception:
        return os.getenv("RAPIDAPI_KEY", "")


def get_adzuna_credentials():
    try:
        import streamlit as st
        app_id = st.secrets.get("ADZUNA_APP_ID", os.getenv("ADZUNA_APP_ID", ""))
        app_key = st.secrets.get("ADZUNA_APP_KEY", os.getenv("ADZUNA_APP_KEY", ""))
    except Exception:
        app_id = os.getenv("ADZUNA_APP_ID", "")
        app_key = os.getenv("ADZUNA_APP_KEY", "")
    return app_id, app_key


# =============================================================================
# THEME COLORS
# =============================================================================
COLORS = {
    "bg": "#0D1117",
    "card": "#161B22",
    "border": "#21262D",
    "accent": "#58A6FF",
    "accent_purple": "#A371F7",
    "success": "#3FB950",
    "warning": "#E3B341",
    "danger": "#F78166",
    "text": "#C9D1D9",
    "text_muted": "#8B949E",
    "heading": "#FFFFFF",
    "gradient_start": "#58A6FF",
    "gradient_end": "#A371F7",
}

# =============================================================================
# CHART LAYOUT DEFAULTS (dark theme)
# =============================================================================
CHART_LAYOUT = {
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "font": {"color": "#C9D1D9", "family": "Inter, sans-serif"},
    "xaxis": {
        "gridcolor": "rgba(255,255,255,0.08)",
        "linecolor": "#21262D",
        "tickfont": {"color": "#8B949E"},
    },
    "yaxis": {
        "gridcolor": "rgba(255,255,255,0.08)",
        "linecolor": "#21262D",
        "tickfont": {"color": "#8B949E"},
    },
    "legend": {
        "bgcolor": "rgba(22,27,34,0.8)",
        "bordercolor": "#21262D",
        "borderwidth": 1,
        "font": {"color": "#C9D1D9"},
    },
    "margin": {"l": 40, "r": 20, "t": 50, "b": 40},
    "colorway": ["#58A6FF", "#3FB950", "#E3B341", "#F78166", "#A371F7", "#79C0FF"],
}

# =============================================================================
# SALARY MOCK DATA (India + Global)
# =============================================================================
SALARY_MOCK = {
    "Software Engineer": {
        "india": {"median": 1200000, "min": 600000, "max": 3500000, "currency": "INR"},
        "global": {"median": 110000, "min": 70000, "max": 200000, "currency": "USD"},
    },
    "Data Scientist": {
        "india": {"median": 1500000, "min": 700000, "max": 4000000, "currency": "INR"},
        "global": {"median": 130000, "min": 80000, "max": 250000, "currency": "USD"},
    },
    "Machine Learning Engineer": {
        "india": {"median": 1800000, "min": 900000, "max": 5000000, "currency": "INR"},
        "global": {"median": 150000, "min": 100000, "max": 280000, "currency": "USD"},
    },
    "Frontend Developer": {
        "india": {"median": 900000, "min": 400000, "max": 2500000, "currency": "INR"},
        "global": {"median": 100000, "min": 60000, "max": 180000, "currency": "USD"},
    },
    "Backend Developer": {
        "india": {"median": 1100000, "min": 500000, "max": 3000000, "currency": "INR"},
        "global": {"median": 115000, "min": 65000, "max": 190000, "currency": "USD"},
    },
    "Full Stack Developer": {
        "india": {"median": 1300000, "min": 600000, "max": 3500000, "currency": "INR"},
        "global": {"median": 120000, "min": 70000, "max": 220000, "currency": "USD"},
    },
    "DevOps Engineer": {
        "india": {"median": 1400000, "min": 700000, "max": 4000000, "currency": "INR"},
        "global": {"median": 130000, "min": 80000, "max": 230000, "currency": "USD"},
    },
    "Default": {
        "india": {"median": 1000000, "min": 400000, "max": 3000000, "currency": "INR"},
        "global": {"median": 100000, "min": 60000, "max": 180000, "currency": "USD"},
    },
}

SKILL_PREMIUM_MAP = {
    "python": {"india": 80000, "global": 8000},
    "machine learning": {"india": 150000, "global": 15000},
    "deep learning": {"india": 180000, "global": 18000},
    "kubernetes": {"india": 120000, "global": 12000},
    "aws": {"india": 100000, "global": 10000},
    "react": {"india": 70000, "global": 7000},
    "docker": {"india": 90000, "global": 9000},
    "tensorflow": {"india": 160000, "global": 16000},
    "pytorch": {"india": 170000, "global": 17000},
    "golang": {"india": 140000, "global": 14000},
    "rust": {"india": 160000, "global": 16000},
    "sql": {"india": 60000, "global": 6000},
    "spark": {"india": 130000, "global": 13000},
    "kafka": {"india": 120000, "global": 12000},
}

# =============================================================================
# LEARNING RESOURCES
# =============================================================================
LEARNING_RESOURCES = {
    "python": {
        "free": {"name": "Python.org Tutorial", "url": "https://docs.python.org/3/tutorial/"},
        "paid": {"name": "Complete Python Bootcamp (Udemy)", "url": "https://www.udemy.com/course/complete-python-bootcamp/"},
        "time": "4-6 weeks",
        "project": "Build a web scraper and data dashboard",
    },
    "machine learning": {
        "free": {"name": "Andrew Ng ML Course (Coursera Audit)", "url": "https://www.coursera.org/learn/machine-learning"},
        "paid": {"name": "ML Specialization (Coursera)", "url": "https://www.coursera.org/specializations/machine-learning-introduction"},
        "time": "8-12 weeks",
        "project": "Predict house prices using regression models",
    },
    "deep learning": {
        "free": {"name": "fast.ai Practical Deep Learning", "url": "https://course.fast.ai/"},
        "paid": {"name": "Deep Learning Specialization (Coursera)", "url": "https://www.coursera.org/specializations/deep-learning"},
        "time": "10-16 weeks",
        "project": "Build an image classifier with transfer learning",
    },
    "react": {
        "free": {"name": "React Official Docs", "url": "https://react.dev/learn"},
        "paid": {"name": "Complete React Developer (Zero to Mastery)", "url": "https://zerotomastery.io/courses/learn-react/"},
        "time": "4-8 weeks",
        "project": "Build a full-stack todo app with authentication",
    },
    "docker": {
        "free": {"name": "Docker Getting Started", "url": "https://docs.docker.com/get-started/"},
        "paid": {"name": "Docker & Kubernetes (Udemy)", "url": "https://www.udemy.com/course/docker-kubernetes-the-practical-guide/"},
        "time": "2-4 weeks",
        "project": "Dockerize a multi-service web application",
    },
    "kubernetes": {
        "free": {"name": "Kubernetes.io Tutorials", "url": "https://kubernetes.io/docs/tutorials/"},
        "paid": {"name": "Kubernetes Certified Admin (Udemy)", "url": "https://www.udemy.com/course/certified-kubernetes-administrator-with-practice-tests/"},
        "time": "6-10 weeks",
        "project": "Deploy a microservices app on a local k8s cluster",
    },
    "aws": {
        "free": {"name": "AWS Free Tier + Documentation", "url": "https://aws.amazon.com/free/"},
        "paid": {"name": "AWS Solutions Architect Associate (Udemy)", "url": "https://www.udemy.com/course/aws-certified-solutions-architect-associate-saa-c03/"},
        "time": "8-12 weeks",
        "project": "Deploy a serverless REST API on AWS Lambda + API Gateway",
    },
    "sql": {
        "free": {"name": "SQLZoo Interactive Tutorial", "url": "https://sqlzoo.net/"},
        "paid": {"name": "The Complete SQL Bootcamp (Udemy)", "url": "https://www.udemy.com/course/the-complete-sql-bootcamp/"},
        "time": "2-4 weeks",
        "project": "Analyze an e-commerce dataset with complex queries",
    },
    "tensorflow": {
        "free": {"name": "TensorFlow Official Tutorials", "url": "https://www.tensorflow.org/tutorials"},
        "paid": {"name": "TensorFlow Developer Certificate (Coursera)", "url": "https://www.coursera.org/professional-certificates/tensorflow-in-practice"},
        "time": "6-10 weeks",
        "project": "Build and train a custom neural network on CIFAR-10",
    },
    "pytorch": {
        "free": {"name": "PyTorch Official Tutorials", "url": "https://pytorch.org/tutorials/"},
        "paid": {"name": "PyTorch for Deep Learning (Udemy)", "url": "https://www.udemy.com/course/pytorch-for-deep-learning-and-computer-vision/"},
        "time": "6-10 weeks",
        "project": "Implement and train a transformer model from scratch",
    },
    "default": {
        "free": {"name": "freeCodeCamp Courses", "url": "https://www.freecodecamp.org/"},
        "paid": {"name": "Udemy Top Courses", "url": "https://www.udemy.com/"},
        "time": "3-6 weeks",
        "project": "Build a portfolio project using this skill",
    },
}

# =============================================================================
# INTERVIEW MOCK Q&A (fallback when no API key)
# =============================================================================
MOCK_INTERVIEW_QA = {
    "python": [
        {
            "question": "Explain the difference between a list and a tuple in Python.",
            "answer": "Lists are mutable (can be changed after creation) while tuples are immutable. Lists use square brackets [], tuples use parentheses (). Tuples are faster and can be used as dictionary keys.",
            "tip": "Give a concrete example. Say: 'I use tuples for fixed data like coordinates (x, y) and lists for dynamic collections like a shopping cart.'",
        },
        {
            "question": "What is a Python decorator and when would you use one?",
            "answer": "A decorator is a function that takes another function and extends its behavior without modifying it. Common use cases include logging, timing, authentication checks, and caching.",
            "tip": "Mention that you've used @property, @staticmethod, or custom decorators in real projects.",
        },
    ],
    "machine learning": [
        {
            "question": "What is the bias-variance tradeoff in machine learning?",
            "answer": "Bias is error from wrong assumptions (underfitting). Variance is error from sensitivity to noise (overfitting). A good model balances both — low enough bias to fit the data and low enough variance to generalize.",
            "tip": "Draw a mental diagram: complex models → high variance; simple models → high bias. Regularization bridges the gap.",
        },
        {
            "question": "How would you handle class imbalance in a dataset?",
            "answer": "Techniques include: oversampling (SMOTE), undersampling, class_weight='balanced', using metrics like F1/AUC-ROC instead of accuracy, and generating synthetic data.",
            "tip": "Always mention choosing the right evaluation metric first — accuracy is misleading on imbalanced datasets.",
        },
    ],
    "default": [
        {
            "question": "Describe a project where you used {skill} and the impact it had.",
            "answer": "Structure your answer using STAR: Situation (what was the problem?), Task (what was your role?), Action (what did you do with {skill}?), Result (what was the measurable outcome?).",
            "tip": "Quantify the result whenever possible — e.g., 'reduced processing time by 40%' or 'improved accuracy from 82% to 94%'.",
        },
        {
            "question": "What are the most important best practices when working with {skill}?",
            "answer": "Mention: following official documentation, writing clean/readable code, testing your implementations, staying updated with new versions, and applying the skill in real projects.",
            "tip": "Show enthusiasm for the technology — interviewers value candidates who genuinely enjoy the tools they work with.",
        },
    ],
}
