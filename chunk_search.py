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

# Adding embeddings in chunks
def add_embedding(chunks):
    for chunk in chunks:
        embd = get_embeddings(chunk["text"])
        chunk["vector"] = embd

    return chunks

# Takes one file and create multiple chunks from it
def chunk_document(document):
    chunks = []
    chunk_id = 0

    for part in document["text"].split("\n\n"):
        part = part.strip()
        if part:
            chunks.append({
                "source":document["filename"],
                "chunk_id":chunk_id,
                "text":part
            })
            
            chunk_id+=1
    return chunks        

def create_chunks():
    documents = load_documents(KB_FOLDER)
    chunks = []

    for document in documents:
        chunks.extend(chunk_document(document))

    return chunks

# Search top k chunks for user query
def search(query, chunks, top_k=3):
    query_vector = get_embeddings(query)

    results = []
    for chunk in chunks:
        similarity = cosine_similarity(query_vector, chunk["vector"])
        results.append({
            "score" : similarity,
            "source" : chunk["source"],
            "chunk_id" : chunk["chunk_id"],
            "text" : chunk["text"],
            "size" : len(chunk["text"])
        })

    results.sort(key=lambda x: x["score"], reverse=True)

    return results[:top_k]




chunks = create_chunks()

final_doc = add_embedding(chunks)

# for doc in final_doc:
#     print(f"file: {doc['filename']}, text: {doc['text']}, embedding: {doc['vector']}")

related = search("How many days I will get for maternity leave?", final_doc, 3)

for item in related:
    print(f"\nscore: {item['score']}, file: {item['source']}, \ntext: {item['text']}")