from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings
from ollama import generate

embedding = SentenceTransformerEmbeddings(
    model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

db = Chroma(
    persist_directory="vector_db",
    embedding_function=embedding
)

def ask_question(question, k=2):
    docs = db.similarity_search(question, k=k)
    context = "\n\n".join([doc.page_content[:800] for doc in docs])

    prompt = f"""
You are an assistant answering questions ONLY from the context below.
If the answer is not present, say "Information not available in the dataset".

Context:
{context}

Question:
{question}
"""

    response = generate(
        model="phi",
        prompt=prompt
    )

    return response["response"], docs
