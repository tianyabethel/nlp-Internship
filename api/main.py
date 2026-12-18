from contextlib import asynccontextmanager
from pathlib import Path
from collections import defaultdict
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import logging
import time
import sys
import json

import faiss
import numpy as np


# --------------------------------------------------
# Project paths and module imports
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "Week-3" / "scripts"))
sys.path.insert(0, str(ROOT / "Week-4"))
sys.path.insert(0, str(ROOT / "Week-8"))
sys.path.insert(0, str(ROOT / "Week-9"))

from entity_extractor import EntityExtractor
from query_parser import QueryParser
from listing_summarizer import ListingSummarizer
from compliance_checker import ComplianceChecker


# --------------------------------------------------
# Logging
# --------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# --------------------------------------------------
# Application startup
# --------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Loading NLP services...")

    from sentence_transformers import SentenceTransformer

    artifacts = ROOT / "Week-5" / "artifacts"

    index_path = artifacts / "properties.faiss"
    metadata_path = artifacts / "properties.json"

    if not index_path.exists():
        raise FileNotFoundError(f"FAISS index not found: {index_path}")

    if not metadata_path.exists():
        raise FileNotFoundError(f"Metadata file not found: {metadata_path}")

    # Load existing model and index
    model = SentenceTransformer("all-MiniLM-L6-v2")
    index = faiss.read_index(str(index_path))

    with open(metadata_path, "r", encoding="utf-8") as file:
        listings = json.load(file)

    # Validate index and metadata
    if index.ntotal != len(listings):
        raise ValueError(
            f"Index/metadata mismatch: {index.ntotal} vectors "
            f"and {len(listings)} records"
        )

    if model.get_embedding_dimension() != index.d:
        raise ValueError(
            f"Embedding dimension mismatch: model={model.get_embedding_dimension()}, "
            f"index={index.d}"
        )

    # Initialize existing NLP modules
    app.state.model = model
    app.state.index = index
    app.state.listings = listings

    app.state.entity_extractor = EntityExtractor()
    app.state.query_parser = QueryParser()
    app.state.summarizer = ListingSummarizer()
    app.state.compliance_checker = ComplianceChecker()

    logger.info("NLP services loaded successfully.")
    logger.info("Indexed listings: %s", index.ntotal)

    yield

    logger.info("Shutting down Real Estate NLP API.")


# --------------------------------------------------
# FastAPI application
# --------------------------------------------------

app = FastAPI(
    title="Real Estate NLP API",
    description="REST API for real estate NLP capabilities",
    version="1.0.0",
    lifespan=lifespan
)

requests_by_ip = defaultdict(list)


# --------------------------------------------------
# Request models
# --------------------------------------------------

class SearchRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(default=10, ge=1, le=100)


class TextRequest(BaseModel):
    text: str = Field(min_length=1)


class QueryResponse(BaseModel):
    query: str
    results: list
    count: int
    filters: dict = {}


# --------------------------------------------------
# Rate limiting and request logging
# --------------------------------------------------

@app.middleware("http")
async def rate_limit(request: Request, call_next):

    ip = request.client.host if request.client else "unknown"
    now = time.time()

    requests_by_ip[ip] = [
        timestamp
        for timestamp in requests_by_ip[ip]
        if now - timestamp < 1
    ]

    if len(requests_by_ip[ip]) >= 10:
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded"}
        )

    requests_by_ip[ip].append(now)

    logger.info("%s %s", request.method, request.url.path)

    return await call_next(request)


# --------------------------------------------------
# Basic endpoints
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "Real Estate NLP API",
        "status": "running"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "index_loaded": hasattr(app.state, "index"),
        "model_loaded": hasattr(app.state, "model")
    }


@app.get("/stats")
def stats():

    return {
        "tracked_ips": len(requests_by_ip),
        "indexed_listings": app.state.index.ntotal
    }


# --------------------------------------------------
# Semantic search - Week 5
# --------------------------------------------------

@app.post("/search", response_model=QueryResponse)
def search(request: SearchRequest):

    # Encode search query
    query_embedding = app.state.model.encode(
        [request.query],
        convert_to_numpy=True,
        normalize_embeddings=True
    ).astype("float32")

    # Search existing FAISS index
    k = min(request.top_k, app.state.index.ntotal)

    scores, indices = app.state.index.search(
        query_embedding,
        k
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx < 0:
            continue

        listing = app.state.listings[int(idx)]

        results.append({
            "listing_id": listing["listing_id"],
            "remarks": listing["remarks"],
            "similarity_score": float(score)
        })

    # Parse filters separately.
    # These are not applied to the FAISS results.
    filters = app.state.query_parser.parse(request.query)

    return QueryResponse(
        query=request.query,
        results=results,
        count=len(results),
        filters=filters
    )


# --------------------------------------------------
# Query parsing - Week 4
# --------------------------------------------------

@app.post("/parse-query")
def parse_query(request: TextRequest):

    filters = app.state.query_parser.parse(request.text)

    return {
        "query": request.text,
        "filters": filters
    }


# --------------------------------------------------
# Entity extraction - Week 3
# --------------------------------------------------

@app.post("/extract-entities")
def extract_entities(request: TextRequest):

    entities = app.state.entity_extractor.extract_all(
        request.text
    )

    return {
        "text": request.text,
        "entities": entities
    }


# --------------------------------------------------
# Listing summarization - Week 8
# --------------------------------------------------

@app.post("/summarize")
def summarize(request: TextRequest):

    entities = app.state.entity_extractor.extract_all(
        request.text
    )

    summary = app.state.summarizer.extractive_summary(
        request.text,
        entities
    )

    return {
        "text": request.text,
        "entities": entities,
        "summary": summary
    }


# --------------------------------------------------
# Fair Housing compliance - Week 9
# --------------------------------------------------

@app.post("/check-compliance")
def check_compliance(request: TextRequest):

    result = app.state.compliance_checker.check_listing(
        request.text
    )

    return {
        "text": request.text,
        **result
    }
