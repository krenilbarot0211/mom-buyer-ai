"""
MomBuyer AI: dataset-backed product comparison app.

Submission-friendly version:
- No retailer scraping
- No required paid API key
- Generated/local product data
- English and Arabic recommendations
"""

from __future__ import annotations

import json
from html import escape
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from rag_engine import run_rag_comparison

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "product_catalog.json"

st.set_page_config(
    page_title="MomBuyer AI - Local RAG Comparator",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Nunito:wght@400;600;700;800&display=swap');

:root {
    --rose:#d94f6b;
    --rose-dark:#b03055;
    --teal:#2bb5ac;
    --ink:#1a1a2e;
    --muted:#555572;
    --soft:#fff8f5;
    --line:#f0e0e8;
    --card:#ffffff;
}

html, body, .stApp {
    background: var(--soft) !important;
    color: var(--ink) !important;
    font-family: 'Nunito', sans-serif !important;
}

header, #MainMenu, footer, [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stSidebar"], [data-testid="collapsedControl"], .stDeployButton {
    display:none !important;
}

.hero {
    background: linear-gradient(135deg, #d94f6b, #e8819a 58%, #f5b8c8);
    color:white;
    border-radius:20px;
    padding:2.2rem;
    margin-bottom:1.2rem;
    box-shadow:0 12px 36px rgba(180,60,90,.22);
}
.hero h1 {
    font-family:'Playfair Display', serif;
    font-size:clamp(2.1rem, 4vw, 3.3rem);
    margin:0 0 .35rem;
    letter-spacing:0;
}
.hero p { margin:0; max-width:850px; color:rgba(255,255,255,.94); font-size:1.05rem; }
.section-label {
    font-family:'Playfair Display', serif;
    font-size:1.35rem;
    font-weight:700;
    margin:1.4rem 0 .8rem;
}
.p-card {
    background:var(--card);
    border-radius:16px;
    padding:1.4rem;
    box-shadow:0 6px 24px rgba(180,60,90,.11);
    height:100%;
}
.p-card-a { border-top:5px solid var(--rose); }
.p-card-b { border-top:5px solid var(--teal); }
.p-card-title {
    font-family:'Playfair Display', serif;
    font-size:1.16rem;
    font-weight:700;
    line-height:1.35;
    margin-bottom:.65rem;
}
.p-card-meta { color:var(--muted); font-size:.92rem; line-height:1.8; }
.pill {
    display:inline-block;
    padding:4px 14px;
    border-radius:999px;
    font-weight:800;
    font-size:.82rem;
    margin:.35rem 4px .2rem 0;
}
.pill-green { background:#d1fae5; color:#065f46; }
.pill-amber { background:#fef3c7; color:#854d0e; }
.pill-red { background:#fee2e2; color:#991b1b; }
.summary { color:var(--muted); line-height:1.6; margin:.85rem 0; }
.pc-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:.7rem; }
.pc-block { background:#fafafa; border-radius:10px; padding:.75rem .9rem; }
.pc-head { font-weight:800; color:var(--muted); font-size:.82rem; margin-bottom:.35rem; }
.pc-item { font-size:.86rem; line-height:1.55; }
.winner {
    text-align:center;
    background:#fff0f3;
    border-radius:16px;
    padding:1.4rem;
    margin:1rem 0;
    border:1px solid #f6d5de;
}
.winner strong { color:var(--rose-dark); }
.verdict {
    background:white;
    border-radius:14px;
    padding:1.2rem 1.4rem;
    line-height:1.65;
    box-shadow:0 4px 18px rgba(180,60,90,.09);
}
.arabic {
    direction:rtl;
    text-align:right;
    font-size:1rem;
}
.chip {
    background:white;
    border-radius:12px;
    padding:1rem;
    text-align:center;
    box-shadow:0 3px 18px rgba(180,60,90,.09);
}
.chip b { display:block; font-size:.78rem; color:var(--muted); text-transform:uppercase; letter-spacing:.06em; margin-bottom:.25rem; }
.stButton > button {
    background:linear-gradient(135deg, var(--rose), var(--rose-dark)) !important;
    border:0 !important;
    color:white !important;
    border-radius:12px !important;
    font-weight:800 !important;
    padding:.75rem 1rem !important;
}
.stRadio label, .stRadio p, [role="radiogroup"] label, [role="radiogroup"] p {
    color: var(--ink) !important;
    font-weight: 700 !important;
}
.stSelectbox label, .stTextInput label, .stNumberInput label, .stSlider label, .stTextArea label {
    color: var(--ink) !important;
    font-weight: 800 !important;
}
.stSelectbox [data-baseweb="select"] > div {
    background:#ffffff !important;
    color:var(--ink) !important;
    border:1px solid var(--line) !important;
    border-radius:10px !important;
}
hr { border-color:var(--line) !important; margin:1.5rem 0 !important; }
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_data
def load_catalog() -> list[dict]:
    with DATA_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def as_float(value, default=0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def pill_class(score: float) -> str:
    if score >= 70:
        return "pill-green"
    if score >= 45:
        return "pill-amber"
    return "pill-red"


def product_card(product: dict, side: str, winner: bool, language: str) -> str:
    cls = "p-card-a" if side == "A" else "p-card-b"
    crown = " 🏆" if winner else ""
    positives = "".join(f'<div class="pc-item">✅ {escape(str(item))}</div>' for item in product.get("key_positives", [])[:4])
    negatives = "".join(f'<div class="pc-item">⚠️ {escape(str(item))}</div>' for item in product.get("key_negatives", [])[:3])
    summary = product["arabic_summary"] if language == "Arabic" else product["mom_summary"]
    summary_cls = "summary arabic" if language == "Arabic" else "summary"
    likes_label = "ما يميز المنتج" if language == "Arabic" else "What Parents Like"
    concerns_label = "ملاحظات" if language == "Arabic" else "Considerations"
    return (
        f'<div class="p-card {cls}">'
        f'<div class="p-card-title">{escape(product["name"])}{crown}</div>'
        '<div class="p-card-meta">'
        f'<b>Price:</b> {escape(product["price"])} &nbsp;·&nbsp; '
        f'<b>Rating:</b> {escape(product["rating"])} &nbsp;·&nbsp; '
        f'<b>Reviews:</b> {escape(product["review_count"])}'
        '</div>'
        f'<span class="pill {pill_class(as_float(product["confidence_score"]))}">🎯 {product["confidence_score"]:.0f}% Confidence</span>'
        f'<span class="pill {pill_class(as_float(product["sentiment_score"]) * 100)}">{escape(product["sentiment_label"])}</span>'
        f'<div class="{summary_cls}">{escape(summary)}</div>'
        '<div class="pc-grid">'
        f'<div class="pc-block"><div class="pc-head">{likes_label}</div>{positives}</div>'
        f'<div class="pc-block"><div class="pc-head">{concerns_label}</div>{negatives}</div>'
        '</div></div>'
    )


def render_gauge(value: float, title: str, color: str) -> go.Figure:
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            number={"suffix": "%", "font": {"size": 26, "color": "#1a1a2e"}},
            title={"text": title, "font": {"size": 13, "color": "#555572"}},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": color},
                "steps": [
                    {"range": [0, 45], "color": "#fee2e2"},
                    {"range": [45, 70], "color": "#fef3c7"},
                    {"range": [70, 100], "color": "#d1fae5"},
                ],
            },
        )
    )
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", height=220, margin=dict(t=35, b=10, l=20, r=20))
    return fig


def render_bars(result: dict) -> go.Figure:
    pa = result["product_a"]
    pb = result["product_b"]
    metrics = [
        ("Price/Value", "value_score", 10),
        ("Reviews", "sentiment_score", 1),
        ("Safety", "safety_score", 10),
        ("Quality", "quality_score", 10),
        ("Comfort", "comfort_score", 10),
    ]
    rows = [
        {
            "Metric": label,
            "Product A": round(as_float(pa[key]) / max_value * 100, 1),
            "Product B": round(as_float(pb[key]) / max_value * 100, 1),
        }
        for label, key, max_value in metrics
    ]
    df = pd.DataFrame(rows)
    fig = go.Figure()
    fig.add_trace(go.Bar(y=df["Metric"], x=df["Product A"], orientation="h", name="Product A", marker_color="#d94f6b"))
    fig.add_trace(go.Bar(y=df["Metric"], x=df["Product B"], orientation="h", name="Product B", marker_color="#2bb5ac"))
    fig.update_layout(
        barmode="group",
        xaxis=dict(range=[0, 100], title="Score (%)"),
        height=330,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=35, b=30),
        legend=dict(orientation="h", y=1.15),
    )
    return fig


def product_by_name(catalog: list[dict], name: str) -> dict:
    for product in catalog:
        if product["name"] == name:
            return dict(product)
    raise ValueError(f"Unknown product: {name}")


catalog = load_catalog()
categories = sorted({product["category"] for product in catalog})

st.markdown(
    """
<div class="hero">
  <h1>🌸 MomBuyer AI</h1>
  <p>A gentle product comparison assistant for mothers, focused on price, reviews, safety, comfort, and child-friendly value.</p>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown('<div class="section-label">Choose Products</div>', unsafe_allow_html=True)
language = st.radio(
    "Output language",
    ["English", "Arabic"],
    index=0,
    horizontal=True,
    key="output_language",
)

category = st.selectbox("Product category", categories, key="catalog_category_v2")
options = [product["name"] for product in catalog if product["category"] == category]
col1, col2 = st.columns(2)
with col1:
    product_a_name = st.selectbox("Product A", options, index=0, key=f"product_a_{category}")
with col2:
    default_b = 1 if len(options) > 1 else 0
    product_b_name = st.selectbox("Product B", options, index=default_b, key=f"product_b_{category}")
product_a = product_by_name(catalog, product_a_name)
product_b = product_by_name(catalog, product_b_name)

compare = st.button("Compare Products", use_container_width=True)

if compare:
    if product_a["name"] == product_b["name"]:
        st.session_state.pop("result", None)
        st.error("Same product is there. Please choose two different products.")
    else:
        st.session_state["result"] = run_rag_comparison(product_a, product_b)

if "result" not in st.session_state:
    st.info("Choose two products and click Compare Products to generate the bilingual recommendation.")
else:
    result = st.session_state["result"]
    pa = result["product_a"]
    pb = result["product_b"]
    comp = result["comparison"]
    is_a_winner = comp["winner"] == "Product A"

    recommendation_text = comp["buy_recommendation_ar"] if language == "Arabic" else comp["buy_recommendation"]
    recommendation_cls = "arabic" if language == "Arabic" else ""
    recommended_label = "الموصى به" if language == "Arabic" else "Recommended"

    st.markdown(
        f"""
<div class="winner">
  <div><strong>{recommended_label}:</strong> {escape(comp["winner_label"])}</div>
  <div class="{recommendation_cls}">{escape(recommendation_text)}</div>
</div>
""",
        unsafe_allow_html=True,
    )

    breakdown_label = "تفاصيل المنتجين" if language == "Arabic" else "Product Breakdown"
    st.markdown(f'<div class="section-label">{breakdown_label}</div>', unsafe_allow_html=True)
    card_a, card_b = st.columns(2)
    with card_a:
        st.markdown(product_card(pa, "A", is_a_winner, language), unsafe_allow_html=True)
    with card_b:
        st.markdown(product_card(pb, "B", not is_a_winner, language), unsafe_allow_html=True)

    st.markdown("<hr/>", unsafe_allow_html=True)
    verdict_label = "الحكم" if language == "Arabic" else "Verdict"
    verdict_text = comp["overall_verdict_ar"] if language == "Arabic" else comp["overall_verdict"]
    tip_label = "نصيحة للأم" if language == "Arabic" else "Mom tip"
    tip_text = comp["mom_tip_ar"] if language == "Arabic" else comp["mom_tip"]
    verdict_cls = "verdict arabic" if language == "Arabic" else "verdict"
    st.markdown(f'<div class="section-label">{verdict_label}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="{verdict_cls}">{escape(verdict_text)}<br><br><b>{tip_label}:</b> {escape(tip_text)}</div>', unsafe_allow_html=True)

    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown('<div class="section-label">Scores</div>', unsafe_allow_html=True)
    g1, g2, g3 = st.columns(3)
    with g1:
        st.plotly_chart(render_gauge(pa["confidence_score"], "Product A", "#d94f6b"), use_container_width=True)
    with g2:
        st.plotly_chart(render_gauge(comp["confidence_in_recommendation"], "Recommendation", "#6d5bd0"), use_container_width=True)
    with g3:
        st.plotly_chart(render_gauge(pb["confidence_score"], "Product B", "#2bb5ac"), use_container_width=True)

    st.plotly_chart(render_bars(result), use_container_width=True)

    st.markdown('<div class="section-label">Category Winners</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f'<div class="chip"><b>Price & Value</b>{escape(comp["price_winner"])}</div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="chip"><b>Reviews</b>{escape(comp["review_winner"])}</div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="chip"><b>Safety</b>{escape(comp["safety_winner"])}</div>', unsafe_allow_html=True)

    if comp.get("key_differentiators"):
        st.markdown("**Key differentiators**")
        for item in comp["key_differentiators"]:
            st.write(f"- {item}")
