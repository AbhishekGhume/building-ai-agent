import os
import numpy
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

EMBED_MODEL = os.getenv("EMBED_MODEL")
KB_FOLDER = os.getenv("KB_FOLDER")

# Get embeddings
def get_embeddings(text):
    response = client.embeddings.create(
        model=EMBED_MODEL,
        input=text
    )
    return response.data[0].embedding

# Cosine Similarity
def cosine_similarity(vectorA, vectorB):
    prod = numpy.dot(vectorA, vectorB)
    lenA = numpy.linalg.norm(vectorA)
    lenB = numpy.linalg.norm(vectorB)
    return prod/(lenA*lenB)

# Load the documents
def load_documents(folder):
    docs = []
    for filename in os.listdir(folder):

        if not filename.endswith(".txt"):
            continue

        path = os.path.join(folder, filename)
        with open(path, "r", encoding="utf-8") as f:
            docs.append({
                "filename" : filename,
                "text" : f.read()
            })

    return docs

# Adding embeddings in document
def add_embedding(document):
    for doc in document:
        embd = get_embeddings(doc["text"])
        doc["vector"] = embd

    return document

# Search top k documents for user query
def search(query, documents, top_k=3):
    query_vector = get_embeddings(query)

    results = []
    for doc in documents:
        similarity = cosine_similarity(query_vector, doc["vector"])
        results.append({
            "score" : similarity,
            "source" : doc["filename"],
            "text" : doc["text"],
            "size" : len(doc["text"])
        })

    results.sort(key=lambda x: x["score"], reverse=True)

    return results[:top_k]









document = load_documents(KB_FOLDER)

final_doc = add_embedding(document)

# for doc in final_doc:
#     print(f"file: {doc['filename']}, text: {doc['text']}, embedding: {doc['vector']}")

related = search("How many days I will get for maternity leave?", final_doc, 3)

for item in related:
    print(f"score: {item['score']}, file: {item['source']}, text: {item['text']}")