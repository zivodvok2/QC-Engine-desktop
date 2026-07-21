from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether, PageBreak
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus.flowables import Flowable

OUTPUT = "QC_Engine_Developer_Guide.pdf"

# ── Colours ──────────────────────────────────────────────────────────────────
IPSOS_ORANGE   = colors.HexColor("#FF6200")
DARK_BG        = colors.HexColor("#1E1E2E")
LIGHT_GREY     = colors.HexColor("#F4F4F4")
MID_GREY       = colors.HexColor("#CCCCCC")
CODE_BG        = colors.HexColor("#EFEFEF")
BODY_TEXT      = colors.HexColor("#222222")
HEADING_COLOR  = colors.HexColor("#1A1A2E")

# ── Styles ────────────────────────────────────────────────────────────────────
styles = getSampleStyleSheet()

def S(name, **kw):
    return ParagraphStyle(name, **kw)

title_style = S("Title",
    fontSize=28, leading=34, textColor=colors.white,
    fontName="Helvetica-Bold", alignment=TA_LEFT, spaceAfter=6)

subtitle_style = S("Subtitle",
    fontSize=13, leading=18, textColor=colors.HexColor("#DDDDDD"),
    fontName="Helvetica", alignment=TA_LEFT, spaceAfter=4)

h1_style = S("H1",
    fontSize=18, leading=22, textColor=IPSOS_ORANGE,
    fontName="Helvetica-Bold", spaceBefore=18, spaceAfter=6)

h2_style = S("H2",
    fontSize=13, leading=17, textColor=HEADING_COLOR,
    fontName="Helvetica-Bold", spaceBefore=12, spaceAfter=4)

h3_style = S("H3",
    fontSize=11, leading=14, textColor=HEADING_COLOR,
    fontName="Helvetica-BoldOblique", spaceBefore=8, spaceAfter=3)

body_style = S("Body",
    fontSize=10, leading=15, textColor=BODY_TEXT,
    fontName="Helvetica", spaceAfter=4)

bullet_style = S("Bullet",
    fontSize=10, leading=14, textColor=BODY_TEXT,
    fontName="Helvetica", leftIndent=14, spaceAfter=3,
    bulletIndent=4, bulletFontName="Helvetica")

code_style = S("Code",
    fontSize=8.5, leading=12, textColor=colors.HexColor("#333333"),
    fontName="Courier", leftIndent=12, spaceAfter=2, spaceBefore=2,
    backColor=CODE_BG)

note_style = S("Note",
    fontSize=9.5, leading=13, textColor=colors.HexColor("#555555"),
    fontName="Helvetica-Oblique", leftIndent=10, spaceAfter=3)

toc_style = S("TOC",
    fontSize=10, leading=16, textColor=HEADING_COLOR,
    fontName="Helvetica", leftIndent=8)

# ── Custom cover background ───────────────────────────────────────────────────
class ColoredRect(Flowable):
    def __init__(self, w, h, color):
        Flowable.__init__(self)
        self.w, self.h, self.color = w, h, color
    def draw(self):
        self.canv.setFillColor(self.color)
        self.canv.rect(0, 0, self.w, self.h, fill=1, stroke=0)
    def wrap(self, *args):
        return self.w, self.h

# ── Helpers ───────────────────────────────────────────────────────────────────
def hr():
    return HRFlowable(width="100%", thickness=1, color=MID_GREY, spaceAfter=8)

def orange_hr():
    return HRFlowable(width="100%", thickness=2, color=IPSOS_ORANGE, spaceAfter=10)

def sp(n=1):
    return Spacer(1, n * 0.35 * cm)

def h1(text):
    return [orange_hr(), Paragraph(text, h1_style), sp(0.4)]

def h2(text):
    return [Paragraph(text, h2_style)]

def h3(text):
    return [Paragraph(text, h3_style)]

def body(text):
    return Paragraph(text, body_style)

def bullet(text):
    return Paragraph(f"• {text}", bullet_style)

def note(text):
    return Paragraph(f"<i>{text}</i>", note_style)

def code_block(lines):
    items = []
    for line in lines:
        safe = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        items.append(Paragraph(safe, code_style))
    return items

def table(headers, rows, col_widths=None):
    data = [headers] + rows
    w = col_widths or ([None] * len(headers))
    t = Table(data, colWidths=w, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), DARK_BG),
        ("TEXTCOLOR",  (0, 0), (-1, 0), colors.white),
        ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",   (0, 0), (-1, 0), 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_GREY]),
        ("FONTNAME",   (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE",   (0, 1), (-1, -1), 9),
        ("GRID",       (0, 0), (-1, -1), 0.4, MID_GREY),
        ("LEFTPADDING",  (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING",   (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 5),
        ("VALIGN",     (0, 0), (-1, -1), "TOP"),
    ]))
    return t

# ── Document ──────────────────────────────────────────────────────────────────
doc = SimpleDocTemplate(
    OUTPUT,
    pagesize=A4,
    leftMargin=2.2*cm, rightMargin=2.2*cm,
    topMargin=2*cm, bottomMargin=2*cm,
    title="QC Engine Developer Guide",
    author="Ipsos QC Team",
)

PAGE_W = A4[0] - 4.4*cm   # usable width

story = []

# ── Cover ─────────────────────────────────────────────────────────────────────
story.append(ColoredRect(PAGE_W, 5*cm, DARK_BG))
story.append(Spacer(1, -5*cm))          # overlay text on rect
story.append(Spacer(1, 0.7*cm))
story.append(Paragraph("QC Engine", title_style))
story.append(Paragraph("Developer Guide — Feature Addition & Customisation", subtitle_style))
story.append(Spacer(1, 3.3*cm))
story.append(HRFlowable(width="100%", thickness=3, color=IPSOS_ORANGE, spaceAfter=10))
story.append(Paragraph("Ipsos QC Team  ·  2026", note_style))
story.append(PageBreak())

# ── Table of Contents ─────────────────────────────────────────────────────────
story += h1("Table of Contents")
toc_items = [
    "1.  Project Overview",
    "2.  Tech Stack",
    "3.  Project Structure",
    "4.  Running Locally",
    "5.  Frontend Deep Dive",
    "6.  Backend Deep Dive",
    "7.  Database",
    "8.  Authentication",
    "9.  How to: Modify the Login Page",
    "10. How to: Add a New Feature Tab",
    "11. How to: Add a New API Endpoint",
    "12. How to: Add a New Database Table or Column",
    "13. Environment Variables",
    "14. Common Pitfalls",
]
for item in toc_items:
    story.append(Paragraph(item, toc_style))
story.append(PageBreak())

# ── 1. Project Overview ───────────────────────────────────────────────────────
story += h1("1. Project Overview")
story.append(body(
    "QC Engine is a survey quality control platform built for Ipsos. It lets users upload "
    "survey data files, run automated quality checks via an external engine (Servallab), "
    "and review results across multiple dimensions — interviewer performance, straight-lining, "
    "logic checks, quotas, wave comparisons, and more."
))
story.append(sp())
story += h2("Two application modes")
story.append(bullet("<b>QC Editor mode</b> — The main tool. Users upload a CSV/Excel file, trigger a QC run, and explore results across feature tabs."))
story.append(bullet("<b>Dashboard mode</b> — A read-only analytics view of saved project data. Activated when the hostname starts with <i>dashboard.*</i>."))
story.append(sp())

# ── 2. Tech Stack ─────────────────────────────────────────────────────────────
story += h1("2. Tech Stack")
story.append(table(
    ["Layer", "Technology"],
    [
        ["Frontend",         "React 18, TypeScript 5.5, Vite 5"],
        ["State management", "Zustand 4.5"],
        ["Data fetching",    "TanStack React Query 5 + Axios"],
        ["Styling",          "Tailwind CSS 3.4"],
        ["Charts / Icons",   "Recharts 2.12, Lucide React"],
        ["Backend",          "Python, FastAPI, Uvicorn"],
        ["Auth",             "JWT (PyJWT) + bcrypt + pyotp (TOTP)"],
        ["Database",         "PostgreSQL (production) / SQLite (local dev)"],
        ["External QC API",  "Servallab (servalab.onrender.com)"],
    ],
    col_widths=[5*cm, 11*cm],
))
story.append(sp())

# ── 3. Project Structure ───────────────────────────────────────────────────────
story += h1("3. Project Structure")
story.append(body("Top-level layout:"))
story += code_block([
    "QC-Engine-desktop/",
    "├── api.py                  # FastAPI app — backend entry point",
    "├── start.py                # Launches uvicorn",
    "├── shared_db.py            # Database layer (PostgreSQL + SQLite)",
    "├── requirements.txt        # Python dependencies",
    "├── .env                    # Backend environment variables",
    "├── routers/",
    "│   ├── auth.py             # /api/auth/* endpoints",
    "│   ├── projects.py         # /api/projects/* endpoints",
    "│   └── dashboard.py        # /api/dashboard/* endpoints",
    "└── datasense-ui/           # React frontend",
    "    ├── vite.config.ts      # Dev proxy: /api → localhost:8000",
    "    └── src/",
    "        ├── main.tsx        # React DOM root",
    "        ├── App.tsx         # Top-level component + routing logic",
    "        ├── api/            # All HTTP calls",
    "        │   ├── client.ts   # Axios instances",
    "        │   ├── auth.ts",
    "        │   ├── projects.ts",
    "        │   └── ...",
    "        ├── components/",
    "        │   ├── auth/LoginModal.tsx   # Login + Register + 2FA UI",
    "        │   ├── AppShell.tsx",
    "        │   ├── Sidebar.tsx",
    "        │   └── tabs/               # One file per feature tab",
    "        ├── store/",
    "        │   └── appStore.ts         # Zustand global state",
    "        └── types/                  # TypeScript type definitions",
])
story.append(sp())

# ── 4. Running Locally ────────────────────────────────────────────────────────
story += h1("4. Running Locally")
story += h2("Prerequisites")
story.append(bullet("Node.js 18+"))
story.append(bullet("Python 3.11+"))
story.append(sp(0.5))
story += h2("Start the backend")
story += code_block([
    "# Install Python dependencies",
    "pip install -r requirements.txt",
    "",
    "# Start the API server on port 8000",
    "python start.py",
])
story.append(body(
    "On first run the backend auto-creates the SQLite database and seeds a default admin account: "
    "<b>admin@example.com</b> / <b>admin1234</b>."
))
story.append(sp(0.5))
story += h2("Start the frontend")
story += code_block([
    "cd datasense-ui",
    "npm install",
    "npm run dev       # runs on http://localhost:5173",
])
story.append(note(
    "The Vite dev server proxies all /api requests to localhost:8000, so no URL changes are needed locally."
))
story.append(sp())

# ── 5. Frontend Deep Dive ─────────────────────────────────────────────────────
story += h1("5. Frontend Deep Dive")

story += h2("How the app decides what to render")
story.append(body(
    "App.tsx checks the hostname. If it starts with <i>dashboard.*</i> the Dashboard mode "
    "is shown; otherwise the full QC Editor is rendered. A LoginModal floats over both "
    "modes when the user is not authenticated."
))
story.append(sp(0.5))

story += h2("Navigation — no React Router")
story.append(body(
    "There is <b>no React Router</b>. Tab navigation is managed by Zustand via the "
    "<i>activeTab</i> field in <b>appStore.ts</b>. Clicking a sidebar item calls "
    "<i>setActiveTab(\"Interviewers\")</i> and App.tsx renders the matching component. "
    "There are no shareable URLs per tab."
))
story.append(sp(0.5))

story += h2("Global state (Zustand — appStore.ts)")
story.append(table(
    ["Field", "Purpose"],
    [
        ["authUser",      "The logged-in user object"],
        ["authToken",     "JWT token (mirrored to localStorage: ds_auth_token)"],
        ["activeTab",     "Which tab/view is currently shown"],
        ["loginOpen",     "Whether the login modal is visible"],
        ["qcResults",     "Results from the most recent QC run"],
        ["uploadedFile",  "The file currently being processed"],
    ],
    col_widths=[4*cm, 12*cm],
))
story.append(note("Use the useAppStore() hook inside any component to read or update these."))
story.append(sp(0.5))

story += h2("Two Axios clients (api/client.ts)")
story.append(bullet(
    "<b>dashboardClient</b> — Points to the local FastAPI backend (via Vite proxy in dev). "
    "Automatically injects the Bearer token on every request. A 401 triggers automatic logout."
))
story.append(bullet(
    "<b>qcClient</b> — Points to the external Servallab QC engine at servalab.onrender.com. "
    "Open access, no API key needed."
))
story.append(note("Always use dashboardClient for backend calls. Using qcClient by mistake will send the request to Servallab."))
story.append(sp())

# ── 6. Backend Deep Dive ──────────────────────────────────────────────────────
story += h1("6. Backend Deep Dive")

story += h2("Entry point — api.py")
story.append(body(
    "api.py creates the FastAPI app, registers CORS middleware, and mounts the three routers:"
))
story += code_block([
    "app.include_router(auth_router,      prefix='/api')",
    "app.include_router(projects_router,  prefix='/api')",
    "app.include_router(dashboard_router, prefix='/api')",
])
story.append(body("The lifespan handler calls shared_db.init_tables() once on startup."))
story.append(sp(0.5))

story += h2("Routers")
story.append(table(
    ["File", "Prefix", "Responsibility"],
    [
        ["routers/auth.py",      "/api/auth",      "Login, register, 2FA, TOTP, /me"],
        ["routers/projects.py",  "/api/projects",  "Project CRUD, QC result saves"],
        ["routers/dashboard.py", "/api/dashboard", "Analytics, record queries, Excel export"],
    ],
    col_widths=[4.5*cm, 4*cm, 7.5*cm],
))
story.append(sp(0.5))

story += h2("Protecting endpoints")
story.append(body("Endpoints that require a logged-in user use the get_current_user dependency:"))
story += code_block([
    "@router.get('/projects')",
    "def list_projects(current_user = Depends(get_current_user)):",
    "    ...",
])
story.append(body(
    "This dependency (defined in routers/auth.py) reads the Authorization: Bearer header, "
    "verifies the JWT, and returns the user dict. For admin-only endpoints, the router also "
    "checks current_user[\"role\"] against an ADMIN_ROLES constant."
))
story.append(sp())

# ── 7. Database ───────────────────────────────────────────────────────────────
story += h1("7. Database")

story += h2("PostgreSQL vs SQLite")
story.append(body(
    "shared_db.py detects which database to use at startup. If the <b>DATABASE_URL</b> "
    "environment variable is set it connects to PostgreSQL; otherwise it uses a local "
    "SQLite file (<i>qc_dashboard.db</i>). A thin adapter translates PostgreSQL-specific "
    "SQL to SQLite syntax automatically."
))
story.append(sp(0.5))

story += h2("Key tables")
story.append(table(
    ["Table", "Purpose"],
    [
        ["users",                    "Accounts, roles, 2FA state"],
        ["projects",                 "QC project definitions"],
        ["project_assignments",      "Which users belong to which projects"],
        ["quality_report_records",   "Per-interview QC data"],
        ["interviewers",             "Interviewer registry"],
        ["interviewer_actions",      "Block/warn/escalate audit trail"],
        ["upload_log",               "Audit trail for every data upload"],
        ["backcheck_records",        "Backcheck data with error flags"],
        ["listen_in_records",        "Quality assurance listen-in logs"],
    ],
    col_widths=[6*cm, 10*cm],
))
story.append(sp(0.5))

story += h2("Making DB calls")
story.append(body(
    "Use the helper functions in shared_db.py rather than raw connections in routers. "
    "Always use <b>%s</b> as the SQL placeholder (not ?). The adapter converts %s to ? "
    "for SQLite automatically — using ? directly breaks PostgreSQL."
))
story.append(sp())

# ── 8. Authentication ─────────────────────────────────────────────────────────
story += h1("8. Authentication")

story += h2("Login flow")
story.append(bullet("User submits email + password in LoginModal.tsx"))
story.append(bullet("Frontend calls POST /api/auth/login"))
story.append(bullet("Backend verifies password hash with bcrypt"))
story.append(bullet("If 2FA is enabled → backend returns {requires_otp: true} → frontend shows OTP input"))
story.append(bullet("On success → backend returns {token, user} → stored in localStorage + Zustand"))
story.append(bullet("All subsequent dashboardClient requests include the token automatically"))
story.append(sp(0.5))

story += h2("JWT configuration")
story.append(body(
    "Tokens are signed with HS256. The secret key is read from the <b>JWT_SECRET</b> env var "
    "(default: <i>\"dev-secret-change-in-prod\"</i> — change this in production). "
    "Tokens expire after <b>7 days</b>."
))
story.append(sp(0.5))

story += h2("User roles")
story.append(table(
    ["Role", "Access level"],
    [
        ["admin",       "Full access — all endpoints and admin actions"],
        ["manager",     "Can upload data and manage projects"],
        ["user",        "Read-only access to project data"],
        ["interviewer", "Interviewer-facing views only"],
    ],
    col_widths=[4*cm, 12*cm],
))
story.append(sp())

# ── 9. How to: Modify the Login Page ─────────────────────────────────────────
story += h1("9. How to: Modify the Login Page")
story.append(body(
    "The entire login UI lives in one file: "
    "<b>datasense-ui/src/components/auth/LoginModal.tsx</b>"
))
story.append(body(
    "It is a modal (overlay) that appears when loginOpen === true in the Zustand store. "
    "Three internal states control what is shown:"
))
story.append(table(
    ["State", "What is shown"],
    [
        ['"login"',    "Email + password form"],
        ['"register"', "Registration form (name, email, password)"],
        ['"otp"',      "OTP verification input (shown after login if 2FA is enabled)"],
    ],
    col_widths=[4*cm, 12*cm],
))
story.append(sp(0.5))

story += h2("Example: Add a 'Forgot Password?' link")
story += code_block([
    "// In LoginModal.tsx — below the password <input>",
    "<button",
    "  type='button'",
    "  className='text-sm text-blue-400 hover:underline mt-1 text-left'",
    "  onClick={() => {",
    "    // TODO: trigger password reset flow",
    "    alert('Password reset email sent!');",
    "  }}",
    ">",
    "  Forgot password?",
    "</button>",
])
story.append(sp(0.5))

story += h2("Example: Add a new field to the registration form")
story.append(bullet("Add a new &lt;input&gt; in the Register form section, wired to local state"))
story.append(bullet("Include the field in the handleRegister function's payload"))
story.append(bullet("Update the register() function in <b>src/api/auth.ts</b>"))
story.append(bullet("Update the RegisterRequest Pydantic model in <b>routers/auth.py</b>"))
story.append(bullet("Update create_user() in <b>shared_db.py</b> and add the column to init_tables()"))
story.append(sp())

# ── 10. How to: Add a New Feature Tab ─────────────────────────────────────────
story += h1("10. How to: Add a New Feature Tab")
story.append(body("Example: adding a 'Comments' tab. Four files to touch:"))
story.append(sp(0.5))

story += h2("Step 1 — Create the component")
story += code_block([
    "// datasense-ui/src/components/tabs/Comments.tsx",
    "export default function Comments() {",
    "  return (",
    "    <div className='p-6'>",
    "      <h2 className='text-xl font-semibold mb-4'>Comments</h2>",
    "      {/* your UI here */}",
    "    </div>",
    "  );",
    "}",
])
story.append(sp(0.5))

story += h2("Step 2 — Register the tab name in the store")
story.append(body(
    "In <b>src/store/appStore.ts</b>, find the TabName type (union of all tab names) "
    "and add <i>\"Comments\"</i> to it."
))
story.append(sp(0.5))

story += h2("Step 3 — Add it to the Sidebar")
story.append(body(
    "In <b>src/components/Sidebar.tsx</b>, find the tabs array and add an entry:"
))
story += code_block([
    "{ label: 'Comments', icon: MessageSquare }",
    "// Import MessageSquare (or any icon) from 'lucide-react'",
])
story.append(sp(0.5))

story += h2("Step 4 — Render it in App.tsx")
story += code_block([
    "// In App.tsx, find the activeTab render block and add:",
    "{activeTab === 'Comments' && <Comments />}",
])
story.append(sp())

# ── 11. How to: Add a New API Endpoint ────────────────────────────────────────
story += h1("11. How to: Add a New API Endpoint")
story.append(body("Example: GET /api/comments — four steps."))
story.append(sp(0.5))

story += h2("Step 1 — Add the route to a router file")
story += code_block([
    "# routers/comments.py",
    "from fastapi import APIRouter, Depends",
    "from routers.auth import get_current_user",
    "import shared_db",
    "",
    "router = APIRouter()",
    "",
    "@router.get('/comments')",
    "def get_comments(current_user = Depends(get_current_user)):",
    "    rows = shared_db.get_comments()",
    "    return {'comments': rows}",
])
story.append(sp(0.5))

story += h2("Step 2 — Register the router in api.py")
story += code_block([
    "from routers.comments import router as comments_router",
    "app.include_router(comments_router, prefix='/api')",
])
story.append(sp(0.5))

story += h2("Step 3 — Add the frontend API call")
story += code_block([
    "// src/api/comments.ts",
    "import { dashboardClient } from './client';",
    "",
    "export async function getComments() {",
    "  const res = await dashboardClient.get('/api/comments');",
    "  return res.data.comments;",
    "}",
])
story.append(sp(0.5))

story += h2("Step 4 — Use it in a component with React Query")
story += code_block([
    "import { useQuery } from '@tanstack/react-query';",
    "import { getComments } from '../api/comments';",
    "",
    "export default function Comments() {",
    "  const { data, isLoading } = useQuery({",
    "    queryKey: ['comments'],",
    "    queryFn: getComments,",
    "  });",
    "  if (isLoading) return <p>Loading...</p>;",
    "  return <ul>{data?.map(c => <li key={c.id}>{c.text}</li>)}</ul>;",
    "}",
])
story.append(sp())

# ── 12. How to: Add DB Table/Column ───────────────────────────────────────────
story += h1("12. How to: Add a New Database Table or Column")
story.append(body(
    "All schema changes go in <b>shared_db.py</b> inside the <i>init_tables()</i> function."
))
story.append(sp(0.5))

story += h2("Adding a new table")
story += code_block([
    "conn.execute('''",
    "    CREATE TABLE IF NOT EXISTS comments (",
    "        id SERIAL PRIMARY KEY,",
    "        project_id INTEGER REFERENCES projects(id),",
    "        author_id  INTEGER REFERENCES users(id),",
    "        body       TEXT NOT NULL,",
    "        created_at TIMESTAMP DEFAULT NOW()",
    "    )",
    "''')",
])
story.append(note("IF NOT EXISTS makes this safe to run on every startup."))
story.append(sp(0.5))

story += h2("Adding a column to an existing table")
story += code_block([
    "try:",
    "    conn.execute('ALTER TABLE users ADD COLUMN phone TEXT')",
    "except Exception:",
    "    pass  # column already exists",
])
story.append(sp(0.5))

story += h2("Add a helper function in shared_db.py")
story += code_block([
    "def get_comments(project_id: int):",
    "    with get_connection() as conn:",
    "        rows = conn.execute(",
    "            'SELECT * FROM comments WHERE project_id = %s ORDER BY created_at DESC',",
    "            (project_id,)",
    "        ).fetchall()",
    "    return [dict(r) for r in rows]",
])
story.append(sp())

# ── 13. Environment Variables ─────────────────────────────────────────────────
story += h1("13. Environment Variables")
story += h2("Backend (.env in project root)")
story.append(table(
    ["Variable", "Required", "Description"],
    [
        ["DATABASE_URL", "No",       "PostgreSQL connection string. If absent, SQLite is used."],
        ["JWT_SECRET",   "Yes (prod)","Secret for signing JWT tokens. Change from default in production."],
        ["ALLOWED_ORIGINS", "No",    "Comma-separated CORS origins. Defaults to *."],
        ["PORT",         "No",       "Port for uvicorn. Defaults to 8000."],
    ],
    col_widths=[4.5*cm, 3*cm, 8.5*cm],
))
story.append(sp(0.5))
story += h2("Frontend (datasense-ui/.env.local  /  .env.production)")
story.append(table(
    ["Variable", "Description"],
    [
        ["VITE_API_URL", "Base URL of the backend. Empty in dev (Vite proxy handles it)."],
    ],
    col_widths=[4.5*cm, 11.5*cm],
))
story.append(note("All frontend env vars must be prefixed VITE_ to be accessible in browser code."))
story.append(sp())

# ── 14. Common Pitfalls ────────────────────────────────────────────────────────
story += h1("14. Common Pitfalls")

pitfalls = [
    (
        "SQL placeholder syntax",
        "Always use %s in SQL queries, not ?. The SQLite adapter converts %s → ? "
        "automatically. Using ? directly breaks PostgreSQL."
    ),
    (
        "JWT secret in production",
        "The default JWT_SECRET is \"dev-secret-change-in-prod\". Deploying without "
        "changing this means any JWT signed with the dev secret is valid in production — "
        "a serious security issue."
    ),
    (
        "Two Axios clients",
        "qcClient sends requests to Servallab (external). dashboardClient sends requests "
        "to your FastAPI backend. Using the wrong one in a component is a silent bug — "
        "the request goes to the wrong server with no error."
    ),
    (
        "Tab navigation is not URL-based",
        "Refreshing the page always returns to the default tab. If you need deep-linking "
        "or shareable tab URLs, you must add React Router and wire it to the Zustand store."
    ),
    (
        "Migrations are additive only",
        "init_tables() is designed to run on every startup and only ever adds things — "
        "it never drops or modifies existing columns. To change a column type or rename "
        "one, do it manually in the database or write a separate migration script."
    ),
    (
        "Default admin account (local only)",
        "SQLite databases are seeded with admin@example.com / admin1234 if no users exist. "
        "In production (PostgreSQL) this seed does not run — create your first admin via "
        "the register endpoint, then update the role directly in the database."
    ),
]

for title, desc in pitfalls:
    story.append(KeepTogether([
        Paragraph(f"<b>{title}</b>", body_style),
        Paragraph(desc, note_style),
        sp(0.4),
    ]))

# ── Build ─────────────────────────────────────────────────────────────────────
doc.build(story)
print(f"PDF written to {OUTPUT}")
