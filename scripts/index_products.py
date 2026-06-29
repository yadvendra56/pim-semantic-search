import os
import pandas as pd
from opensearchpy import OpenSearch
import sys
sys.path.append('.')
from app.embedder import get_embedding


host = 'opensearch'
client = OpenSearch(
    hosts=[{'host': host, 'port': 9200}],
    use_ssl=False,
    verify_certs=False
)

index_name = 'pim-products'


index_body = {
    "settings": {
        "index": {
            "knn": True,
            "knn.algo_param.ef_search": 100
        }
    },
    "mappings": {
        "properties": {
            "id":          {"type": "keyword"},
            "name":        {"type": "text"},
            "description": {"type": "text"},
            "category":    {"type": "keyword"},
            "brand":       {"type": "keyword"},
            "price":       {"type": "float"},
            "color":       {"type": "keyword"},
            "rating":      {"type": "float"},
            "stock":       {"type": "integer"},
            "embedding": {
                "type": "knn_vector",
                "dimension": 384,
                "method": {
                    "name": "hnsw",
                    "space_type": "l2",     
                    "engine": "nmslib"       
                }
            }
        }
    }
}


if client.indices.exists(index=index_name):
    client.indices.delete(index=index_name)
    print("Deleted old index.")


client.indices.create(index=index_name, body=index_body)
print("Created new index.")


df = pd.read_csv('data/products.csv')
print(f"Loaded {len(df)} products. Starting indexing...")

BATCH_SIZE = 100

def index_batch(batch):
    body = []

    for doc in batch:
        body.append({"index": {"_index": index_name, "_id": doc["id"]}})
        body.append(doc)

    response = client.bulk(body=body)

   
    if response.get("errors"):
        print("⚠️ Some documents failed to index")


batch = []

for i, row in df.iterrows():
    text_to_embed = f"{row['name']} {row['description']}"
    embedding_vector = get_embedding(text_to_embed)

    document = {
        "id":          str(row['id']),
        "name":        row['name'],
        "description": row['description'],
        "category":    row['category'],
        "brand":       str(row['brand']),
        "price":       float(row['price']),
        "color":       row['color'],
        "rating":      float(row['rating']),
        "stock":       int(row['stock']),
        "embedding":   embedding_vector
    }

    batch.append(document)

    if len(batch) == BATCH_SIZE:
        index_batch(batch)
        batch = []
        print(f"Indexed {i + 1}/{len(df)} products...")


if batch:
    index_batch(batch)

print(f"\n✅ All {len(df)} products indexed successfully!")
print("🚀 Start your server:")
print("uvicorn app.main:app --reload --port 8000")