import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

chroma_client = chromadb.Client()

collection = chroma_client.get_or_create_collection(
    name="civil_engineering_knowledge"
)


def add_documents(documents):

    texts = [doc["text"] for doc in documents]

    embeddings = model.encode(texts).tolist()

    ids = [str(i) for i in range(len(texts))]

    collection.add(
        documents=texts,
        embeddings=embeddings,
        ids=ids
    )