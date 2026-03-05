import os

DATA_DIR = "data/civil_engineering_docs"


def load_documents():

    documents = []

    for filename in os.listdir(DATA_DIR):

        if filename.endswith(".txt"):

            with open(os.path.join(DATA_DIR, filename), "r", encoding="utf-8") as f:

                content = f.read()

                documents.append({
                    "text": content,
                    "source": filename
                })

    return documents