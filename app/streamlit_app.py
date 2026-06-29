

import streamlit as st
from opensearchpy import OpenSearch
from embedder import get_embedding
from nlp_parser import parse_query, filters_to_display
from synonyms import expand_query
import time


st.set_page_config(
    page_title="PIM Semantic Search",
    page_icon="🔍",
    layout="wide"          
)


@st.cache_resource
def get_client():
    return OpenSearch(
        hosts=[{'host': 'opensearch', 'port': 9200}],
        use_ssl=False,
        verify_certs=False
    )

client = get_client()
INDEX = 'pim-products'


@st.cache_resource
def load_embedder():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer('all-MiniLM-L6-v2')

model = load_embedder()

def get_embedding_cached(text):
    return model.encode(text).tolist()



def run_search(query, top_k, color_filter, category_filter,
               price_min, price_max, min_rating):
    """
    Runs the full semantic search pipeline:
    1. Parse NLP filters from query
    2. Apply manual sidebar filters (override NLP if user set them)
    3. Expand query with synonyms
    4. Embed query to vector
    5. Run hybrid search in OpenSearch
    6. Return results
    """
    start = time.time()

    
    parsed = parse_query(query)

    
    if color_filter != "Any":
        parsed["color"] = color_filter
    if category_filter != "Any":
        parsed["category"] = category_filter.lower()
    if price_min > 0:
        parsed["price_min"] = price_min
    if price_max < 200000:
        parsed["price_max"] = price_max
    if min_rating > 0:
        parsed["rating_min"] = min_rating

    
    expanded = expand_query(parsed["clean_query"])

  
    vector = get_embedding_cached(expanded)

    
    knn_query = {
        "knn": {
            "embedding": {
                "vector": vector,
                "k": top_k * 3
            }
        }
    }

    filters = []
    if parsed.get("color"):
        filters.append({"term": {"color": parsed["color"]}})
    if parsed.get("category"):
        filters.append({"term": {"category": parsed["category"]}})
    if parsed.get("price_min") is not None:
        filters.append({"range": {"price": {"gte": parsed["price_min"]}}})
    if parsed.get("price_max") is not None:
        filters.append({"range": {"price": {"lte": parsed["price_max"]}}})
    if parsed.get("rating_min") is not None:
        filters.append({"range": {"rating": {"gte": parsed["rating_min"]}}})

    if filters:
        search_body = {
            "size": top_k,
            "query": {
                "bool": {
                    "must":   [knn_query],
                    "filter": filters
                }
            },
            "_source": {"excludes": ["embedding"]}
        }
    else:
        search_body = {
            "size": top_k,
            "query": knn_query,
            "_source": {"excludes": ["embedding"]}
        }

    try:
        response = client.search(index=INDEX, body=search_body)
        hits = response['hits']['hits']
        elapsed = round((time.time() - start) * 1000)
        return hits, parsed, expanded, elapsed
    except Exception as e:
        st.error(f"Search error: {e}")
        return [], parsed, expanded, 0



def get_similar(product_id, top_k=4):
    """Fetches similar products for a given product ID."""
    try:
        doc = client.get(index=INDEX, id=product_id)
        vector = doc['_source'].get('embedding')
        if not vector:
            return []

        response = client.search(index=INDEX, body={
            "size": top_k + 1,
            "query": {"knn": {"embedding": {"vector": vector, "k": top_k + 1}}},
            "_source": {"excludes": ["embedding"]}
        })

        return [
            hit for hit in response['hits']['hits']
            if str(hit['_id']) != str(product_id)
        ][:top_k]
    except:
        return []



st.title("PIM Semantic Search")
st.caption("Intelligent product search · OpenSearch + Sentence-BERT · 10,000 products")


st.divider()



with st.sidebar:
    st.header("Filters")
    st.caption("These override filters extracted from your query")

    
    category_filter = st.selectbox(
        "Category",
        ["Any", "Electronics", "Clothing", "Footwear", "Furniture", "Accessories"]
    )

   
    color_filter = st.selectbox(
        "Color",
        ["Any", "Black", "White", "Red", "Blue", "Navy Blue", "Green",
         "Yellow", "Pink", "Purple", "Grey", "Brown", "Gold", "Silver",
         "Maroon", "Teal", "Beige", "Rust", "Olive", "Mustard"]
    )

    
    st.subheader("Price range (₹)")
    price_range = st.slider(
        "Price",
        min_value=0,
        max_value=200000,
        value=(0, 200000),   
        step=500,
        label_visibility="collapsed"   
    )
    price_min, price_max = price_range

  
    min_rating = st.slider(
        "Minimum rating",
        min_value=0.0,
        max_value=5.0,
        value=0.0,
        step=0.5
    )

   
    top_k = st.slider(
        "Number of results",
        min_value=5,
        max_value=30,
        value=10,
        step=5
    )

    st.divider()

    st.subheader("Try these queries")
    examples = [
        "comfortable running shoes",
        "affordable men's black jacket for winter",
        "red color products",
        "products above 500",
        "wireless headphones with good battery",
        "sofa for living room",
        "premium leather wallet",
        "women's ethnic wear for festival",
    ]
    
    for ex in examples:
        if st.button(ex, use_container_width=True):
            
            st.session_state["query_input"] = ex



default_query = st.session_state.get("query_input", "")

query = st.text_input(
    "Search products",
    value=default_query,
    placeholder='Try: "affordable men\'s black leather jacket for winter"',
    label_visibility="collapsed"
)


col1, col2 = st.columns([1, 6])
with col1:
    search_clicked = st.button("Search", type="primary", use_container_width=True)
with col2:
    st.caption("Press Enter or click Search")


if (search_clicked or query) and query.strip():

    hits, parsed, expanded, elapsed_ms = run_search(
        query, top_k, color_filter, category_filter,
        price_min, price_max, min_rating
    )

    
    meta_col1, meta_col2, meta_col3 = st.columns(3)

    with meta_col1:
        st.metric("Results found", len(hits))
    with meta_col2:
        st.metric("Search time", f"{elapsed_ms}ms")
    with meta_col3:
        filters_found = filters_to_display(parsed)
        st.metric("Filters extracted", len(filters_found))

    
    if filters_found:
        st.write("**Filters auto-extracted from your query:**")
        tag_cols = st.columns(len(filters_found))
        for i, (k, v) in enumerate(filters_found.items()):
            with tag_cols[i]:
                st.success(f"{k}: {v}")

    
    if expanded != parsed["clean_query"] and len(expanded) > len(parsed["clean_query"]):
        with st.expander("Synonym expansion applied"):
            st.caption(f"Original: {parsed['clean_query']}")
            st.caption(f"Expanded: {expanded}")

    st.divider()

    
    if not hits:
        st.warning("No products found. Try a different query or adjust filters.")
    else:
        
        cols_per_row = 3

        for i in range(0, len(hits), cols_per_row):
            
            row_cols = st.columns(cols_per_row)

           
            for j, col in enumerate(row_cols):
                result_index = i + j
                if result_index >= len(hits):
                    break   

                hit = hits[result_index]
                src = hit['_source']
                score = round(hit['_score'], 3)

                with col:
                    
                    with st.container(border=True):

                        
                        st.markdown(f"**{src.get('name', 'Unknown')}**")

                        
                        score_pct = min(round(score * 100), 100)
                        st.progress(
                            score_pct / 100,
                            text=f"Relevance: {score_pct}%"
                        )

                        
                        details = {
                            "Brand":    src.get('brand', '-'),
                            "Category": src.get('category', '-').title(),
                            "Price":    f"₹{src.get('price', 0):,.0f}",
                            "Color":    src.get('color', '-'),
                            "Rating":   f"{src.get('rating', 0)} / 5.0",
                            "Stock":    src.get('stock', 0),
                        }

                        for label, value in details.items():
                            detail_col1, detail_col2 = st.columns([1, 1.5])
                            with detail_col1:
                                st.caption(label)
                            with detail_col2:
                                st.caption(str(value))

                        
                        with st.expander("Description"):
                            st.caption(src.get('description', 'No description'))

                       
                        if st.button(
                            "Similar products",
                            key=f"sim_{hit['_id']}_{i}_{j}",
                            use_container_width=True
                        ):
                            
                            st.session_state[f"show_similar"] = hit['_id']
                            st.session_state[f"similar_name"] = src.get('name')

    
    if "show_similar" in st.session_state:
        product_id = st.session_state["show_similar"]
        product_name = st.session_state.get("similar_name", "this product")

        st.divider()
        st.subheader(f"Products similar to: {product_name}")

        similar_hits = get_similar(product_id, top_k=4)

        if similar_hits:
            sim_cols = st.columns(4)
            for idx, hit in enumerate(similar_hits):
                src = hit['_source']
                with sim_cols[idx]:
                    with st.container(border=True):
                        st.markdown(f"**{src.get('name', '')}**")
                        st.caption(f"₹{src.get('price', 0):,.0f}")
                        st.caption(f"{src.get('color', '')} · {src.get('rating', '')}/5")
        else:
            st.info("No similar products found.")

     
        if st.button("Clear similar products"):
            del st.session_state["show_similar"]
            st.rerun()


else:
    st.info(
        "Type a natural language query above to search 10,000 products. "
        "Try something like: **'affordable men's black jacket for winter'** "
        "and watch the AI extract color, price and category automatically."
    )

    st.divider()
    stat1, stat2, stat3, stat4 = st.columns(4)
    with stat1:
        st.metric("Total products", "10,000")
    with stat2:
        st.metric("Categories", "5")
    with stat3:
        st.metric("Embedding dimensions", "384")
    with stat4:
        st.metric("Use cases", "6")