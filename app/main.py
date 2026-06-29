
import time                     # for measuring how long searches take
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional     # Optional means a field can be None
from opensearchpy import OpenSearch

# Import our two new modules from today
from app.embedder import get_embedding
from app.nlp_parser import parse_query, filters_to_display
from app.synonyms import expand_query


# ── CREATE THE APP ───────────────────────────────────────────────────────
app = FastAPI(
    title="PIM Semantic Search API",
    description="Intelligent product search using OpenSearch + Sentence-BERT",
    version="2.0.0"
)

# ── CONNECT TO OPENSEARCH ────────────────────────────────────────────────
client = OpenSearch(
    hosts=[{'host': 'opensearch', 'port': 9200}],
    use_ssl=False,
    verify_certs=False
)

INDEX = 'pim-products'


# ── REQUEST AND RESPONSE MODELS ──────────────────────────────────────────
# Pydantic models define the shape of data that goes in and out of the API.
# FastAPI uses these to validate input automatically.

class SearchRequest(BaseModel):
    # The user's natural language query — required
    query: str

    # How many results to return — optional, defaults to 10
    top_k: int = 10

    # Manual filter overrides — optional
    # If the user provides these, they override what the NLP parser extracts.
    # e.g. a frontend could pass color="Red" from a dropdown
    color_override:    Optional[str] = None
    category_override: Optional[str] = None
    price_max_override: Optional[float] = None
    price_min_override: Optional[float] = None


class SimilarRequest(BaseModel):
    # For the /similar endpoint — find products like this one
    product_id: str
    top_k: int = 6


# ════════════════════════════════════════════════════════════════════════
# ENDPOINT 1: /search  — the main semantic search
# ════════════════════════════════════════════════════════════════════════
@app.post("/search")
def search(request: SearchRequest):
    """
    Main search endpoint. Accepts a natural language query,
    extracts filters automatically, and returns ranked results.

    Example request body:
    {
        "query": "affordable men's black leather jacket for winter",
        "top_k": 10
    }
    """
    # Record start time so we can report how long the search took
    start_time = time.time()

    # ── STEP 1: Parse the natural language query ─────────────────────────
    # parse_query returns a dict like:
    # { "clean_query": "men's leather jacket", "color": "Black", "price_max": 5000, ... }
    parsed = parse_query(request.query)

    # ── STEP 2: Apply manual overrides if provided ───────────────────────
    # If the frontend sends explicit filters, they take priority over NLP
    if request.color_override:
        parsed["color"] = request.color_override
    if request.category_override:
        parsed["category"] = request.category_override
    if request.price_max_override is not None:
        parsed["price_max"] = request.price_max_override
    if request.price_min_override is not None:
        parsed["price_min"] = request.price_min_override

    # ── STEP 3: Expand the clean query with synonyms ─────────────────────
    # e.g. "men's leather jacket" → "men's leather jacket coat blazer outerwear"
    expanded_query = expand_query(parsed["clean_query"])

    # ── STEP 4: Convert the expanded query to a vector ───────────────────
    # Sentence-BERT turns "men's leather jacket coat blazer" into 384 numbers
    query_vector = get_embedding(expanded_query)

    # ── STEP 5: Build the OpenSearch query ───────────────────────────────
    # This is the HYBRID SEARCH — semantic (knn) + structured (filter) combined.
    # The "must" clause finds semantically similar products.
    # The "filter" clause narrows results by exact fields (color, price, etc.)
    # Both must be satisfied — a product must be semantically relevant
    # AND match the filters.

    # Start with the semantic search part
    # We ask for more results than needed (top_k * 3) so we have
    # enough to filter down. After filters, we take the final top_k.
    knn_query = {
        "knn": {
            "embedding": {
                "vector": query_vector,
                "k": request.top_k * 3   # fetch extra for post-filter ranking
            }
        }
    }

    # Build the filter list — only add filters that were actually extracted
    filters = []

    if parsed.get("color"):
        # "term" filter = exact match. "Navy Blue" must match exactly.
        filters.append({"term": {"color": parsed["color"]}})

    if parsed.get("category"):
        filters.append({"term": {"category": parsed["category"]}})

    if parsed.get("price_max") is not None:
        # "range" filter = OpenSearch supports lt (less than), lte, gt, gte
        filters.append({"range": {"price": {"lte": parsed["price_max"]}}})

    if parsed.get("price_min") is not None:
        filters.append({"range": {"price": {"gte": parsed["price_min"]}}})

    if parsed.get("rating_min") is not None:
        filters.append({"range": {"rating": {"gte": parsed["rating_min"]}}})

    # Combine semantic + filter into one OpenSearch query
    if filters:
        # bool query: "must" = semantic match, "filter" = structured filters
        search_body = {
            "size": request.top_k,
            "query": {
                "bool": {
                    "must":   [knn_query],   # must match semantically
                    "filter": filters         # must also pass these filters
                }
            },
            # Don't return the 384-number embedding in the response
            "_source": {
                "excludes": ["embedding"]
            }
        }
    else:
        # No filters — pure semantic search
        search_body = {
            "size": request.top_k,
            "query": knn_query,
            "_source": {"excludes": ["embedding"]}
        }

    # ── STEP 6: Execute the search ───────────────────────────────────────
    try:
        response = client.search(index=INDEX, body=search_body)
    except Exception as e:
        # If OpenSearch is down or the query is malformed, return a clear error
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

    # ── STEP 7: Format and return results ───────────────────────────────
    hits = response['hits']['hits']
    elapsed_ms = round((time.time() - start_time) * 1000)  # convert to ms

    results = []
    for hit in hits:
        src = hit['_source']
        results.append({
            "score":       round(hit['_score'], 4),
            "id":          src.get("id"),
            "name":        src.get("name"),
            "brand":       src.get("brand"),
            "category":    src.get("category"),
            "price":       src.get("price"),
            "color":       src.get("color"),
            "rating":      src.get("rating"),
            "description": src.get("description"),
        })

    # Return everything the frontend needs, plus debug info
    return {
        "query":            request.query,
        "clean_query":      parsed["clean_query"],
        "expanded_query":   expanded_query,
        "filters_applied":  filters_to_display(parsed),
        "total_results":    len(results),
        "search_time_ms":   elapsed_ms,
        "results":          results
    }


# ════════════════════════════════════════════════════════════════════════
# ENDPOINT 2: /similar/{product_id} — related products (Use Case 4)
# ════════════════════════════════════════════════════════════════════════
@app.get("/similar/{product_id}")
def get_similar(product_id: str, top_k: int = 6):
    """
    Given a product ID, returns the most similar products.
    Powers the "customers also viewed" / related products feature.

    How it works:
    1. Fetch the product's existing embedding vector from OpenSearch
    2. Use that vector as the query — find other products close to it
    3. Exclude the product itself from results
    """
    # ── STEP 1: Fetch the source product ─────────────────────────────────
    try:
        doc = client.get(index=INDEX, id=product_id)
    except Exception:
        raise HTTPException(status_code=404, detail=f"Product {product_id} not found")

    source = doc['_source']
    source_vector = source.get("embedding")

    if not source_vector:
        raise HTTPException(status_code=500, detail="Product has no embedding stored")

    # ── STEP 2: Search for similar products using the stored vector ───────
    search_body = {
        "size": top_k + 1,    # +1 because we'll remove the product itself
        "query": {
            "knn": {
                "embedding": {
                    "vector": source_vector,
                    "k": top_k + 1
                }
            }
        },
        "_source": {"excludes": ["embedding"]}
    }

    response = client.search(index=INDEX, body=search_body)

    # ── STEP 3: Filter out the source product and format results ──────────
    results = []
    for hit in response['hits']['hits']:
        # Skip the product itself — it will be the closest match (score ≈ 1.0)
        if str(hit['_id']) == str(product_id):
            continue
        src = hit['_source']
        results.append({
            "score":    round(hit['_score'], 4),
            "id":       src.get("id"),
            "name":     src.get("name"),
            "brand":    src.get("brand"),
            "category": src.get("category"),
            "price":    src.get("price"),
            "color":    src.get("color"),
            "rating":   src.get("rating"),
        })

    return {
        "source_product": {
            "id":       source.get("id"),
            "name":     source.get("name"),
            "category": source.get("category"),
        },
        "similar_products": results[:top_k]
    }


# ════════════════════════════════════════════════════════════════════════
# ENDPOINT 3: /products/{product_id} — get a single product
# ════════════════════════════════════════════════════════════════════════
@app.get("/products/{product_id}")
def get_product(product_id: str):
    """
    Returns all fields for a single product by ID.
    Useful for the frontend to show a full product page.
    """
    try:
        doc = client.get(index=INDEX, id=product_id)
        src = doc['_source']
        # Remove the vector from the response — not useful for display
        src.pop("embedding", None)
        return src
    except Exception:
        raise HTTPException(status_code=404, detail=f"Product {product_id} not found")


# ════════════════════════════════════════════════════════════════════════
# ENDPOINT 4: /health — check if everything is running
# ════════════════════════════════════════════════════════════════════════
@app.get("/health")
def health():
    """
    Returns the status of the API and OpenSearch connection.
    Always check this first if something seems broken.
    """
    try:
        # Ping OpenSearch — if this fails, OpenSearch is down
        os_health = client.cluster.health()
        os_status = os_health.get("status", "unknown")

        # Check the product index exists and count documents
        count_response = client.count(index=INDEX)
        product_count = count_response.get("count", 0)

        return {
            "api_status":       "running",
            "api_version":      "2.0.0",
            "opensearch_status": os_status,
            "products_indexed": product_count,
        }
    except Exception as e:
        return {
            "api_status":        "running",
            "opensearch_status": "unreachable",
            "error":             str(e)
        }


# ════════════════════════════════════════════════════════════════════════
# ENDPOINT 5: / — root, quick sanity check
# ════════════════════════════════════════════════════════════════════════
@app.get("/")
def root():
    return {
        "message": "PIM Semantic Search API v2.0 is live",
        "endpoints": {
            "search":     "POST /search",
            "similar":    "GET  /similar/{product_id}",
            "product":    "GET  /products/{product_id}",
            "health":     "GET  /health",
            "docs":       "GET  /docs"
        }
    }