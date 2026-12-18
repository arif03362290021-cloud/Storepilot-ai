# StorePilot AI — Full-stack Retail Operations MVP

A responsive React + TypeScript frontend with a FastAPI + SQLAlchemy backend. The MVP includes account registration/login, an HttpOnly session cookie, account-level business data isolation, inventory, sales, expenses, reports, an advisory AI assistant, and English/Urdu interface support.

## 1. Requirements
- Windows 10/11 (PowerShell instructions below)
- Node.js 20 or newer
- Python 3.11 or newer
- Internet access during the first dependency installation

## 2. Backend setup (PowerShell)
Open a terminal in the project folder:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `backend/.env` and replace `JWT_SECRET` with a unique random secret. Generate one with:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Copy the generated value into `JWT_SECRET`. Do not share or publish this value.

Start the backend:

```powershell
uvicorn app.main:app --reload
```

Backend health check: http://127.0.0.1:8000/api/health
API documentation: http://127.0.0.1:8000/docs

## 3. Frontend setup (open a second terminal)
From the project root:

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. Register an account and business to begin. The Vite development server proxies `/api` requests to `http://127.0.0.1:8000`.

For a separately hosted frontend, copy `frontend/.env.example` to `frontend/.env` and set `VITE_API_BASE_URL` to your backend URL. Configure the backend's exact `FRONTEND_ORIGIN` and secure cookie settings for that deployment.

## 4. Add an AI API key (optional)
The app's core inventory, sales, expenses and reporting features do not require an AI API key. AI chat requires one provider key.

1. Open `backend/.env` (not any frontend file).
2. Choose `AI_PROVIDER=groq`, `openrouter`, or `gemini`.
3. Paste your own key on the matching line: `GROQ_API_KEY=`, `OPENROUTER_API_KEY=`, or `GEMINI_API_KEY=`.
4. Set `AI_MODEL` to a model supported by the provider you selected.
5. Restart the backend.

Never place a provider API key in `frontend/.env`, React code, screenshots, or a public repository. `.env` files are ignored by Git.

## 5. Verification commands
Backend tests:

```powershell
cd backend
pytest -q
```

Frontend production build:

```powershell
cd frontend
npm install
npm run build
```

The repository includes a GitHub Actions workflow that runs backend tests and the frontend production build on pushes and pull requests.

## 6. Security and scope
- Passwords are hashed with Argon2.
- Sessions use a signed JWT in an HttpOnly cookie; the token is not stored in browser localStorage.
- Product, sales and expense queries are scoped to the signed-in account's business.
- Product SKU uniqueness is enforced per business.
- AI provider keys are read only by the backend.
- AI chat is advisory and does not create, edit or delete business records.

This is an MVP, not a production security certification. It currently supports one business workspace per user account; multiple workspaces per user, roles/invitations, password reset, email verification, MFA, rate limiting, Alembic migrations, PostgreSQL deployment, backups and monitoring are not implemented.

Before public deployment, use PostgreSQL, HTTPS, a long random `JWT_SECRET`, `COOKIE_SECURE=true`, an exact HTTPS `FRONTEND_ORIGIN`, and an appropriate cookie/CORS/CSRF configuration. Prefer same-site frontend and backend domains. Review and test the deployment security settings before storing real business data.

## 7. Database upgrade warning
This version changes the database schema. For a new test setup, use a fresh database. Do not delete an existing database containing real records. Existing databases require a planned schema migration; Alembic migrations are not included yet.
