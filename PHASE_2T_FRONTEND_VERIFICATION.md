# Phase 2T Frontend Verification

## Browser test

The existing FastAPI-served static frontend was tested at
`http://127.0.0.1:8001/` using a temporary Uvicorn process, which was stopped
afterward. The page displayed Historical Weekly Evidence, jurisdiction and
target-week controls, Copy 01 through Copy 15 only, retrospective/as-of mode,
four separate forecast components, two separate anomaly components, the
central read-only assessment, provenance, limitations, and the evidence chat.

Switching the UI to `As-of (strictly prior only)` displayed an exclusive
2024-12-23 cutoff, only strictly prior vectors, masked target evidence, and
`insufficient_evidence`. No replay start or alert mutation was performed.

During the smoke test `/`, evidence options, weekly, and assessment routes
returned HTTP 200 and the server reported replay paused. A favicon request
returned 404, unrelated to the evidence flow.

This is a controlled browser smoke test, not a production-scale UI test. Live
Qwen responses were not sent.
