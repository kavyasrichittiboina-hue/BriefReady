# BriefReady
 Live Demo link: https://brief-ready-ay3enzcvc-kavyasrichittiboina-5243.vercel.app/
> **Turn Vague Requests into Clear Project Briefs.**

AI-Powered Requirements Engineering and Project Readiness Platform built for a national-level hackathon. BriefReady converts vague client project requests into structured, evidence-backed, and editable project briefs.

---

## Key Innovation: Evidence Intelligence Engine

Every extracted requirement includes:

- **Requirement description**
- **Classification**: `Confirmed`, `Unclear`, or `Missing`
- **Exact supporting evidence** quoted from the original request (when available)
- **Classification rationale** explaining why it received that status
- **Missing information**, if any
- **Suggested clarification question**

Every evidence quote is verified programmatically in Python against the preserved original request. BriefReady never invents evidence or treats unsupported assumptions as confirmed requirements.

---

## Round 2 Workflow

1. User pastes a client project request.
2. Exact original request is preserved verbatim.
3. Project requirements are extracted.
4. Each requirement is classified as **Confirmed**, **Unclear**, or **Missing**.
5. Every evidence quote is verified against the original request.
6. Vague words and phrases are detected.
7. Missing project decisions and gaps are identified.
8. Prioritised clarification questions are generated.
9. An editable project brief is generated.
10. A deliverables checklist is generated.
11. User copies the final brief.

---

## Technology Stack

| Layer | Technologies |
| --- | --- |
| **Frontend** | React, TypeScript, Vite, Tailwind CSS, shadcn/ui, Lucide React, React Router, Axios, React Hook Form, Zod, Sonner |
| **Backend** | Python 3.11, FastAPI, Uvicorn, Pydantic, HTTPX, python-dotenv, Tenacity |
| **AI** | Google Gemini API (structured JSON via HTTPX), custom Python workflow orchestrator, Python evidence validation |
| **Testing** | Pytest, HTTPX, Vitest, React Testing Library, Playwright |
| **Deployment** | Git, GitHub, Vercel (frontend), Render (backend) |

---

## Design Direction

Professional SaaS interface (not a basic chatbot):

- **Deep Teal:** `#102B35`
- **Indigo:** `#6B61C8`
- **Off-White:** `#F7F8FA`
- **Semantic Status Colors:** Mint (Confirmed), Amber (Unclear), Soft Red (Missing)
- **Typography:** Poppins (headings), Inter (body)

---

## Project Structure

```text
briefready/
├── .gitignore
├── README.md
├── PROJECT_STATUS.md
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   ├── pytest.ini
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── api/routes/          # health.py, analysis.py
│   │   ├── schemas/             # Pydantic request/response contracts
│   │   ├── services/            # Gemini client, Evidence Intelligence Engine, orchestrator
│   │   ├── prompts/             # Structured Gemini prompt templates
│   │   └── utils/               # Text normalization & exact quote matching
│   └── tests/                   # Pytest unit and API tests
└── frontend/
    ├── .env.example
    ├── package.json
    ├── index.html
    ├── tsconfig*.json
    ├── vite.config.ts
    ├── tailwind.config.ts
    ├── postcss.config.js
    ├── components.json
    ├── vitest.config.ts
    ├── playwright.config.ts
    ├── public/
    ├── src/
    │   ├── lib/                 # cn() utility & Axios client
    │   ├── types/               # Shared TypeScript interfaces
    │   ├── schemas/             # Zod form validation schemas
    │   ├── services/            # Typed API calls
    │   ├── hooks/               # Workflow state management
    │   ├── pages/               # HomePage, ResultsPage
    │   ├── components/          # ui/, layout/, input/, analysis/, brief/
    │   └── tests/               # Vitest + React Testing Library tests
    └── e2e/                     # Playwright E2E workflow tests
```

---

## Local Setup

> **Current status:** Scaffolding only. No application logic or dependencies have been installed yet.

### Prerequisites

- Python 3.11 (recommended for backend compatibility and Render deployment)
- Node.js (LTS recommended) and npm
- Git
- A Google Gemini API key

### Backend Setup

```bash
cd backend
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
Copy-Item .env.example .env
# Edit .env and set GEMINI_API_KEY

# Run development server (after implementation)
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment variables
Copy-Item .env.example .env
# Confirm VITE_API_BASE_URL matches the backend URL

# Run development server (after implementation)
npm run dev
```

### Testing Commands (after implementation)

```bash
# Backend
cd backend
pytest

# Frontend unit & component tests
cd frontend
npm test

# Frontend E2E tests
cd frontend
npx playwright install
npm run test:e2e
```

---

## Deployment Plan

- **Frontend:** Vercel (root directory: `frontend`, build command: `npm run build`, output directory: `dist`, env: `VITE_API_BASE_URL`)
- **Backend:** Render (root directory: `backend`, build command: `pip install -r requirements.txt`, start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`, env: `GEMINI_API_KEY`, `GEMINI_MODEL`, `CORS_ORIGINS`)

---

## Architecture Notes

- **No database or authentication** in Round 2 scope to keep the workflow focused and stateless.
- **Gemini integration via HTTPX + Tenacity** (no extra SDK dependency) gives explicit control over structured JSON payloads, timeouts, and retry policies.
- **Strict evidence verification** runs deterministically in Python after LLM extraction so hallucinated or altered quotes cannot pass as confirmed evidence.
