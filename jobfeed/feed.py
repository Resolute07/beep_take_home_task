"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    if not city:
        return city

    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not experience:
        return None

    e = str(experience).lower()

    if "fresher" in e or "intern" in e:
        return 0

    nums = re.findall(r"\d+(?:\.\d+)?", e)

    return min(float(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    seen, out = set(), []

    for j in jobs:
        key = (
            j["company"].strip().casefold(),
            j["title"].strip().casefold(),
            normalize_city(j["city"]).casefold(),
        )

        if key not in seen:
            seen.add(key)
            out.append(j)

    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]



def search(jobs, city=None, role_contains=None, fresher_only=True):
    """
    Search jobs by city and role.

    By default, only jobs suitable for freshers are returned.
    """

    if fresher_only:
        results = fresher_feed(jobs)
    else:
        results = [
            dict(job, city=normalize_city(job["city"]))
            for job in dedupe(jobs)
        ]

    if city:
        target_city = normalize_city(city).casefold()

        results = [
            job for job in results
            if job["city"].casefold() == target_city
        ]

    if role_contains:
        query = role_contains.strip().casefold()

        results = [
            job for job in results
            if query in job.get("title", "").casefold()
        ]
        
    results.sort(
        key=lambda job: job.get("posted_on") or "",
        reverse=True
    )

    return results
