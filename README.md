# CampusFlow – College ERP (Academic Project)

A runnable full-stack college ERP starter with role-based login, dashboard analytics, and working student, faculty, attendance, fee, notice and library modules.

## Stack
- Frontend: React + Vite
- Backend: FastAPI + SQLAlchemy
- Database: SQLite by default (easy local setup)
- Authentication: JWT + PBKDF2 password hashing
- Charts: Recharts

## Requirements
- Python 3.10+
- Node.js 18+

## Run on Windows (PowerShell)

### 1. Backend
```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python seed.py
uvicorn app.main:app --reload
```
Backend: http://127.0.0.1:8000  
API docs: http://127.0.0.1:8000/docs

If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 2. Frontend (open a second terminal)
```powershell
cd frontend
npm install
npm run dev
```
Open the URL shown by Vite (normally http://localhost:5173).

## Demo accounts
All demo accounts use password: `Campus@123`
- Admin: `admin@campusflow.local`
- Faculty: `faculty@campusflow.local`
- Student: `student@campusflow.local`
- Accountant: `accounts@campusflow.local`
- Librarian: `librarian@campusflow.local`

These are local academic demo credentials. Change them before any real deployment.

## Included modules
- Login and role-aware navigation
- Dashboard summary and charts
- Student CRUD
- Faculty directory
- Attendance records
- Fee records and status updates
- Notices
- Library books and issue/return status
- Searchable tables and CSV export for student records

## Important notes
- This is a functional academic MVP, not a certified production ERP.
- Payments are recorded as demo records; no real money is collected.
- The AI assistant is a rule-based demo placeholder. Connect a real LLM through the backend only after adding a secure API key and access controls.
- SQLite is used for zero-configuration local setup. PostgreSQL can be configured later using `DATABASE_URL`.
