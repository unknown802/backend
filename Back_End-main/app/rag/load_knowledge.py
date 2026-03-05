from app.rag.knowledge_loader import load_documents
from app.rag.vector_store import add_documents


def load_knowledge_base():

    docs = load_documents()

    add_documents(docs)

    print("Knowledge base loaded successfully")


if __name__ == "__main__":
    load_knowledge_base()