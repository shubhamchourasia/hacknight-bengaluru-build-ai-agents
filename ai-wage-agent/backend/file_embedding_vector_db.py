"""
PDF -> Local Embeddings -> AWS Elasticsearch Vector DB
------------------------------------------------------

Features:
1. Reads PDFs
2. Extracts text using PyMuPDF
3. Chunks text
4. Creates multilingual embeddings locally
5. Stores vectors in Elasticsearch on AWS

Languages Supported:
- English
- Hindi
- Bengali
- Tamil
- Kannada
- Odia

Install:
pip install pymupdf sentence-transformers elasticsearch python-dotenv

Run:
python3 elastic_vector_pipeline.py
"""

import os
import uuid
import fitz

from dotenv import find_dotenv, load_dotenv
from elasticsearch import Elasticsearch
from sentence_transformers import SentenceTransformer

# =====================================================
# LOAD ENV VARIABLES
# =====================================================

load_dotenv(find_dotenv())

ELASTIC_ENDPOINT = os.getenv("ELASTIC_ENDPOINT")
ELASTIC_API_KEY = os.getenv("ELASTIC_API_KEY")

# =====================================================
# CONFIG
# =====================================================

PDF_FOLDER = "data/pdfs"

INDEX_NAME = "labour-rights-index"

# Multilingual embedding model
MODEL_NAME = "intfloat/multilingual-e5-base"

# =====================================================
# CONNECT TO ELASTICSEARCH
# =====================================================

es = Elasticsearch(
    ELASTIC_ENDPOINT,
    api_key=ELASTIC_API_KEY,
    verify_certs=False
)

# =====================================================
# LOAD EMBEDDING MODEL
# =====================================================

print("Loading embedding model...")

model = SentenceTransformer(MODEL_NAME)

print("Embedding model loaded.")

# =====================================================
# CREATE INDEX
# =====================================================

INDEX_MAPPING = {
    "mappings": {
        "properties": {
            "id": {"type": "keyword"},
            "title": {"type": "text"},
            "content": {"type": "text"},
            "source_file": {"type": "keyword"},
            "page": {"type": "integer"},
            "language": {"type": "keyword"},
            "category": {"type": "keyword"},
            "embedding": {
                "type": "dense_vector",
                "dims": 768,
                "index": True,
                "similarity": "cosine"
            }
        }
    }
}

if not es.indices.exists(index=INDEX_NAME):

    es.indices.create(
        index=INDEX_NAME,
        body=INDEX_MAPPING
    )

    print(f"Created index: {INDEX_NAME}")

else:
    print(f"Index already exists: {INDEX_NAME}")

# =====================================================
# PDF TEXT EXTRACTION
# =====================================================

def extract_text_from_pdf(pdf_path):

    pages = []

    try:

        doc = fitz.open(pdf_path)

        for page_num, page in enumerate(doc):

            text = page.get_text()

            pages.append({
                "page": page_num + 1,
                "text": text
            })

        doc.close()

    except Exception as e:
        print(f"Error reading PDF: {e}")

    return pages

# =====================================================
# TEXT CLEANING
# =====================================================

def clean_text(text):

    text = text.replace("\n", " ")
    text = " ".join(text.split())

    return text

# =====================================================
# CHUNKING
# =====================================================

def chunk_text(text, chunk_size=1000, overlap=200):

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end]

        chunks.append(chunk)

        start += chunk_size - overlap

    return chunks

# =====================================================
# SIMPLE CATEGORY DETECTION
# =====================================================

def detect_category(text):

    text = text.lower()

    if "minimum wage" in text:
        return "Minimum Wage"

    if "esi" in text:
        return "ESI"

    if "pf" in text or "provident fund" in text:
        return "PF"

    if "working hours" in text:
        return "Working Hours"

    if "complaint" in text:
        return "Complaint"

    return "General"

# =====================================================
# LANGUAGE DETECTION (SIMPLE)
# =====================================================

def detect_language(text):

    if any('\u0900' <= c <= '\u097F' for c in text):
        return "Hindi"

    if any('\u0980' <= c <= '\u09FF' for c in text):
        return "Bengali"

    if any('\u0B80' <= c <= '\u0BFF' for c in text):
        return "Tamil"

    if any('\u0C80' <= c <= '\u0CFF' for c in text):
        return "Kannada"

    return "English"

# =====================================================
# GENERATE EMBEDDING
# =====================================================

def generate_embedding(text):

    embedding = model.encode(text)

    return embedding.tolist()

# =====================================================
# INGESTION PIPELINE
# =====================================================

for filename in os.listdir(PDF_FOLDER):

    if filename.lower().endswith(".pdf"):

        pdf_path = os.path.join(PDF_FOLDER, filename)

        print(f"\nProcessing: {filename}")

        pages = extract_text_from_pdf(pdf_path)

        for page_data in pages:

            page_number = page_data["page"]

            text = clean_text(page_data["text"])

            if len(text.strip()) == 0:
                continue

            chunks = chunk_text(text)

            for chunk in chunks:

                try:

                    embedding = generate_embedding(chunk)

                    category = detect_category(chunk)

                    language = detect_language(chunk)

                    document = {
                        "id": str(uuid.uuid4()),
                        "title": filename.replace(".pdf", ""),
                        "content": chunk,
                        "source_file": filename,
                        "page": page_number,
                        "language": language,
                        "category": category,
                        "embedding": embedding
                    }

                    es.index(
                        index=INDEX_NAME,
                        document=document
                    )

                    print(
                        f"Indexed | "
                        f"{filename} | "
                        f"Page {page_number}"
                    )

                except Exception as e:
                    print(f"Error indexing chunk: {e}")

print("\nCompleted PDF embedding pipeline.")
