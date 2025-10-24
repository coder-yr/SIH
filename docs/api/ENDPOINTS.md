# API Endpoints (Draft)

Base URL: `/api/v1`

## Auth
- POST `/auth/register` – create user (user/analyst/admin – admin-only)
- POST `/auth/login` – issue JWT
- GET `/auth/me` – current user profile

## DPR Upload & Documents
- POST `/dpr/upload` – multipart file upload + metadata
- GET `/dpr/documents` – list docs (filters: status, state, project_type)
- GET `/dpr/{document_id}` – metadata + status

## Analysis
- POST `/analysis/run/{document_id}` – run analysis (async)
- GET `/analysis/status/{document_id}` – status + partial results
- GET `/analysis/result/{document_id}` – final scores + issues + recommendations

## Risk
- POST `/risk/run/{document_id}` – run risk model (async)
- GET `/risk/status/{document_id}` – status
- GET `/risk/result/{document_id}` – scores + category + factors

## Compliance
- POST `/compliance/run/{document_id}` – run compliance checks
- GET `/compliance/result/{document_id}` – compliance summary

## Reports
- GET `/reports/latest` – recent analyses summary
- GET `/reports/{document_id}` – detailed report

## Health
- GET `/health` – status and version

## Notes
- All mutating endpoints require auth; role guards applied per route
- Long-running tasks return 202 Accepted + polling endpoints
- Errors use standard problem+json with trace IDs
