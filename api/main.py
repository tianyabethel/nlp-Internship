from fastapi import FastAPI, Request
from pydantic import BaseModel, Field
from functools import lru_cache
import logging
import time
from collections import defaultdict

app = FastAPI(
    title="Real Estate NLP API",
    description="REST API for real estate NLP capabilities",
    version="1.0.0"
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

requests_by_ip = defaultdict(list)

class SearchRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(default=10, ge=1, le=100)

class TextRequest(BaseModel):
    text: str = Field(min_length=1)

class QueryResponse(BaseModel):
    query: str
    results: list
    count: int

@app.middleware("http")
async def rate_limit(request: Request, call_next):
    ip = request.client.host
    now = time.time()
    requests_by_ip[ip] = [
        t for t in requests_by_ip[ip] if now - t < 1
    ]
    if len(requests_by_ip[ip]) >= 10:
        from fastapi.responses import JSONResponse
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded"}
        )
    requests_by_ip[ip].append(now)
    logger.info("%s %s", request.method, request.url.path)
    return await call_next(request)

@app.get("/")
def home():
    return {"message": "Real Estate NLP API", "status": "running"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/stats")
def stats():
    return {"tracked_ips": len(requests_by_ip)}

@app.post("/search", response_model=QueryResponse)
def search(request: SearchRequest):
    return QueryResponse(
        query=request.query,
        results=[],
        count=0
    )

@app.post("/parse-query")
def parse_query(request: TextRequest):
    return {"query": request.text, "filters": {}}

@app.post("/extract-entities")
def extract_entities(request: TextRequest):
    return {"text": request.text, "entities": []}

@app.post("/summarize")
def summarize(request: TextRequest):
    return {"text": request.text, "summary": request.text[:200]}

@app.post("/check-compliance")
def check_compliance(request: TextRequest):
    return {
        "text": request.text,
        "compliant": None,
        "message": "Connect the Week 8 compliance checker for actual analysis."
    }
