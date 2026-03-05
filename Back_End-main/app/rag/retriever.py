from sentence_transformers import SentenceTransformer
from app.rag.vector_store import collection

model = SentenceTransformer("all-MiniLM-L6-v2")


def retrieve_context(query: str):

    query_embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=3
    )

    docs = results["documents"][0]

    context = "\n\n".join(docs)

    return context