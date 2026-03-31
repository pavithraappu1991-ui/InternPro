# ============================================================
#  yeseeeooo — Brand Intelligence API
#  File: backend/api.py
#  What it does: runs a local server so the frontend can
#  call your crawler by sending a URL via the browser.
#  Run: uvicorn api:app --reload
# ============================================================

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json
import os

# Import your crawler functions
from crawler import crawl_brand

# ── Create the FastAPI app ───────────────────────────────────
app = FastAPI(
    title="yeseeeooo Brand Intelligence API",
    description="Crawls a client URL and returns brand data",
    version="1.0.0"
)

# ── Allow frontend (React) to call this API ──────────────────
# This is called CORS — without it the browser will block
# requests from your React app to this Python server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Define what the request body looks like ─────────────────
class CrawlRequest(BaseModel):
    url: str  # The client's website URL


# ── ROUTE 1: Health check ────────────────────────────────────
# Visit http://localhost:8000/ to check if server is running
@app.get("/")
def root():
    return {"status": "running", "message": "yeseeeooo API is live!"}


# ── ROUTE 2: Crawl a URL ─────────────────────────────────────
# POST http://localhost:8000/crawl
# Body: { "url": "https://example.com" }
@app.post("/crawl")
def crawl(request: CrawlRequest):
    """
    Accepts a URL, runs the brand crawler,
    saves the result, and returns it as JSON.
    """
    if not request.url:
        raise HTTPException(status_code=400, detail="URL is required")

    print(f"\n📥 Crawl request received for: {request.url}")

    # Run your crawler
    profile = crawl_brand(request.url)

    if not profile:
        raise HTTPException(
            status_code=500,
            detail="Crawl failed. Check the URL and try again."
        )

    # Save to outputs folder
    output_path = os.path.join("..", "outputs", "brand_profile.json")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(profile, f, indent=2)

    print(f"✅ Crawl complete for: {profile.get('brand_name')}")
    return profile


# ── ROUTE 3: Get the last saved brand profile ────────────────
# GET http://localhost:8000/brand-profile
@app.get("/brand-profile")
def get_brand_profile():
    """
    Returns the most recently crawled brand profile from disk.
    """
    output_path = os.path.join("..", "outputs", "brand_profile.json")

    if not os.path.exists(output_path):
        raise HTTPException(
            status_code=404,
            detail="No brand profile found. Run a crawl first."
        )

    with open(output_path, "r") as f:
        profile = json.load(f)

    return profile