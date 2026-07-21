from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import os

SCREENSHOTS = "/home/dvock/Pictures/Screenshots"

# Brand colors from the app
NAVY   = RGBColor(0x1a, 0x27, 0x3c)   # sidebar dark
TEAL   = RGBColor(0x2d, 0xd4, 0xbf)   # accent teal
WHITE  = RGBColor(0xff, 0xff, 0xff)
LIGHT  = RGBColor(0xf1, 0xf5, 0xf9)   # slide bg

SLIDE_W = Inches(13.33)
SLIDE_H = Inches(7.5)

prs = Presentation()
prs.slide_width  = SLIDE_W
prs.slide_height = SLIDE_H

BLANK = prs.slide_layouts[6]   # completely blank


def bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_title_slide(title, subtitle=""):
    slide = prs.slides.add_slide(BLANK)
    bg(slide, NAVY)

    # teal accent bar on left
    bar = slide.shapes.add_shape(1, 0, 0, Inches(0.25), SLIDE_H)
    bar.fill.solid(); bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    tx = slide.shapes.add_textbox(Inches(0.6), Inches(2.8), Inches(12), Inches(1.2))
    tf = tx.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title; p.alignment = PP_ALIGN.LEFT
    r = p.runs[0]; r.font.size = Pt(40); r.font.bold = True; r.font.color.rgb = WHITE

    if subtitle:
        tx2 = slide.shapes.add_textbox(Inches(0.6), Inches(4.1), Inches(12), Inches(0.8))
        tf2 = tx2.text_frame
        p2 = tf2.paragraphs[0]
        p2.text = subtitle; p2.alignment = PP_ALIGN.LEFT
        r2 = p2.runs[0]; r2.font.size = Pt(20); r2.font.color.rgb = TEAL


def add_section_divider(section_title):
    slide = prs.slides.add_slide(BLANK)
    bg(slide, NAVY)

    # full-width teal bar at top
    bar = slide.shapes.add_shape(1, 0, 0, SLIDE_W, Inches(0.12))
    bar.fill.solid(); bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    tx = slide.shapes.add_textbox(Inches(1), Inches(2.9), Inches(11), Inches(1.5))
    tf = tx.text_frame
    p = tf.paragraphs[0]
    p.text = section_title; p.alignment = PP_ALIGN.CENTER
    r = p.runs[0]; r.font.size = Pt(36); r.font.bold = True; r.font.color.rgb = TEAL


def add_screenshot_slide(img_filename, slide_title, label=""):
    img_path = os.path.join(SCREENSHOTS, img_filename)
    slide = prs.slides.add_slide(BLANK)
    bg(slide, LIGHT)

    # Header bar
    hdr = slide.shapes.add_shape(1, 0, 0, SLIDE_W, Inches(0.65))
    hdr.fill.solid(); hdr.fill.fore_color.rgb = NAVY
    hdr.line.fill.background()

    # teal left accent on header
    acc = slide.shapes.add_shape(1, 0, 0, Inches(0.22), Inches(0.65))
    acc.fill.solid(); acc.fill.fore_color.rgb = TEAL
    acc.line.fill.background()

    # Title text
    tx = slide.shapes.add_textbox(Inches(0.38), Inches(0.08), Inches(11), Inches(0.5))
    tf = tx.text_frame
    p = tf.paragraphs[0]; p.text = slide_title
    r = p.runs[0]; r.font.size = Pt(18); r.font.bold = True; r.font.color.rgb = WHITE

    # Optional label (top right)
    if label:
        lx = slide.shapes.add_textbox(Inches(11), Inches(0.1), Inches(2.1), Inches(0.45))
        lt = lx.text_frame
        lp = lt.paragraphs[0]; lp.text = label; lp.alignment = PP_ALIGN.RIGHT
        lr = lp.runs[0]; lr.font.size = Pt(11); lr.font.color.rgb = TEAL

    # Screenshot image — fill remaining space with small padding
    IMG_TOP  = Inches(0.75)
    IMG_H    = SLIDE_H - IMG_TOP - Inches(0.15)
    IMG_W    = SLIDE_W - Inches(0.3)
    slide.shapes.add_picture(img_path, Inches(0.15), IMG_TOP, IMG_W, IMG_H)


# ── TITLE SLIDE ──────────────────────────────────────────────────────────────
add_title_slide(
    "QC Central",
    "Survey Quality Control Platform  ·  Servallab"
)

# ── SECTION: QC ENGINE ───────────────────────────────────────────────────────
add_section_divider("QC Engine")

add_screenshot_slide(
    "Screenshot from 2026-07-21 20-36-13.png",
    "QC Central — Home",
    "QC Engine"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-37-07.png",
    "QC Report — Flags by Severity",
    "QC Engine"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-37-15.png",
    "Logic Checks — IF / THEN Rule Builder",
    "QC Engine"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-37-22.png",
    "Straightlining Detection",
    "QC Engine"
)

# ── SECTION: DASHBOARD ────────────────────────────────────────────────────────
add_section_divider("Dashboard")

add_screenshot_slide(
    "Screenshot from 2026-07-21 20-33-39.png",
    "Dashboard — Overview",
    "Dashboard"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-33-52.png",
    "Dashboard — Interviewers Analytics",
    "Dashboard"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-33-58.png",
    "Dashboard — Interviewers List (Risk Ranked)",
    "Dashboard"
)

# ── SECTION: ADMIN ────────────────────────────────────────────────────────────
add_section_divider("Admin Panel")

add_screenshot_slide(
    "Screenshot from 2026-07-21 20-34-07.png",
    "Admin — User Management",
    "Admin"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-34-14.png",
    "Admin — Project Management",
    "Admin"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-34-20.png",
    "Admin — Assignments",
    "Admin"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-34-28.png",
    "Admin — Upload History",
    "Admin"
)

# ── SECTION: PROJECT DEEP-DIVE ────────────────────────────────────────────────
add_section_divider("Project Deep-Dive\nConsumer Satisfaction Survey 2025")

add_screenshot_slide(
    "Screenshot from 2026-07-21 20-34-36.png",
    "Project Overview — Consumer Satisfaction Survey 2025",
    "Project"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-34-45.png",
    "Data Tab — Upload History",
    "Project"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-34-52.png",
    "Quality Report — Approval Status & Errors",
    "Project"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-35-08.png",
    "Back-check — Records & Overview",
    "Project"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-35-18.png",
    "Listen-in — Session Results",
    "Project"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-35-29.png",
    "Performance — Completes vs Flags (All Interviewers)",
    "Project"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-35-38.png",
    "Performance — Detailed Interviewer Breakdown",
    "Project"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-35-52.png",
    "Cancelled Interviews — Region & Interviewer",
    "Project"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-35-58.png",
    "Combined Report — Full QC Summary",
    "Project"
)
add_screenshot_slide(
    "Screenshot from 2026-07-21 20-36-04.png",
    "Combined Report — Back-check & Listen-in Details",
    "Project"
)

out = "/home/dvock/QC-Engine-desktop/QC_Central_Demo.pptx"
prs.save(out)
print(f"Saved: {out}")
