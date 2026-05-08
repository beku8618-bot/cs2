import os
import sqlite3
import base64
import mimetypes
from html import escape
from math import exp

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Бие даалт",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEFAULT_DB_PATH = r"C:\cs2bd\cs2_players_excel_updated_2026_04.db"
EXCLUDED_TEAMS = {"Blaze Warriors"}


# ---------- STYLE ----------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }

    /* ── Background ── */
    .stApp {
        background: #0d0f14 !important;
    }
    .main {
        background: #0d0f14 !important;
        color: #e2e8f0;
    }
    .block-container {
        padding-top: 1rem;
        padding-bottom: 2.5rem;
        max-width: 1500px;
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: #111318 !important;
        border-right: 1px solid #1e2130 !important;
    }
    [data-testid="stSidebar"] .stTextInput input,
    [data-testid="stSidebar"] .stSelectbox select {
        background: #181c27 !important;
        border-color: #2a3050 !important;
        color: #e2e8f0 !important;
    }

    /* ── Hero banner ── */
    .hero {
        background: linear-gradient(135deg, #141928 0%, #0f1622 60%, #111827 100%);
        border: 1px solid #1e2d4a;
        border-radius: 16px;
        padding: 28px 32px 22px 32px;
        margin-bottom: 20px;
        box-shadow: 0 0 0 1px rgba(99,102,241,0.08), 0 20px 60px rgba(0,0,0,0.5);
        position: relative;
        overflow: hidden;
    }
    .hero::before {
        content: '';
        position: absolute;
        top: -60px; right: -60px;
        width: 260px; height: 260px;
        background: radial-gradient(circle, rgba(99,102,241,0.12) 0%, transparent 70%);
        pointer-events: none;
    }

    .hero-title-wrap {
        display: flex;
        align-items: center;
        gap: 16px;
        margin-bottom: 8px;
        position: relative;
        z-index: 1;
    }
    .cs2-logo {
        width: 58px;
        height: 58px;
        flex: 0 0 58px;
        display: grid;
        place-items: center;
        border-radius: 14px;
        background: radial-gradient(circle at 35% 30%, rgba(245,158,11,0.22), rgba(99,102,241,0.12) 45%, rgba(15,23,42,0.9));
        border: 1px solid rgba(245,158,11,0.35);
        box-shadow: 0 12px 28px rgba(0,0,0,0.35), 0 0 22px rgba(245,158,11,0.12);
        overflow: hidden;
    }
    .cs2-logo img {
        width: 86%;
        height: 86%;
        object-fit: contain;
        filter: drop-shadow(0 0 10px rgba(245,158,11,0.25));
    }
    .cs2-logo-fallback {
        position: relative;
        color: #f8fafc;
        font-weight: 900;
        letter-spacing: -1.2px;
        font-size: 1.18rem;
        text-shadow: 0 0 14px rgba(245,158,11,0.32);
    }
    .cs2-logo-fallback::before,
    .cs2-logo-fallback::after {
        content: '';
        position: absolute;
        background: rgba(245,158,11,0.68);
        border-radius: 999px;
    }
    .cs2-logo-fallback::before {
        width: 30px;
        height: 2px;
        top: 50%;
        left: 14px;
    }
    .cs2-logo-fallback::after {
        width: 2px;
        height: 30px;
        top: 14px;
        left: 50%;
    }
    .cs2-logo-fallback .cs2-main {
        position: relative;
        z-index: 1;
        padding: 2px 5px;
        border-radius: 6px;
        background: rgba(13,15,20,0.58);
    }

    .hero h1 {
        font-size: 1.9rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.5px;
        background: linear-gradient(90deg, #e2e8f0 0%, #a5b4fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0 0 8px 0 !important;
    }


    /* ── Prediction result cards ── */
    .prediction-card {
        background: linear-gradient(135deg, rgba(19,22,31,0.98), rgba(15,23,42,0.96));
        border: 1px solid #25304a;
        border-radius: 18px;
        padding: 22px 24px;
        margin: 12px 0 16px 0;
        box-shadow: 0 14px 42px rgba(0,0,0,0.34);
        position: relative;
        overflow: hidden;
    }
    .prediction-card::before {
        content: '';
        position: absolute;
        top: -80px;
        right: -70px;
        width: 240px;
        height: 240px;
        background: radial-gradient(circle, rgba(99,102,241,0.18) 0%, transparent 70%);
        pointer-events: none;
    }
    .prediction-eyebrow {
        color: #818cf8;
        font-size: 0.72rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 1.4px;
        margin-bottom: 7px;
    }
    .prediction-match {
        font-size: 1.72rem;
        font-weight: 900;
        color: #f8fafc;
        letter-spacing: -0.7px;
        margin-bottom: 15px;
        position: relative;
        z-index: 1;
    }
    .prediction-vs {
        color: #818cf8;
        font-size: 1rem;
        font-weight: 800;
        margin: 0 8px;
    }
    .prediction-kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 12px;
        position: relative;
        z-index: 1;
    }
    .prediction-kpi {
        background: rgba(15,23,42,0.68);
        border: 1px solid #2a3050;
        border-radius: 14px;
        padding: 14px 15px;
    }
    .prediction-kpi-label {
        color: #64748b;
        font-size: 0.72rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        margin-bottom: 7px;
    }
    .prediction-kpi-value {
        color: #e2e8f0;
        font-size: 1.25rem;
        font-weight: 900;
        letter-spacing: -0.3px;
        line-height: 1.2;
    }
    .prediction-note {
        margin-top: 14px;
        color: #94a3b8;
        font-size: 0.92rem;
        line-height: 1.55;
        position: relative;
        z-index: 1;
    }
    .prediction-section-title {
        color: #e2e8f0;
        font-size: 1.08rem;
        font-weight: 800;
        margin: 18px 0 8px 0;
    }

    /* ── Summary / conclusion cards ── */
    .summary-card {
        background: linear-gradient(135deg, rgba(19,22,31,0.98), rgba(17,24,39,0.96));
        border: 1px solid #25304a;
        border-radius: 18px;
        padding: 20px 22px;
        margin: 12px 0 16px 0;
        box-shadow: 0 14px 42px rgba(0,0,0,0.30);
        position: relative;
        overflow: hidden;
    }
    .summary-card::before {
        content: '';
        position: absolute;
        top: -60px;
        right: -40px;
        width: 180px;
        height: 180px;
        background: radial-gradient(circle, rgba(34,211,238,0.13) 0%, transparent 72%);
        pointer-events: none;
    }
    .summary-eyebrow {
        color: #22d3ee;
        font-size: 0.72rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 1.3px;
        margin-bottom: 6px;
        position: relative;
        z-index: 1;
    }
    .summary-title {
        color: #f8fafc;
        font-size: 1.34rem;
        font-weight: 900;
        letter-spacing: -0.5px;
        margin-bottom: 14px;
        position: relative;
        z-index: 1;
    }
    .summary-subtitle {
        color: #94a3b8;
        font-size: 0.92rem;
        line-height: 1.55;
        margin-bottom: 14px;
        position: relative;
        z-index: 1;
    }
    .summary-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 12px;
        position: relative;
        z-index: 1;
    }
    .summary-grid-4 {
        grid-template-columns: repeat(4, minmax(0, 1fr));
    }
    .summary-mini {
        background: rgba(15,23,42,0.68);
        border: 1px solid #2a3050;
        border-radius: 14px;
        padding: 14px 15px;
    }
    .summary-label {
        color: #64748b;
        font-size: 0.72rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.7px;
        margin-bottom: 7px;
    }
    .summary-value {
        color: #e2e8f0;
        font-size: 1.08rem;
        font-weight: 800;
        line-height: 1.35;
    }
    .summary-accent {
        color: #a5b4fc;
    }
    .summary-scoreline {
        color: #f8fafc;
        font-size: 1.35rem;
        font-weight: 900;
        letter-spacing: -0.4px;
        margin-top: 2px;
    }
    .summary-score-note {
        color: #94a3b8;
        font-size: 0.84rem;
        margin-top: 6px;
        line-height: 1.45;
    }
    .summary-highlight {
        margin-top: 14px;
        padding: 12px 14px;
        border-radius: 12px;
        background: rgba(99,102,241,0.12);
        border: 1px solid rgba(99,102,241,0.22);
        color: #cbd5e1;
        line-height: 1.6;
        position: relative;
        z-index: 1;
    }
    .summary-highlight b {
        color: #ffffff;
    }
    @media (max-width: 900px) {
        .prediction-kpi-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
        .summary-grid,
        .summary-grid-4 {
            grid-template-columns: repeat(1, minmax(0, 1fr));
        }
    }

    /* ── Stat pills ── */
    .pill {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 5px 14px;
        border-radius: 999px;
        background: rgba(99,102,241,0.12);
        border: 1px solid rgba(99,102,241,0.3);
        color: #a5b4fc;
        margin-right: 8px;
        margin-bottom: 8px;
        font-size: 0.82rem;
        font-weight: 600;
        letter-spacing: 0.2px;
    }

    /* ── Cards ── */
    .card {
        background: #13161f;
        border: 1px solid #1e2435;
        border-radius: 14px;
        padding: 20px 22px;
        margin-bottom: 12px;
        box-shadow: 0 4px 24px rgba(0,0,0,0.3);
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        background: #111318 !important;
        border-radius: 12px !important;
        padding: 5px !important;
        gap: 2px !important;
        border: 1px solid #1e2130 !important;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 9px !important;
        padding: 8px 18px !important;
        font-size: 0.83rem !important;
        font-weight: 600 !important;
        color: #6b7280 !important;
        background: transparent !important;
        transition: all 0.2s !important;
        letter-spacing: 0.2px;
    }
    .stTabs [aria-selected="true"] {
        background: #6366f1 !important;
        color: #ffffff !important;
        box-shadow: 0 2px 12px rgba(99,102,241,0.45) !important;
    }
    .stTabs [data-baseweb="tab"]:hover:not([aria-selected="true"]) {
        color: #c4b5fd !important;
        background: rgba(99,102,241,0.08) !important;
    }

    /* ── Metric cards ── */
    [data-testid="metric-container"] {
        background: #13161f !important;
        border: 1px solid #1e2435 !important;
        border-radius: 14px !important;
        padding: 16px 20px !important;
        box-shadow: 0 4px 20px rgba(0,0,0,0.25) !important;
    }
    [data-testid="metric-container"] label {
        color: #6b7280 !important;
        font-size: 0.78rem !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.8px !important;
    }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        font-size: 1.7rem !important;
        font-weight: 800 !important;
        color: #e2e8f0 !important;
        letter-spacing: -0.5px !important;
    }

    /* ── Inputs, selects, sliders ── */
    .stTextInput input,
    .stSelectbox > div > div,
    .stMultiSelect > div > div {
        background: #13161f !important;
        border: 1px solid #2a3050 !important;
        border-radius: 10px !important;
        color: #e2e8f0 !important;
        font-size: 0.88rem !important;
    }
    .stTextInput input:focus,
    .stSelectbox > div > div:focus-within {
        border-color: #6366f1 !important;
        box-shadow: 0 0 0 2px rgba(99,102,241,0.2) !important;
    }
    .stSlider [data-baseweb="slider"] {
        padding: 0 6px !important;
    }

    /* ── Buttons ── */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1, #4f46e5) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 10px 22px !important;
        font-weight: 700 !important;
        font-size: 0.85rem !important;
        letter-spacing: 0.3px !important;
        box-shadow: 0 4px 16px rgba(99,102,241,0.4) !important;
        transition: all 0.2s !important;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #818cf8, #6366f1) !important;
        box-shadow: 0 6px 22px rgba(99,102,241,0.55) !important;
        transform: translateY(-1px) !important;
    }

    /* ── Download button ── */
    .stDownloadButton > button {
        background: #13161f !important;
        color: #a5b4fc !important;
        border: 1px solid #3730a3 !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }

    /* ── Dataframe ── */
    [data-testid="stDataFrame"] {
        border-radius: 12px !important;
        overflow: hidden !important;
        border: 1px solid #1e2435 !important;
    }

    /* ── Section headers ── */
    h2, h3 {
        font-weight: 700 !important;
        letter-spacing: -0.3px !important;
        color: #e2e8f0 !important;
    }
    h3 {
        font-size: 1.05rem !important;
        margin-bottom: 10px !important;
    }

    /* ── Info / caption ── */
    .small-note, .stCaption, [data-testid="stCaptionContainer"] {
        color: #4b5563 !important;
        font-size: 0.82rem !important;
    }
    [data-testid="stInfo"] {
        background: rgba(99,102,241,0.08) !important;
        border: 1px solid rgba(99,102,241,0.2) !important;
        border-radius: 10px !important;
        color: #a5b4fc !important;
    }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 5px; height: 5px; }
    ::-webkit-scrollbar-track { background: #0d0f14; }
    ::-webkit-scrollbar-thumb { background: #2a3050; border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: #6366f1; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------- HELPERS ----------
LEETIFY_COLORS = [
    "#6366f1",  # indigo
    "#22d3ee",  # cyan
    "#f59e0b",  # amber
    "#10b981",  # emerald
    "#f43f5e",  # rose
    "#a78bfa",  # violet
    "#34d399",  # green
    "#fb923c",  # orange
]

CHART_BG = "#13161f"
CHART_PAPER = "#13161f"
GRID_COLOR = "#1e2435"
TICK_COLOR = "#4b5563"
TEXT_COLOR = "#9ca3af"


def leetify_layout(fig, height: int = 420, title: str = ""):
    """Apply Leetify-style dark layout to any Plotly figure."""
    fig.update_layout(
        height=height,
        paper_bgcolor=CHART_PAPER,
        plot_bgcolor=CHART_BG,
        font=dict(family="Inter, sans-serif", color=TEXT_COLOR, size=12),
        title=dict(text=title, font=dict(size=14, color="#e2e8f0", weight=700), x=0, xanchor="left", pad=dict(b=10)) if title else {},
        legend=dict(
            bgcolor="rgba(19,22,31,0.85)",
            bordercolor="#2a3050",
            borderwidth=1,
            font=dict(color="#9ca3af", size=11),
        ),
        margin=dict(l=12, r=12, t=40 if title else 20, b=12),
        colorway=LEETIFY_COLORS,
    )
    fig.update_xaxes(
        gridcolor=GRID_COLOR,
        zerolinecolor=GRID_COLOR,
        tickcolor=TICK_COLOR,
        linecolor=GRID_COLOR,
        tickfont=dict(color=TICK_COLOR, size=11),
        title_font=dict(color=TEXT_COLOR, size=12),
    )
    fig.update_yaxes(
        gridcolor=GRID_COLOR,
        zerolinecolor=GRID_COLOR,
        tickcolor=TICK_COLOR,
        linecolor=GRID_COLOR,
        tickfont=dict(color=TICK_COLOR, size=11),
        title_font=dict(color=TEXT_COLOR, size=12),
    )
    return fig


def safe_sigmoid(x: float) -> float:
    return 1.0 / (1.0 + exp(-x))


def normalize_series(series: pd.Series, invert: bool = False) -> pd.Series:
    s = pd.to_numeric(series, errors="coerce")
    if s.isna().all():
        return pd.Series(np.zeros(len(s)), index=s.index)
    min_v, max_v = s.min(), s.max()
    if pd.isna(min_v) or pd.isna(max_v) or max_v == min_v:
        scaled = pd.Series(np.full(len(s), 50.0), index=s.index)
    else:
        scaled = (s - min_v) / (max_v - min_v) * 100
    if invert:
        scaled = 100 - scaled
    return scaled.fillna(0)


def fmt_pct(x: float) -> str:
    if pd.isna(x):
        return "-"
    return f"{x*100:.1f}%"


def fmt_num(x: float, digits: int = 2) -> str:
    if pd.isna(x):
        return "-"
    return f"{x:.{digits}f}"





def asset_to_data_uri(path: str):
    """Convert a local image asset into a data URI for Streamlit HTML blocks."""
    try:
        mime_type, _ = mimetypes.guess_type(path)
        if mime_type is None:
            mime_type = "image/png"
        with open(path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
        return f"data:{mime_type};base64,{encoded}"
    except Exception:
        return None


def get_cs2_logo_html() -> str:
    """Use a local CS2 logo image when available; otherwise show a clean CS2 fallback badge."""
    script_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
    candidates = [
        os.path.join(script_dir, "cs2_logo.png"),
        os.path.join(script_dir, "cs2_logo.jpg"),
        os.path.join(script_dir, "cs2_logo.jpeg"),
        os.path.join(script_dir, "cs2_logo.webp"),
        os.path.join(script_dir, "cs2_logo.svg"),
        os.path.join(os.getcwd(), "cs2_logo.png"),
        os.path.join(os.getcwd(), "cs2_logo.jpg"),
        os.path.join(os.getcwd(), "cs2_logo.svg"),
    ]
    for candidate in candidates:
        if os.path.exists(candidate):
            data_uri = asset_to_data_uri(candidate)
            if data_uri:
                return f'<div class="cs2-logo"><img src="{data_uri}" alt="CS2 logo"></div>'

    return '<div class="cs2-logo cs2-logo-fallback" aria-label="CS2 logo"><span class="cs2-main">CS2</span></div>'


def confidence_label(probability: float) -> str:
    if probability < 0.55:
        return "Ойролцоо"
    if probability < 0.65:
        return "Бага давуу"
    if probability < 0.75:
        return "Дунд давуу"
    return "Илэрхий давуу"


def format_prediction_value(value: float, kind: str) -> str:
    if pd.isna(value):
        return "-"
    if kind == "percent":
        return f"{value * 100:.1f}%"
    if kind == "rating":
        return f"{value:.2f}"
    if kind == "score":
        return f"{value:.1f}"
    if kind == "adr":
        return f"{value:.1f}"
    return f"{value:.2f}"


def format_prediction_gap(gap: float, kind: str) -> str:
    if pd.isna(gap):
        return "-"
    if kind == "percent":
        return f"{gap * 100:.1f} пункт"
    if kind == "rating":
        return f"{gap:.2f}"
    if kind == "score":
        return f"{gap:.1f}"
    if kind == "adr":
        return f"{gap:.1f}"
    return f"{gap:.2f}"


def build_prediction_factor_table(t1: pd.Series, t2: pd.Series) -> pd.DataFrame:
    """Return a clean, presentation-ready table explaining which team leads each prediction factor."""
    configs = [
        ("Fire power", "team_power_score", True, "score", "Нийлмэл хүчний оноо"),
        ("Match win rate", "team_match_win_rate", True, "percent", "Өмнөх тоглолтын хожлын хувь"),
        ("Avg rating", "avg_rating", True, "rating", "Дундаж HLTV rating"),
        ("ADR", "avg_adr", True, "adr", "Нэг раунд дахь дундаж damage"),
        ("KAST", "avg_kast", True, "adr", "Тогтвортой оролцооны хувь"),
        ("KPR", "avg_kpr", True, "rating", "Нэг раунд дахь kill"),
        ("DPR", "avg_dpr", False, "rating", "Бага байх тусам survivability сайн"),
    ]

    rows = []
    team1_name = t1["team"]
    team2_name = t2["team"]
    for label, col, high_better, kind, note in configs:
        a = t1.get(col, np.nan)
        b = t2.get(col, np.nan)
        if pd.isna(a) or pd.isna(b):
            continue

        if high_better:
            better = team1_name if a >= b else team2_name
        else:
            better = team1_name if a <= b else team2_name

        rows.append(
            {
                "Фактор": label,
                team1_name: format_prediction_value(a, kind),
                team2_name: format_prediction_value(b, kind),
                "Давуу баг": better,
                "Зөрүү": format_prediction_gap(abs(a - b), kind),
                "Тайлбар": note,
            }
        )
    return pd.DataFrame(rows)


def build_prediction_note(factor_table: pd.DataFrame, favorite: str) -> str:
    if factor_table.empty or "Давуу баг" not in factor_table.columns:
        return "Факторын дэлгэрэнгүй тайлбар үүсгэхэд хангалттай өгөгдөл алга."

    favorite_factors = factor_table.loc[factor_table["Давуу баг"] == favorite, "Фактор"].tolist()
    if favorite_factors:
        return f"{favorite} дараах {len(favorite_factors)} гол фактор дээр тэргүүлж байна: {', '.join(favorite_factors)}. DPR дээр бага утга нь сайн гэж тооцсон."
    return "Нийлмэл power score дээр давуу гарсан ч тус тусын факторууд нэлээн тэнцүү байна. DPR дээр бага утга нь сайн гэж тооцсон."


def build_quick_matchup_html(team1: str, team2: str, key1: str, key2: str, wins1: int | None, wins2: int | None) -> str:
    if wins1 is None or wins2 is None:
        scoreline = "No H2H data"
        note = "Энэ 2 багийн шууд таарсан түүх DB-д алга."
    else:
        scoreline = f"{escape(team1)} {wins1} - {wins2} {escape(team2)}"
        if wins1 == wins2:
            note = "Head-to-head тэнцүүхэн байна."
        else:
            leader = team1 if wins1 > wins2 else team2
            note = f"Түүхэн head-to-head дээр {escape(leader)} бага зэрэг илүү байна."

    return f"""
    <div class="summary-card">
        <div class="summary-eyebrow">Quick matchup summary</div>
        <div class="summary-title">Товч тойм</div>
        <div class="summary-grid">
            <div class="summary-mini">
                <div class="summary-label">Key player · {escape(team1)}</div>
                <div class="summary-value summary-accent">{escape(key1)}</div>
            </div>
            <div class="summary-mini">
                <div class="summary-label">Key player · {escape(team2)}</div>
                <div class="summary-value summary-accent">{escape(key2)}</div>
            </div>
            <div class="summary-mini">
                <div class="summary-label">Head-to-head in DB</div>
                <div class="summary-scoreline">{scoreline}</div>
                <div class="summary-score-note">{note}</div>
            </div>
        </div>
    </div>
    """


def build_custom_team_factor_table(a_stats: dict, b_stats: dict) -> pd.DataFrame:
    configs = [
        ("Build score", "team_build_score", True, "Нийлмэл багийн үнэлгээ"),
        ("Fire power", "fire_power", True, "Гол fragging ба damage potential"),
        ("Consistency", "consistency_index", True, "Тогтвортой гүйцэтгэл"),
        ("Survivability", "survivability_index", True, "Амьд үлдэх болон алдаа багатай байдал"),
        ("Clutch", "clutch_index", True, "Хүнд үед нөлөөлөх чадвар"),
        ("Role variety", "role_variety", True, "Role-ийн олон талт байдал"),
        ("Balance", "balance_index", True, "Багийн доторх жигд тархалт"),
        ("Star dependency", "star_dependency", False, "Бага байх тусам нэг тоглогчоос хамаарал багатай"),
    ]

    rows = []
    team_a = a_stats["team"]
    team_b = b_stats["team"]
    for label, key, high_better, note in configs:
        a_val = a_stats.get(key, np.nan)
        b_val = b_stats.get(key, np.nan)
        if pd.isna(a_val) or pd.isna(b_val):
            continue

        if high_better:
            better = team_a if a_val >= b_val else team_b
        else:
            better = team_a if a_val <= b_val else team_b

        rows.append(
            {
                "Фактор": label,
                team_a: fmt_num(a_val, 1),
                team_b: fmt_num(b_val, 1),
                "Давуу баг": better,
                "Зөрүү": fmt_num(abs(a_val - b_val), 1),
                "Тайлбар": note,
            }
        )
    return pd.DataFrame(rows)


def build_custom_team_summary_html(a_stats: dict, b_stats: dict) -> str:
    diff = a_stats["team_build_score"] - b_stats["team_build_score"]
    prob_a = safe_sigmoid(diff / 9)
    favored = a_stats["team"] if prob_a >= 0.5 else b_stats["team"]
    favored_prob = prob_a if prob_a >= 0.5 else 1 - prob_a
    other = b_stats["team"] if favored == a_stats["team"] else a_stats["team"]

    return f"""
    <div class="summary-card">
        <div class="summary-eyebrow">Custom team verdict</div>
        <div class="summary-title">Баг бүрдүүлэлтийн дүгнэлт</div>
        <div class="summary-subtitle">{escape(favored)} багийн бүрдүүлэлт арай илүү харагдаж байна. Heuristic магадлал ойролцоогоор <b>{favored_prob*100:.1f}%</b>.</div>
        <div class="summary-grid summary-grid-4">
            <div class="summary-mini">
                <div class="summary-label">Favored side</div>
                <div class="summary-value summary-accent">{escape(favored)}</div>
            </div>
            <div class="summary-mini">
                <div class="summary-label">Confidence</div>
                <div class="summary-value">{confidence_label(favored_prob)}</div>
            </div>
            <div class="summary-mini">
                <div class="summary-label">Best player · {escape(a_stats['team'])}</div>
                <div class="summary-value">{escape(a_stats['best_player'])}</div>
            </div>
            <div class="summary-mini">
                <div class="summary-label">Best player · {escape(b_stats['team'])}</div>
                <div class="summary-value">{escape(b_stats['best_player'])}</div>
            </div>
        </div>
        <div class="summary-highlight"><b>{escape(favored)}</b> нь <b>{escape(other)}</b>-оос build score дээр давуу гарсан. Доорх factor table-аас яг ямар үзүүлэлтүүдээр давуу байгааг харж болно.</div>
    </div>
    """


def load_table(con: sqlite3.Connection, sql: str) -> pd.DataFrame:
    return pd.read_sql_query(sql, con)


def remove_excluded_teams(players: pd.DataFrame, apps: pd.DataFrame, snapshot: pd.DataFrame):
    if "current_team" in players.columns:
        players = players[~players["current_team"].fillna("").isin(EXCLUDED_TEAMS)].copy()
    if {"team", "opponent"}.issubset(apps.columns):
        apps = apps[
            ~apps["team"].fillna("").isin(EXCLUDED_TEAMS)
            & ~apps["opponent"].fillna("").isin(EXCLUDED_TEAMS)
        ].copy()
    elif "team" in apps.columns:
        apps = apps[~apps["team"].fillna("").isin(EXCLUDED_TEAMS)].copy()
    if "current_team" in snapshot.columns:
        snapshot = snapshot[~snapshot["current_team"].fillna("").isin(EXCLUDED_TEAMS)].copy()
    elif "team" in snapshot.columns:
        snapshot = snapshot[~snapshot["team"].fillna("").isin(EXCLUDED_TEAMS)].copy()
    return players, apps, snapshot


def add_player_scores(players: pd.DataFrame) -> pd.DataFrame:
    filtered_players = players.copy()
    if "match_appearances" in filtered_players.columns:
        filtered_players = filtered_players[filtered_players["match_appearances"].fillna(0) >= 5].copy()

    filtered_players["fragging_score"] = normalize_series(filtered_players["kpr"])
    filtered_players["damage_score"] = normalize_series(filtered_players["adr"])
    filtered_players["consistency_score"] = normalize_series(filtered_players["kast"])
    filtered_players["survivability_score"] = normalize_series(filtered_players["dpr"], invert=True)
    filtered_players["overall_score"] = normalize_series(filtered_players["hltv_rating"])
    filtered_players["clutch_proxy_score"] = (
        filtered_players[["consistency_score", "survivability_score", "overall_score"]].mean(axis=1)
    )
    return filtered_players


def assign_player_role(row: pd.Series) -> str:
    frag = row.get("fragging_score", 0)
    dmg = row.get("damage_score", 0)
    cons = row.get("consistency_score", 0)
    surv = row.get("survivability_score", 0)
    overall = row.get("overall_score", 0)

    if frag >= 80 and dmg >= 75:
        return "Entry / Carry"
    if overall >= 78 and cons >= 68:
        return "Star / Closer"
    if cons >= 75 and surv >= 72 and frag < 62:
        return "Support / Anchor"
    if dmg >= 70 and frag >= 60:
        return "Rifler"
    if surv >= 75 and cons >= 70:
        return "Closer"
    return "Balanced"


def enrich_player_profiles(player_scores: pd.DataFrame) -> pd.DataFrame:
    df = player_scores.copy()
    df["role"] = df.apply(assign_player_role, axis=1)

    percentile_map = {
        "fragging_score": "fragging_percentile",
        "damage_score": "damage_percentile",
        "consistency_score": "consistency_percentile",
        "survivability_score": "survivability_percentile",
        "overall_score": "overall_percentile",
        "clutch_proxy_score": "clutch_percentile",
    }
    for src, dst in percentile_map.items():
        if src in df.columns:
            df[dst] = df[src].rank(pct=True, method="average") * 100
    return df


def build_percentile_df(p1: pd.Series, p2: pd.Series) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Skill": ["Fragging", "Damage", "Consistency", "Survivability", "Overall", "Clutch"],
            p1["name"]: [
                p1.get("fragging_percentile", np.nan),
                p1.get("damage_percentile", np.nan),
                p1.get("consistency_percentile", np.nan),
                p1.get("survivability_percentile", np.nan),
                p1.get("overall_percentile", np.nan),
                p1.get("clutch_percentile", np.nan),
            ],
            p2["name"]: [
                p2.get("fragging_percentile", np.nan),
                p2.get("damage_percentile", np.nan),
                p2.get("consistency_percentile", np.nan),
                p2.get("survivability_percentile", np.nan),
                p2.get("overall_percentile", np.nan),
                p2.get("clutch_percentile", np.nan),
            ],
        }
    )


def aggregate_custom_team(team_df: pd.DataFrame, label: str) -> dict:
    impact_sum = pd.to_numeric(team_df.get("impact_score", 0), errors="coerce").fillna(0).sum()
    best_player = "-"
    if not team_df.empty and "impact_score" in team_df.columns:
        best_player = team_df.sort_values("impact_score", ascending=False).iloc[0]["name"]

    fire_power = (
        team_df["overall_score"].mean() * 0.40
        + team_df["fragging_score"].mean() * 0.30
        + team_df["damage_score"].mean() * 0.20
        + team_df["clutch_proxy_score"].mean() * 0.10
    )
    consistency_index = team_df["consistency_score"].mean()
    survivability_index = team_df["survivability_score"].mean()
    clutch_index = team_df["clutch_proxy_score"].mean()
    role_variety = (team_df["role"].nunique() / max(len(team_df), 1)) * 100
    balance_index = float(np.clip(100 - team_df["overall_score"].std(ddof=0) * 1.4, 0, 100))
    star_dependency = np.nan
    if impact_sum > 0 and not team_df.empty:
        star_dependency = team_df["impact_score"].max() / impact_sum * 100

    team_build_score = (
        fire_power * 0.30
        + consistency_index * 0.18
        + survivability_index * 0.14
        + clutch_index * 0.12
        + balance_index * 0.16
        + role_variety * 0.10
    )

    return {
        "team": label,
        "players": len(team_df),
        "avg_rating": team_df["hltv_rating"].mean(),
        "avg_adr": team_df["adr"].mean(),
        "avg_kast": team_df["kast"].mean(),
        "avg_kpr": team_df["kpr"].mean(),
        "avg_dpr": team_df["dpr"].mean(),
        "fire_power": fire_power,
        "consistency_index": consistency_index,
        "survivability_index": survivability_index,
        "clutch_index": clutch_index,
        "role_variety": role_variety,
        "balance_index": balance_index,
        "star_dependency": star_dependency,
        "team_build_score": team_build_score,
        "best_player": best_player,
    }


def custom_team_conclusion(a_stats: dict, b_stats: dict) -> str:
    diff = a_stats["team_build_score"] - b_stats["team_build_score"]
    prob_a = safe_sigmoid(diff / 9)
    favored = a_stats["team"] if prob_a >= 0.5 else b_stats["team"]
    favored_prob = prob_a if prob_a >= 0.5 else 1 - prob_a

    lines = [f"**{favored}** багийн бүрдүүлэлт арай илүү харагдаж байна. Магадлал ойролцоогоор **{favored_prob*100:.1f}%**."]

    comparisons = [
        ("Fire power", "fire_power", True),
        ("Consistency", "consistency_index", True),
        ("Survivability", "survivability_index", True),
        ("Role variety", "role_variety", True),
        ("Balance", "balance_index", True),
        ("Star dependency", "star_dependency", False),
    ]
    for label, key, high_better in comparisons:
        a_val = a_stats.get(key, np.nan)
        b_val = b_stats.get(key, np.nan)
        if pd.isna(a_val) or pd.isna(b_val):
            continue
        if high_better:
            better = a_stats["team"] if a_val >= b_val else b_stats["team"]
        else:
            better = a_stats["team"] if a_val <= b_val else b_stats["team"]
        lines.append(f"**{label}** үзүүлэлт дээр {better} илүү.")

    lines.append(f"{a_stats['team']} багийн гол тоглогч: **{a_stats['best_player']}**")
    lines.append(f"{b_stats['team']} багийн гол тоглогч: **{b_stats['best_player']}**")
    return "\n\n".join(lines)


def compute_numeric_stats(df: pd.DataFrame, numeric_cols: list[str]) -> pd.DataFrame:
    rows = []
    for col in numeric_cols:
        s = pd.to_numeric(df[col], errors="coerce").dropna()
        if s.empty:
            continue
        mode_vals = s.mode()
        mode_val = mode_vals.iloc[0] if not mode_vals.empty else np.nan
        mean_val = s.mean()
        std_val = s.std(ddof=1)
        variance_val = s.var(ddof=1)
        min_val = s.min()
        max_val = s.max()
        range_val = max_val - min_val
        cv_val = (std_val / mean_val * 100) if pd.notna(mean_val) and mean_val != 0 else np.nan
        rows.append(
            {
                "Хувьсагч": col,
                "Count": len(s),
                "Дундаж": mean_val,
                "Медиан": s.median(),
                "Mode": mode_val,
                "Стандарт хазайлт": std_val,
                "Variance": variance_val,
                "Min": min_val,
                "Max": max_val,
                "Range": range_val,
                "CV %": cv_val,
            }
        )
    if not rows:
        return pd.DataFrame()
    stats_df = pd.DataFrame(rows)
    for col in stats_df.columns[1:]:
        stats_df[col] = pd.to_numeric(stats_df[col], errors="ignore")
    return stats_df


def get_grouped_proportions(df: pd.DataFrame, x_col: str, color_col: str) -> pd.DataFrame:
    tmp = df[[x_col, color_col]].dropna().copy()
    if tmp.empty:
        return pd.DataFrame(columns=[x_col, color_col, "count", "share"])
    grouped = tmp.groupby([x_col, color_col]).size().reset_index(name="count")
    totals = grouped.groupby(x_col)["count"].transform("sum")
    grouped["share"] = grouped["count"] / totals
    return grouped


def build_radar(title: str, categories: list[str], values1: list[float], values2: list[float], name1: str, name2: str):
    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=values1 + [values1[0]],
            theta=categories + [categories[0]],
            fill="toself",
            name=name1,
            line=dict(color=LEETIFY_COLORS[0], width=2),
            fillcolor="rgba(99,102,241,0.15)",
        )
    )
    fig.add_trace(
        go.Scatterpolar(
            r=values2 + [values2[0]],
            theta=categories + [categories[0]],
            fill="toself",
            name=name2,
            line=dict(color=LEETIFY_COLORS[1], width=2),
            fillcolor="rgba(34,211,238,0.12)",
        )
    )
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color="#e2e8f0", weight=700), x=0, xanchor="left"),
        polar=dict(
            bgcolor=CHART_BG,
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                gridcolor=GRID_COLOR,
                linecolor=GRID_COLOR,
                tickfont=dict(color=TICK_COLOR, size=10),
                tickcolor=TICK_COLOR,
            ),
            angularaxis=dict(
                gridcolor=GRID_COLOR,
                linecolor=GRID_COLOR,
                tickfont=dict(color=TEXT_COLOR, size=11),
            ),
        ),
        paper_bgcolor=CHART_PAPER,
        plot_bgcolor=CHART_BG,
        font=dict(family="Inter, sans-serif", color=TEXT_COLOR),
        legend=dict(bgcolor="rgba(19,22,31,0.85)", bordercolor="#2a3050", borderwidth=1, font=dict(color="#9ca3af", size=11)),
        height=520,
        margin=dict(l=40, r=40, t=60, b=40),
    )
    return fig


def player_insight(p1: pd.Series, p2: pd.Series) -> str:
    skills = {
        "fragging": (p1["fragging_score"], p2["fragging_score"]),
        "damage": (p1["damage_score"], p2["damage_score"]),
        "consistency": (p1["consistency_score"], p2["consistency_score"]),
        "survivability": (p1["survivability_score"], p2["survivability_score"]),
        "overall impact": (p1["overall_score"], p2["overall_score"]),
    }
    p1_edges, p2_edges = [], []
    for skill, (a, b) in skills.items():
        if a - b >= 6:
            p1_edges.append(skill)
        elif b - a >= 6:
            p2_edges.append(skill)

    lines = []
    lines.append(f"**{p1['name']}** HLTV rating: **{p1['hltv_rating']:.2f}**, ADR: **{p1['adr']:.1f}**, KAST: **{p1['kast']:.1f}**, KPR: **{p1['kpr']:.2f}**")
    lines.append(f"**{p2['name']}** HLTV rating: **{p2['hltv_rating']:.2f}**, ADR: **{p2['adr']:.1f}**, KAST: **{p2['kast']:.1f}**, KPR: **{p2['kpr']:.2f}**")
    if p1_edges:
        lines.append(f"{p1['name']} илүү давуу талтай skill: **{', '.join(p1_edges)}**")
    if p2_edges:
        lines.append(f"{p2['name']} илүү давуу талтай skill: **{', '.join(p2_edges)}**")
    if not p1_edges and not p2_edges:
        lines.append("Энэ 2 тоглогчийн profile нэлээн ойролцоо байна.")
    return "\n\n".join(lines)


def team_insight(t1: pd.Series, t2: pd.Series) -> str:
    diff = t1["team_power_score"] - t2["team_power_score"]
    prob = safe_sigmoid(diff / 11)
    winner = t1["team"] if prob >= 0.5 else t2["team"]
    winner_prob = prob if prob >= 0.5 else 1 - prob

    bullets = []
    bullets.append(f"Heuristic prediction: **{winner}** давуу, магадлал ойролцоогоор **{winner_prob*100:.1f}%**.")

    metrics = [
        ("team_match_win_rate", "match win rate"),
        ("avg_rating", "avg rating"),
        ("avg_adr", "ADR"),
        ("avg_kast", "KAST"),
        ("avg_kpr", "KPR"),
        ("avg_dpr", "DPR (бага байх тусам сайн)"),
    ]

    for col, label in metrics:
        a = t1[col]
        b = t2[col]
        if pd.isna(a) or pd.isna(b):
            continue
        if col == "avg_dpr":
            better = t1["team"] if a < b else t2["team"]
        else:
            better = t1["team"] if a > b else t2["team"]
        gap = abs(a - b)
        if gap > 0:
            bullets.append(f"**{label}** үзүүлэлтээр {better} илүү.")

    return "\n\n".join(bullets)


def head_to_head(team_matches: pd.DataFrame, team1: str, team2: str) -> pd.DataFrame:
    h2h = team_matches[
        ((team_matches["team"] == team1) & (team_matches["opponent"] == team2))
        | ((team_matches["team"] == team2) & (team_matches["opponent"] == team1))
    ].copy()
    if h2h.empty:
        return h2h
    return h2h.sort_values("date", ascending=False)


@st.cache_data(show_spinner=False)
def load_data(db_path: str):
    con = sqlite3.connect(db_path)

    players = load_table(con, "SELECT * FROM cs2_all_players")
    apps = load_table(con, "SELECT * FROM cs2_player_appearances")
    snapshot = load_table(con, "SELECT * FROM hltv_top100_snapshot")
    tables = load_table(con, "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")

    cols = {}
    for t in tables["name"].tolist():
        cols[t] = load_table(con, f"PRAGMA table_info('{t}')")["name"].tolist()

    con.close()

    players, apps, snapshot = remove_excluded_teams(players, apps, snapshot)

    for df in [players, apps, snapshot]:
        for col in ["win_rate", "dpr", "kast", "adr", "kpr", "hltv_rating", "rating_3_0", "maps", "rounds", "kd_ratio", "won"]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

    if "date" in apps.columns:
        apps["date"] = pd.to_datetime(apps["date"], errors="coerce")

    players["impact_score"] = (
        players["hltv_rating"].fillna(0) * 40
        + players["adr"].fillna(0) * 0.30
        + players["kast"].fillna(0) * 0.20
        + players["kpr"].fillna(0) * 35
        - players["dpr"].fillna(0) * 18
    )

    player_scores = add_player_scores(players)
    player_scores = enrich_player_profiles(player_scores)

    team_matches = apps[["match_id", "date", "team", "opponent", "won", "game_version"]].drop_duplicates().copy()

    team_summary = (
        apps.groupby("team", dropna=False)
        .agg(
            player_rows=("name", "count"),
            avg_rating=("hltv_rating", "mean"),
            avg_adr=("adr", "mean"),
            avg_kast=("kast", "mean"),
            avg_kpr=("kpr", "mean"),
            avg_dpr=("dpr", "mean"),
            player_win_rate=("won", "mean"),
            unique_players=("name", pd.Series.nunique),
            unique_matches=("match_id", pd.Series.nunique),
        )
        .reset_index()
    )

    team_match_summary = (
        team_matches.groupby("team", dropna=False)
        .agg(team_match_wins=("won", "sum"), team_matches=("match_id", "count"))
        .reset_index()
    )
    team_match_summary["team_match_win_rate"] = np.where(
        team_match_summary["team_matches"] > 0,
        team_match_summary["team_match_wins"] / team_match_summary["team_matches"],
        np.nan,
    )

    team_summary = team_summary.merge(team_match_summary, on="team", how="left")
    team_summary["team_power_score"] = (
        normalize_series(team_summary["team_match_win_rate"]) * 0.30
        + normalize_series(team_summary["avg_rating"]) * 0.25
        + normalize_series(team_summary["avg_adr"]) * 0.15
        + normalize_series(team_summary["avg_kast"]) * 0.10
        + normalize_series(team_summary["avg_kpr"]) * 0.15
        + normalize_series(team_summary["avg_dpr"], invert=True) * 0.05
    )

    roster_metrics = (
        players.groupby("current_team", dropna=False)
        .agg(
            roster_size=("name", "count"),
            roster_rating_median=("hltv_rating", "median"),
            roster_rating_std=("hltv_rating", "std"),
            roster_adr_median=("adr", "median"),
            roster_kast_median=("kast", "median"),
        )
        .reset_index()
        .rename(columns={"current_team": "team"})
    )
    team_summary = team_summary.merge(roster_metrics, on="team", how="left")

    latest_date = apps["date"].max() if "date" in apps.columns else None
    earliest_date = apps["date"].min() if "date" in apps.columns else None
    total_matches = apps["match_id"].nunique() if "match_id" in apps.columns else len(team_matches)

    meta = {
        "players": players,
        "player_scores": player_scores,
        "apps": apps,
        "snapshot": snapshot,
        "team_summary": team_summary.sort_values("team_power_score", ascending=False).reset_index(drop=True),
        "team_matches": team_matches,
        "total_matches": total_matches,
        "tables": tables,
        "columns": cols,
        "latest_date": latest_date,
        "earliest_date": earliest_date,
    }
    return meta


# ---------- SIDEBAR ----------
st.sidebar.title("⚙️ Control Panel")
db_path = st.sidebar.text_input("SQLite DB path", value=DEFAULT_DB_PATH)
refresh = st.sidebar.button("Reload data")

if refresh:
    st.cache_data.clear()

if not os.path.exists(db_path):
    st.error(f"DB файл олдсонгүй: {db_path}")
    st.info("DB файлаа C:\\cs2bd хавтсанд байрлуулаад дахин ажиллуулаарай.")
    st.stop()

try:
    data = load_data(db_path)
except Exception as e:
    st.error(f"DB унших үед алдаа гарлаа: {e}")
    st.stop()

players = data["players"]
player_scores = data["player_scores"]
apps = data["apps"]
team_summary = data["team_summary"]
team_matches = data["team_matches"]
total_matches = data["total_matches"]
snapshot = data["snapshot"]

# ---------- HERO ----------
st.markdown(
    f"""
    <div class="hero">
        <div class="hero-title-wrap">
            {get_cs2_logo_html()}
            <h1>CS2 Analytics Dashboard</h1>
        </div>
        <div style="font-size:0.95rem; color:#6b7280; margin-bottom:14px; font-weight:500;">Баг · Тоглогч · Prediction · Тоон шинжилгээ</div>
        <span class="pill">👤 {len(players):,} тоглогч</span>
        <span class="pill">🎮 {total_matches:,} тоглолт</span>
        <span class="pill">🏆 {team_summary['team'].nunique():,} баг</span>
        <span class="pill">📅 {str(data['earliest_date']).split(' ')[0] if pd.notna(data['earliest_date']) else '-'} → {str(data['latest_date']).split(' ')[0] if pd.notna(data['latest_date']) else '-'}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- TABS ----------
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
    [
        "Ерөнхий тойм",
        "Баг хоорондын харьцуулалт",
        "Тоглогч хоорондын харьцуулалт",
        "Prediction",
        "Өөрийн баг бүрдүүлэлт",
        "Өгөгдөл судлах",
        "Тоо статистик",
    ]
)

with tab1:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Нийт тоглогч", f"{len(players):,}")
    c2.metric("Нийт баг", f"{team_summary['team'].nunique():,}")
    c3.metric("Тоглолтын тоо", f"{total_matches:,}")
    c4.metric("Дундаж хүчний оноо", fmt_num(team_summary["team_power_score"].mean(), 1))

    left, right = st.columns((1.15, 1))

    with left:
        st.subheader("Fire Power")
        show_n = st.slider("Хэдэн баг харуулах вэ", 5, 25, 12, key="team_count")
        top_teams = team_summary.head(show_n).copy()
        fig = px.bar(
            top_teams.sort_values("team_power_score", ascending=True),
            x="team_power_score",
            y="team",
            orientation="h",
            text="team_power_score",
            hover_data=["team_match_win_rate", "avg_rating", "avg_adr", "avg_kast", "avg_kpr"],
        )
        fig.update_traces(texttemplate="%{text:.1f}", textposition="outside", marker_color=LEETIFY_COLORS[0])
        leetify_layout(fig, height=540)
        fig.update_layout(yaxis_title="Баг", xaxis_title="Fire power")
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Шилдэг тоглогчид")
        player_view = player_scores.sort_values(["overall_score", "match_appearances"], ascending=[False, False]).head(15).copy()
        st.dataframe(
            player_view[["name", "current_team", "match_appearances", "hltv_rating", "adr", "kast", "kpr", "dpr"]],
            use_container_width=True,
            hide_index=True,
        )

        st.subheader("Rating тархалт")
        hist = px.histogram(players, x="hltv_rating", nbins=30, color_discrete_sequence=[LEETIFY_COLORS[0]])
        leetify_layout(hist, height=300)
        hist.update_layout(xaxis_title="HLTV rating", yaxis_title="Давтамж")
        st.plotly_chart(hist, use_container_width=True)

with tab2:
    st.subheader("Баг хоорондын харьцуулалт")
    team_list = team_summary["team"].dropna().sort_values().unique().tolist()
    default_t1 = team_list.index("Vitality") if "Vitality" in team_list else 0
    default_t2 = team_list.index("Spirit") if "Spirit" in team_list else min(1, len(team_list) - 1)

    col_a, col_b = st.columns(2)
    team1 = col_a.selectbox("Эхний баг", team_list, index=default_t1)
    team2 = col_b.selectbox("Хоёр дахь баг", team_list, index=default_t2)

    t1 = team_summary[team_summary["team"] == team1].iloc[0]
    t2 = team_summary[team_summary["team"] == team2].iloc[0]

    m1, m2, m3, m4 = st.columns(4)
    m1.metric(team1 + " хүч", f"{t1['team_power_score']:.1f}")
    m2.metric(team2 + " хүч", f"{t2['team_power_score']:.1f}")
    m3.metric(team1 + " win rate", fmt_pct(t1["team_match_win_rate"]))
    m4.metric(team2 + " win rate", fmt_pct(t2["team_match_win_rate"]))

    compare_df = pd.DataFrame(
        {
            "Үзүүлэлт": ["Power Score", "Match Win Rate", "Avg Rating", "ADR", "KAST", "KPR", "DPR", "Unique Matches"],
            team1: [
                t1["team_power_score"],
                t1["team_match_win_rate"] * 100 if pd.notna(t1["team_match_win_rate"]) else np.nan,
                t1["avg_rating"],
                t1["avg_adr"],
                t1["avg_kast"],
                t1["avg_kpr"],
                t1["avg_dpr"],
                t1["unique_matches"],
            ],
            team2: [
                t2["team_power_score"],
                t2["team_match_win_rate"] * 100 if pd.notna(t2["team_match_win_rate"]) else np.nan,
                t2["avg_rating"],
                t2["avg_adr"],
                t2["avg_kast"],
                t2["avg_kpr"],
                t2["avg_dpr"],
                t2["unique_matches"],
            ],
        }
    )

    top_team_left, top_team_right = st.columns((1.15, 1))
    with top_team_left:
        st.dataframe(compare_df, use_container_width=True, hide_index=True)
        categories = ["Win Rate", "Rating", "ADR", "KAST", "KPR", "Low DPR"]
        idx1 = team_summary.index[team_summary["team"] == team1][0]
        idx2 = team_summary.index[team_summary["team"] == team2][0]
        radar1 = [
            normalize_series(team_summary["team_match_win_rate"])[idx1],
            normalize_series(team_summary["avg_rating"])[idx1],
            normalize_series(team_summary["avg_adr"])[idx1],
            normalize_series(team_summary["avg_kast"])[idx1],
            normalize_series(team_summary["avg_kpr"])[idx1],
            normalize_series(team_summary["avg_dpr"], invert=True)[idx1],
        ]
        radar2 = [
            normalize_series(team_summary["team_match_win_rate"])[idx2],
            normalize_series(team_summary["avg_rating"])[idx2],
            normalize_series(team_summary["avg_adr"])[idx2],
            normalize_series(team_summary["avg_kast"])[idx2],
            normalize_series(team_summary["avg_kpr"])[idx2],
            normalize_series(team_summary["avg_dpr"], invert=True)[idx2],
        ]
        st.plotly_chart(build_radar("Багийн radar chart", categories, radar1, radar2, team1, team2), use_container_width=True)

    with top_team_right:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### Үүсгэсэн тайлбар")
        if st.button("Багийн тайлбар үүсгэх", key="team_insight_btn"):
            st.markdown(team_insight(t1, t2))
        else:
            st.caption("Товч дарвал энэ 2 багийн тайлбар гарна.")
        st.markdown("</div>", unsafe_allow_html=True)

        team_bar_df = pd.DataFrame(
            {
                "Үзүүлэлт": ["Power", "Rating", "ADR", "KAST", "KPR"],
                team1: [t1["team_power_score"], t1["avg_rating"], t1["avg_adr"], t1["avg_kast"], t1["avg_kpr"]],
                team2: [t2["team_power_score"], t2["avg_rating"], t2["avg_adr"], t2["avg_kast"], t2["avg_kpr"]],
            }
        )
        team_bar_long = team_bar_df.melt(id_vars="Үзүүлэлт", var_name="Баг", value_name="Утга")
        fig_team_bar = px.bar(team_bar_long, x="Үзүүлэлт", y="Утга", color="Баг", barmode="group", title="Үндсэн үзүүлэлтийн bar chart")
        leetify_layout(fig_team_bar, height=360)
        st.plotly_chart(fig_team_bar, use_container_width=True)

    mid_left, mid_right = st.columns(2)
    with mid_left:
        st.markdown("### Roster rating box plot")
        roster_compare = players[players["current_team"].isin([team1, team2])].copy()
        if not roster_compare.empty and "hltv_rating" in roster_compare.columns:
            fig_box = px.box(roster_compare, x="current_team", y="hltv_rating", color="current_team", points="all")
            leetify_layout(fig_box, height=420)
            fig_box.update_layout(xaxis_title="Баг", yaxis_title="HLTV rating")
            st.plotly_chart(fig_box, use_container_width=True)

    with mid_right:
        st.markdown("### ADR ба KAST харьцуулалт")
        team_scatter = players[players["current_team"].isin([team1, team2])].copy()
        if not team_scatter.empty:
            fig_scatter = px.scatter(
                team_scatter,
                x="adr",
                y="kast",
                color="current_team",
                hover_name="name",
                size="hltv_rating" if "hltv_rating" in team_scatter.columns else None,
            )
            leetify_layout(fig_scatter, height=420)
            fig_scatter.update_layout(xaxis_title="ADR", yaxis_title="KAST")
            st.plotly_chart(fig_scatter, use_container_width=True)

    bottom_left, bottom_right = st.columns(2)
    with bottom_left:
        st.markdown("### Бүрэлдэхүүний тойм")
        roster1 = players[players["current_team"] == team1][["name", "hltv_rating", "adr", "kast", "kpr", "match_appearances"]].sort_values("hltv_rating", ascending=False)
        roster2 = players[players["current_team"] == team2][["name", "hltv_rating", "adr", "kast", "kpr", "match_appearances"]].sort_values("hltv_rating", ascending=False)
        a, b = st.columns(2)
        a.markdown(f"**{team1}**")
        a.dataframe(roster1.head(10), use_container_width=True, hide_index=True)
        b.markdown(f"**{team2}**")
        b.dataframe(roster2.head(10), use_container_width=True, hide_index=True)

    with bottom_right:
        st.markdown("### Head-to-head")
        h2h = head_to_head(team_matches, team1, team2)
        if h2h.empty:
            st.info("Энэ 2 багийн шууд таарсан match энэ DB дотор олдсонгүй.")
        else:
            team1_wins = ((h2h["team"] == team1) & (h2h["won"] == 1)).sum()
            team2_wins = ((h2h["team"] == team2) & (h2h["won"] == 1)).sum()
            donut_df = pd.DataFrame({"Баг": [team1, team2], "Хожил": [team1_wins, team2_wins]})
            fig_donut = px.pie(donut_df, names="Баг", values="Хожил", hole=0.55, title="Head-to-head win share")
            leetify_layout(fig_donut, height=340)
            st.plotly_chart(fig_donut, use_container_width=True)
            st.dataframe(h2h[["date", "team", "opponent", "won", "match_id"]].head(20), use_container_width=True, hide_index=True)

with tab3:
    st.subheader("Тоглогч хоорондын харьцуулалт")
    player_list = player_scores.sort_values("name")["name"].dropna().tolist()
    p1_default = player_list.index("donk") if "donk" in player_list else 0
    p2_default = player_list.index("zywoo") if "zywoo" in player_list else min(1, len(player_list) - 1)
    col_x, col_y = st.columns(2)
    player1 = col_x.selectbox("Эхний тоглогч", player_list, index=p1_default)
    player2 = col_y.selectbox("Хоёр дахь тоглогч", player_list, index=p2_default)

    p1 = player_scores[player_scores["name"] == player1].iloc[0]
    p2 = player_scores[player_scores["name"] == player2].iloc[0]
    percentile_df = build_percentile_df(p1, p2)

    q1, q2, q3, q4 = st.columns(4)
    q1.metric(player1 + " rating", fmt_num(p1["hltv_rating"]))
    q2.metric(player2 + " rating", fmt_num(p2["hltv_rating"]))
    q3.metric(player1 + " ADR", fmt_num(p1["adr"], 1))
    q4.metric(player2 + " ADR", fmt_num(p2["adr"], 1))

    role_left, role_right = st.columns(2)
    role_left.markdown(f"**{player1} role:** {p1.get('role', '-')}")
    role_right.markdown(f"**{player2} role:** {p2.get('role', '-')}")

    p_left, p_right = st.columns((1.12, 1))
    with p_left:
        cats = ["Fragging", "Damage", "Consistency", "Survivability", "Overall"]
        vals1 = [p1["fragging_score"], p1["damage_score"], p1["consistency_score"], p1["survivability_score"], p1["overall_score"]]
        vals2 = [p2["fragging_score"], p2["damage_score"], p2["consistency_score"], p2["survivability_score"], p2["overall_score"]]
        st.plotly_chart(build_radar("Тоглогчийн radar chart", cats, vals1, vals2, player1, player2), use_container_width=True)

        metric_df = pd.DataFrame(
            {
                "Skill": ["Fragging", "Damage", "Consistency", "Survivability", "Overall", "Clutch Proxy"],
                player1: [p1["fragging_score"], p1["damage_score"], p1["consistency_score"], p1["survivability_score"], p1["overall_score"], p1["clutch_proxy_score"]],
                player2: [p2["fragging_score"], p2["damage_score"], p2["consistency_score"], p2["survivability_score"], p2["overall_score"], p2["clutch_proxy_score"]],
            }
        )
        st.dataframe(metric_df, use_container_width=True, hide_index=True)

    with p_right:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### Үүсгэсэн тайлбар")
        if st.button("Тоглогчийн тайлбар үүсгэх", key="player_insight_btn"):
            st.markdown(player_insight(p1, p2))
        else:
            st.caption("Товч дарвал аль тоглогч ямар skill дээр давууг тайлбарлана.")
        st.markdown("</div>", unsafe_allow_html=True)

        raw = pd.DataFrame(
            {
                "Үзүүлэлт": ["Баг", "Тоглолт", "HLTV Rating", "ADR", "KAST", "KPR", "DPR", "Win Rate"],
                player1: [p1["current_team"], p1["match_appearances"], p1["hltv_rating"], p1["adr"], p1["kast"], p1["kpr"], p1["dpr"], p1["win_rate"]],
                player2: [p2["current_team"], p2["match_appearances"], p2["hltv_rating"], p2["adr"], p2["kast"], p2["kpr"], p2["dpr"], p2["win_rate"]],
            }
        )
        st.dataframe(raw, use_container_width=True, hide_index=True)

    p_mid_left, p_mid_right = st.columns(2)
    with p_mid_left:
        st.markdown("### Skill bar chart")
        metric_long = metric_df.melt(id_vars="Skill", var_name="Тоглогч", value_name="Оноо")
        fig_skill_bar = px.bar(metric_long, x="Skill", y="Оноо", color="Тоглогч", barmode="group")
        leetify_layout(fig_skill_bar, height=400)
        st.plotly_chart(fig_skill_bar, use_container_width=True)

    with p_mid_right:
        st.markdown("### Percentile chart")
        percentile_long = percentile_df.melt(id_vars="Skill", var_name="Тоглогч", value_name="Хувь")
        fig_pct = px.bar(percentile_long, x="Skill", y="Хувь", color="Тоглогч", barmode="group")
        leetify_layout(fig_pct, height=400)
        fig_pct.update_layout(yaxis_title="Percentile")
        st.plotly_chart(fig_pct, use_container_width=True)

    p_bottom_left, p_bottom_right = st.columns(2)
    with p_bottom_left:
        st.markdown("### Raw stat bar chart")
        raw_numeric = pd.DataFrame(
            {
                "Үзүүлэлт": ["Rating", "ADR", "KAST", "KPR", "DPR", "Win Rate"],
                player1: [p1["hltv_rating"], p1["adr"], p1["kast"], p1["kpr"], p1["dpr"], (p1["win_rate"] * 100) if pd.notna(p1["win_rate"]) else np.nan],
                player2: [p2["hltv_rating"], p2["adr"], p2["kast"], p2["kpr"], p2["dpr"], (p2["win_rate"] * 100) if pd.notna(p2["win_rate"]) else np.nan],
            }
        )
        raw_long = raw_numeric.melt(id_vars="Үзүүлэлт", var_name="Тоглогч", value_name="Утга")
        fig_raw_bar = px.bar(raw_long, x="Үзүүлэлт", y="Утга", color="Тоглогч", barmode="group")
        leetify_layout(fig_raw_bar, height=400)
        st.plotly_chart(fig_raw_bar, use_container_width=True)

    with p_bottom_right:
        st.markdown("### Ижил багийн доторх box plot")
        same_team_pool = players[players["current_team"].isin([p1["current_team"], p2["current_team"]])].copy()
        if not same_team_pool.empty:
            fig_player_box = px.box(same_team_pool, x="current_team", y="hltv_rating", color="current_team", points="all", hover_name="name")
            leetify_layout(fig_player_box, height=390)
            fig_player_box.update_layout(xaxis_title="Баг", yaxis_title="HLTV rating")
            st.plotly_chart(fig_player_box, use_container_width=True)


with tab4:
    st.subheader("Prediction")
    st.caption("Энэ хэсэгт 2 баг сонгоод тайлбар, ялалтын магадлал, график дүрслэл гаргана.")
    gx, gy = st.columns(2)
    g_team1 = gx.selectbox("Эхний баг", team_list, index=default_t1, key="g_team1")
    g_team2 = gy.selectbox("Хоёр дахь баг", team_list, index=default_t2, key="g_team2")

    gt1 = team_summary[team_summary["team"] == g_team1].iloc[0]
    gt2 = team_summary[team_summary["team"] == g_team2].iloc[0]

    if st.button("Prediction", key="generate_matchup"):
        diff = gt1["team_power_score"] - gt2["team_power_score"]
        prob_team1 = safe_sigmoid(diff / 11)
        favorite = g_team1 if prob_team1 >= 0.5 else g_team2
        favorite_prob = prob_team1 if prob_team1 >= 0.5 else 1 - prob_team1

        factor_table = build_prediction_factor_table(gt1, gt2)
        prediction_note = build_prediction_note(factor_table, favorite)
        team1_prob_pct = prob_team1 * 100
        team2_prob_pct = (1 - prob_team1) * 100

        st.markdown(
            f"""
            <div class="prediction-card">
                <div class="prediction-eyebrow">Match prediction</div>
                <div class="prediction-match">{escape(g_team1)} <span class="prediction-vs">vs</span> {escape(g_team2)}</div>
                <div class="prediction-kpi-grid">
                    <div class="prediction-kpi">
                        <div class="prediction-kpi-label">Favorite</div>
                        <div class="prediction-kpi-value">{escape(favorite)}</div>
                    </div>
                    <div class="prediction-kpi">
                        <div class="prediction-kpi-label">Win probability</div>
                        <div class="prediction-kpi-value">{favorite_prob*100:.1f}%</div>
                    </div>
                    <div class="prediction-kpi">
                        <div class="prediction-kpi-label">{escape(g_team1)}</div>
                        <div class="prediction-kpi-value">{team1_prob_pct:.1f}%</div>
                    </div>
                    <div class="prediction-kpi">
                        <div class="prediction-kpi-label">{escape(g_team2)}</div>
                        <div class="prediction-kpi-value">{team2_prob_pct:.1f}%</div>
                    </div>
                </div>
                <div class="prediction-note"><b>Дүгнэлт:</b> {escape(favorite)} баг {confidence_label(favorite_prob).lower()} байрлалтай байна. {escape(prediction_note)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="prediction-section-title">Факторын эмхтэй тайлбар</div>', unsafe_allow_html=True)
        st.dataframe(factor_table, use_container_width=True, hide_index=True)

        prob_df = pd.DataFrame({"Баг": [g_team1, g_team2], "Магадлал": [team1_prob_pct, team2_prob_pct]})
        pred_top_left, pred_top_right = st.columns(2)
        with pred_top_left:
            fig_prob = px.bar(prob_df, x="Баг", y="Магадлал", color="Баг", text="Магадлал", title="Win probability")
            fig_prob.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
            leetify_layout(fig_prob, height=360)
            fig_prob.update_layout(yaxis_title="%")
            st.plotly_chart(fig_prob, use_container_width=True)

        with pred_top_right:
            fig_prob_donut = px.pie(prob_df, names="Баг", values="Магадлал", hole=0.6, title="Prediction share")
            leetify_layout(fig_prob_donut, height=360)
            st.plotly_chart(fig_prob_donut, use_container_width=True)

        pred_mid_left, pred_mid_right = st.columns(2)
        with pred_mid_left:
            team_pred_df = pd.DataFrame(
                {
                    "Үзүүлэлт": ["Power", "Win Rate", "Rating", "ADR", "KAST", "KPR"],
                    g_team1: [gt1["team_power_score"], gt1["team_match_win_rate"] * 100, gt1["avg_rating"], gt1["avg_adr"], gt1["avg_kast"], gt1["avg_kpr"]],
                    g_team2: [gt2["team_power_score"], gt2["team_match_win_rate"] * 100, gt2["avg_rating"], gt2["avg_adr"], gt2["avg_kast"], gt2["avg_kpr"]],
                }
            )
            team_pred_long = team_pred_df.melt(id_vars="Үзүүлэлт", var_name="Баг", value_name="Утга")
            fig_pred_compare = px.bar(team_pred_long, x="Үзүүлэлт", y="Утга", color="Баг", barmode="group", title="Prediction-ийн үндсэн үзүүлэлтүүд")
            leetify_layout(fig_pred_compare, height=390)
            st.plotly_chart(fig_pred_compare, use_container_width=True)

        with pred_mid_right:
            factor_df = pd.DataFrame(
                {
                    "Фактор": ["Fire power", "Win rate", "Rating", "ADR", "KAST", "KPR", "Low DPR"],
                    "Давуу тал": [
                        gt1["team_power_score"] - gt2["team_power_score"],
                        (gt1["team_match_win_rate"] - gt2["team_match_win_rate"]) * 100,
                        (gt1["avg_rating"] - gt2["avg_rating"]) * 100,
                        gt1["avg_adr"] - gt2["avg_adr"],
                        gt1["avg_kast"] - gt2["avg_kast"],
                        (gt1["avg_kpr"] - gt2["avg_kpr"]) * 100,
                        (gt2["avg_dpr"] - gt1["avg_dpr"]) * 100,
                    ],
                }
            )
            factor_df["Тайлбар"] = factor_df["Давуу тал"].apply(lambda x: g_team1 if x >= 0 else g_team2)
            fig_factor = px.bar(
                factor_df.sort_values("Давуу тал"),
                x="Давуу тал",
                y="Фактор",
                color="Тайлбар",
                orientation="h",
                title="Prediction factor breakdown",
            )
            leetify_layout(fig_factor, height=390)
            fig_factor.update_layout(xaxis_title=f"Эерэг утга = {g_team1}, сөрөг утга = {g_team2}")
            st.plotly_chart(fig_factor, use_container_width=True)

        pred_bottom_left, pred_bottom_right = st.columns(2)
        with pred_bottom_left:
            pred_players = players[players["current_team"].isin([g_team1, g_team2])].copy()
            if not pred_players.empty:
                fig_pred_scatter = px.scatter(
                    pred_players,
                    x="adr",
                    y="hltv_rating",
                    color="current_team",
                    hover_name="name",
                    size="kast" if "kast" in pred_players.columns else None,
                    title="Тоглогчдын тархалт",
                )
                leetify_layout(fig_pred_scatter, height=390)
                fig_pred_scatter.update_layout(xaxis_title="ADR", yaxis_title="HLTV rating")
                st.plotly_chart(fig_pred_scatter, use_container_width=True)

        with pred_bottom_right:
            roster_compare = players[players["current_team"].isin([g_team1, g_team2])].copy()
            if not roster_compare.empty:
                fig_roster_box = px.box(roster_compare, x="current_team", y="hltv_rating", color="current_team", points="all", hover_name="name", title="Roster rating тархалт")
                leetify_layout(fig_roster_box, height=390)
                fig_roster_box.update_layout(xaxis_title="Баг", yaxis_title="HLTV rating")
                st.plotly_chart(fig_roster_box, use_container_width=True)

        roster1 = players[players["current_team"] == g_team1].sort_values("hltv_rating", ascending=False)
        roster2 = players[players["current_team"] == g_team2].sort_values("hltv_rating", ascending=False)
        key1 = roster1.iloc[0]["name"] if not roster1.empty else "-"
        key2 = roster2.iloc[0]["name"] if not roster2.empty else "-"

        h2h = head_to_head(team_matches, g_team1, g_team2)
        if not h2h.empty:
            wins1 = ((h2h["team"] == g_team1) & (h2h["won"] == 1)).sum()
            wins2 = ((h2h["team"] == g_team2) & (h2h["won"] == 1)).sum()
        else:
            wins1 = None
            wins2 = None

        st.markdown(build_quick_matchup_html(g_team1, g_team2, key1, key2, wins1, wins2), unsafe_allow_html=True)


with tab5:
    st.subheader("Өөрийн баг бүрдүүлэлт")
    st.caption("Энд 5, 5 тоглогч сонгоод хоёр өөрийн баг бүрдүүлж шууд харьцуулалт, график, дүгнэлт гаргана.")

    custom_player_pool = player_scores.sort_values(["overall_score", "name"], ascending=[False, True])["name"].dropna().tolist()
    default_a = custom_player_pool[:5]
    default_b = custom_player_pool[5:10]

    build_left, build_right = st.columns(2)
    custom_team_a = build_left.multiselect("А багийн 5 тоглогч", custom_player_pool, default=default_a, key="custom_team_a")
    custom_team_b = build_right.multiselect("Б багийн 5 тоглогч", custom_player_pool, default=default_b, key="custom_team_b")

    if len(custom_team_a) != 5 or len(custom_team_b) != 5:
        st.info("Хоёр талдаа яг 5 тоглогч сонговол бүрэн анализ гарна.")
    else:
        team_a_df = player_scores[player_scores["name"].isin(custom_team_a)].copy()
        team_b_df = player_scores[player_scores["name"].isin(custom_team_b)].copy()

        a_stats = aggregate_custom_team(team_a_df, "А баг")
        b_stats = aggregate_custom_team(team_b_df, "Б баг")

        top_metrics = st.columns(4)
        top_metrics[0].metric("А багийн build score", fmt_num(a_stats["team_build_score"], 1))
        top_metrics[1].metric("Б багийн build score", fmt_num(b_stats["team_build_score"], 1))
        top_metrics[2].metric("А багийн fire power", fmt_num(a_stats["fire_power"], 1))
        top_metrics[3].metric("Б багийн fire power", fmt_num(b_stats["fire_power"], 1))

        custom_summary = pd.DataFrame(
            {
                "Үзүүлэлт": ["Build score", "Fire power", "Consistency", "Survivability", "Clutch", "Balance", "Role variety", "Star dependency"],
                "А баг": [a_stats["team_build_score"], a_stats["fire_power"], a_stats["consistency_index"], a_stats["survivability_index"], a_stats["clutch_index"], a_stats["balance_index"], a_stats["role_variety"], a_stats["star_dependency"]],
                "Б баг": [b_stats["team_build_score"], b_stats["fire_power"], b_stats["consistency_index"], b_stats["survivability_index"], b_stats["clutch_index"], b_stats["balance_index"], b_stats["role_variety"], b_stats["star_dependency"]],
            }
        )
        st.dataframe(custom_summary, use_container_width=True, hide_index=True)

        custom_top_left, custom_top_right = st.columns(2)
        with custom_top_left:
            custom_radar_cats = ["Fire power", "Consistency", "Survivability", "Clutch", "Balance", "Role variety"]
            radar_a = [a_stats["fire_power"], a_stats["consistency_index"], a_stats["survivability_index"], a_stats["clutch_index"], a_stats["balance_index"], a_stats["role_variety"]]
            radar_b = [b_stats["fire_power"], b_stats["consistency_index"], b_stats["survivability_index"], b_stats["clutch_index"], b_stats["balance_index"], b_stats["role_variety"]]
            st.plotly_chart(build_radar("Өөрийн багийн radar chart", custom_radar_cats, radar_a, radar_b, "А баг", "Б баг"), use_container_width=True)

        with custom_top_right:
            team_build_long = custom_summary[custom_summary["Үзүүлэлт"] != "Star dependency"].melt(id_vars="Үзүүлэлт", var_name="Баг", value_name="Утга")
            fig_custom_bar = px.bar(team_build_long, x="Үзүүлэлт", y="Утга", color="Баг", barmode="group", title="Багийн үндсэн үзүүлэлтүүд")
            leetify_layout(fig_custom_bar, height=430)
            st.plotly_chart(fig_custom_bar, use_container_width=True)

        custom_mid_left, custom_mid_right = st.columns(2)
        with custom_mid_left:
            player_build_df = pd.concat(
                [
                    team_a_df.assign(custom_team="А баг"),
                    team_b_df.assign(custom_team="Б баг"),
                ],
                ignore_index=True,
            )
            fig_player_build = px.bar(
                player_build_df.sort_values(["custom_team", "impact_score"], ascending=[True, False]),
                x="name",
                y="impact_score",
                color="custom_team",
                hover_data=["hltv_rating", "adr", "kast", "role"],
                title="Сонгосон тоглогчдын impact score",
            )
            leetify_layout(fig_player_build, height=420)
            fig_player_build.update_layout(xaxis_title="Тоглогч", yaxis_title="Impact score")
            st.plotly_chart(fig_player_build, use_container_width=True)

        with custom_mid_right:
            role_df = pd.concat(
                [
                    team_a_df[["role"]].assign(custom_team="А баг"),
                    team_b_df[["role"]].assign(custom_team="Б баг"),
                ],
                ignore_index=True,
            )
            role_counts = role_df.groupby(["custom_team", "role"]).size().reset_index(name="count")
            fig_roles = px.bar(role_counts, x="role", y="count", color="custom_team", barmode="group", title="Role distribution")
            leetify_layout(fig_roles, height=420)
            fig_roles.update_layout(xaxis_title="Role", yaxis_title="Тоглогчийн тоо")
            st.plotly_chart(fig_roles, use_container_width=True)

        custom_bottom_left, custom_bottom_right = st.columns(2)
        with custom_bottom_left:
            dist_df = pd.concat(
                [
                    team_a_df.assign(custom_team="А баг"),
                    team_b_df.assign(custom_team="Б баг"),
                ],
                ignore_index=True,
            )
            fig_box_custom = px.box(dist_df, x="custom_team", y="overall_score", color="custom_team", points="all", hover_name="name", title="Багийн доторх overall score тархалт")
            leetify_layout(fig_box_custom, height=400)
            fig_box_custom.update_layout(xaxis_title="Баг", yaxis_title="Overall score")
            st.plotly_chart(fig_box_custom, use_container_width=True)

        with custom_bottom_right:
            fig_scatter_custom = px.scatter(
                dist_df,
                x="adr",
                y="hltv_rating",
                color="custom_team",
                hover_name="name",
                symbol="role",
                size="kast",
                title="Сонгосон бүрэлдэхүүний тоглогчдын байрлал",
            )
            leetify_layout(fig_scatter_custom, height=400)
            fig_scatter_custom.update_layout(xaxis_title="ADR", yaxis_title="HLTV rating")
            st.plotly_chart(fig_scatter_custom, use_container_width=True)

        st.markdown('<div class="prediction-section-title">Дүгнэлт</div>', unsafe_allow_html=True)
        st.markdown(build_custom_team_summary_html(a_stats, b_stats), unsafe_allow_html=True)
        custom_factor_table = build_custom_team_factor_table(a_stats, b_stats)
        if not custom_factor_table.empty:
            st.markdown('<div class="prediction-section-title">Факторын эмхтэй тайлбар</div>', unsafe_allow_html=True)
            st.dataframe(custom_factor_table, use_container_width=True, hide_index=True)


with tab6:
    st.subheader("Өгөгдөл судлах")
    st.caption("Хүснэгтээ сонгож, хайлт хийж, баганаа шүүж, олон төрлийн chart-аар өгөгдлөө судална.")

    data_choice = st.selectbox("Хүснэгт сонгох", ["players", "player_scores", "apps", "team_summary", "snapshot"])
    source_df = {
        "players": players,
        "player_scores": player_scores,
        "apps": apps,
        "team_summary": team_summary,
        "snapshot": snapshot,
    }[data_choice].copy()
    current_df = source_df.copy()

    top_left, top_right, top_right2 = st.columns((1.2, 1, 1))
    search_text = top_left.text_input("Хайх үг", placeholder="Жишээ: donk, Vitality, Spirit")
    sort_col_options = ["Эрэмбэлэхгүй"] + current_df.columns.tolist()
    sort_col = top_right.selectbox("Эрэмбэлэх багана", sort_col_options)
    sort_order = top_right2.selectbox("Эрэмбэлэх дараалал", ["Өсөх", "Буурах"])

    if search_text.strip():
        text_cols = [c for c in current_df.columns if current_df[c].dtype == "object"]
        if text_cols:
            mask = pd.Series(False, index=current_df.index)
            for col in text_cols:
                mask = mask | current_df[col].astype(str).str.contains(search_text, case=False, na=False)
            current_df = current_df[mask].copy()

    display_cols = st.multiselect(
        "Харагдах баганууд",
        current_df.columns.tolist(),
        default=current_df.columns.tolist()[: min(8, len(current_df.columns))],
    )
    if display_cols:
        current_df = current_df[display_cols].copy()

    if sort_col != "Эрэмбэлэхгүй" and sort_col in current_df.columns:
        current_df = current_df.sort_values(sort_col, ascending=(sort_order == "Өсөх"), na_position="last")

    max_rows = st.slider("Хэдэн мөр харах вэ", 10, 300, 50)
    st.caption(f"Шүүлт хийсний дараах мөрийн тоо: {len(current_df):,}")
    export_df = current_df.head(max_rows).copy()
    st.download_button(
        "Шүүсэн өгөгдлийг CSV-ээр татах",
        data=export_df.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"{data_choice}_filtered.csv",
        mime="text/csv",
        key=f"download_{data_choice}",
    )
    st.dataframe(export_df, use_container_width=True, hide_index=True)

    numeric_cols = [c for c in source_df.columns if pd.api.types.is_numeric_dtype(source_df[c])]
    categorical_cols = [c for c in source_df.columns if source_df[c].dtype == "object"]

    if numeric_cols:
        st.markdown("### Scatter chart")
        xcol, ycol, ccol = st.columns(3)
        x_axis = xcol.selectbox("X тэнхлэг", numeric_cols, index=numeric_cols.index("adr") if "adr" in numeric_cols else 0)
        y_axis = ycol.selectbox("Y тэнхлэг", numeric_cols, index=numeric_cols.index("hltv_rating") if "hltv_rating" in numeric_cols else min(1, len(numeric_cols) - 1))
        color_options = ["Өнгөгүй"] + [c for c in ["current_team", "team", "opponent", "game_version"] if c in source_df.columns]
        color_choice = ccol.selectbox("Өнгөөр ялгах", color_options)

        chart_df = source_df.copy()
        if search_text.strip():
            text_cols = [c for c in chart_df.columns if chart_df[c].dtype == "object"]
            if text_cols:
                mask = pd.Series(False, index=chart_df.index)
                for col in text_cols:
                    mask = mask | chart_df[col].astype(str).str.contains(search_text, case=False, na=False)
                chart_df = chart_df[mask].copy()

        chart = px.scatter(
            chart_df,
            x=x_axis,
            y=y_axis,
            hover_name="name" if "name" in chart_df.columns else None,
            color=None if color_choice == "Өнгөгүй" else color_choice,
        )
        leetify_layout(chart, height=520)
        st.plotly_chart(chart, use_container_width=True)

        box_left, box_right = st.columns(2)
        with box_left:
            st.markdown("### Box plot")
            box_y = st.selectbox("Box plot үзүүлэлт", numeric_cols, index=numeric_cols.index("hltv_rating") if "hltv_rating" in numeric_cols else 0)
            box_group_opts = ["Группгүй"] + categorical_cols[:10]
            box_group = st.selectbox("Box plot ангилах багана", box_group_opts)
            if box_group == "Группгүй":
                fig_box = px.box(chart_df, y=box_y, points="all")
            else:
                fig_box = px.box(chart_df, x=box_group, y=box_y, color=box_group, points="outliers")
            leetify_layout(fig_box, height=420)
            st.plotly_chart(fig_box, use_container_width=True)

        with box_right:
            st.markdown("### Pie chart")
            if categorical_cols:
                pie_col = st.selectbox("Pie chart багана", categorical_cols[:10])
                pie_df = chart_df[pie_col].fillna("Unknown").astype(str).value_counts().reset_index()
                pie_df.columns = [pie_col, "count"]
                pie_df = pie_df.head(10)
                fig_pie = px.pie(pie_df, names=pie_col, values="count", hole=0.45)
                leetify_layout(fig_pie, height=420)
                st.plotly_chart(fig_pie, use_container_width=True)
            else:
                st.info("Pie chart-д тохирох categorical багана алга.")

        st.info("Энд scatter, pie, box plot графикууд ашиглан өгөгдлөө судалж болно.")

with tab7:
    st.subheader("Тоо статистик")
    st.caption("Тоон үзүүлэлтүүдийн дундаж, медиан, mode, стандарт хазайлт, variance, range, CV зэрэг статистикийг тооцно.")

    stats_choice = st.selectbox("Хүснэгт сонгох", ["players", "player_scores", "apps", "team_summary", "snapshot"], key="stats_choice")
    stats_source = {
        "players": players,
        "player_scores": player_scores,
        "apps": apps,
        "team_summary": team_summary,
        "snapshot": snapshot,
    }[stats_choice].copy()

    stats_numeric_cols = [c for c in stats_source.columns if pd.api.types.is_numeric_dtype(stats_source[c])]
    default_stats_cols = [c for c in ["hltv_rating", "adr", "kast", "kpr", "dpr", "team_power_score"] if c in stats_numeric_cols]
    selected_stats_cols = st.multiselect("Тоолох тоон баганууд", stats_numeric_cols, default=default_stats_cols if default_stats_cols else stats_numeric_cols[:5])

    if selected_stats_cols:
        stats_df = compute_numeric_stats(stats_source, selected_stats_cols)
        if not stats_df.empty:
            st.dataframe(stats_df, use_container_width=True, hide_index=True)

            stat_vis_left, stat_vis_right = st.columns(2)
            with stat_vis_left:
                st.markdown("### Дундаж ба медиан")
                mean_med_df = stats_df[["Хувьсагч", "Дундаж", "Медиан"]].melt(id_vars="Хувьсагч", var_name="Төрөл", value_name="Утга")
                fig_mean_med = px.bar(mean_med_df, x="Хувьсагч", y="Утга", color="Төрөл", barmode="group")
                leetify_layout(fig_mean_med, height=420)
                st.plotly_chart(fig_mean_med, use_container_width=True)

            with stat_vis_right:
                st.markdown("### Стандарт хазайлт ба variance")
                std_var_df = stats_df[["Хувьсагч", "Стандарт хазайлт", "Variance"]].melt(id_vars="Хувьсагч", var_name="Төрөл", value_name="Утга")
                fig_std_var = px.bar(std_var_df, x="Хувьсагч", y="Утга", color="Төрөл", barmode="group")
                leetify_layout(fig_std_var, height=420)
                st.plotly_chart(fig_std_var, use_container_width=True)

            st.markdown("### Range ба CV")
            range_cv_df = stats_df[["Хувьсагч", "Range", "CV %"]].melt(id_vars="Хувьсагч", var_name="Төрөл", value_name="Утга")
            fig_range_cv = px.line(range_cv_df, x="Хувьсагч", y="Утга", color="Төрөл", markers=True)
            leetify_layout(fig_range_cv, height=420)
            st.plotly_chart(fig_range_cv, use_container_width=True)
        else:
            st.info("Статистик тооцоход тохирох өгөгдөл алга.")
    else:
        st.info("Ядаж нэг тоон багана сонгоно уу.")
