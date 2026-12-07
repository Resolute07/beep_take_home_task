1. Fixed case-sensitive city alias normalization so city variants resolve consistently.
2. Updated experience parsing to use the lowest number in a range (for example, `0-2` → `0`).
3. Treated fresher and internship descriptions as zero years of experience.
4. Made duplicate detection case-insensitive across company, title, and normalized city.
5. Added `search(jobs, city=None, role_contains=None, fresher_only=True)` with city, title, and fresher filters.
6. Added a FastAPI service exposing `/`, `/health`, and `/jobs` with query parameters.
7. Added Render service configuration and documented local setup and API usage.
8. Kept the provided JSON dataset and test cases unchanged.
9. Did not add a separate database; the API reads the supplied JSON file.
10. Newest first filtering added to the api
