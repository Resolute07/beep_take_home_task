from jobfeed.feed import normalize_city, min_years, is_fresher, dedupe, search

def test_city_aliases_ignore_case():
    assert normalize_city("bangalore") == "Bengaluru"
    assert normalize_city("Bangalore") == "Bengaluru"
    assert normalize_city("PUNE") == "Pune"

def test_min_years_takes_the_lowest_number():
    assert min_years("0-2 yrs") == 0
    assert min_years("1-3 years") == 1
    assert min_years("5+ years") == 5

def test_dedupe_ignores_case_and_tracking_params():
    a = {"company": "Acme Labs", "title": "Data Analyst", "city": "Pune", "url": "https://x/1"}
    b = {"company": "Acme Labs", "title": "DATA ANALYST", "city": "pune", "url": "https://x/1?utm_source=feed"}
    assert len(dedupe([a, b])) == 1


import pytest
from fastapi.testclient import TestClient

from jobfeed.api import app
from jobfeed import api


@pytest.fixture
def client(monkeypatch):
    jobs = [
        {
            "company": "Acme Labs",
            "title": "Data Analyst",
            "city": "Pune",
            "experience": "0-2 years",
            "url": "https://example.com/1",
        },
        {
            "company": "TechCo",
            "title": "Python Developer",
            "city": "Bangalore",
            "experience": "0-1 years",
            "url": "https://example.com/2",
        },
        {
            "company": "BigData Inc",
            "title": "Senior Data Analyst",
            "city": "Pune",
            "experience": "3-5 years",
            "url": "https://example.com/3",
        },
    ]

    monkeypatch.setattr(api, "load", lambda path: jobs)

    return TestClient(app)


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_get_jobs_returns_freshers_by_default(client):
    response = client.get("/jobs")

    assert response.status_code == 200

    data = response.json()

    assert data["count"] == 2
    assert all(
        job["experience"] in ("0-2 years", "0-1 years")
        for job in data["jobs"]
    )


def test_filter_jobs_by_city(client):
    response = client.get("/jobs?city=Pune")

    assert response.status_code == 200

    data = response.json()

    assert data["count"] == 1
    assert data["jobs"][0]["city"] == "Pune"


def test_search_jobs_by_title(client):
    response = client.get("/jobs?q=analyst")

    assert response.status_code == 200

    data = response.json()

    assert data["count"] == 1
    assert data["jobs"][0]["title"] == "Data Analyst"


def test_search_combined_filters(client):
    response = client.get("/jobs?city=Pune&q=analyst")

    assert response.status_code == 200

    data = response.json()

    assert data["count"] == 1
    assert data["jobs"][0]["company"] == "Acme Labs"


def test_include_experienced_jobs(client):
    response = client.get("/jobs?fresher_only=false")

    assert response.status_code == 200

    data = response.json()

    assert data["count"] == 3


def test_city_search_is_case_insensitive(client):
    response = client.get("/jobs?city=pUnE")

    assert response.status_code == 200
    assert response.json()["count"] == 1


def test_bangalore_alias(client):
    response = client.get("/jobs?city=bangalore")

    assert response.status_code == 200

    data = response.json()

    assert data["count"] == 1
    assert data["jobs"][0]["city"] == "Bengaluru"



def test_search_returns_newest_jobs_first():
    jobs = [
        {
            "company": "Company A",
            "title": "Developer",
            "city": "Pune",
            "experience": "Fresher",
            "posted_on": "2026-10-10",
        },
        {
            "company": "Company B",
            "title": "Developer",
            "city": "Pune",
            "experience": "Fresher",
            "posted_on": "2026-11-25",
        },
        {
            "company": "Company C",
            "title": "Developer",
            "city": "Pune",
            "experience": "Fresher",
            "posted_on": "2026-11-01",
        },
    ]

    results = search(jobs)

    assert [
        job["posted_on"] for job in results
    ] == [
        "2026-11-25",
        "2026-11-01",
        "2026-10-10",
    ]