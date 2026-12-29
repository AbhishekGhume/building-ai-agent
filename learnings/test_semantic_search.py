import os
import numpy
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

response = client.embeddings.create(
    model=os.getenv("EMBED_MODEL"),
    input=["Cricket is my favourite Sport", "I am sleeping"]
)


embed1 = response.data[0].embedding
embed2 = response.data[1].embedding


def cosine_similarity(embed1, embed2):
    dotprod = numpy.dot(embed1, embed2)
    len1 = numpy.linalg.norm(embed1)
    len2 = numpy.linalg.norm(embed2)
    return dotprod/(len1*len2)

similarity = cosine_similarity(embed1, embed2)

print(similarity)