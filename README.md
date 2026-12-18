
# 🚀 StorePilot AI — Full-Stack Retail Operations MVP

<p align="center">
  <strong>Smart Retail Management. Simplified with AI.</strong>
  <br/>
  AI-powered retail operations platform for modern businesses and Pakistani retailers.
</p>

<p align="center">
  <a href="https://storepilot-ai-kohl.vercel.app/">🌐 Live Demo</a> •
  <a href="https://github.com/arif03362290021-cloud/Storepilot-ai">💻 GitHub Repository</a>
</p>

![React](https://img.shields.io/badge/React-TypeScript-blue)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-green)
![Python](https://img.shields.io/badge/Python-3.11+-yellow)
![Vite](https://img.shields.io/badge/Frontend-Vite-purple)
![Status](https://img.shields.io/badge/Project-MVP-orange)

---

## 📌 Table of Contents

- [🌟 About](#-about)
- [✨ Features](#-features)
- [🖥️ Screenshots](#️-screenshots)
- [🛠️ Tech Stack](#️-tech-stack)
- [⚙️ Requirements](#️-requirements)
- [🚀 Installation](#-installation)
- [🤖 AI API Setup](#-ai-api-setup-optional)
- [🧪 Verification](#-verification)
- [🔐 Security](#-security)
- [⚠️ Project Scope](#️-project-scope)
- [🗄️ Database Warning](#️-database-upgrade-warning)
- [👨‍💻 Founder & Team](#-founder--team)
- [📄 License](#-license)

---

## 🌟 About

**StorePilot AI** is a full-stack retail operations management MVP built with React, TypeScript, FastAPI, and SQLAlchemy.

It helps retailers manage inventory, track sales, record expenses, view business reports, and receive AI-powered business advice.

The platform includes secure account registration/login, HttpOnly session cookies, account-level business data isolation, and English/Urdu interface support.

**Live Demo:** https://storepilot-ai-kohl.vercel.app/

**GitHub:** https://github.com/arif03362290021-cloud/Storepilot-ai

---

## ✨ Features
<img width="1080" height="2052" alt="1000309915" src="https://github.com/user-attachments/assets/a0c20a47-8e8e-48ff-91c0-995654e215aa" />

- 📦 **Inventory Management** — Stock, SKU, product catalogue, and low-stock alerts.
- <img width="1014" height="676" alt="1000309914" src="https://github.com/user-attachments/assets/6983b313-9be9-40b8-b7b0-61f950fa9859" />

- 💰 **Sales Tracking** — Daily sales, profit, and transaction records.
- <img width="1080" height="720" alt="1000309925" src="https://github.com/user-attachments/assets/6cc0facb-5b6a-4c90-b4b9-b9d63ef8df03" />

- 🧾 **Expense Management** — Complete business expense records.
- <img width="1080" height="720" alt="1000309923" src="https://github.com/user-attachments/assets/814c1240-da84-46f3-85e9-cf74a229d051" />

- 📊 **Smart Reports** — Business performance in one click.
- <img width="1080" height="720" alt="1000309921" src="https://github.com/user-attachments/assets/c2667f34-5b99-426c-9059-b42fe150d6fe" />

- 🤖 **AI Assistant** — Advisory AI that does NOT create, edit, or delete business records.
- <img width="1080" height="929" alt="1000309911" src="https://github.com/user-attachments/assets/4226a8f6-ac39-4c71-85fa-4c7a13887d1e" />

- 🌐 **English / Urdu Interface** — Designed for Pakistani retailers.
- 🔐 **Secure Login** — HttpOnly cookies and Argon2 password hashing.
- 🏢 **Business Isolation** — Every account sees only its own data.
- 🏷️ **SKU Uniqueness** — Product SKUs are unique per business.

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Frontend | React + TypeScript + Vite |
| Backend | FastAPI + SQLAlchemy |
| Database | SQLite / PostgreSQL |
| AI Providers | Groq / OpenRouter / Gemini |
| Authentication | JWT + HttpOnly Cookies |
| Password Security | Argon2 |
| Testing | Pytest |
| CI/CD | GitHub Actions |

---

## ⚙️ Requirements

- Windows 10/11
- Node.js 20 or newer
- Python 3.11 or newer
- Internet access during first dependency installation
- PowerShell

---

## 🚀 Installation

### 1. Clone Repository

```powershell
git clone https://github.com/arif03362290021-cloud/Storepilot-ai.git
cd Storepilot-ai
```

### 2. Backend Setup

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `backend/.env` and replace `JWT_SECRET` with a unique random secret.

Generate it using:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Copy the generated value into `JWT_SECRET`.

**Never share or publish this value.**

Start backend:

```powershell
uvicorn app.main:app --reload
```

**Backend Health Check:**

http://127.0.0.1:8000/api/health

**API Documentation:**

http://127.0.0.1:8000/docs

### 3. Frontend Setup

Open a new PowerShell terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open:

http://localhost:5173

Register an account and business to begin.

**Note:** Vite proxies `/api` to `http://127.0.0.1:8000`.

For separately hosted frontend:

- Copy `frontend/.env.example` to `frontend/.env`.
- Set `VITE_API_BASE_URL` to the backend URL.
- Configure the backend's exact `FRONTEND_ORIGIN`.
- Configure secure cookie settings.

---

## 🤖 AI API Setup (Optional)

Core features do not require an AI API key. AI chat requires one provider key.

1. Open `backend/.env`.
2. Choose your provider:

```env
AI_PROVIDER=groq
```

Supported providers:

- `groq`
- `openrouter`
- `gemini`

3. Add your key to the matching variable:

```env
GROQ_API_KEY=
OPENROUTER_API_KEY=
GEMINI_API_KEY=
```

4. Set `AI_MODEL` to a model supported by your provider.
5. Restart the backend.

**⚠️ Warning:** Never place provider API keys in `frontend/.env`, React code, screenshots, or public repositories. `.env` files are ignored by Git.

---

## 🧪 Verification

### Backend Tests

```powershell
cd backend
pytest -q
```

### Frontend Build

```powershell
cd frontend
npm install
npm run build
```

The repository includes a GitHub Actions workflow that runs backend tests and frontend builds on pushes and pull requests.

---

## 🔐 Security

Implemented security features:

- Passwords hashed with Argon2.
- Sessions use signed JWT in HttpOnly cookies.
- Authentication tokens are not stored in localStorage.
- Product queries are scoped to the signed-in account's business.
- Sales queries are scoped to the signed-in account's business.
- Expense queries are scoped to the signed-in account's business.
- Product SKU uniqueness is enforced per business.
- AI provider keys are read only by the backend.
- AI Assistant is advisory only and cannot create, edit, or delete business records.

### Production Deployment Recommendations

Before public deployment:

- Use PostgreSQL.
- Enable HTTPS.
- Generate a long, random `JWT_SECRET`.
- Set `COOKIE_SECURE=true`.
- Configure the exact HTTPS `FRONTEND_ORIGIN`.
- Configure appropriate cookie, CORS, and CSRF settings.
- Prefer same-site frontend and backend domains.

---

## ⚠️ Project Scope

StorePilot AI is an MVP, not a production security certification.

Currently supports **one business workspace per user**.

Not yet implemented:

- Multiple workspaces.
- Roles and invitations.
- Password reset.
- Email verification.
- MFA.
- Rate limiting.
- Alembic migrations.
- PostgreSQL deployment.
- Backups.
- Monitoring.

---

## 🗄️ Database Upgrade Warning

This version changes the database schema.

- For a new test setup, use a fresh database.
- Do not delete an existing database containing real records.
- Existing databases require a planned schema migration.
- Alembic migrations are not included yet.

---

## 🌍 Live Project Links

**Live Demo:**  
https://storepilot-ai-kohl.vercel.app/

**GitHub Repository:**  
https://github.com/arif03362290021-cloud/Storepilot-ai

---

## 👨‍💻 Founder & Team

### 👑 Team Leader & Founder

**Syed Arif Shah**  
Founder & Team Leader — StorePilot AI

- 📱 WhatsApp: 03339249971
- 📧 Gmail: syedarifshah987@gmail.com
- 🔗 LinkedIn: https://www.linkedin.com/in/syed-arif-shah-0449b83a9
- 💻 GitHub: https://github.com/arif03362290021-cloud

### 🤝 Team Members

| # | Name | LinkedIn |
|---|---|---|
| 1 | Azhar Mehmood | [LinkedIn](https://linkedin.com/in/ch-azhar-mehmood-27ba47449) |
| 2 | Abdullah Shah | — |
| 3 | Muhammad Tayyab | [LinkedIn](https://www.linkedin.com/in/m-tayyab-894a2b449) |
| 4 | Munir Ishaq Awan | — |
| 5 | Rao Subhan Athar | [LinkedIn](https://www.linkedin.com/in/rao-subhan-41107a245/) |

---

## 📄 License

No specific open-source license has been declared for this repository yet.

Please contact the project owner before redistributing or using the project commercially.

---

<p align="center">
  <strong>StorePilot AI</strong><br/>
  Smart Retail. Better Decisions. Powered by AI.
</p>

<p align="center">
  🇵🇰 Built with love in Pakistan by Team StorePilot AI ❤️
</p>
