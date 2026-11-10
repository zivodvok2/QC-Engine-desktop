# QC Central — Ipsos Survey QC Engine

A survey quality-control platform for CATI and CAPI research teams. Upload a dataset, configure checks, and get a flagged report covering missing values, duration anomalies, straightlining, interviewer fraud signals, quota monitoring, and more.

## Features

### QC Engine (file-based)
- **QC Report** — missing values, range violations, duplicate records, fabrication patterns, consent/eligibility failures, verbatim quality scoring
- **Logic Checks** — custom IF / THEN rules to catch invalid conditional response patterns
- **Straightlining** — flags respondents giving identical answers across rating scale batteries
- **Interviewers** — weighted risk scores (0–100) per interviewer across fabrication, duration anomaly, straightlining, and productivity signals; supervisor grouping; flag trend chart; AI-generated feedback letters
- **Quotas** — target vs achieved tracking with RAG colouring; value dropdowns populated from the uploaded dataset; interlocked cross-quota groups; backend persistence per project
- **Wave Compare** — compare two dataset waves to detect drift, new interviewers, and changed values
- **EDA** — interactive frequency plots, distributions, correlations, and cross-tabs
- **Data Preview** — browse the cleaned dataset with column filtering and pagination
- **Config** — view active configuration and QC run audit trail
- **Demos** — video walkthroughs for every feature

### Dashboard (project management)
- Project registry with country-based row-level access control
- Upload QC results to a project (CSV, XLSX, SAV, Parquet supported)
- Quality Report, Timing, Back-check, Listen-In, Performance, Cancelled, and Combined Report tabs per project
- Executive summary with KPI grid, key findings, and high-risk interviewer table
- Interviewer directory with cross-project metrics
- Quota definitions — CRUD, bulk replace, achievement tracking
- Admin panel — user management (with country assignment), project creation and editing, upload history, supervisor management
- Excel and PowerPoint report exports

### Auth
- JWT sessions (7-day expiry)
- Email OTP for all logins; demo code shown in-UI when SMTP is not configured
- Google Authenticator TOTP as an alternative to email OTP
- Role-based access: `admin`, `manager`, `analyst`, `other`

## Supported file formats

| Format | Extension |
|---|---|
| CSV / TSV | `.csv`, `.tsv` |
| Excel | `.xlsx`, `.xls` |
| SPSS / SAV | `.sav` |
| Parquet | `.parquet` |

## Quick start

```bash
git clone https://github.com/zivodvok2/ipsos-qc-engine.git
cd ipsos-qc-engine
cp .env.example .env          # edit as needed
./start.sh                    # starts API + serves built frontend
```

Open `http://localhost:8000`. Sign in with `admin@example.com` and the password set in `BOOTSTRAP_ADMIN_PASSWORD`.

## Manual setup

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-api.txt

cd datasense-ui
npm ci
npm run build
cd ..

uvicorn api:app --host 0.0.0.0 --port 8000
```

## Environment variables

| Variable | Required | Description |
|---|---|---|
| `BOOTSTRAP_ADMIN_EMAIL` | Yes | Email for the seeded admin account |
| `BOOTSTRAP_ADMIN_PASSWORD` | Yes | Password for the seeded admin account |
| `JWT_SECRET` | Production | Stable secret for JWT signing; auto-generated in dev (sessions reset on restart) |
| `APP_ENV` | No | `production` enforces `JWT_SECRET`; default `development` |
| `GROQ_API_KEY` | No | Enables Groq AI features (verbatim scoring, feedback letters) |
| `SMTP_HOST` | No | SMTP server for OTP email delivery |
| `SMTP_PORT` | No | Default `587`; use `465` for SSL |
| `SMTP_USER` | No | SMTP login username |
| `SMTP_PASS` | No | SMTP login password |
| `DISABLE_OTP` | No | Set to `1` to skip OTP in development |
| `DATABASE_URL` | No | PostgreSQL URL for production; SQLite used if unset |

## Key API routes

| Route | Purpose |
|---|---|
| `POST /api/upload` | Upload a dataset file |
| `GET /api/sheets/{file_id}` | List sheet names for Excel uploads |
| `POST /api/run` | Run the QC rule engine |
| `GET /api/status/{job_id}` | Poll job progress |
| `GET /api/results/{job_id}` | Retrieve QC results |
| `GET /api/report/{job_id}` | Download Excel QC report |
| `POST /api/eda` | Generate EDA chart data |
| `GET /api/eda/values/{file_id}/{column}` | Get distinct values for a column |
| `GET /api/eda/summary/{file_id}` | Dataset summary statistics |
| `POST /api/logic/validate` | Validate custom IF/THEN logic rules |
| `POST /api/auth/login` | Authenticate and receive OTP challenge |
| `POST /api/auth/verify-otp` | Complete OTP and receive JWT |
| `POST /api/auth/register` | Self-register a new account |
| `GET /api/auth/me` | Current user profile |
| `GET /api/dashboard/summary` | Project summary list |
| `POST /api/dashboard/projects/full` | Create a project |
| `GET /api/dashboard/projects/{id}/executive-summary` | Executive summary |
| `GET /api/dashboard/projects/{id}/quota-definitions` | List quota definitions |
| `GET /api/dashboard/projects/{id}/quota-report` | Quota achievement report |
| `GET /api/dashboard/projects/{id}/ppt` | Download PowerPoint report |
| `GET /docs` | OpenAPI documentation |

## 19-item enhancement roadmap — completed

All 19 items from the Ipsos QC Engine Enhancement & Implementation Proposal have been delivered:

| # | Item | Status |
|---|---|---|
| 1 | Country-based project access control | Done |
| 2 | Edit project name and sample target after creation | Done |
| 3 | 2FA OTP code delivery (email + in-UI fallback) | Done |
| 4 | Multi-sheet QC configuration for Excel workbooks | Done |
| 5 | Interactive charts with Excel and PowerPoint export | Done |
| 6 | Interviewer module usage guidance and zero-value explanation | Done |
| 7 | QC report save 500 error fixed | Done |
| 8 | AI Generate Summary 502 error fixed with clear error messages | Done |
| 9 | SAV / SPSS file format support | Done |
| 10 | Interlocked quota tracking across combined segments | Done |
| 11 | Admin file upload at project setup unblocked | Done |
| 12 | Intermittent upload 422 error fixed | Done |
| 13 | Inactive Manage link fixed | Done |
| 14 | Quota outstanding report 404 fixed | Done |
| 15 | Quota target values auto-populated from uploaded dataset | Done |
| 16 | Large dataset loading — 150 MB limit enforced with clear message | Done |
| 17 | Variable quick-access fields now support typing and search | Done |
| 18 | QC report progress bar and size limit for large datasets | Done |
| 19 | Executive summary section in project dashboard | Done |

## Production notes

- Set `APP_ENV=production` and a stable `JWT_SECRET` before deployment.
- Use `DATABASE_URL` to point at PostgreSQL; SQLite is for development only.
- Configure SMTP variables to enable real OTP email delivery.
- Production refuses to start without `JWT_SECRET`.
