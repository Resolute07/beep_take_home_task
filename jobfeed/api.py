
"""FastAPI application for the job feed."""

from pathlib import Path

from fastapi.middleware.cors import CORSMiddleware

from fastapi import FastAPI, Query

from jobfeed.feed import load, search

app = FastAPI(
    title="BEEP Job Feed API",
    description="Search fresher-friendly job opportunities.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5000",
        "http://127.0.0.1:5000",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Locate jobs.json relative to the project root
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "jobs.json"


@app.get("/")
def root():
    return {
        "message": "Welcome to BEEP Job Feed API",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/jobs")
def get_jobs(
    city: str | None = Query(default=None, description="Filter by city"),
    q: str | None = Query(default=None, description="Search job title"),
    fresher_only: bool = Query(
        default=True,
        description="Only return jobs suitable for freshers",
    ),
):
    jobs = load(DATA_PATH)

    results = search(
        jobs,
        city=city,
        role_contains=q,
        fresher_only=fresher_only,
    )

    return {
        "count": len(results),
        "filters": {
            "city": city,
            "q": q,
            "fresher_only": fresher_only,
        },
        "jobs": results,
    }
