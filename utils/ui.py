import streamlit as st

def apply_theme():
    st.set_page_config(
        page_title="Mauri-Fast",
        page_icon="⚡",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    st.markdown("""
    <style>
    .block-container {
        max-width: 1400px;
        padding-top: 1rem;
        padding-bottom: 1rem;
    }

    .hero-box {
        background: linear-gradient(135deg, #0f172a, #2563eb);
        color: white;
        padding: 24px;
        border-radius: 22px;
        margin-bottom: 18px;
        box-shadow: 0 10px 30px rgba(37, 99, 235, 0.22);
    }

    .hero-title {
        font-size: 2rem;
        font-weight: 800;
        margin-bottom: 8px;
    }

    .hero-sub {
        font-size: 1rem;
        opacity: 0.95;
    }

    .result-card {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 18px;
        padding: 18px;
        margin-bottom: 14px;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
    }

    .result-name {
        font-size: 1.15rem;
        font-weight: 800;
        color: #1d4ed8;
        margin-bottom: 8px;
    }

    .result-meta {
        color: #334155;
        font-size: 0.95rem;
        margin: 4px 0;
    }

    .score-pill {
        display: inline-block;
        background: #dbeafe;
        color: #1d4ed8;
        padding: 6px 12px;
        border-radius: 999px;
        font-weight: 700;
        margin-top: 8px;
    }

    .stButton > button,
    .stDownloadButton > button {
        border-radius: 12px !important;
        font-weight: 700 !important;
        min-height: 42px;
    }

    @media (max-width: 768px) {
        .hero-title {
            font-size: 1.45rem;
        }
        .result-name {
            font-size: 1rem;
        }
    }
    </style>
    """, unsafe_allow_html=True)

def render_header():
    st.markdown("""
    <div class="hero-box">
        <div class="hero-title">⚡ Mauri-Fast</div>
        <div class="hero-sub">
            Fast, flexible, and beautiful search for BAC result files
        </div>
    </div>
    """, unsafe_allow_html=True)