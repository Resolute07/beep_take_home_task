# BEEP Job Feed API

A small Python job-feed service that cleans and searches a dataset of 325 fictional job posts. The API supports fresher-focused results by default, city filtering, and case-insensitive job-title search.

## Features

- Loads job posts from `data/jobs.json`.
- Normalizes city names and common aliases (for example, `bangalore` and `Bangalore` become `Bengaluru`).
- Removes duplicate listings using company, title, and normalized city, ignoring case and surrounding whitespace.
- Interprets experience ranges using their lowest numeric value (`0-2 yrs` → `0`, `1-3 years` → `1`). Posts mentioning `fresher` or `internship` are treated as zero years of experience.
- Returns fresher-eligible jobs by default. Set `fresher_only=false` to include experienced roles.
- Filters by city and partial job-title match without case sensitivity.
- Exposes interactive API documentation through FastAPI/Swagger UI.

## Tech stack

- Python
- FastAPI
- Uvicorn
- pytest
- HTTPX / FastAPI TestClient for endpoint tests

## Project structure

```text
.
├── data/
│   └── jobs.json          # 325 fictional job posts
├── jobfeed/
│   ├── __init__.py
│   ├── feed.py            # Loading, normalization, deduplication and search logic
│   └── api.py             # FastAPI application and HTTP routes
├── tests/
│   └── test_feed.py       # Feed logic and API tests
├── requirements.txt
├── render.yaml            # Render web-service configuration
├── ISSUE.md
├── NOTES.md
└── README.md
```

## Requirements

- Python 3.10 or newer (the API uses `str | None` type annotations)
- pip

## Run locally

### 1. Clone the repository and enter the project directory

```bash
git clone <your-public-repository-url>
cd job-feed-starter
```

### 2. Create and activate a virtual environment

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Start the API

Run from the project root:

```bash
uvicorn jobfeed.api:app --reload
```

The service will be available at `http://127.0.0.1:8000`.

## API reference

### `GET /`

Returns a welcome message and the API documentation path.

Example response:

```json
{
  "message": "Welcome to BEEP Job Feed API",
  "docs": "/docs"
}
```

### `GET /health`

Health-check endpoint.

Example response:

```json
{
  "status": "healthy"
}
```

### `GET /jobs`

Returns job listings. By default, only jobs suitable for freshers are included.

| Query parameter | Type | Default | Description |
|---|---|---|---|
| `city` | string, optional | `null` | Filter by normalized city name. Matching is case-insensitive and supported aliases are normalized. |
| `q` | string, optional | `null` | Case-insensitive partial match against the job title. |
| `fresher_only` | boolean | `true` | When `true`, include only jobs whose minimum experience is 0 or 1 year. Set to `false` to include all experience levels. |

Examples:

```bash
# Default fresher feed
curl "http://127.0.0.1:8000/jobs"

# Filter by city
curl "http://127.0.0.1:8000/jobs?city=Pune"

# Search titles
curl "http://127.0.0.1:8000/jobs?q=analyst"

# Combine city and title filters
curl "http://127.0.0.1:8000/jobs?city=Pune&q=analyst"

# Include experienced roles as well
curl "http://127.0.0.1:8000/jobs?fresher_only=false"

# City aliases and case-insensitive matching
curl "http://127.0.0.1:8000/jobs?city=bangalore"
```

The endpoint returns an object containing the number of matching records, the filters used, and the job list:

```json
{
  "count": 1,
  "filters": {
    "city": "Pune",
    "q": "analyst",
    "fresher_only": true
  },
  "jobs": [
    {
      "id": "J001",
      "title": "Data Analyst",
      "company": "Example Company",
      "city": "Pune",
      "experience": "0-2 years",
      "posted_on": "2026-11-22",
      "url": "https://jobs.example.com/1"
    }
  ]
}
```

The job shown above is an illustrative response shape; actual values come from `data/jobs.json`.

## Feed logic

The core functions are in `jobfeed/feed.py`:

- `load(path)`: reads the JSON dataset.
- `normalize_city(city)`: trims and normalizes city names and aliases.
- `min_years(experience)`: extracts the smallest numeric experience value, or returns zero for fresher/internship descriptions.
- `is_fresher(job)`: considers a job fresher-eligible when its minimum experience is at most one year.
- `dedupe(jobs)`: keeps the first listing for each company/title/city combination, comparing those fields case-insensitively.
- `fresher_feed(jobs)`: deduplicates, filters for freshers, and returns normalized city values.
- `search(jobs, city=None, role_contains=None, fresher_only=True)`: applies fresher, city, and title filters.

## Run tests

From the project root, run:

```bash
python -m pytest -v
```

The test suite covers city alias normalization, experience-range parsing, duplicate removal, health checks, default fresher filtering, city and title search, combined filters, experienced-job inclusion, and case-insensitive matching.

## Deployment

The repository includes `render.yaml` for deploying the API as a Render web service. It specifies:

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn jobfeed.api:app --host 0.0.0.0 --port $PORT`
- Health-check path: `/health`

To deploy, push the repository to GitHub, create a new Web Service in Render, connect the repository, and use the configuration from `render.yaml`. After deployment, use the assigned service URL with `/jobs`, `/health`, or `/docs`.

## Current implementation note

The hiring-task specification asks for job results to be sorted newest first. The current `search()` implementation applies the filters but does not yet sort the results by `posted_on`. Add descending date sorting and a corresponding test before treating that requirement as complete.

## Dataset

`data/jobs.json` contains 325 fictional job posts. It is sample data for this exercise and does not represent verified live vacancies.
