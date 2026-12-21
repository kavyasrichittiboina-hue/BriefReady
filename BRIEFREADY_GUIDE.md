# BriefReady Developer Guide

## Project Overview

BriefReady turns vague client project requests into evidence-backed project briefs.
It separates original source text, extracted requirements, evidence validation,
missing decisions, vague wording, clarification questions, and the final brief.

## Architecture

```text
briefready/
├── backend/
│   ├── app/
│   │   ├── api/routes/       # Health and analysis endpoints
│   │   ├── schemas/          # Pydantic API and domain models
│   │   ├── services/         # Gemini, extraction, evidence, gaps, questions, brief
│   │   ├── prompts/          # Gemini structured extraction prompts
│   │   └── utils/            # Exact substring and offset utilities
│   └── tests/                # Pytest unit and API tests
└── frontend/
    ├── src/
    │   ├── types/            # Backend-compatible TypeScript types
    │   ├── lib/              # Axios API client and offset conversion
    │   ├── schemas/          # Zod request validation
    │   ├── services/         # Typed API functions
    │   ├── hooks/            # In-memory analysis state
    │   ├── pages/            # Home and results pages
    │   ├── components/       # UI and feature components
    │   └── tests/            # Vitest and React Testing Library tests
    └── e2e/                  # Planned Playwright workflow tests
```

The primary analysis endpoint is:

```text
POST /api/v1/analyze
```

It accepts `{"original_request":"..."}` and returns extraction, evidence validation,
confirmed and unclear requirements, vague wording, missing information,
clarification questions, the project brief, and readiness status.

## Completed Backend Stages

- Phase 1–2: FastAPI foundation and configuration.
- Phase 3: Secure Gemini structured JSON integration.
- Phase 4: Requirement extraction.
- Phase 5: Deterministic evidence validation and exact offsets.
- Phase 6: Vague wording and missing-information detection.
- Phase 7: Clarification question orchestration.
- Phase 8: Structured project brief generation.
- Phase 9: Complete `/api/v1/analyze` backend orchestration.

## Completed Frontend Stages

- Stage 1: React, Vite, TypeScript, Tailwind, design tokens, and base layout setup.
- Stage 2: Existing backend-compatible TypeScript types, Zod validation,
  Axios API client, offset utilities, typed service, and analysis state hook.

## Prerequisites

- Windows 11
- Python 3.11
- Node.js 20 or newer
- npm
- A Google Gemini API key

## Run the Backend on Windows PowerShell

Open PowerShell at the project root:

```powershell
Set-Location "C:\Users\kavya\.gemini\antigravity\scratch\briefready"

Set-Location backend

if (-not (Test-Path .venv)) {
    py -3.11 -m venv .venv
}

.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}

# Edit backend\.env and set GEMINI_API_KEY and GEMINI_MODEL.
# Never commit .env or paste a real key into chat, logs, or source code.

uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Verify backend health:

```powershell
Invoke-RestMethod "http://127.0.0.1:8000/health"
Invoke-WebRequest "http://127.0.0.1:8000/openapi.json" | Select-Object StatusCode
```

OpenAPI documentation:

- Swagger: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Run the Frontend on Windows PowerShell

From a second PowerShell window:

```powershell
Set-Location "C:\Users\kavya\.gemini\antigravity\scratch\briefready\frontend"

npm install

if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}

npm run dev
```

Open `http://127.0.0.1:5173`. Vite proxies `/api` to
`http://127.0.0.1:8000`.

## Verify Gemini Integration

Backend unit tests run without a real Gemini call:

```powershell
Set-Location "C:\Users\kavya\.gemini\antigravity\scratch\briefready\backend"
.\.venv\Scripts\Activate.ps1
python -m pytest tests/test_gemini_client.py tests/test_requirement_extractor.py -q
```

Run the complete opt-in live smoke test:

```powershell
Set-Location "C:\Users\kavya\.gemini\antigravity\scratch\briefready\backend"
.\.venv\Scripts\Activate.ps1
python -m pytest tests/test_gemini_live.py -q
```

The live test:

- Skips automatically when `GEMINI_API_KEY` is unavailable.
- Uses the existing `RequirementExtractor` and `GeminiClient`.
- Makes one short extraction call.
- Checks the original request is preserved.
- Checks evidence quotes are exact substrings.
- Never logs or prints the API key.

If it fails, inspect only safe error categories:

- `503`: missing/invalid configuration.
- `502`: authentication or upstream malformed response.
- `429`: quota/rate limit.
- `504`: timeout.

Do not repeat live calls during debugging. Use mocked tests first.

## Applying Remaining Frontend Stages

Before each stage:

1. Read existing types in `frontend/src/types/analysis.ts`.
2. Read `frontend/src/lib/api.ts`, `analysisService.ts`, and `useAnalysis.ts`.
3. Preserve the `/api/v1/analyze` contract and existing design tokens.
4. Build from existing files instead of recreating the API layer.
5. Run typecheck, unit tests, and build after the stage.

### Stage 3 Prompt: Home and Request Experience

```text
In BriefReady, implement Frontend Stage 3 only.

Inspect and preserve:
- frontend/src/types/analysis.ts
- frontend/src/lib/api.ts
- frontend/src/services/analysisService.ts
- frontend/src/hooks/useAnalysis.ts
- frontend/src/schemas/requestSchema.ts
- frontend/src/index.css

Build a professional responsive home/request page using the existing data layer.
Do not modify backend APIs or working TypeScript types.
Add a clear prompt textarea, character validation, submit/cancel behavior,
loading state, validation error state, backend error state, and success navigation.
Use navy/deep-teal and purple styling, existing Tailwind tokens, and responsive
layouts. Add focused tests. Run the frontend typecheck, tests, and build.
Do not start Stage 4.
```

### Stage 4 Prompt: Analysis Results Dashboard

```text
In BriefReady, implement Frontend Stage 4 only.

Inspect:
- frontend/src/types/analysis.ts
- frontend/src/hooks/useAnalysis.ts
- frontend/src/pages/ResultsPage.tsx
- existing evidence and classification components

Build a responsive results dashboard showing original request, evidence-validated
requirements, confirmed/unclear classifications, vague wording, missing information,
and clarification priorities. Preserve source offsets and requirement IDs.
Use loading, empty, error, and success states. Do not fabricate evidence.
Reuse existing types and API responses. Add focused tests and run typecheck,
tests, and build. Do not start Stage 5.
```

### Stage 5 Prompt: Structured Brief and Deliverables

```text
In BriefReady, implement Frontend Stage 5 only.

Inspect existing ProjectBrief types and confirmed/unclear/missing sections.

Build an editable, professional brief workspace for:
- project overview
- objectives
- target users
- confirmed requirements
- unclear requirements
- missing information
- vague wording
- clarification questions
- deliverables
- assumptions and constraints
- readiness summary

Keep confirmed facts separate from assumptions and missing information.
Add copy and deliverables interactions only if they reuse existing UI patterns.
Do not invent deliverables or evidence. Add focused tests and run typecheck,
tests, and build. Do not start Stage 6.
```

### Stage 6 Prompt: Polish and Verification

```text
In BriefReady, implement Frontend Stage 6 only.

Inspect existing Stage 3–5 implementation, tests, and design tokens.
Improve responsive layouts, accessibility, keyboard focus, reduced motion,
loading skeletons, empty states, error recovery, and mobile behavior.
Add or update Playwright coverage for the complete workflow.
Do not change backend behavior or the API contract.
Run npm run typecheck, npm test, npm run build, and npm run test:e2e
as appropriate. Report exact files changed and actual command results.
Do not start later phases.
```

## Testing and Debugging

Backend full suite:

```powershell
Set-Location "C:\Users\kavya\.gemini\antigravity\scratch\briefready\backend"
.\.venv\Scripts\Activate.ps1
python -m pytest -q
```

Backend OpenAPI verification:

```powershell
python -c "from app.main import app; s=app.openapi(); print('/api/v1/analyze' in s['paths']); print('/health' in s['paths'])"
```

Frontend verification:

```powershell
Set-Location "C:\Users\kavya\.gemini\antigravity\scratch\briefready\frontend"
npm run typecheck
npm test
npm run build
npm run test:e2e
```

Application-level debugging:

1. Confirm the backend starts at `127.0.0.1:8000`.
2. Confirm `/health` returns HTTP 200.
3. Confirm Vite is running at `127.0.0.1:5173`.
4. Confirm `/api/v1/analyze` appears in OpenAPI.
5. Inspect browser Network responses; do not log API keys or secrets.
6. Use mocked API tests before live Gemini calls.

## Safety and Scope

- Never commit `.env`.
- Never expose a Gemini key in source, documentation, logs, screenshots, or responses.
- Preserve exact original request text.
- Never convert missing or uncertain information into confirmed requirements.
- Do not modify backend schemas or routes for frontend convenience.
- Do not start Phase 10 or later frontend/backend phases.
