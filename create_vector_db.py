
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

with open("knowledge.txt") as f:
    text = f.read()

docs = text.split("\n\n")

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

db = FAISS.from_texts(docs, embeddings)
db.save_local("vector_db")

print("Vector DB created")
