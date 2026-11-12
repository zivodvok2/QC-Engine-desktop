"""
Generates QC_Central_MSSQL_Setup_Guide.pdf
Run: python3 generate_mssql_setup_guide.py
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import ListFlowable, ListItem
import os

# ── Ipsos brand colours ────────────────────────────────────────────────────────
IPSOS_PURPLE  = colors.HexColor("#6D1F7E")
IPSOS_ORANGE  = colors.HexColor("#E05206")
IPSOS_LIGHT   = colors.HexColor("#F3EDF5")
IPSOS_BORDER  = colors.HexColor("#D5B8DC")
CODE_BG       = colors.HexColor("#F0F0F0")
CODE_BORDER   = colors.HexColor("#CCCCCC")
STEP_BG       = colors.HexColor("#EEE4F0")
WARN_BG       = colors.HexColor("#FFF3CD")
WARN_BORDER   = colors.HexColor("#FFC107")
SUCCESS_BG    = colors.HexColor("#D4EDDA")
SUCCESS_BDR   = colors.HexColor("#28A745")

W, H = A4

styles = getSampleStyleSheet()

def S(name, **kw):
    return ParagraphStyle(name, parent=styles["Normal"], **kw)

title_style    = S("Title",    fontName="Helvetica-Bold", fontSize=22, textColor=colors.white,    alignment=TA_CENTER, spaceAfter=4)
subtitle_style = S("Sub",      fontName="Helvetica",      fontSize=12, textColor=colors.white,    alignment=TA_CENTER, spaceAfter=2)
h1_style       = S("H1",       fontName="Helvetica-Bold", fontSize=15, textColor=IPSOS_PURPLE,    spaceBefore=14, spaceAfter=4)
h2_style       = S("H2",       fontName="Helvetica-Bold", fontSize=11, textColor=IPSOS_PURPLE,    spaceBefore=8,  spaceAfter=2)
body_style     = S("Body",     fontName="Helvetica",      fontSize=10, leading=15,                spaceBefore=2,  spaceAfter=2)
code_style     = S("Code",     fontName="Courier",        fontSize=9,  leading=13, textColor=colors.HexColor("#222222"))
note_style     = S("Note",     fontName="Helvetica-Oblique", fontSize=9, textColor=colors.HexColor("#555555"), spaceBefore=2)
step_style     = S("Step",     fontName="Helvetica-Bold", fontSize=10, textColor=IPSOS_PURPLE)
label_style    = S("Label",    fontName="Helvetica-Bold", fontSize=9,  textColor=colors.HexColor("#333333"))
footer_style   = S("Footer",   fontName="Helvetica",      fontSize=8,  textColor=colors.HexColor("#888888"), alignment=TA_CENTER)
toc_style      = S("TOC",      fontName="Helvetica",      fontSize=10, leading=18)
toc_num_style  = S("TOCNum",   fontName="Helvetica-Bold", fontSize=10, textColor=IPSOS_PURPLE)
white_style    = S("White",    fontName="Helvetica",      fontSize=10, textColor=colors.white)
white_b_style  = S("WhiteB",   fontName="Helvetica-Bold", fontSize=10, textColor=colors.white)

def code_block(lines, label=None):
    """Styled code block table."""
    rows = []
    if label:
        rows.append([Paragraph(label, label_style)])
    for line in lines:
        rows.append([Paragraph(line, code_style)])
    t = Table(rows, colWidths=[W - 4*cm])
    style = [
        ("BACKGROUND",  (0,0), (-1,-1), CODE_BG),
        ("BOX",         (0,0), (-1,-1), 0.5, CODE_BORDER),
        ("LEFTPADDING",  (0,0), (-1,-1), 10),
        ("RIGHTPADDING", (0,0), (-1,-1), 10),
        ("TOPPADDING",   (0,0), (-1,-1), 6),
        ("BOTTOMPADDING",(0,0), (-1,-1), 6),
    ]
    if label:
        style += [
            ("BACKGROUND",  (0,0), (0,0), IPSOS_PURPLE),
            ("TEXTCOLOR",   (0,0), (0,0), colors.white),
            ("LEFTPADDING",  (0,0), (0,0), 10),
            ("TOPPADDING",   (0,0), (0,0), 4),
            ("BOTTOMPADDING",(0,0), (0,0), 4),
        ]
    t.setStyle(TableStyle(style))
    return t

def callout(text, bg=STEP_BG, border=IPSOS_BORDER, icon=""):
    full = f"<b>{icon} </b>{text}" if icon else text
    t = Table([[Paragraph(full, body_style)]], colWidths=[W - 4*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), bg),
        ("BOX",          (0,0),(-1,-1), 0.8, border),
        ("LEFTPADDING",  (0,0),(-1,-1), 12),
        ("RIGHTPADDING", (0,0),(-1,-1), 12),
        ("TOPPADDING",   (0,0),(-1,-1), 8),
        ("BOTTOMPADDING",(0,0),(-1,-1), 8),
    ]))
    return t

def step_header(n, title):
    t = Table([[
        Paragraph(f"Step {n}", S("SN", fontName="Helvetica-Bold", fontSize=11, textColor=colors.white)),
        Paragraph(title,       S("ST", fontName="Helvetica-Bold", fontSize=11, textColor=colors.white)),
    ]], colWidths=[2*cm, W - 6*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), IPSOS_PURPLE),
        ("LEFTPADDING",  (0,0),(-1,-1), 10),
        ("RIGHTPADDING", (0,0),(-1,-1), 10),
        ("TOPPADDING",   (0,0),(-1,-1), 7),
        ("BOTTOMPADDING",(0,0),(-1,-1), 7),
        ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
    ]))
    return t

def section_divider(text):
    return Table([[Paragraph(text, S("SD", fontName="Helvetica-Bold", fontSize=13, textColor=colors.white))]],
        colWidths=[W - 4*cm],
        style=TableStyle([
            ("BACKGROUND",  (0,0),(-1,-1), IPSOS_ORANGE),
            ("LEFTPADDING", (0,0),(-1,-1), 14),
            ("TOPPADDING",  (0,0),(-1,-1), 8),
            ("BOTTOMPADDING",(0,0),(-1,-1), 8),
        ]))

def two_col(left_items, right_items):
    cw = (W - 4*cm) / 2 - 0.3*cm
    rows = []
    max_len = max(len(left_items), len(right_items))
    left_items  += [""] * (max_len - len(left_items))
    right_items += [""] * (max_len - len(right_items))
    for l, r in zip(left_items, right_items):
        rows.append([
            Paragraph(l, body_style) if l else Spacer(1,1),
            Paragraph(r, body_style) if r else Spacer(1,1),
        ])
    t = Table(rows, colWidths=[cw, cw])
    t.setStyle(TableStyle([
        ("VALIGN",       (0,0),(-1,-1), "TOP"),
        ("LEFTPADDING",  (0,0),(-1,-1), 4),
        ("RIGHTPADDING", (0,0),(-1,-1), 4),
        ("TOPPADDING",   (0,0),(-1,-1), 2),
        ("BOTTOMPADDING",(0,0),(-1,-1), 2),
    ]))
    return t

# ── Page template with header/footer ──────────────────────────────────────────
def on_page(canvas, doc):
    canvas.saveState()
    # Purple top bar
    canvas.setFillColor(IPSOS_PURPLE)
    canvas.rect(0, H - 1*cm, W, 1*cm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 9)
    canvas.drawString(1.5*cm, H - 0.65*cm, "QC Central — SQL Server Setup Guide")
    canvas.setFont("Helvetica", 9)
    canvas.drawRightString(W - 1.5*cm, H - 0.65*cm, "Ipsos Africa QC Team")
    # Orange bottom bar
    canvas.setFillColor(IPSOS_ORANGE)
    canvas.rect(0, 0, W, 0.7*cm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica", 8)
    canvas.drawCentredString(W/2, 0.22*cm, f"Page {doc.page}  |  Confidential – Internal Use Only")
    canvas.restoreState()

# ── Build document ─────────────────────────────────────────────────────────────
OUT = "/home/dvock/Downloads/QC_Central_MSSQL_Setup_Guide.pdf"
doc = SimpleDocTemplate(OUT, pagesize=A4,
    leftMargin=2*cm, rightMargin=2*cm, topMargin=1.8*cm, bottomMargin=1.5*cm)

story = []
sp = lambda n=6: Spacer(1, n)
hr = lambda: HRFlowable(width="100%", thickness=0.5, color=IPSOS_BORDER, spaceAfter=4, spaceBefore=4)

# ══════════════════════════════════════════════════════════════════════
# COVER PAGE
# ══════════════════════════════════════════════════════════════════════
cover = Table([[
    Paragraph("QC Central", title_style),
]], colWidths=[W - 4*cm])
cover.setStyle(TableStyle([
    ("BACKGROUND",   (0,0),(-1,-1), IPSOS_PURPLE),
    ("ALIGN",        (0,0),(-1,-1), "CENTER"),
    ("TOPPADDING",   (0,0),(-1,-1), 30),
    ("BOTTOMPADDING",(0,0),(-1,-1), 10),
]))
story.append(cover)

cover2 = Table([[
    Paragraph("Microsoft SQL Server Setup Guide", subtitle_style),
    Paragraph("Windows Server Deployment", subtitle_style),
    Paragraph("Ipsos Africa QC Team  ·  November 2026", subtitle_style),
]], colWidths=[W - 4*cm])
cover2.setStyle(TableStyle([
    ("BACKGROUND",   (0,0),(-1,-1), IPSOS_PURPLE),
    ("ALIGN",        (0,0),(-1,-1), "CENTER"),
    ("TOPPADDING",   (0,0),(-1,-1), 2),
    ("BOTTOMPADDING",(0,0),(-1,-1), 30),
]))
story.append(cover2)
story.append(sp(20))

# Quick-facts box
qf_data = [
    [Paragraph("<b>Applies to</b>", label_style),   Paragraph("QC Central v3.0+", body_style)],
    [Paragraph("<b>Database</b>", label_style),      Paragraph("Microsoft SQL Server 2019 or 2022", body_style)],
    [Paragraph("<b>OS</b>", label_style),            Paragraph("Windows Server 2019 / 2022", body_style)],
    [Paragraph("<b>Python</b>", label_style),        Paragraph("3.10 or later (64-bit)", body_style)],
    [Paragraph("<b>ODBC Driver</b>", label_style),   Paragraph("ODBC Driver 18 for SQL Server", body_style)],
    [Paragraph("<b>Prepared by</b>", label_style),   Paragraph("Ipsos Africa QC Team", body_style)],
]
qf_t = Table(qf_data, colWidths=[4*cm, W - 8*cm])
qf_t.setStyle(TableStyle([
    ("BACKGROUND",   (0,0),(-1,-1), IPSOS_LIGHT),
    ("BACKGROUND",   (0,0),(0,-1),  IPSOS_PURPLE),
    ("TEXTCOLOR",    (0,0),(0,-1),  colors.white),
    ("BOX",          (0,0),(-1,-1), 0.8, IPSOS_BORDER),
    ("INNERGRID",    (0,0),(-1,-1), 0.3, IPSOS_BORDER),
    ("LEFTPADDING",  (0,0),(-1,-1), 10),
    ("RIGHTPADDING", (0,0),(-1,-1), 10),
    ("TOPPADDING",   (0,0),(-1,-1), 5),
    ("BOTTOMPADDING",(0,0),(-1,-1), 5),
]))
story.append(qf_t)
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════════════
# TABLE OF CONTENTS
# ══════════════════════════════════════════════════════════════════════
story.append(Paragraph("Contents", h1_style))
story.append(hr())
toc_items = [
    ("1", "Prerequisites"),
    ("2", "Install SQL Server 2022"),
    ("3", "Create the qc_dashboard Database"),
    ("4", "Run the Migration Script"),
    ("5", "Install the Python ODBC Driver"),
    ("6", "Configure run.bat"),
    ("7", "Launch the Application"),
    ("8", "Verify the Connection"),
    ("9", "Troubleshooting"),
    ("10","Connection String Reference"),
]
for num, title in toc_items:
    t = Table([[
        Paragraph(f"{num}.", toc_num_style),
        Paragraph(title, toc_style),
        Paragraph("", toc_style),
    ]], colWidths=[0.8*cm, W - 7*cm, 2*cm])
    t.setStyle(TableStyle([
        ("LINEBELOW",    (0,0),(-1,-1), 0.3, IPSOS_BORDER),
        ("TOPPADDING",   (0,0),(-1,-1), 3),
        ("BOTTOMPADDING",(0,0),(-1,-1), 3),
        ("LEFTPADDING",  (0,0),(-1,-1), 2),
    ]))
    story.append(t)
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════════════
# SECTION 1 — PREREQUISITES
# ══════════════════════════════════════════════════════════════════════
story.append(section_divider("1  Prerequisites"))
story.append(sp(10))
story.append(Paragraph("Before you begin, ensure the following are available on the Windows Server:", body_style))
story.append(sp(6))

prereq_data = [
    [Paragraph("<b>Requirement</b>",   S("H", fontName="Helvetica-Bold", fontSize=10, textColor=colors.white)),
     Paragraph("<b>Version / Notes</b>", S("H", fontName="Helvetica-Bold", fontSize=10, textColor=colors.white)),
     Paragraph("<b>Where to get it</b>", S("H", fontName="Helvetica-Bold", fontSize=10, textColor=colors.white))],
    [Paragraph("Windows Server", body_style), Paragraph("2019 or 2022 (64-bit)", body_style), Paragraph("Ipsos IT / Azure", body_style)],
    [Paragraph("SQL Server", body_style),     Paragraph("2019 or 2022 — Standard or Developer edition", body_style), Paragraph("microsoft.com/sql-server", body_style)],
    [Paragraph("SQL Server Management Studio (SSMS)", body_style), Paragraph("v19 or later", body_style), Paragraph("aka.ms/ssmsfullsetup", body_style)],
    [Paragraph("Python 3.10+", body_style),   Paragraph("64-bit installer", body_style), Paragraph("python.org/downloads", body_style)],
    [Paragraph("ODBC Driver 18", body_style), Paragraph("For SQL Server", body_style), Paragraph("Step 5 in this guide", body_style)],
    [Paragraph("QC Central app files", body_style), Paragraph("Extracted to C:\\QCCentral", body_style), Paragraph("From deployment ZIP", body_style)],
    [Paragraph("migrate_to_mssql.sql", body_style), Paragraph("Migration script", body_style), Paragraph("Included in deployment ZIP", body_style)],
]
pt = Table(prereq_data, colWidths=[4.5*cm, 6*cm, 4.5*cm])
pt.setStyle(TableStyle([
    ("BACKGROUND",   (0,0),(-1,0),  IPSOS_PURPLE),
    ("TEXTCOLOR",    (0,0),(-1,0),  colors.white),
    ("BACKGROUND",   (0,1),(-1,-1), colors.white),
    ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white, IPSOS_LIGHT]),
    ("BOX",          (0,0),(-1,-1), 0.8, IPSOS_BORDER),
    ("INNERGRID",    (0,0),(-1,-1), 0.3, IPSOS_BORDER),
    ("LEFTPADDING",  (0,0),(-1,-1), 8),
    ("RIGHTPADDING", (0,0),(-1,-1), 8),
    ("TOPPADDING",   (0,0),(-1,-1), 5),
    ("BOTTOMPADDING",(0,0),(-1,-1), 5),
    ("VALIGN",       (0,0),(-1,-1), "TOP"),
]))
story.append(pt)
story.append(sp(10))
story.append(callout(
    "<b>Administrator rights required.</b>  All steps in this guide require a Windows account "
    "with local Administrator privileges.",
    bg=WARN_BG, border=WARN_BORDER
))

story.append(PageBreak())

# ══════════════════════════════════════════════════════════════════════
# SECTION 2 — INSTALL SQL SERVER
# ══════════════════════════════════════════════════════════════════════
story.append(section_divider("2  Install SQL Server 2022"))
story.append(sp(10))

story.append(step_header(1, "Download SQL Server 2022"))
story.append(sp(5))
story.append(Paragraph(
    "Go to <b>microsoft.com/en-us/sql-server/sql-server-downloads</b> and download "
    "<b>SQL Server 2022 Developer</b> (free for non-production) or the licensed edition "
    "provided by Ipsos IT.", body_style))
story.append(sp(10))

story.append(step_header(2, "Run the Installer"))
story.append(sp(5))
story.append(Paragraph("Launch <b>SQLServer2022-SSEI-Dev.exe</b> and choose <b>Basic</b> installation.", body_style))
story.append(sp(5))
story.append(callout(
    "During setup, note the <b>Server name</b> shown on the final screen — "
    "you will need it for the connection string (usually <b>localhost</b> or <b>.\\SQLEXPRESS</b>).",
    bg=WARN_BG, border=WARN_BORDER
))
story.append(sp(10))

story.append(step_header(3, "Enable SQL Server Authentication (Mixed Mode)"))
story.append(sp(5))
story.append(Paragraph("QC Central connects using a SQL login (SA). Ensure Mixed Mode is enabled:", body_style))
story.append(sp(5))
steps_txt = [
    "Open <b>SSMS</b> and connect to your SQL Server instance.",
    "Right-click the server node → <b>Properties</b> → <b>Security</b>.",
    "Under <i>Server Authentication</i>, select <b>SQL Server and Windows Authentication mode</b>.",
    "Click <b>OK</b>.",
    "In <b>Object Explorer</b> expand <b>Security → Logins → SA</b>.",
    "Right-click <b>SA</b> → <b>Properties</b> → set a strong password → uncheck <i>Login is disabled</i>.",
    "Restart the SQL Server service: <b>SQL Server Configuration Manager</b> → restart.",
]
for i, s in enumerate(steps_txt, 1):
    story.append(Paragraph(f"&nbsp;&nbsp;&nbsp;{i}. {s}", body_style))
story.append(sp(10))

story.append(step_header(4, "Open Port 1433 in Windows Firewall"))
story.append(sp(5))
story.append(Paragraph("Run the following in an Administrator PowerShell:", body_style))
story.append(sp(5))
story.append(code_block([
    "New-NetFirewallRule -DisplayName 'SQL Server 1433' `",
    "  -Direction Inbound -Protocol TCP `",
    "  -LocalPort 1433 -Action Allow",
], label="PowerShell (run as Administrator)"))

story.append(PageBreak())

# ══════════════════════════════════════════════════════════════════════
# SECTION 3 — CREATE DATABASE
# ══════════════════════════════════════════════════════════════════════
story.append(section_divider("3  Create the qc_dashboard Database"))
story.append(sp(10))

story.append(step_header(1, "Open SSMS and Connect"))
story.append(sp(5))
story.append(Paragraph(
    "Launch <b>SQL Server Management Studio</b>. In the Connect dialog:", body_style))
story.append(sp(5))

conn_data = [
    [Paragraph("<b>Field</b>", label_style),          Paragraph("<b>Value</b>", label_style)],
    [Paragraph("Server name", body_style),            Paragraph("localhost  (or your server name)", body_style)],
    [Paragraph("Authentication", body_style),         Paragraph("SQL Server Authentication", body_style)],
    [Paragraph("Login", body_style),                  Paragraph("SA", body_style)],
    [Paragraph("Password", body_style),               Paragraph("(the SA password you set in Step 2)", body_style)],
]
ct = Table(conn_data, colWidths=[4*cm, 10*cm])
ct.setStyle(TableStyle([
    ("BACKGROUND",   (0,0),(-1,0),  IPSOS_PURPLE),
    ("TEXTCOLOR",    (0,0),(-1,0),  colors.white),
    ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white, IPSOS_LIGHT]),
    ("BOX",          (0,0),(-1,-1), 0.8, IPSOS_BORDER),
    ("INNERGRID",    (0,0),(-1,-1), 0.3, IPSOS_BORDER),
    ("LEFTPADDING",  (0,0),(-1,-1), 8),
    ("RIGHTPADDING", (0,0),(-1,-1), 8),
    ("TOPPADDING",   (0,0),(-1,-1), 5),
    ("BOTTOMPADDING",(0,0),(-1,-1), 5),
]))
story.append(ct)
story.append(sp(10))

story.append(step_header(2, "Create the Database"))
story.append(sp(5))
story.append(Paragraph("In SSMS, open a New Query window and run:", body_style))
story.append(sp(5))
story.append(code_block([
    "CREATE DATABASE qc_dashboard",
    "  COLLATE Latin1_General_CI_AS;",
    "GO",
], label="SQL Server Management Studio — New Query"))
story.append(sp(8))
story.append(callout(
    "The collation <b>Latin1_General_CI_AS</b> (case-insensitive, accent-sensitive) is "
    "recommended for compatibility with the application's text comparisons.",
    bg=STEP_BG, border=IPSOS_BORDER
))
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════════════
# SECTION 4 — RUN MIGRATION SCRIPT
# ══════════════════════════════════════════════════════════════════════
story.append(section_divider("4  Run the Migration Script"))
story.append(sp(10))
story.append(Paragraph(
    "The file <b>migrate_to_mssql.sql</b> (included in the deployment package) creates all "
    "14 tables and imports the existing data from the SQLite database. "
    "This is a one-time operation.", body_style))
story.append(sp(8))

story.append(step_header(1, "Edit the Script (Database Name)"))
story.append(sp(5))
story.append(Paragraph(
    "Open <b>migrate_to_mssql.sql</b> in a text editor. "
    "Line 8 sets the target database — confirm it matches:", body_style))
story.append(sp(5))
story.append(code_block([
    "USE [qc_dashboard];  -- change if your DBA named it differently",
], label="migrate_to_mssql.sql — Line 8"))
story.append(sp(10))

story.append(step_header(2, "Run in SSMS"))
story.append(sp(5))
steps_sql = [
    "In SSMS, click <b>File → Open → File…</b> and select <b>migrate_to_mssql.sql</b>.",
    "In the toolbar, ensure the database dropdown shows <b>qc_dashboard</b>.",
    "Press <b>F5</b> (or click <b>Execute</b>) to run.",
    "Wait for <i>Command(s) completed successfully</i> in the Messages tab.",
]
for i, s in enumerate(steps_sql, 1):
    story.append(Paragraph(f"&nbsp;&nbsp;&nbsp;{i}. {s}", body_style))
story.append(sp(8))

story.append(step_header(3, "Verify Data Was Imported"))
story.append(sp(5))
story.append(Paragraph("Run this query to confirm all tables have data:", body_style))
story.append(sp(5))
story.append(code_block([
    "SELECT 'users'       AS tbl, COUNT(*) AS rows FROM dbo.users",
    "UNION ALL SELECT 'projects',     COUNT(*) FROM dbo.projects",
    "UNION ALL SELECT 'interviewers', COUNT(*) FROM dbo.interviewers",
    "UNION ALL SELECT 'timing_records', COUNT(*) FROM dbo.timing_records",
    "ORDER BY tbl;",
], label="SSMS — Verification Query"))
story.append(sp(8))

expected = [
    [Paragraph("<b>Table</b>", label_style),           Paragraph("<b>Expected rows</b>", label_style)],
    [Paragraph("users", body_style),                   Paragraph("35", body_style)],
    [Paragraph("projects", body_style),                Paragraph("22", body_style)],
    [Paragraph("interviewers", body_style),            Paragraph("49", body_style)],
    [Paragraph("timing_records", body_style),          Paragraph("56", body_style)],
    [Paragraph("backcheck_records", body_style),       Paragraph("18", body_style)],
    [Paragraph("listen_in_records", body_style),       Paragraph("13", body_style)],
    [Paragraph("password_reset_tokens", body_style),   Paragraph("32", body_style)],
]
et = Table(expected, colWidths=[7*cm, 7*cm])
et.setStyle(TableStyle([
    ("BACKGROUND",    (0,0),(-1,0),  IPSOS_PURPLE),
    ("TEXTCOLOR",     (0,0),(-1,0),  colors.white),
    ("ROWBACKGROUNDS",(0,1),(-1,-1), [colors.white, IPSOS_LIGHT]),
    ("BOX",           (0,0),(-1,-1), 0.8, IPSOS_BORDER),
    ("INNERGRID",     (0,0),(-1,-1), 0.3, IPSOS_BORDER),
    ("LEFTPADDING",   (0,0),(-1,-1), 10),
    ("RIGHTPADDING",  (0,0),(-1,-1), 10),
    ("TOPPADDING",    (0,0),(-1,-1), 5),
    ("BOTTOMPADDING", (0,0),(-1,-1), 5),
]))
story.append(et)
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════════════
# SECTION 5 — PYTHON + ODBC DRIVER
# ══════════════════════════════════════════════════════════════════════
story.append(section_divider("5  Install Python and the ODBC Driver"))
story.append(sp(10))

story.append(step_header(1, "Install Python 3.10+ (64-bit)"))
story.append(sp(5))
story.append(Paragraph(
    "Download from <b>python.org/downloads</b> and run the installer. "
    "On the first screen, check <b>Add Python to PATH</b>.", body_style))
story.append(sp(5))
story.append(callout(
    "Must be the <b>64-bit</b> installer. SQL Server's ODBC driver is 64-bit only.",
    bg=WARN_BG, border=WARN_BORDER
))
story.append(sp(10))

story.append(step_header(2, "Install ODBC Driver 18 for SQL Server"))
story.append(sp(5))
story.append(Paragraph(
    "Download <b>msodbcsql.msi</b> from Microsoft's website and run it:", body_style))
story.append(sp(5))
story.append(code_block([
    "# Verify the driver is registered after installation:",
    'odbcconf /Q QUERY | find "ODBC Driver 18"',
], label="Command Prompt"))
story.append(sp(5))
story.append(Paragraph(
    "You should see: <b>ODBC Driver 18 for SQL Server</b>", body_style))
story.append(sp(10))

story.append(step_header(3, "Install Python Dependencies"))
story.append(sp(5))
story.append(Paragraph(
    "Open a Command Prompt in the QC Central folder and run:", body_style))
story.append(sp(5))
story.append(code_block([
    "pip install -r requirements.txt",
], label="Command Prompt  (run from C:\\QCCentral)"))
story.append(sp(5))
story.append(Paragraph(
    "This installs <b>pyodbc</b> (SQL Server bridge), FastAPI, and all other dependencies.", body_style))
story.append(sp(10))

story.append(step_header(4, "Quick Connection Test"))
story.append(sp(5))
story.append(Paragraph("Confirm Python can reach SQL Server:", body_style))
story.append(sp(5))
story.append(code_block([
    "python -c \"",
    "import pyodbc",
    "conn = pyodbc.connect(",
    "  'DRIVER={ODBC Driver 18 for SQL Server};'",
    "  'SERVER=localhost;DATABASE=qc_dashboard;'",
    "  'UID=SA;PWD=YourPassword;TrustServerCertificate=yes;'",
    ")",
    "print('Connection OK:', conn.getinfo(pyodbc.SQL_SERVER_NAME))",
    "conn.close()",
    "\"",
], label="Command Prompt — Connection Test"))
story.append(sp(5))
story.append(callout(
    "Replace <b>YourPassword</b> with the actual SA password. "
    "Expected output: <b>Connection OK: localhost</b>",
    bg=SUCCESS_BG, border=SUCCESS_BDR
))
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════════════
# SECTION 6 — CONFIGURE run.bat
# ══════════════════════════════════════════════════════════════════════
story.append(section_divider("6  Configure run.bat"))
story.append(sp(10))

story.append(Paragraph(
    "The file <b>run.bat</b> (in the QC Central root folder) is the single startup script. "
    "It starts the SQL Server service, sets the database connection, and launches the app.", body_style))
story.append(sp(10))

story.append(step_header(1, "Edit the Password"))
story.append(sp(5))
story.append(Paragraph("Open <b>run.bat</b> in Notepad and find line 23:", body_style))
story.append(sp(5))
story.append(code_block([
    "set DATABASE_URL=mssql://SA:Ipsos@QC2026!@localhost,1433/qc_dashboard",
    "",
    "# Change to your SA password, e.g.:",
    "set DATABASE_URL=mssql://SA:YourActualPassword@localhost,1433/qc_dashboard",
], label="run.bat — Line 23 (edit password)"))
story.append(sp(5))
story.append(callout(
    "<b>Password rules:</b> If your SA password contains the characters <b>@  /  :</b> they must "
    "still work because the parser handles them correctly. "
    "However, avoid a password that starts with these characters.",
    bg=WARN_BG, border=WARN_BORDER
))
story.append(sp(10))

story.append(step_header(2, "Adjust the SQL Server Service Name (if needed)"))
story.append(sp(5))
story.append(Paragraph(
    "Line 14 of run.bat checks for the Windows service <b>MSSQLSERVER</b> (default instance). "
    "If your SQL Server is a named instance (e.g. SQLEXPRESS), change it:", body_style))
story.append(sp(5))
story.append(code_block([
    "# Default instance (SQL Server 2022 Basic install):",
    "sc query MSSQLSERVER",
    "",
    "# Named instance SQLEXPRESS:",
    "sc query MSSQL$SQLEXPRESS",
    "",
    "# Also update net start line:",
    "net start MSSQL$SQLEXPRESS",
], label="run.bat — Line 14 (service name)"))
story.append(sp(10))

story.append(step_header(3, "Save and Close"))
story.append(sp(5))
story.append(Paragraph("Save run.bat. No other changes are needed.", body_style))
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════════════
# SECTION 7 — LAUNCH THE APP
# ══════════════════════════════════════════════════════════════════════
story.append(section_divider("7  Launch the Application"))
story.append(sp(10))

story.append(step_header(1, "Right-Click run.bat → Run as Administrator"))
story.append(sp(5))
story.append(Paragraph(
    "Navigate to <b>C:\\QCCentral</b> in File Explorer. "
    "Right-click <b>run.bat</b> and select <b>Run as administrator</b>. "
    "A terminal window opens showing the startup sequence:", body_style))
story.append(sp(5))
story.append(code_block([
    "============================================",
    " QC Central  |  Ipsos",
    "============================================",
    "",
    "[1/3] Checking SQL Server...",
    "      SQL Server is already running.",
    "[2/3] Configuring environment...",
    "[3/3] Starting QC Central...",
    "",
    " API will be available at: http://localhost:8000",
    " Press Ctrl+C to stop.",
    "",
    "INFO:     Application startup complete.",
    "INFO:     Uvicorn running on http://0.0.0.0:8000",
], label="Expected console output"))
story.append(sp(10))

story.append(step_header(2, "Open the App in a Browser"))
story.append(sp(5))
story.append(Paragraph(
    "Open a browser and go to <b>http://localhost:8000</b>. "
    "Log in with the admin credentials.", body_style))
story.append(sp(5))

login_data = [
    [Paragraph("<b>Field</b>", label_style),    Paragraph("<b>Default Value</b>", label_style)],
    [Paragraph("Email", body_style),            Paragraph("admin@example.com", body_style)],
    [Paragraph("Password", body_style),         Paragraph("admin123", body_style)],
]
lt = Table(login_data, colWidths=[4*cm, 10*cm])
lt.setStyle(TableStyle([
    ("BACKGROUND",    (0,0),(-1,0),  IPSOS_PURPLE),
    ("TEXTCOLOR",     (0,0),(-1,0),  colors.white),
    ("ROWBACKGROUNDS",(0,1),(-1,-1), [colors.white, IPSOS_LIGHT]),
    ("BOX",           (0,0),(-1,-1), 0.8, IPSOS_BORDER),
    ("INNERGRID",     (0,0),(-1,-1), 0.3, IPSOS_BORDER),
    ("LEFTPADDING",   (0,0),(-1,-1), 10),
    ("RIGHTPADDING",  (0,0),(-1,-1), 10),
    ("TOPPADDING",    (0,0),(-1,-1), 5),
    ("BOTTOMPADDING", (0,0),(-1,-1), 5),
]))
story.append(lt)
story.append(sp(5))
story.append(callout(
    "<b>Change the default password immediately</b> after first login via "
    "Profile → Change Password.",
    bg=WARN_BG, border=WARN_BORDER
))
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════════════
# SECTION 8 — VERIFY CONNECTION
# ══════════════════════════════════════════════════════════════════════
story.append(section_divider("8  Verify the Connection"))
story.append(sp(10))

story.append(Paragraph(
    "After the app is running, run the following checks to confirm SQL Server is being used "
    "correctly:", body_style))
story.append(sp(8))

story.append(step_header(1, "API Health Check"))
story.append(sp(5))
story.append(code_block([
    "curl http://localhost:8000/health",
    "",
    '# Expected: {"status":"ok","version":"3.0.0"}',
], label="Command Prompt"))
story.append(sp(10))

story.append(step_header(2, "Database Row Count (SSMS)"))
story.append(sp(5))
story.append(Paragraph(
    "In SSMS, run this after some use to confirm writes are going to SQL Server:", body_style))
story.append(sp(5))
story.append(code_block([
    "USE qc_dashboard;",
    "SELECT TABLE_NAME, SUM(row_count) AS rows",
    "FROM sys.dm_db_partition_stats s",
    "JOIN INFORMATION_SCHEMA.TABLES t",
    "  ON s.object_id = OBJECT_ID(t.TABLE_NAME)",
    "WHERE index_id < 2",
    "GROUP BY TABLE_NAME ORDER BY TABLE_NAME;",
], label="SSMS — Row Count Query"))
story.append(sp(10))

story.append(step_header(3, "Login and Browse Projects"))
story.append(sp(5))
story.append(Paragraph(
    "Log into the app. Navigate to <b>Projects</b> — you should see 22 projects "
    "loaded from the migrated database.", body_style))
story.append(sp(8))

story.append(callout(
    "<b>All data confirmed:</b> 22 projects · 49 interviewers · 35 users · "
    "56 timing records · 18 backcheck records",
    bg=SUCCESS_BG, border=SUCCESS_BDR
))
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════════════
# SECTION 9 — TROUBLESHOOTING
# ══════════════════════════════════════════════════════════════════════
story.append(section_divider("9  Troubleshooting"))
story.append(sp(10))

issues = [
    (
        "Login timeout / Cannot connect to server",
        [
            "SQL Server service is not running → open Services.msc and start MSSQLSERVER.",
            "Port 1433 is blocked → check Windows Firewall (Section 2, Step 4).",
            "SA login is disabled → re-enable it in SSMS (Section 2, Step 3).",
            "Wrong server name → check SQL Server Configuration Manager for the exact instance name.",
        ]
    ),
    (
        "run.bat: 'Could not start SQL Server'",
        [
            "Must be run as Administrator → right-click → Run as administrator.",
            "Service name mismatch → update line 14 and 17 of run.bat (Section 6, Step 2).",
        ]
    ),
    (
        "ODBC Driver not found",
        [
            "ODBC Driver 18 is not installed → run installer from Microsoft (Section 5, Step 2).",
            "32-bit Python + 64-bit driver mismatch → install 64-bit Python.",
            "Confirm: run  odbcconf /Q QUERY  in cmd and look for 'ODBC Driver 18 for SQL Server'.",
        ]
    ),
    (
        "Migration script errors",
        [
            "Run the script in SSMS connected as SA with qc_dashboard selected.",
            "If tables already exist: the script uses DROP IF EXISTS — it is safe to re-run.",
            "Collation errors: ensure the database was created with Latin1_General_CI_AS.",
        ]
    ),
    (
        "App starts but shows no data",
        [
            "DATABASE_URL not set correctly in run.bat → double-check the password (Section 6).",
            "Migration script was not run → run migrate_to_mssql.sql (Section 4).",
            "Database name mismatch → ensure run.bat and SSMS both use 'qc_dashboard'.",
        ]
    ),
]

for title, points in issues:
    story.append(KeepTogether([
        Paragraph(f"<b>{title}</b>", h2_style),
        *[Paragraph(f"&nbsp;&nbsp;&nbsp;• {p}", body_style) for p in points],
        sp(6),
    ]))

story.append(PageBreak())

# ══════════════════════════════════════════════════════════════════════
# SECTION 10 — CONNECTION STRING REFERENCE
# ══════════════════════════════════════════════════════════════════════
story.append(section_divider("10  Connection String Reference"))
story.append(sp(10))

story.append(Paragraph(
    "The <b>DATABASE_URL</b> environment variable in run.bat controls which database "
    "the application uses. Format:", body_style))
story.append(sp(5))
story.append(code_block([
    "mssql://[user]:[password]@[server],[port]/[database]",
], label="DATABASE_URL format"))
story.append(sp(10))

cs_data = [
    [Paragraph("<b>Scenario</b>", label_style),          Paragraph("<b>DATABASE_URL value</b>", label_style)],
    [Paragraph("Local default instance\n(SQL Server 2022 Basic)", body_style),
     Paragraph("mssql://SA:Password@localhost,1433/qc_dashboard", code_style)],
    [Paragraph("Named instance SQLEXPRESS", body_style),
     Paragraph("mssql://SA:Password@localhost\\SQLEXPRESS,1433/qc_dashboard", code_style)],
    [Paragraph("Remote server (IP address)", body_style),
     Paragraph("mssql://SA:Password@192.168.1.10,1433/qc_dashboard", code_style)],
    [Paragraph("Remote server (hostname)", body_style),
     Paragraph("mssql://SA:Password@dbserver.ipsos.com,1433/qc_dashboard", code_style)],
    [Paragraph("Azure SQL Database", body_style),
     Paragraph("mssql://SA:Password@xxx.database.windows.net,1433/qc_dashboard", code_style)],
    [Paragraph("SQLite (local dev only)", body_style),
     Paragraph("Leave DATABASE_URL empty — app uses qc_dashboard.db", body_style)],
]
cs_t = Table(cs_data, colWidths=[5*cm, W - 9*cm])
cs_t.setStyle(TableStyle([
    ("BACKGROUND",    (0,0),(-1,0),  IPSOS_PURPLE),
    ("TEXTCOLOR",     (0,0),(-1,0),  colors.white),
    ("ROWBACKGROUNDS",(0,1),(-1,-1), [colors.white, IPSOS_LIGHT]),
    ("BOX",           (0,0),(-1,-1), 0.8, IPSOS_BORDER),
    ("INNERGRID",     (0,0),(-1,-1), 0.3, IPSOS_BORDER),
    ("LEFTPADDING",   (0,0),(-1,-1), 8),
    ("RIGHTPADDING",  (0,0),(-1,-1), 8),
    ("TOPPADDING",    (0,0),(-1,-1), 6),
    ("BOTTOMPADDING", (0,0),(-1,-1), 6),
    ("VALIGN",        (0,0),(-1,-1), "TOP"),
]))
story.append(cs_t)
story.append(sp(14))

# Final note
story.append(callout(
    "<b>Security note:</b>  Do not store the SA password in version control. "
    "On production servers, set DATABASE_URL as a Windows Environment Variable "
    "(System Properties → Advanced → Environment Variables) instead of hardcoding "
    "it in run.bat.",
    bg=WARN_BG, border=WARN_BORDER
))

story.append(sp(16))

# Sign-off table
sign = Table([[
    Paragraph("QC Central v3.0", S("SF", fontName="Helvetica-Bold", fontSize=10, textColor=IPSOS_PURPLE)),
    Paragraph("Ipsos Africa QC Team", body_style),
    Paragraph("November 2026", body_style),
]], colWidths=[(W - 4*cm)/3]*3)
sign.setStyle(TableStyle([
    ("BACKGROUND",   (0,0),(-1,-1), IPSOS_LIGHT),
    ("BOX",          (0,0),(-1,-1), 0.8, IPSOS_BORDER),
    ("ALIGN",        (0,0),(-1,-1), "CENTER"),
    ("TOPPADDING",   (0,0),(-1,-1), 8),
    ("BOTTOMPADDING",(0,0),(-1,-1), 8),
]))
story.append(sign)

# ── Build ──────────────────────────────────────────────────────────────────────
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print(f"PDF written: {OUT}")
print(f"Size: {os.path.getsize(OUT):,} bytes")
