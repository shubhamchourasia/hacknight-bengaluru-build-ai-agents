import os
from dotenv import find_dotenv, load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from elasticsearch import Elasticsearch

load_dotenv(find_dotenv())

ELASTIC_ENDPOINT = os.getenv("ELASTIC_ENDPOINT")
ELASTIC_API_KEY = os.getenv("ELASTIC_API_KEY")

INDEX_NAME = "labour-rights-index"

FALLBACK_ANSWER = (
    "I could not reach the document search service right now, but here is a "
    "general answer: workers should check the applicable state labour department "
    "notification for minimum wages, keep records of salary slips and attendance, "
    "and contact the local labour office or official helpline if wages are unpaid "
    "or below the notified rate."
)

es = Elasticsearch(
    ELASTIC_ENDPOINT,
    api_key=ELASTIC_API_KEY,
    verify_certs=False
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    query: str

@app.get("/")
def health_check():
    return {"status": "running"}

@app.post("/chat")
def chat(request: ChatRequest):
    if not ELASTIC_ENDPOINT or not ELASTIC_API_KEY:
        return fallback_response(
            "Elastic configuration is missing. Check ELASTIC_ENDPOINT and ELASTIC_API_KEY in your .env file."
        )

    query = request.query

    search_body = {
        "size": 3,
        "query": {
            "match": {
                "content": query
            }
        }
    }

    try:
        response = es.search(
            index=INDEX_NAME,
            body=search_body
        )
    except Exception as exc:
        return fallback_response(f"Elasticsearch search failed: {exc}")

    hits = response["hits"]["hits"]

    contexts = []

    for hit in hits:

        source = hit["_source"]

        contexts.append({
            "title": source.get("title"),
            "content": source.get("content"),
            "page": source.get("page")
        })

    if not contexts:
        return fallback_response("No matching documents found.")

    final_answer = "\n\n".join(
        [(x["content"] or "")[:300] for x in contexts]
    )

    return {
        "answer": final_answer,
        "sources": contexts
    }

def fallback_response(reason: str):
    return {
        "answer": FALLBACK_ANSWER,
        "sources": [
            {
                "title": "Demo fallback response",
                "content": reason,
                "page": None
            }
        ],
        "fallback": True,
        "reason": reason
    }
