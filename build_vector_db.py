from langchain.vectorstores import Chroma
from langchain.embeddings import SentenceTransformerEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from ingestion import load_all_documents

embedding = SentenceTransformerEmbeddings(
    model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

documents = load_all_documents()

splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=50
)

chunks = splitter.split_documents(documents)

db = Chroma.from_documents(
    chunks,
    embedding,
    persist_directory="vector_db"
)

print(f"Documents loaded: {len(documents)}")

chunks = splitter.split_documents(documents)

print(f"Chunks created: {len(chunks)}")
print("Embedding chunks and building vector DB (this will take time)...")

db.persist()
print("Vector DB built successfully")