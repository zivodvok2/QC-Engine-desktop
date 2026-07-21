"""
Servallab — 10-slide Ipsos-branded presentation.
Ipsos navy #1B2A4A + Ipsos teal #00B5A3 only.
Run: python3 generate_servallab_ppt.py
"""

from datetime import date
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# ── Ipsos palette (navy + teal only) ──────────────────────────────────────────
NAVY       = RGBColor(0x1B, 0x2A, 0x4A)
TEAL       = RGBColor(0x00, 0xB5, 0xA3)
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT      = RGBColor(0xF1, 0xF4, 0xF8)   # near-white card bg
TEAL_PALE  = RGBColor(0xE0, 0xF7, 0xF5)   # very light teal tint
NAVY_MID   = RGBColor(0x2E, 0x44, 0x6E)   # mid navy for alt rows
GRAY       = RGBColor(0x6B, 0x72, 0x80)
DARK       = RGBColor(0x1B, 0x2A, 0x4A)
SUB_WHITE  = RGBColor(0xCC, 0xDD, 0xFF)   # light blue-white for header subtitles

SLIDE_W = Inches(13.33)
SLIDE_H = Inches(7.5)


# ── Primitives ─────────────────────────────────────────────────────────────────

def prs():
    p = Presentation()
    p.slide_width  = SLIDE_W
    p.slide_height = SLIDE_H
    return p


def blank(p):
    return p.slides.add_slide(p.slide_layouts[6])


def bg(s, color=WHITE):
    f = s.background.fill
    f.solid()
    f.fore_color.rgb = color


def rect(s, x, y, w, h, color):
    sh = s.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    return sh


def txt(s, text, x, y, w, h, size=12, bold=False, color=DARK,
        align=PP_ALIGN.LEFT, italic=False):
    txb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    txb.word_wrap = True
    tf = txb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = str(text)
    run.font.size      = Pt(size)
    run.font.bold      = bold
    run.font.italic    = italic
    run.font.color.rgb = color
    run.font.name      = "Calibri"


def header(s, title, subtitle=None, color=NAVY):
    rect(s, 0, 0, 13.33, 0.95, color)
    txt(s, title, 0.5, 0.09, 11, 0.58, size=27, bold=True, color=WHITE)
    if subtitle:
        txt(s, subtitle, 0.5, 0.65, 12.5, 0.28, size=11, color=SUB_WHITE)


def kpi(s, x, y, w, h, value, label, color=NAVY):
    rect(s, x, y, w, h, LIGHT)
    rect(s, x, y, w, 0.07, color)
    txt(s, value, x + 0.1, y + 0.18, w - 0.2, 0.65,
        size=32, bold=True, color=color, align=PP_ALIGN.CENTER)
    txt(s, label, x + 0.1, y + 0.85, w - 0.2, 0.42,
        size=10, color=GRAY, align=PP_ALIGN.CENTER)


def card(s, x, y, w, h, icon, title, body, accent=NAVY):
    """Benefit card with top-colour bar."""
    rect(s, x, y, w, h, LIGHT)
    rect(s, x, y, w, 0.07, accent)
    txt(s, icon,  x + 0.16, y + 0.13, 0.6, 0.5, size=20, color=accent)
    txt(s, title, x + 0.82, y + 0.13, w - 0.96, 0.4, size=12, bold=True, color=DARK)
    txt(s, body,  x + 0.16, y + 0.66, w - 0.3, h - 0.78, size=9.5, color=GRAY)


def step_col(s, x, num, title, desc, accent=NAVY):
    rect(s, x, 1.08, 2.32, 5.9, LIGHT)
    rect(s, x, 1.08, 2.32, 0.07, accent)
    # circle number
    rect(s, x + 0.88, 1.2, 0.56, 0.56, accent)
    txt(s, num, x + 0.88, 1.2, 0.56, 0.56, size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    txt(s, title, x + 0.12, 1.9,  2.08, 0.52, size=12, bold=True, color=DARK)
    txt(s, desc,  x + 0.12, 2.5,  2.08, 4.38, size=9.5, color=GRAY)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 1 — TITLE
# ══════════════════════════════════════════════════════════════════════════════

def slide_01_title(prs_obj):
    s = blank(prs_obj)
    bg(s, WHITE)

    # Full-width navy hero
    rect(s, 0, 0, 13.33, 3.55, NAVY)
    rect(s, 0, 3.55, 13.33, 0.09, TEAL)

    txt(s, "SERVALLAB", 0.7, 0.42, 12, 1.0,
        size=58, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    txt(s, "Automated Survey Data Quality Control + Manager Dashboard",
        0.7, 1.55, 12, 0.55,
        size=17, color=SUB_WHITE, align=PP_ALIGN.CENTER)
    txt(s, f"Operations Briefing  ·  {date.today().strftime('%B %Y')}",
        0.7, 2.22, 12, 0.38,
        size=12, color=GRAY, align=PP_ALIGN.CENTER, italic=True)

    txt(s, "From upload to audit-ready report — in under 60 seconds.",
        0.7, 3.75, 12, 0.5,
        size=15, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

    # 4 stat boxes
    stats = [
        ("< 60s",  "QC Report Time"),
        ("10+",    "Analysis Modules"),
        ("100%",   "Automated Pipeline"),
        ("AI",     "Verbatim Scoring"),
    ]
    for i, (val, lbl) in enumerate(stats):
        kpi(s, 0.5 + i * 3.1, 4.42, 2.82, 1.62, val, lbl, NAVY if i % 2 == 0 else TEAL)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 2 — THE PROBLEM
# ══════════════════════════════════════════════════════════════════════════════

def slide_02_problem(prs_obj):
    s = blank(prs_obj)
    bg(s, WHITE)
    header(s, "The Problem with Manual QC",
           "Why automated quality control is essential for CATI survey data", NAVY)

    # Left — problems
    rect(s, 0.5, 1.08, 5.9, 5.9, LIGHT)
    rect(s, 0.5, 1.08, 5.9, 0.07, NAVY)
    txt(s, "Without Servallab", 0.7, 1.2, 5.5, 0.45,
        size=15, bold=True, color=NAVY)
    problems = [
        ("Hours lost per study",
         "Manual QC of a 1,000-row dataset takes 4–6 analyst-hours. "
         "Errors get missed because reviewers fatigue."),
        ("Fraud slips through",
         "Interviewers who fabricate data or rush through interviews "
         "are nearly impossible to catch manually at scale."),
        ("No consistency",
         "Different analysts apply different thresholds. The same file "
         "reviewed twice produces different outputs."),
        ("Delayed delivery",
         "Data release is blocked waiting for QC sign-off. "
         "Client timelines slip when fieldwork runs late."),
        ("No audit trail",
         "Manual corrections leave no traceable record. Disputes with "
         "clients or regulators cannot be evidenced."),
    ]
    for i, (title, body) in enumerate(problems):
        y = 1.78 + i * 0.98
        rect(s, 0.65, y, 5.6, 0.86, WHITE if i % 2 == 0 else LIGHT)
        txt(s, "✕  " + title, 0.8, y + 0.05, 5.3, 0.32,
            size=10, bold=True, color=NAVY)
        txt(s, body, 0.8, y + 0.4, 5.3, 0.42, size=9, color=GRAY)

    # Right — solution
    rect(s, 6.9, 1.08, 5.9, 5.9, TEAL_PALE)
    rect(s, 6.9, 1.08, 5.9, 0.07, TEAL)
    txt(s, "With Servallab", 7.1, 1.2, 5.5, 0.45,
        size=15, bold=True, color=TEAL)
    solutions = [
        ("QC done in seconds",
         "Upload a file, click Run — full structured report across "
         "10 check types in under 60 seconds."),
        ("Fabrication detected automatically",
         "Sequential ID checks, numeric variance analysis, and "
         "speed flags catch bad interviewers without guesswork."),
        ("Rules applied identically every time",
         "The same configurable rule set runs on every dataset. "
         "Zero analyst variation, zero missed edge cases."),
        ("Same-day data release",
         "QC completes the day fieldwork closes. Analysts spend time "
         "on insights, not cleaning spreadsheets."),
        ("Full row-level audit trail",
         "Every flag, every fix, every QC run is timestamped and "
         "downloadable. Client disputes resolved in minutes."),
    ]
    for i, (title, body) in enumerate(solutions):
        y = 1.78 + i * 0.98
        rect(s, 7.05, y, 5.6, 0.86, WHITE if i % 2 == 0 else TEAL_PALE)
        txt(s, "✓  " + title, 7.2, y + 0.05, 5.3, 0.32,
            size=10, bold=True, color=TEAL)
        txt(s, body, 7.2, y + 0.4, 5.3, 0.42, size=9, color=GRAY)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 3 — PLATFORM OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════

def slide_03_platform(prs_obj):
    s = blank(prs_obj)
    bg(s, WHITE)
    header(s, "The Servallab Platform",
           "Two products, one ecosystem — QC Engine + Manager Dashboard", TEAL)

    # Central connector line
    rect(s, 6.55, 3.55, 0.25, 0.45, TEAL)

    # Left — QC Engine
    rect(s, 0.5, 1.08, 5.9, 6.3, LIGHT)
    rect(s, 0.5, 1.08, 5.9, 0.09, NAVY)
    txt(s, "QC ENGINE", 0.7, 1.22, 5.5, 0.42,
        size=16, bold=True, color=NAVY)
    txt(s, "servallab.com", 0.7, 1.65, 5.5, 0.28,
        size=10, color=GRAY, italic=True)

    engine_items = [
        ("Upload", "CSV, Excel, SPSS .sav — any format"),
        ("Auto-detect", "Columns, types, and survey structure"),
        ("Run 10+ checks", "Missing data, logic, duration, straightlining, AI verbatim"),
        ("Interviewer risk", "Composite fraud & quality risk score per interviewer"),
        ("Wave compare", "Statistical diff between survey waves"),
        ("Download report", "Excel/CSV with per-row flag detail"),
    ]
    for i, (bold_part, rest) in enumerate(engine_items):
        y = 2.05 + i * 0.82
        bg_c = WHITE if i % 2 == 0 else LIGHT
        rect(s, 0.65, y, 5.6, 0.72, bg_c)
        txt(s, bold_part + ":  " + rest, 0.82, y + 0.18, 5.3, 0.42,
            size=10, color=DARK)

    # Right — Dashboard
    rect(s, 6.95, 1.08, 5.9, 6.3, TEAL_PALE)
    rect(s, 6.95, 1.08, 5.9, 0.09, TEAL)
    txt(s, "MANAGER DASHBOARD", 7.15, 1.22, 5.5, 0.42,
        size=16, bold=True, color=TEAL)
    txt(s, "dashboard.servallab.com", 7.15, 1.65, 5.5, 0.28,
        size=10, color=GRAY, italic=True)

    dash_items = [
        ("Multi-project view", "All active studies tracked in one portal"),
        ("Live QC results", "QC Engine exports feed directly into the dashboard"),
        ("Backcheck tracking", "Log and review field verification outcomes"),
        ("Listen-in logging", "Supervisor monitoring sessions with pass/fail results"),
        ("Interviewer directory", "Cross-project performance history per field agent"),
        ("Role-based access", "QC Officers, Supervisors, Managers — different views"),
    ]
    for i, (bold_part, rest) in enumerate(dash_items):
        y = 2.05 + i * 0.82
        bg_c = WHITE if i % 2 == 0 else TEAL_PALE
        rect(s, 7.1, y, 5.6, 0.72, bg_c)
        txt(s, bold_part + ":  " + rest, 7.27, y + 0.18, 5.3, 0.42,
            size=10, color=DARK)

    # Arrow connector
    txt(s, "→", 6.48, 3.45, 0.55, 0.55, size=22, bold=True, color=TEAL, align=PP_ALIGN.CENTER)
    txt(s, "QC results\nflow in", 6.2, 4.05, 1.0, 0.55, size=8, color=GRAY, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 4 — AUTOMATED QC PIPELINE
# ══════════════════════════════════════════════════════════════════════════════

def slide_04_pipeline(prs_obj):
    s = blank(prs_obj)
    bg(s, WHITE)
    header(s, "Automated QC Pipeline",
           "Five steps from raw data to actionable report — no analyst required", NAVY)

    steps = [
        ("1", "Upload\nYour Data",
         "Drag-and-drop CSV, Excel, or SPSS .sav onto the upload panel. "
         "Servallab auto-detects all column names and data types.",
         NAVY),
        ("2", "Configure\nQC Rules",
         "Use sidebar toggles to activate checks: missing values, duration thresholds, "
         "logic rules, straightlining, AI verbatim scoring, duplicates, and more.",
         TEAL),
        ("3", "Run\nQC Analysis",
         "Click Run QC. The pipeline processes your data in under 60 seconds "
         "and returns a structured report across all active check modules.",
         NAVY),
        ("4", "Review\nFindings",
         "Explore 10 tabs: QC Report, Interviewers, Straightlining, Logic Checks, "
         "EDA, Wave Compare, Quotas, Data Preview, Config, and Demos.",
         TEAL),
        ("5", "Act &\nExport",
         "Download flagged rows, share reports with your team, adjust rules, "
         "or push QC results directly into the Manager Dashboard for sign-off.",
         NAVY),
    ]

    for i, (num, title, desc, accent) in enumerate(steps):
        step_col(s, 0.38 + i * 2.54, num, title, desc, accent)

    # Connector arrows
    for i in range(4):
        ax = 2.58 + i * 2.54
        txt(s, "→", ax, 3.75, 0.35, 0.42, size=16, bold=True, color=TEAL)

    # Bottom note
    rect(s, 0.38, 7.08, 12.6, 0.3, TEAL_PALE)
    txt(s, "The full pipeline runs headlessly via CLI for batch processing: "
        "python main.py --input survey.csv --output reports/",
        0.55, 7.1, 12.3, 0.26, size=9, color=NAVY, italic=True)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 5 — 10 ANALYSIS MODULES
# ══════════════════════════════════════════════════════════════════════════════

def slide_05_modules(prs_obj):
    s = blank(prs_obj)
    bg(s, WHITE)
    header(s, "10 Built-in Analysis Modules",
           "Every check runs automatically — configure thresholds in the sidebar or via JSON config", TEAL)

    modules = [
        ("QC Report",       "Summary of all flagged issues, severity counts, and pass/fail per check type"),
        ("Straightlining",  "Detects respondents giving identical answers across a rating battery"),
        ("Interviewers",    "Composite risk score per interviewer — fabrication, speed, productivity, SL"),
        ("Logic Checks",    "IF/THEN rule engine: catches contradictory or impossible cross-question responses"),
        ("EDA",             "Exploratory data analysis: distributions, correlations, missing-value heatmaps"),
        ("Wave Compare",    "Statistical diff between two survey waves — flags shifts and reassigned interviewers"),
        ("Quotas",          "Monitor quota fill rates; flag under/over-representation by segment"),
        ("Data Preview",    "Filterable, sortable table view of the raw uploaded dataset"),
        ("Config",          "Customise thresholds, rule sets, and active checks — exportable as JSON"),
        ("AI Rule Suggest", "Groq LLM analyses your dataset and suggests new QC rules automatically"),
    ]

    for i, (title, desc) in enumerate(modules):
        col, row = i % 2, i // 2
        x = 0.5 + col * 6.42
        y = 1.1  + row * 1.22
        accent = NAVY if col == 0 else TEAL
        rect(s, x, y, 6.12, 1.1, LIGHT)
        rect(s, x, y, 6.12, 0.06, accent)
        # number badge
        rect(s, x + 0.12, y + 0.12, 0.42, 0.42, accent)
        txt(s, str(i + 1), x + 0.12, y + 0.12, 0.42, 0.42,
            size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        txt(s, title, x + 0.65, y + 0.1, 2.1, 0.38,
            size=11, bold=True, color=DARK)
        txt(s, desc,  x + 0.65, y + 0.5, 5.35, 0.55,
            size=9, color=GRAY)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 6 — INTERVIEWER RISK INTELLIGENCE
# ══════════════════════════════════════════════════════════════════════════════

def slide_06_risk(prs_obj):
    s = blank(prs_obj)
    bg(s, WHITE)
    header(s, "Interviewer Risk Intelligence",
           "Automated composite risk scoring — know who to investigate before data leaves the field", NAVY)

    # Intro banner
    rect(s, 0.5, 1.08, 12.3, 0.72, TEAL_PALE)
    rect(s, 0.5, 1.08, 12.3, 0.07, TEAL)
    txt(s, "Every interviewer receives a composite risk score (0–100) combining four weighted signals. "
        "Supervisors see exactly who to check first — no spreadsheet trawling, no guesswork.",
        0.65, 1.13, 12.0, 0.62, size=11, color=DARK)

    # 4 score components
    components = [
        ("Fabrication\nDetection", "40%",
         "Sequential instance IDs, low numeric variance, and response pattern clustering "
         "— the strongest indicators of invented data."),
        ("Duration\nAnomaly", "25%",
         "Interviewer's average LOI vs peer IQR. Outliers who are consistently too fast "
         "are flagged for rushing or fabricating."),
        ("Straight-\nlining", "25%",
         "Percentage of an interviewer's respondents giving identical answers across a "
         "rating battery — indicates respondent disengagement or coaching."),
        ("Productivity\nOutlier", "10%",
         "Interview count vs peer distribution. Unusually high output suggests "
         "ghost interviews inflated to hit targets."),
    ]

    for i, (label, weight, desc) in enumerate(components):
        x = 0.5 + i * 3.1
        accent = NAVY if i % 2 == 0 else TEAL
        rect(s, x, 1.95, 2.92, 3.6, LIGHT)
        rect(s, x, 1.95, 2.92, 0.07, accent)
        txt(s, label,  x + 0.14, 2.1,  2.65, 0.58, size=12, bold=True, color=DARK)
        txt(s, weight, x + 0.14, 2.72, 2.65, 0.68,
            size=30, bold=True, color=accent, align=PP_ALIGN.CENTER)
        txt(s, "weight", x + 0.14, 3.38, 2.65, 0.28, size=9, color=GRAY, align=PP_ALIGN.CENTER)
        txt(s, desc,   x + 0.14, 3.72, 2.65, 1.72, size=9, color=GRAY)

    # Risk level band
    rect(s, 0.5, 5.7, 12.3, 1.58, LIGHT)
    rect(s, 0.5, 5.7, 12.3, 0.07, NAVY)
    txt(s, "Risk Levels", 0.7, 5.82, 2.2, 0.38, size=12, bold=True, color=DARK)

    levels = [
        ("HIGH  ≥ 60", "Escalate immediately to senior QC — do not release data", NAVY),
        ("MEDIUM  30–59", "Review closely, issue feedback letter to interviewer", TEAL),
        ("LOW  < 30", "Standard oversight — no immediate action required", GRAY),
    ]
    for j, (lbl, desc, color) in enumerate(levels):
        lx = 3.1 + j * 3.4
        rect(s, lx, 5.82, 3.15, 1.35, WHITE if j % 2 == 0 else TEAL_PALE)
        txt(s, lbl,  lx + 0.15, 5.9,  2.85, 0.38, size=11, bold=True, color=color)
        txt(s, desc, lx + 0.15, 6.32, 2.85, 0.78, size=9,  color=GRAY)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 7 — MANAGER DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════

def slide_07_dashboard(prs_obj):
    s = blank(prs_obj)
    bg(s, WHITE)
    header(s, "Manager Dashboard",
           "Live multi-project tracking portal — dashboard.servallab.com", TEAL)

    # Intro
    rect(s, 0.5, 1.08, 12.3, 0.72, TEAL_PALE)
    rect(s, 0.5, 1.08, 12.3, 0.07, TEAL)
    txt(s, "A dedicated management portal for QC Officers, Supervisors, and Operations Managers. "
        "QC results saved from the engine flow directly into the dashboard — no manual imports, no spreadsheet transfers. "
        "Every project tracked in real time, across all waves.",
        0.65, 1.13, 12.0, 0.62, size=11, color=DARK)

    # 6 dashboard sections
    sections = [
        ("Overview",
         "All active projects at a glance — wave status, QC completion rates, "
         "open flag counts, and interviewer headcount per study."),
        ("Quality Report",
         "Per-project QC records with approval status, duration flags, and "
         "straight-lining. Filter by interviewer, region, wave, or date range."),
        ("Performance Report",
         "Stacked bar chart of completes vs flags per interviewer. "
         "Identifies who is producing volume with high error rates."),
        ("Back-check",
         "Upload BC completion sheets — errors logged by type (fraudulent, "
         "refused, wrong respondent, etc.) with full interviewer breakdown."),
        ("Listen-in",
         "Log supervisor monitoring sessions manually or via batch upload. "
         "Pass/fail outcomes tracked per interviewer and supervisor."),
        ("Cancelled Interviews",
         "Upload cancellation records — regional and interviewer-level "
         "breakdown shows where dropout rates are abnormally high."),
    ]

    for i, (title, desc) in enumerate(sections):
        col, row = i % 3, i // 3
        x = 0.5 + col * 4.27
        y = 1.95 + row * 2.68
        accent = TEAL if col % 2 == 0 else NAVY
        rect(s, x, y, 4.02, 2.52, LIGHT)
        rect(s, x, y, 4.02, 0.07, accent)
        txt(s, title, x + 0.16, y + 0.15, 3.7, 0.38, size=12, bold=True, color=DARK)
        txt(s, desc,  x + 0.16, y + 0.6,  3.7, 1.82, size=9.5, color=GRAY)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 8 — DASHBOARD BUSINESS VALUE
# ══════════════════════════════════════════════════════════════════════════════

def slide_08_dash_value(prs_obj):
    s = blank(prs_obj)
    bg(s, WHITE)
    header(s, "Business Value of the Dashboard",
           "What management gains beyond the QC Engine alone", NAVY)

    left_items = [
        ("Real-time project health",
         "Management sees live QC completion rates without waiting for an analyst to compile a status update. "
         "One login — all studies, all waves, all in one view."),
        ("Interviewer accountability",
         "Field agents know their backcheck and listen-in results are logged centrally. "
         "Consistent monitoring deters fraud and motivates quality."),
        ("Supervisor oversight tracking",
         "The system records which supervisors completed backchecks and listen-in sessions — "
         "and when. Accountability is automatic, not self-reported."),
        ("Wave sign-off workflow",
         "QC Executives see the complete quality picture before a wave is released. "
         "Data cannot leave the field without a traceable dashboard sign-off step."),
    ]

    right_items = [
        ("Cross-project interviewer view",
         "A field agent who underperformed on Project A is flagged before they "
         "are assigned to Project B. Risk travels with the interviewer, not the study."),
        ("Audit-ready documentation",
         "Every upload, every flag, every action is timestamped and exportable as Excel. "
         "Client disputes and compliance audits are resolved in minutes, not days."),
        ("Reduced management overhead",
         "Operations managers previously spent 3–4 hours per week chasing QC status updates. "
         "The dashboard eliminates that entirely — the data is always current."),
        ("Scalable to any portfolio",
         "Adding a new project takes minutes. The same dashboard tracks 3 studies "
         "or 30 — no additional infrastructure or analyst headcount required."),
    ]

    for panel_x, items, accent in [(0.5, left_items, NAVY), (6.9, right_items, TEAL)]:
        rect(s, panel_x, 1.08, 5.9, 6.2, LIGHT)
        rect(s, panel_x, 1.08, 5.9, 0.07, accent)
        for i, (title, body) in enumerate(items):
            y = 1.22 + i * 1.48
            bg_c = WHITE if i % 2 == 0 else (TEAL_PALE if accent == TEAL else LIGHT)
            rect(s, panel_x + 0.15, y, 5.6, 1.36, bg_c)
            txt(s, title, panel_x + 0.3, y + 0.1,  5.25, 0.34, size=11, bold=True, color=accent)
            txt(s, body,  panel_x + 0.3, y + 0.48, 5.25, 0.82, size=9, color=GRAY)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 9 — BUSINESS CASE
# ══════════════════════════════════════════════════════════════════════════════

def slide_09_business_case(prs_obj):
    s = blank(prs_obj)
    bg(s, WHITE)
    header(s, "The Business Case",
           "Quantified impact on operations cost, data quality, and delivery time", TEAL)

    # Top 4 KPIs
    kpi(s, 0.5, 1.08, 2.9, 1.55, "< 60s",  "Time to QC Report\n(was 4–6 hours)",   NAVY)
    kpi(s, 3.6, 1.08, 2.9, 1.55, "60%",    "Analyst Time\nReduction",               TEAL)
    kpi(s, 6.7, 1.08, 2.9, 1.55, "3×",     "More Fraud Cases\nDetected",            NAVY)
    kpi(s, 9.8, 1.08, 2.9, 1.55, "0%",     "Rule Application\nVariation",           TEAL)

    # Comparison table
    rect(s, 0.5, 2.82, 12.3, 0.42, NAVY)
    for h, x, w in zip(
        ["Metric", "Manual Process", "With Servallab", "Impact"],
        [0.65, 3.5, 7.0, 10.2],
        [2.75, 3.4, 3.1, 2.95],
    ):
        txt(s, h, x, 2.9, w, 0.28, size=10, bold=True, color=WHITE)

    rows = [
        ("QC cycle time",        "4–6 hours per study",     "Under 60 seconds",          "Hours → seconds"),
        ("Analyst headcount",    "5 analysts per study",    "2 analysts per study",       "60% cost reduction"),
        ("Error detection rate", "~40% of issues caught",   "95%+ issues flagged",        "2.5× improvement"),
        ("Consistency",          "Varies by analyst",       "Identical every run",        "100% repeatable"),
        ("Audit readiness",      "Hours to compile",        "Instant Excel export",       "Same-day compliance"),
        ("Project visibility",   "Email status updates",    "Live dashboard for all PMs", "Real-time oversight"),
        ("Interviewer oversight","Manual spot checks",      "Automated risk scoring",     "Every interviewer, every wave"),
    ]

    for i, (metric, before, after, impact) in enumerate(rows):
        y = 3.38 + i * 0.52
        bg_c = LIGHT if i % 2 == 0 else WHITE
        rect(s, 0.5, y, 12.3, 0.5, bg_c)
        txt(s, metric, 0.65, y + 0.1, 2.75, 0.32, size=9, bold=True, color=DARK)
        txt(s, before, 3.5,  y + 0.1, 3.4,  0.32, size=9, color=GRAY)
        txt(s, after,  7.0,  y + 0.1, 3.1,  0.32, size=9, color=TEAL, bold=True)
        txt(s, impact, 10.2, y + 0.1, 2.95, 0.32, size=9, color=NAVY, bold=True)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 10 — CLOSING
# ══════════════════════════════════════════════════════════════════════════════

def slide_10_closing(prs_obj):
    s = blank(prs_obj)
    bg(s, WHITE)

    rect(s, 0, 0, 13.33, 3.62, NAVY)
    rect(s, 0, 3.62, 13.33, 0.1, TEAL)

    txt(s, "Servallab", 0.7, 0.42, 12, 0.95,
        size=54, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    txt(s, "Better Data. Faster. Every Time.",
        0.7, 1.52, 12, 0.52,
        size=20, color=SUB_WHITE, align=PP_ALIGN.CENTER, italic=True)
    txt(s, "servallab.com  ·  dashboard.servallab.com",
        0.7, 2.28, 12, 0.38,
        size=13, color=GRAY, align=PP_ALIGN.CENTER)

    txt(s, "What we've built", 0.7, 3.82, 12.0, 0.38,
        size=14, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

    bullets = [
        "Fully automated QC pipeline — 10 check modules, AI verbatim scoring, < 60s per study",
        "Interviewer risk intelligence — composite fraud score, flagging fabrication before data delivery",
        "Wave-over-wave comparison — statistical shift detection for longitudinal tracking studies",
        "Manager Dashboard — live multi-project oversight, backcheck & listen-in logging, role-based access",
        "Audit-ready exports — per-row traceability in Excel, timestamped QC history for every study",
        "Scalable — from a single survey to an entire quarterly tracking programme, same platform",
    ]
    for i, b in enumerate(bullets):
        txt(s, "▸  " + b, 1.0, 4.3 + i * 0.48, 11.33, 0.4,
            size=11, color=DARK, align=PP_ALIGN.CENTER)


# ── Build ──────────────────────────────────────────────────────────────────────

def build():
    p = prs()
    slide_01_title(p)
    slide_02_problem(p)
    slide_03_platform(p)
    slide_04_pipeline(p)
    slide_05_modules(p)
    slide_06_risk(p)
    slide_07_dashboard(p)
    slide_08_dash_value(p)
    slide_09_business_case(p)
    slide_10_closing(p)

    out = "Servallab_Presentation.pptx"
    p.save(out)
    print(f"Saved {len(p.slides)} slides → {out}")


if __name__ == "__main__":
    build()
