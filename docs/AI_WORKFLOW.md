# AI Tools And Workflow Transparency

## Goal

Build a child-focused product comparison app for mothers that follows the instructor requirements:

- use generated/local data
- do not scrape retailer websites
- avoid paid API requirements
- provide English and Arabic output
- document the AI workflow clearly

## Tools Used

| Tool | Purpose |
|---|---|
| Streamlit | Interactive web app interface |
| LangChain | Local document chunking for the RAG pipeline |
| Plotly | Confidence gauges and score charts |
| Pandas | Score table preparation for charts |
| Codex | Assisted with implementation, debugging, and documentation |

## Data Workflow

1. Product records are stored in `data/product_catalog.json`.
2. The user selects two products from the generated catalog or enters custom demo data.
3. Product fields include price, rating, review count, materials, safety notes, comfort notes, durability notes, and generated review samples.
4. No retailer URLs are accepted or scraped.

## RAG Workflow

1. Each product is converted into a local text document.
2. LangChain's `RecursiveCharacterTextSplitter` splits product documents into smaller chunks.
3. The app retrieves relevant local chunks using keyword matching for:
   - price
   - reviews
   - safety
   - comfort
   - quality
   - value
4. Retrieved chunks can be shown in the app using the sidebar toggle.

## Scoring Workflow

The recommendation uses explainable deterministic scoring:

| Factor | Weight |
|---|---:|
| Price / Value | 30% |
| Review sentiment | 30% |
| Safety | 15% |
| Quality | 15% |
| Comfort | 10% |

Review sentiment is estimated from positive and negative terms in generated review samples. Safety, comfort, and quality scores are based on product notes, materials, features, and rating.

## Multilingual Output

The app shows:

- English product summaries
- Arabic product summaries
- English recommendation
- Arabic recommendation
- English and Arabic verdict/tip

Arabic text uses fixed bilingual templates so the app works without paid translation APIs.

## Limitations

Because this app uses generated data, it is best viewed as a transparent classroom prototype. Real-world deployment would require verified product datasets, stronger review analysis, and careful validation of safety claims.
