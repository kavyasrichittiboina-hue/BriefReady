# BriefReady Permanent Development Rules

## General Workflow

- Inspect existing files before every change.
- Read relevant interfaces, types, schemas, services, and tests before editing.
- Never rewrite working modules, API contracts, or completed phases unnecessarily.
- Make minimal, targeted changes and preserve existing architecture.
- Report exact files created and modified after implementation.
- Never claim a test passed unless the command was actually executed successfully.

## Project Scope

- Preserve the existing FastAPI backend and Pydantic response contracts.
- Preserve Gemini extraction, evidence validation, gap detection, clarification
  orchestration, and project brief logic.
- Do not modify backend functionality unless the user explicitly requests a
  backend change or a demonstrated backend bug blocks the requested work.
- Do not create frontend pages or components that invent their own API models.
- Do not implement authentication, database persistence, deployment, or later
  phases unless explicitly requested.

## Frontend Architecture

- Use the existing TypeScript types in `frontend/src/types/analysis.ts`.
- Use `frontend/src/lib/api.ts` and `frontend/src/services/analysisService.ts`
  for backend communication.
- Use `frontend/src/hooks/useAnalysis.ts` for analysis state unless a focused
  change demonstrably requires a new hook.
- Use `frontend/src/schemas/requestSchema.ts` for request validation.
- Use existing Unicode offset utilities for evidence highlighting.
- Do not add ad hoc API response types or duplicate Pydantic structures.
- Prefer existing components and utilities before creating replacements.

## User Interface

- Build a professional, modern SaaS interface.
- Use consistent navy/deep-teal and purple visual styling.
- Preserve the existing design tokens:
  - Deep teal/navy: `#102B35`
  - Purple: `#6B61C8`
  - Off-white: `#F7F8FA`
- Use Poppins for headings and Inter for body text where available.
- Make every page responsive across mobile, tablet, and desktop.
- Handle loading, empty, error, validation, cancellation, and success states.
- Use clear status colors for confirmed, unclear, missing, and critical information.
- Preserve keyboard accessibility, visible focus states, labels, and reduced motion.
- Keep source evidence, requirement IDs, and readiness status visible and traceable.

## Accuracy and Security

- Preserve the original request exactly.
- Do not fabricate requirements, evidence, budgets, deadlines, users,
  technologies, integrations, deliverables, or constraints.
- Keep assumptions separate from confirmed requirements.
- Keep missing information separate from unclear or confirmed requirements.
- Never display a Gemini API key or secret in UI, logs, source, tests, or docs.
- Never commit `.env` or real credentials.
- Never silently replace real API failures with fallback project data.

## Testing and Verification

- Add tests for meaningful behavior changes.
- Preserve existing tests and do not weaken assertions to make a suite pass.
- After each implementation stage run the smallest relevant test suite first.
- Then run the relevant typecheck/build or backend suite.
- Use mocked HTTP boundaries for automated Gemini/API tests.
- Never require a real API key for ordinary automated tests.
- If a live test is skipped or cannot run, state that clearly.

## Implementation Reporting

- Report exact files created and modified.
- Report exact commands and actual results.
- Report remaining limitations and unresolved failures honestly.
- Do not claim success without executed verification.
