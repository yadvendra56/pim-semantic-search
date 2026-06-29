# PIM Semantic Search — Live Demo Guide

> **Intelligent product search powered by OpenSearch, Sentence Transformers, and FastAPI**

---

## What This Project Does

This is a **Product Information Management (PIM) semantic search system** that goes beyond simple keyword matching. When you type *"red running shoes under ₹3000"*, the system:

1. **Parses your intent** (NLP parser extracts color=red, category=shoes, price_max=3000)
2. **Generates a semantic embedding** (Sentence Transformers turn your query into a 384-dim vector)
3. **Runs a hybrid search** in OpenSearch (vector similarity + BM25 keyword match)
4. **Returns ranked results** with synonyms expanded (e.g. "sneakers" also matches "running shoes")

---

## Project Structure

```
pim-semantic-search/
├── app/
│   ├── main.py              # FastAPI backend — all search endpoints
│   ├── embedder.py          # Sentence Transformer model wrapper
│   ├── nlp_parser.py        # Extracts filters from natural language queries
│   └── streamlit_app.py     # Interactive demo UI
├── data/
│   ├── products.csv         # Product dataset
│   └── generate_products.py # Script to generate sample products
├── scripts/
│   └── index_products.py    # Indexes products into OpenSearch with embeddings
├── synonyms.py              # Synonym expansion dictionary
├── requirements.txt
├── docker-compose.yml
├── run_demo.sh              # One-command local startup
└── README.md
```

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Search Engine | OpenSearch 2.11 | Stores products, runs hybrid search |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` | 384-dim semantic vectors |
| NLP Parsing | spaCy + custom rules | Extracts price/color/category from queries |
| Backend API | FastAPI | REST endpoints for search + similar products |
| Demo UI | Streamlit | Interactive search interface |
| Data Models | Pydantic | Request/response validation |

---

## Running the Demo

### Option A — Docker (Recommended, zero setup)

```bash
# Clone and enter the project
git clone <your-repo-url>
cd pim-semantic-search

# Start everything (OpenSearch + API + Streamlit UI)
docker-compose up --build

# First time only: index the products
docker exec pim-api python scripts/index_products.py
```

Open **http://localhost:8501** in your browser.

---

### Option B — Local (Manual)

#### Prerequisites

- Python 3.10+
- OpenSearch running locally on port 9200

**Step 1 — Start OpenSearch**

```bash
docker run -d \
  --name opensearch \
  -p 9200:9200 \
  -e discovery.type=single-node \
  -e DISABLE_SECURITY_PLUGIN=true \
  opensearchproject/opensearch:2.11.0
```

**Step 2 — Install dependencies**

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**Step 3 — Index products** (first time only)

```bash
# Generate sample products if products.csv doesn't exist
python data/generate_products.py

# Embed and index all products into OpenSearch
python scripts/index_products.py
```

This step takes 2–5 minutes — it encodes every product description into a vector.

**Step 4 — Start the API**

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

API is live at **http://localhost:8000**. Swagger docs at **http://localhost:8000/docs**.

**Step 5 — Start the Streamlit UI**

```bash
# In a new terminal, with venv activated
streamlit run app/streamlit_app.py
```

Open **http://localhost:8501** in your browser.

---

### One-command shortcut (local)

```bash
bash run_demo.sh    # starts everything
bash stop_demo.sh   # stops everything
```

---

## Demo Walkthrough

### 1. Semantic Search

Open the Streamlit UI at **http://localhost:8501** and try these queries:

| Query | What it demonstrates |
|-------|---------------------|
| `red running shoes` | Color + category extraction |
| `wireless headphones under 2000` | Price filter from natural language |
| `casual shirts for men size L` | Multi-attribute parsing |
| `laptop for video editing` | Intent-based semantic match |
| `something cozy for winter` | Vague query → semantic similarity |

### 2. Filter Overrides

The sidebar has **manual filter controls**. These override what the NLP extracts:
- Force a color, category, price range
- Useful to show: *"the NLP extracted these automatically, but you can also set them manually"*

### 3. Similar Products

Click **"Find Similar"** on any result card. This calls the `/similar` endpoint, which:
- Takes the product's embedding vector
- Runs a k-NN search for the nearest neighbors
- Returns products with similar descriptions/attributes

### 4. API Explorer

The auto-generated Swagger UI at **http://localhost:8000/docs** lets your mentor:
- Try API calls directly in the browser
- See the full request/response schema
- Test edge cases without the UI

---

## API Endpoints

### `POST /search`

Search for products using natural language.

```json
// Request
{
  "query": "red running shoes under 3000",
  "top_k": 10,
  "color_override": null,
  "category_override": null,
  "price_max_override": null,
  "price_min_override": null
}

// Response
{
  "results": [...],
  "parsed_filters": {
    "color": "red",
    "category": "shoes",
    "price_max": 3000
  },
  "total": 47,
  "query_time_ms": 82
}
```

### `POST /similar`

Find products similar to a given product.

```json
// Request
{ "product_id": "prod_12345", "top_k": 5 }
```

### `GET /health`

Returns API status and OpenSearch cluster health.

---

## How Semantic Search Works

```
User Query: "affordable wireless earbuds"
       │
       ▼
  NLP Parser (nlp_parser.py)
  → price_range: budget
  → category: earbuds / headphones
       │
       ▼
  Synonym Expansion (synonyms.py)
  → "earbuds" → ["earphones", "TWS", "in-ear headphones"]
       │
       ▼
  Embedder (embedder.py)
  → all-MiniLM-L6-v2 encodes query → 384-dim vector
       │
       ▼
  OpenSearch Hybrid Query
  ├─ kNN: vector similarity against indexed product embeddings
  └─ BM25: keyword match on name, description, tags
       │
       ▼
  Ranked Results (by combined score)
```

---

## Troubleshooting

**OpenSearch connection refused**
```bash
curl http://localhost:9200/_cluster/health
# Should return JSON with "status":"green" or "yellow"
```
If it fails, OpenSearch isn't running. Start it with the Docker command above.

**"Index not found" error**
```bash
python scripts/index_products.py
```
The index needs to be created and products need to be indexed before searching.

**Streamlit shows "Connection error"**
Make sure the FastAPI server is running on port 8000 before starting Streamlit.

**Slow first search**
The first query loads the Sentence Transformer model into memory (~500MB). Subsequent searches are fast (50–150ms).

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENSEARCH_HOST` | `localhost` | OpenSearch host |
| `OPENSEARCH_PORT` | `9200` | OpenSearch port |
| `API_BASE_URL` | `http://localhost:8000` | Used by Streamlit to call the API |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Sentence Transformer model name |

---

## Demo Tips for the Presentation

1. **Start with a vague query** like *"something for the gym"* to show semantic understanding
2. **Show the parsed filters panel** in the UI — explains what NLP extracted automatically
3. **Open Swagger docs** alongside to show the API is production-ready
4. **Use "Find Similar"** to demonstrate vector similarity — click a shoe, get more shoes
5. **Try a typo** like *"runnnig shoees"* — semantic search is tolerant, keyword search wouldn't be

---

*Built with FastAPI · OpenSearch · Sentence Transformers · Streamlit*