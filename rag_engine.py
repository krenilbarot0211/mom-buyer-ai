"""
Local RAG and scoring engine for MomBuyer AI.

This version intentionally does not scrape retailer sites and does not require a
paid API key. It compares products from a generated/local catalog using:
- LangChain text splitting for document chunks
- keyword retrieval over local chunks
- transparent scoring rules focused on price and reviews
"""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Iterable

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

POSITIVE_TERMS = {
    "comfortable",
    "soft",
    "safe",
    "sturdy",
    "durable",
    "lightweight",
    "easy",
    "washable",
    "breathable",
    "adjustable",
    "supportive",
    "value",
    "gentle",
    "leakproof",
    "reliable",
    "padded",
}

NEGATIVE_TERMS = {
    "heavy",
    "expensive",
    "rough",
    "leak",
    "leaks",
    "small",
    "tight",
    "weak",
    "difficult",
    "unsafe",
    "uncomfortable",
    "thin",
    "odor",
    "hard",
}

SAFETY_TERMS = {
    "bpa-free",
    "non-toxic",
    "certified",
    "rounded",
    "secure",
    "anti-slip",
    "hypoallergenic",
    "food-grade",
    "ergonomic",
}

COMFORT_TERMS = {
    "soft",
    "padded",
    "breathable",
    "adjustable",
    "lightweight",
    "ergonomic",
    "comfortable",
    "supportive",
}

QUALITY_TERMS = {
    "durable",
    "sturdy",
    "washable",
    "reinforced",
    "steel",
    "cotton",
    "warranty",
    "strong",
    "premium",
}


def product_to_document_text(product: dict) -> str:
    """Convert a product dict into a readable local document."""
    reviews = "\n".join(f"- {review}" for review in product.get("reviews", []))
    features = ", ".join(product.get("features", []))
    safety_notes = ", ".join(product.get("safety_notes", []))
    return f"""
Product: {product.get('name')}
Category: {product.get('category')}
Age range: {product.get('age_range')}
Price: {product.get('currency', '₹')}{product.get('price')}
Rating: {product.get('rating')}/5
Review count: {product.get('review_count')}
Materials: {product.get('materials')}
Features: {features}
Safety notes: {safety_notes}
Comfort notes: {product.get('comfort_notes')}
Durability notes: {product.get('durability_notes')}
Generated review samples:
{reviews}
Data source: {product.get('source', 'Generated dataset')}
""".strip()


def build_local_documents(products: Iterable[dict]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=650, chunk_overlap=80)
    docs: list[Document] = []
    for product in products:
        chunks = splitter.create_documents(
            [product_to_document_text(product)],
            metadatas=[{"product_id": product["id"], "product_name": product["name"]}],
        )
        docs.extend(chunks)
    return docs


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z][a-zA-Z\-]+", text.lower())


def keyword_retrieve(products: list[dict], query: str, k: int = 6) -> list[Document]:
    """Retrieve relevant chunks from local product data."""
    docs = build_local_documents(products)
    query_terms = Counter(tokenize(query))
    scored = []
    for doc in docs:
        doc_terms = Counter(tokenize(doc.page_content))
        score = sum(doc_terms[term] * weight for term, weight in query_terms.items())
        if score:
            scored.append((score, doc))
    if not scored:
        scored = [(1, doc) for doc in docs]
    return [doc for _, doc in sorted(scored, key=lambda item: item[0], reverse=True)[:k]]


def sentiment_score(reviews: list[str]) -> tuple[float, str, list[str], list[str]]:
    text = " ".join(reviews).lower()
    tokens = tokenize(text)
    positives = [term for term in POSITIVE_TERMS if term in tokens or term in text]
    negatives = [term for term in NEGATIVE_TERMS if term in tokens or term in text]
    pos_count = sum(text.count(term) for term in POSITIVE_TERMS)
    neg_count = sum(text.count(term) for term in NEGATIVE_TERMS)
    score = (pos_count + 1) / (pos_count + neg_count + 2)
    if score >= 0.68:
        label = "Positive"
    elif score >= 0.45:
        label = "Mixed"
    else:
        label = "Negative"
    return round(score, 2), label, positives[:4], negatives[:3]


def term_score(product: dict, terms: set[str], baseline: float = 5.5) -> float:
    text = product_to_document_text(product).lower()
    hits = sum(1 for term in terms if term in text)
    rating_bonus = (float(product.get("rating", 3.5)) - 3.5) * 0.9
    score = baseline + hits * 0.7 + rating_bonus
    return round(max(1.0, min(10.0, score)), 1)


def value_score(product: dict, peer: dict) -> float:
    price = max(float(product.get("price", 1)), 1)
    peer_price = max(float(peer.get("price", price)), 1)
    rating = float(product.get("rating", 3.5))
    review_factor = min(math.log10(max(int(product.get("review_count", 1)), 1) + 1), 4) / 4
    price_advantage = peer_price / price
    raw = 4.8 + (rating - 3.5) * 1.2 + review_factor * 1.5 + (price_advantage - 1) * 2.2
    return round(max(1.0, min(10.0, raw)), 1)


def confidence_score(value: float, sentiment: float, safety: float, quality: float, comfort: float) -> float:
    score = (
        value * 10 * 0.30
        + sentiment * 100 * 0.30
        + safety * 10 * 0.15
        + quality * 10 * 0.15
        + comfort * 10 * 0.10
    )
    return round(max(0, min(100, score)), 0)


def analyze_product(product: dict, peer: dict) -> dict:
    sentiment, sentiment_label, positives, negatives = sentiment_score(product.get("reviews", []))
    safety = term_score(product, SAFETY_TERMS)
    quality = term_score(product, QUALITY_TERMS)
    comfort = term_score(product, COMFORT_TERMS)
    value = value_score(product, peer)
    confidence = confidence_score(value, sentiment, safety, quality, comfort)
    features = product.get("features", [])

    key_positives = positives or features[:3] or ["clear product details available"]
    key_negatives = negatives or ["no major concern in generated reviews"]

    return {
        "id": product["id"],
        "name": product["name"],
        "price": f"{product.get('currency', '₹')}{product.get('price')}",
        "price_numeric": float(product.get("price", 0)),
        "rating": f"{product.get('rating')}/5",
        "review_count": str(product.get("review_count", "N/A")),
        "sentiment_score": sentiment,
        "sentiment_label": sentiment_label,
        "key_positives": key_positives[:4],
        "key_negatives": key_negatives[:3],
        "safety_score": safety,
        "quality_score": quality,
        "value_score": value,
        "comfort_score": comfort,
        "confidence_score": confidence,
        "recommendation_strength": recommendation_strength(confidence),
        "mom_summary": english_product_summary(product, confidence, sentiment_label),
        "arabic_summary": arabic_product_summary(product, confidence, sentiment_label),
    }


def recommendation_strength(score: float) -> str:
    if score >= 80:
        return "Highly Recommended"
    if score >= 66:
        return "Recommended"
    if score >= 50:
        return "Neutral"
    return "Not Recommended"


def english_product_summary(product: dict, confidence: float, sentiment_label: str) -> str:
    return (
        f"{product['name']} is a {sentiment_label.lower()} option with a {confidence:.0f}% buy-confidence score. "
        f"It is strongest for {', '.join(product.get('features', [])[:2])}, based on the generated review data."
    )


def arabic_product_summary(product: dict, confidence: float, sentiment_label: str) -> str:
    sentiment_ar = {"Positive": "إيجابية", "Mixed": "مختلطة", "Negative": "سلبية"}.get(sentiment_label, "غير واضحة")
    return (
        f"{product['name']} خيار بتقييم مراجعات {sentiment_ar} مع درجة ثقة {confidence:.0f}٪. "
        "يعتمد التقييم على السعر والمراجعات والسلامة والراحة في البيانات المحلية."
    )


def compare_products(product_a: dict, product_b: dict) -> dict:
    pa = analyze_product(product_a, product_b)
    pb = analyze_product(product_b, product_a)

    a_wins = pa["confidence_score"] >= pb["confidence_score"]
    winner = "Product A" if a_wins else "Product B"
    winner_data = pa if a_wins else pb
    loser_data = pb if a_wins else pa

    price_winner = "Product A" if pa["price_numeric"] <= pb["price_numeric"] else "Product B"
    review_winner = "Product A" if (pa["sentiment_score"], float(product_a["rating"])) >= (pb["sentiment_score"], float(product_b["rating"])) else "Product B"
    safety_winner = "Product A" if pa["safety_score"] >= pb["safety_score"] else "Product B"
    confidence_gap = abs(pa["confidence_score"] - pb["confidence_score"])
    recommendation_confidence = round(min(96, 62 + confidence_gap * 1.15), 0)

    context_docs = keyword_retrieve(
        [product_a, product_b],
        "price reviews safety comfort quality value child mother",
        k=8,
    )

    return {
        "product_a": pa,
        "product_b": pb,
        "comparison": {
            "winner": winner,
            "winner_label": winner_data["name"],
            "price_winner": price_winner,
            "review_winner": review_winner,
            "safety_winner": safety_winner,
            "overall_verdict": (
                f"{winner_data['name']} is the better choice because it has a stronger balance of price, review sentiment, "
                f"and child-focused usability. {loser_data['name']} can still be considered if its specific features matter more, "
                "but the final confidence score favors the recommended product."
            ),
            "overall_verdict_ar": (
                f"الاختيار الأفضل هو {winner_data['name']} لأنه يحقق توازناً أقوى بين السعر والمراجعات والراحة والسلامة. "
                f"يمكن التفكير في {loser_data['name']} إذا كانت ميزاته المحددة أهم، لكن درجة الثقة النهائية تميل للمنتج الموصى به."
            ),
            "buy_recommendation": (
                f"Buy {winner_data['name']} if your main decision factors are price and reviews. "
                f"It scored {winner_data['confidence_score']:.0f}% versus {loser_data['confidence_score']:.0f}%."
            ),
            "buy_recommendation_ar": (
                f"ننصح بشراء {winner_data['name']} إذا كان السعر والمراجعات هما العاملين الأهم. "
                f"حصل على {winner_data['confidence_score']:.0f}٪ مقابل {loser_data['confidence_score']:.0f}٪."
            ),
            "confidence_in_recommendation": recommendation_confidence,
            "key_differentiators": key_differentiators(pa, pb),
            "mom_tip": "For child products, do not choose by price alone. Check fit, age range, cleaning needs, and whether reviews mention daily comfort.",
            "mom_tip_ar": "عند شراء منتجات للأطفال، لا تعتمدي على السعر فقط. راجعي المقاس والعمر المناسب وسهولة التنظيف وهل تذكر المراجعات الراحة في الاستخدام اليومي.",
        },
        "retrieved_context": [
            {
                "product": doc.metadata.get("product_name"),
                "text": doc.page_content,
            }
            for doc in context_docs
        ],
        "scores_explanation": {
            "sentiment_score_info": "0.0-1.0 from generated review positive/negative terms",
            "safety_score_info": "0.0-10.0 from safety terms, materials, certifications, and rating",
            "quality_score_info": "0.0-10.0 from durability/build-quality terms and rating",
            "value_score_info": "0.0-10.0 from price advantage, rating, and review volume",
            "comfort_score_info": "0.0-10.0 from comfort/ease-of-use terms and rating",
            "confidence_score_info": "0.0-100.0 weighted score: price/value 30%, reviews 30%, safety 15%, quality 15%, comfort 10%",
        },
        "_meta": {
            "data_source": "Generated local dataset; no retailer scraping",
            "api_required": "No",
            "rag_method": "LangChain text chunks + local keyword retrieval",
        },
    }


def key_differentiators(pa: dict, pb: dict) -> list[str]:
    diffs = []
    if pa["price_numeric"] != pb["price_numeric"]:
        cheaper = "Product A" if pa["price_numeric"] < pb["price_numeric"] else "Product B"
        diffs.append(f"{cheaper} has the lower price")
    if pa["sentiment_score"] != pb["sentiment_score"]:
        stronger = "Product A" if pa["sentiment_score"] > pb["sentiment_score"] else "Product B"
        diffs.append(f"{stronger} has stronger review sentiment")
    if pa["safety_score"] != pb["safety_score"]:
        safer = "Product A" if pa["safety_score"] > pb["safety_score"] else "Product B"
        diffs.append(f"{safer} has stronger safety signals")
    if pa["comfort_score"] != pb["comfort_score"]:
        comfy = "Product A" if pa["comfort_score"] > pb["comfort_score"] else "Product B"
        diffs.append(f"{comfy} looks more comfortable for daily use")
    return diffs[:4]


def run_rag_comparison(product_a: dict, product_b: dict, *_, **__) -> dict:
    """Backward-compatible entry point used by the Streamlit app."""
    return compare_products(product_a, product_b)
