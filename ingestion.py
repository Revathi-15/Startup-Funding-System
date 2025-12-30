import os
import pandas as pd
from pypdf import PdfReader
from langchain.schema import Document

DATASET_DIR = "dataset"

def ingest_pdfs():
    docs = []
    for file in os.listdir(DATASET_DIR):
        if file.endswith(".pdf"):
            reader = PdfReader(os.path.join(DATASET_DIR, file))
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    docs.append(
                        Document(
                            page_content=text,
                            metadata={
                                "source": file,
                                "page": i + 1,
                                "type": "policy_pdf"
                            }
                        )
                    )
    return docs

def ingest_csvs():
    docs = []
    for file in os.listdir(DATASET_DIR):
        if file.endswith(".csv"):
            df = pd.read_csv(os.path.join(DATASET_DIR, file))
            df=df.head(200)
            for _, row in df.iterrows():
                docs.append(
                    Document(
                        page_content=row.to_string(),
                        metadata={
                            "source": file,
                            "type": "csv_data"
                        }
                    )
                )
    return docs

def load_all_documents():
    docs = []
    docs.extend(ingest_pdfs())
    docs.extend(ingest_csvs())
    return docs