# MomBuyer AI - Local RAG Product Comparator

MomBuyer AI is a Streamlit app that helps mothers compare two child-focused products using generated/local data. It is designed for the instructor requirements:

- No retailer scraping
- No paid API key required
- Bring/generate your own data
- English and Arabic output
- Transparent AI tools and workflow documentation

#video



https://github.com/user-attachments/assets/a60a8de9-c8a8-4241-b493-ab8572fc4c29






## How To Run

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open:

```text
http://localhost:8501
```

## Project Structure

```text
mombuyer-ai/
├── app.py
├── rag_engine.py
├── data/
│   └── product_catalog.json
├── docs/
│   └── AI_WORKFLOW.md
├── requirements.txt
└── README.md
```

## Data Source

The app uses generated product records in `data/product_catalog.json`. The dataset includes:

- baby carriers
- school bags
- water bottles
- price, rating, review count
- materials and child-safety notes
- generated review samples

No live retailer pages are scraped or loaded.

## RAG Method

The RAG pipeline is local and explainable:

1. Each product record is converted into a local text document.
2. LangChain's `RecursiveCharacterTextSplitter` splits documents into chunks.
3. A keyword retriever selects chunks related to price, reviews, safety, comfort, and quality.
4. A deterministic scoring engine compares both products.
5. The app shows English and Arabic recommendations.

## Scoring Weights

| Factor | Weight |
|---|---:|
| Price / Value | 30% |
| Reviews / Sentiment | 30% |
| Safety | 15% |
| Quality | 15% |
| Comfort | 10% |

## AI Tools And Transparency

This project was developed with help from Codex for coding, debugging, and documentation. The final app does not require a paid LLM API. It uses transparent local scoring and fixed bilingual templates so the output can be explained during grading.
