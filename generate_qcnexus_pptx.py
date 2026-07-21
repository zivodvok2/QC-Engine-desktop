#!/usr/bin/env python3
"""
QC Central Presentation Generator
• Cover matches Elevate slide-3 layout (white bg, angular photo, left text)
• Real Ipsos SVG logo embedded via ImagePart
• PIL illustrations on key slides
• MTN-style Thank You closing
• Positive-only framing on slides 3 & 9
"""

import io, zipfile
from pptx import Presentation
from pptx.parts.image import ImagePart
from pptx.opc.packuri import PackURI
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from lxml import etree
from PIL import Image, ImageDraw, ImageFont

# ── FONTS ────────────────────────────────────────────────────────────────────
FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FONT_REG  = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

def fnt(size, bold=True):
    try:
        return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)
    except:
        return ImageFont.load_default()

# ── COLOUR PALETTE (Ipsos brand) ──────────────────────────────────────────────
NAVY     = RGBColor(0x2F, 0x46, 0x9C)   # Ipsos brand blue
NAVY_DK  = RGBColor(0x1B, 0x2A, 0x4A)   # dark navy background
TEAL     = RGBColor(0x00, 0xB5, 0xA3)   # Ipsos teal
TEAL_DK  = RGBColor(0x00, 0x8A, 0x7C)
BLUE_LT  = RGBColor(0xCC, 0xDD, 0xFF)
WHITE    = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT    = RGBColor(0xF1, 0xF4, 0xF8)
GREY     = RGBColor(0x6B, 0x72, 0x80)
DIM      = RGBColor(0x3A, 0x4A, 0x62)
CARD_DK  = RGBColor(0x12, 0x1E, 0x36)
BODY_LT  = RGBColor(0xB8, 0xCE, 0xE0)
RED_SOFT = RGBColor(0xC0, 0x39, 0x2B)
ORANGE   = RGBColor(0xE8, 0x7A, 0x1E)

P_NAVY   = (0x2F, 0x46, 0x9C)
P_NAVYDK = (0x1B, 0x2A, 0x4A)
P_TEAL   = (0x00, 0xB5, 0xA3)
P_TEAL2  = (0x00, 0x8A, 0x7C)
P_WHITE  = (0xFF, 0xFF, 0xFF)
P_LIGHT  = (0xF1, 0xF4, 0xF8)
P_GREY   = (0xB8, 0xCE, 0xE0)
P_CARD   = (0x12, 0x1E, 0x36)
P_DIM    = (0x3A, 0x4A, 0x62)
P_RED    = (0xDE, 0x2F, 0x4A)
P_ORANGE = (0xE8, 0x7A, 0x1E)
P_YELLOW = (0xFF, 0xC1, 0x07)
P_BLUE   = (0x33, 0x88, 0xFF)
P_MID    = (0x90, 0xA0, 0xB8)   # mid-grey for illustration


# ═══════════════════════════════════════════════════════════════════════════════
# PIL HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def png_buf(img):
    b = io.BytesIO(); img.save(b, 'PNG'); b.seek(0); return b

def rr(draw, x0, y0, x1, y1, r, fill, outline=None, width=1):
    try:    draw.rounded_rectangle([x0,y0,x1,y1], radius=r, fill=fill, outline=outline, width=width)
    except: draw.rectangle([x0,y0,x1,y1], fill=fill, outline=outline, width=width)


# ═══════════════════════════════════════════════════════════════════════════════
# COVER ILLUSTRATION  (full-slide RGBA, transparent where slide bg shows)
# Matches Image #2 layout: angular photo on right, white left area
# ═══════════════════════════════════════════════════════════════════════════════

def make_cover_png(W=2666, H=1500):
    """
    Returns RGBA PNG. Transparent pixels → white slide bg shows through.
    Filled pixels → the illustration occupying the right portion of the slide.
    Angular left edge + bottom-right notch, matching the Elevate cover style.
    """
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))   # fully transparent

    # ── define the angular polygon for the illustration area ──────────────
    # (pixels, origin top-left)
    # Left edge: diagonal from (850, 0) at top to (460, H) at bottom
    # Bottom-right notch: triangle cut from corner
    UL = (860, 0)        # upper-left of illustration
    UR = (W,   0)        # upper-right
    MR = (W,   1100)     # right side, 73% down
    NL = (2050, H)       # notch inner corner (bottom, ~77% from left)
    BL = (460, H)        # lower-left of illustration

    photo_mask = Image.new('L', (W, H), 0)
    md = ImageDraw.Draw(photo_mask)
    md.polygon([UL, UR, MR, NL, BL], fill=255)

    # ── draw the illustration scene ───────────────────────────────────────
    scene = Image.new('RGB', (W, H), (0xD8, 0xE4, 0xEE))   # light grey-blue bg
    sd = ImageDraw.Draw(scene)

    # Gradient-like bands (simulate depth/wall)
    for i in range(H):
        t = i / H
        r = int(0xD8 * (1-t) + 0xB0 * t)
        g = int(0xE4 * (1-t) + 0xC4 * t)
        b = int(0xEE * (1-t) + 0xD4 * t)
        sd.line([(0, i), (W, i)], fill=(r, g, b))

    # ── Laptop + screen ───────────────────────────────────────────────────
    # Laptop base
    lx, ly = 1150, 800
    rr(sd, lx, ly, lx+920, ly+60, 8, (0x4A, 0x4A, 0x4A))
    # Laptop lid (screen)
    scr_pts = [(lx+80, ly-560), (lx+840, ly-580), (lx+900, ly+0), (lx+20, ly+0)]
    sd.polygon(scr_pts, fill=(0x22, 0x22, 0x22))
    # Screen bezel
    scr_inner = [(lx+110, ly-530), (lx+810, ly-548), (lx+870, ly-15), (lx+50, ly-15)]
    sd.polygon(scr_inner, fill=(0x08, 0x14, 0x28))

    # Screen content: QC Central dashboard
    sx1, sy1, sx2, sy2 = lx+115, ly-525, lx+865, ly-18
    # Header bar
    sd.rectangle([sx1, sy1, sx2, sy1+38], fill=P_TEAL)
    sd.text((sx1+12, sy1+10), "QC CENTRAL  ·  Live Dashboard", fill=P_WHITE, font=fnt(16))
    # Left panel: risk bar chart
    bar_data = [("Mwangi", 0.82, P_RED), ("Otieno", 0.55, P_ORANGE),
                ("Kamau",  0.38, P_YELLOW), ("Njeri", 0.21, P_TEAL),
                ("Wanjiku",0.15, P_TEAL)]
    bw, bmax = 62, 190
    for i, (name, v, c) in enumerate(bar_data):
        bx = sx1 + 18 + i * 78
        bh = int(bmax * v)
        rr(sd, bx, sy1+38+bmax-bh, bx+bw, sy1+38+bmax, 4, c)
        sd.text((bx+5, sy1+38+bmax-bh-18), f"{int(v*100)}", fill=c, font=fnt(12))
    # Right panel: project cards
    px = sx1 + 430
    for i, (proj, stat, c) in enumerate([
        ("Alpha Study", "QC Done ✓", P_TEAL),
        ("Beta Survey", "3 Flags !", P_ORANGE),
        ("Gamma Track","Running  ", P_BLUE),
    ]):
        py2 = sy1 + 50 + i * 90
        rr(sd, px, py2, sx2-8, py2+75, 6, (0x10, 0x1C, 0x30))
        sd.rectangle([px, py2, px+5, py2+75], fill=c)
        sd.text((px+14, py2+10), proj, fill=P_WHITE, font=fnt(14))
        sd.text((px+14, py2+35), stat, fill=c,      font=fnt(12, False))
    # Hinge line
    sd.rectangle([lx+10, ly, lx+910, ly+4], fill=(0x30, 0x30, 0x30))

    # ── Person (professional, at laptop) ─────────────────────────────────
    # Sitting person – simple geometric cartoon with skin, blouse, hair
    px0, py0 = 1000, 390   # anchor: centre-top of head

    # Chair back (dark)
    rr(sd, px0-30, py0+280, px0+20, py0+640, 8, (0x3A, 0x3A, 0x3A))

    # Body/blazer (dark navy)
    sd.polygon([(px0-80, py0+200), (px0-120, py0+500),
                (px0+150, py0+500), (px0+110, py0+200)], fill=P_NAVYDK)
    # Collar/white shirt
    sd.polygon([(px0-15, py0+195), (px0+45, py0+195),
                (px0+30, py0+280), (px0,    py0+280)], fill=(0xF0,0xF0,0xF0))
    # Arms
    sd.polygon([(px0-80, py0+210), (px0-130, py0+460),
                (px0-95, py0+475), (px0-45, py0+225)], fill=P_NAVYDK)
    sd.polygon([(px0+110, py0+210), (px0+130, py0+460),
                (px0+95,  py0+475), (px0+65,  py0+225)], fill=P_NAVYDK)
    # Hands on keyboard area
    rr(sd, px0-130, py0+455, px0-80, py0+495, 10, (0xD4, 0xA8, 0x80))
    rr(sd, px0+80,  py0+455, px0+130,py0+495, 10, (0xD4, 0xA8, 0x80))

    # Neck
    rr(sd, px0-18, py0+155, px0+48, py0+205, 6, (0xD4, 0xA8, 0x80))

    # Head
    sd.ellipse([px0-65, py0, px0+95, py0+180], fill=(0xD4, 0xA8, 0x80))

    # Hair (natural, shoulder length)
    sd.ellipse([px0-68, py0-10, px0+98, py0+100], fill=(0x20, 0x10, 0x08))
    sd.polygon([(px0-68, py0+40), (px0-90, py0+200), (px0-45, py0+185)],
               fill=(0x20, 0x10, 0x08))
    sd.polygon([(px0+98, py0+40), (px0+115, py0+200), (px0+70, py0+185)],
               fill=(0x20, 0x10, 0x08))

    # Face: glasses
    for ex in [px0-30, px0+22]:
        sd.ellipse([ex, py0+55, ex+40, py0+90], outline=(0x20,0x20,0x20), width=3)
    sd.line([(px0+10, py0+70), (px0+22, py0+70)], fill=(0x20,0x20,0x20), width=2)

    # Slight smile
    sd.arc([px0-10, py0+108, px0+42, py0+130], start=10, end=170,
           fill=(0x8B, 0x4A, 0x2A), width=3)

    # ── Decorative kente-style stripe (top, diagonal) ─────────────────────
    stripe_colors = [P_NAVY, P_TEAL, P_ORANGE, P_NAVY, P_TEAL,
                     P_RED, P_NAVY, P_YELLOW, P_TEAL, P_NAVY,
                     P_TEAL2, P_ORANGE, P_NAVY, P_TEAL]
    stripe_w = 35
    for i, c in enumerate(stripe_colors):
        x0 = UL[0] + i * stripe_w + 60
        sd.polygon([(x0, 0), (x0+stripe_w, 0),
                    (x0+stripe_w-80, 180), (x0-80, 180)], fill=c)

    # ── Bottom-right angular notch: light grey triangle (like Image #2) ──
    sd.polygon([MR, (W, H), NL], fill=(0xC8, 0xD4, 0xDC))

    # ── Desk surface ──────────────────────────────────────────────────────
    sd.polygon([(UL[0], H), (W, H), (W, 850), (UL[0]+200, 830)],
               fill=(0xBE, 0xC8, 0xD0))

    # Apply the polygon mask so cut areas are transparent
    scene_rgba = scene.convert('RGBA')
    scene_rgba.putalpha(photo_mask)

    # Composite onto transparent base
    img = Image.alpha_composite(img, scene_rgba)
    return png_buf(img)


# ═══════════════════════════════════════════════════════════════════════════════
# OTHER ILLUSTRATIONS
# ═══════════════════════════════════════════════════════════════════════════════

def make_challenge_scene(W=600, H=920):
    img = Image.new('RGB', (W, H), P_CARD)
    d = ImageDraw.Draw(img)
    top_h = H // 2 - 10

    # ── Analyst scene (top half) ──────────────────────────────────────────
    # Desk
    rr(d, 60, top_h-85, W-60, top_h-58, 6, (0x3A, 0x28, 0x18))

    # Paper stack (chaotic)
    for i in range(7):
        ox = (i-3)*14; a = (i-3)*5
        pts = [(180+ox, top_h-220-i*10), (320+ox, top_h-220-i*10+a),
               (320+ox, top_h-130+a), (180+ox, top_h-130)]
        d.polygon(pts, fill=(0xF1,0xF4,0xF8) if i%2==0 else (0xCC,0xDD,0xFF))
        for ly in range(top_h-215-i*10, top_h-148+a, 11):
            d.rectangle([190+ox, ly, 298+ox, ly+4], fill=P_GREY)

    # Laptop screen
    rr(d, 340, top_h-200, 550, top_h-72, 4, (0x1B,0x2A,0x4A))
    for row in range(5):
        ry = top_h-193+row*22
        d.rectangle([348, ry, 542, ry+16], fill=(0x12,0x1E,0x36))
        for col in range(3):
            cx = 352+col*60
            d.rectangle([cx, ry+2, cx+50, ry+12],
                        fill=P_TEAL if (row+col)%4==0 else P_DIM)

    # Person
    hx, hy = 270, top_h-280
    d.ellipse([hx, hy, hx+70, hy+70], fill=(0xD4,0xA8,0x80))
    # Stressed hair
    for i in range(5):
        d.line([(hx+10+i*12, hy), (hx+6+i*14, hy-22)], fill=(0x40,0x28,0x10), width=3)
    # Eyes, flat mouth
    d.ellipse([hx+12, hy+20, hx+26, hy+34], fill=P_NAVYDK)
    d.ellipse([hx+44, hy+20, hx+58, hy+34], fill=P_NAVYDK)
    d.line([(hx+20, hy+55), (hx+50, hy+55)], fill=(0x8B,0x4A,0x2A), width=3)
    # Body
    d.polygon([(hx, hy+70), (hx-30, top_h-100), (hx+100, top_h-100), (hx+70, hy+70)],
              fill=P_NAVYDK)

    # Clock (almost 5pm)
    cx2, cy2 = W-80, 55
    d.ellipse([cx2-42, cy2-42, cx2+42, cy2+42], fill=(0xF1,0xF4,0xF8))
    d.line([(cx2, cy2), (cx2+8, cy2+26)],  fill=P_NAVYDK, width=4)
    d.line([(cx2, cy2), (cx2+2, cy2-30)], fill=P_NAVYDK, width=3)
    d.text((cx2-18, cy2+48), "4:58pm", fill=P_RED, font=fnt(12))

    d.text((48, top_h-345), "6 hours in...", fill=P_TEAL, font=fnt(18))
    d.text((48, top_h-318), "Still not done.", fill=P_RED, font=fnt(14,False))

    d.rectangle([28, top_h, W-28, top_h+4], fill=P_TEAL)

    # ── Manager scene (bottom half) ───────────────────────────────────────
    my = top_h + 28
    d.text((48, my+10), "Meanwhile...", fill=P_TEAL, font=fnt(18))
    d.text((48, my+36), "Management has no idea.", fill=P_GREY, font=fnt(13,False))

    # Empty screen with question marks
    rr(d, 310, my+140, 555, my+300, 6, (0x1B,0x2A,0x4A))
    d.text((370, my+190), "???", fill=P_MID, font=fnt(44))
    d.text((328, my+256), "No status update", fill=P_MID, font=fnt(12,False))

    # Manager person
    mx, mmy = 230, my+145
    d.ellipse([mx, mmy, mx+70, mmy+70], fill=(0xD4,0xA8,0x80))
    d.ellipse([mx-3, mmy-8, mx+73, mmy+38], fill=(0x20,0x10,0x08))
    d.ellipse([mx+12, mmy+20, mx+28, mmy+35], fill=P_NAVYDK)
    d.ellipse([mx+44, mmy+20, mx+60, mmy+35], fill=P_NAVYDK)
    d.arc([mx+18, mmy+46, mx+54, mmy+64], start=180, end=360, fill=(0x8B,0x4A,0x2A), width=3)
    d.polygon([(mx, mmy+70), (mx-28, my+380), (mx+98, my+380), (mx+70, mmy+70)],
              fill=(0x3A,0x4A,0x62))

    # Phone with unread badge
    rr(d, 72, my+180, 112, my+290, 8, P_DIM)
    d.rectangle([78, my+198, 106, my+272], fill=P_NAVYDK)
    d.ellipse([102, my+174, 126, my+198], fill=P_RED)
    d.text((109, my+178), "5", fill=P_WHITE, font=fnt(14))

    # Question marks
    for qx, qy, sz in [(152, my+140, 28), (195, my+110, 22), (215, my+165, 18)]:
        d.text((qx, qy), "?", fill=P_ORANGE, font=fnt(sz))

    return png_buf(img)


def make_positive_icon(icon_type, W=180, H=180):
    img = Image.new('RGBA', (W, H), (0,0,0,0))
    d = ImageDraw.Draw(img)
    cx, cy, r = W//2, H//2, W//2-8
    c = P_TEAL
    d.ellipse([8,8,W-8,H-8], fill=(*c,25), outline=c, width=3)
    {
        'time':       _icon_clock,
        'fraud':      _icon_shield,
        'consistent': _icon_equal,
        'delivery':   _icon_bolt,
        'visible':    _icon_eye,
        'audit':      _icon_lock,
    }.get(icon_type, _icon_clock)(d, cx, cy, r-14, c)
    return png_buf(img)

def _icon_clock(d,cx,cy,r,c):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=c,width=3)
    d.line([(cx,cy),(cx,cy-r+6)],fill=c,width=3)
    d.line([(cx,cy),(cx+r-8,cy+8)],fill=c,width=3)
    d.ellipse([cx+r//2-10,cy+r//2-10,cx+r//2+18,cy+r//2+18],fill=c)
    d.line([(cx+r//2-3,cy+r//2+2),(cx+r//2+3,cy+r//2+9),(cx+r//2+12,cy+r//2-4)],fill=P_WHITE,width=3)

def _icon_shield(d,cx,cy,r,c):
    d.polygon([(cx,cy-r),(cx+r,cy-r//2),(cx+r,cy+r//4),(cx,cy+r),(cx-r,cy+r//4),(cx-r,cy-r//2)],outline=c,width=3)
    d.line([(cx-r//2+4,cy+2),(cx-4,cy+r//3),(cx+r//2-4,cy-r//3+4)],fill=c,width=4)

def _icon_equal(d,cx,cy,r,c):
    for i in range(3):
        y=cy-r//2+i*(r//2)
        rr(d,cx-r+4,y,cx+r-4,y+r//4-2,4,c)

def _icon_bolt(d,cx,cy,r,c):
    d.polygon([(cx+6,cy-r),(cx-r//2,cy+4),(cx+4,cy+4),(cx-6,cy+r),(cx+r//2,cy-4),(cx-4,cy-4)],fill=c)

def _icon_eye(d,cx,cy,r,c):
    d.arc([cx-r,cy-r//2,cx+r,cy+r//2],start=30,end=150,fill=c,width=3)
    d.arc([cx-r,cy-r//2,cx+r,cy+r//2],start=210,end=330,fill=c,width=3)
    d.ellipse([cx-r//3,cy-r//3,cx+r//3,cy+r//3],fill=c)

def _icon_lock(d,cx,cy,r,c):
    rr(d,cx-r+4,cy-r//4,cx+r-4,cy+r,4,c)
    d.arc([cx-r//3+4,cy-r//4-r//2-2,cx+r//3-4,cy-r//4-6],start=200,end=340,fill=c,width=3)
    for i in range(3): d.rectangle([cx-r+14,cy+i*14,cx+r-14,cy+i*14+5],fill=P_WHITE)


def make_thank_you_bg(W=2666, H=1500):
    img = Image.new('RGB', (W, H), P_NAVYDK)
    d = ImageDraw.Draw(img)
    d.polygon([(0,H*0.52),(W*0.68,H*0.28),(W,H*0.35),(W,H),(0,H)], fill=P_TEAL)
    d.polygon([(0,H*0.62),(W*0.55,H*0.42),(W*0.7,H*0.46),(W*0.15,H*0.68)], fill=P_TEAL2)
    d.polygon([(W*0.65,0),(W,0),(W,H*0.4)], fill=(0x0C,0x16,0x28))
    for x in range(0,W,60):
        for y in range(0,int(H*0.5),60):
            d.ellipse([x-1,y-1,x+2,y+2], fill=(0x24,0x38,0x58))
    return png_buf(img)


# ═══════════════════════════════════════════════════════════════════════════════
# PPTX HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

prs = Presentation()
prs.slide_width = Inches(13.33)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]

# Load real Ipsos SVG logo once; embed into each slide as needed
_SVG_DATA = open('/home/dvock/QC-Engine-desktop/ipsos_logo.svg', 'rb').read()
_svg_counter = [0]

def bg(slide, color):
    f = slide.background.fill; f.solid(); f.fore_color.rgb = color

def box(slide, l, t, w, h, fill=None, line_color=None, lw=0.75):
    s = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    if fill:   s.fill.solid(); s.fill.fore_color.rgb = fill
    else:      s.fill.background()
    if line_color: s.line.color.rgb = line_color; s.line.width = Pt(lw)
    else:          s.line.fill.background()
    return s

def tx(slide, text, l, t, w, h, size=14, bold=False, color=WHITE,
       align=PP_ALIGN.LEFT, italic=False):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run()
    r.text = text; r.font.size = Pt(size); r.font.bold = bold
    r.font.color.rgb = color; r.font.italic = italic
    return tb

def tag(slide, text, l, t, fill=NAVY_DK, color=WHITE):
    w = len(text)*0.092+0.35
    box(slide,l,t,w,0.34,fill=fill)
    tx(slide,text,l+0.12,t+0.04,w-0.12,0.27,size=9,bold=True,color=color)

def add_img(slide, buf, l, t, w, h):
    slide.shapes.add_picture(buf, Inches(l), Inches(t), Inches(w), Inches(h))

def add_ipsos_svg(slide, l=12.0, t=6.78, w=1.15, h=1.05):
    """Embed the real Ipsos SVG logo (from Elevate PPTX) into a slide."""
    _svg_counter[0] += 1
    name = f'ipsos_logo_{_svg_counter[0]}.svg'
    svg_part = ImagePart(
        PackURI(f'/ppt/media/{name}'),
        'image/svg+xml',
        prs.part.package,
        _SVG_DATA,
        name
    )
    rId = slide.part.relate_to(svg_part, RT.IMAGE)
    le = int(914400 * l); te = int(914400 * t)
    we = int(914400 * w); he = int(914400 * h)
    pid = 900 + _svg_counter[0]
    xml = (
        f'<p:pic xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"'
        f' xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
        f' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<p:nvPicPr>'
        f'<p:cNvPr id="{pid}" name="{name}"/>'
        f'<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr>'
        f'<p:nvPr/></p:nvPicPr>'
        f'<p:blipFill>'
        f'<a:blip>'
        f'<a:extLst>'
        f'<a:ext uri="{{96DAC541-7B7A-43D3-8B79-37D633B846F1}}">'
        f'<asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main"'
        f' r:embed="{rId}"/>'
        f'</a:ext>'
        f'</a:extLst>'
        f'</a:blip>'
        f'<a:stretch><a:fillRect/></a:stretch>'
        f'</p:blipFill>'
        f'<p:spPr>'
        f'<a:xfrm><a:off x="{le}" y="{te}"/><a:ext cx="{we}" cy="{he}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'</p:spPr>'
        f'</p:pic>'
    )
    slide.shapes._spTree.append(etree.fromstring(xml))


# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 1 — COVER  (matching Elevate slide-3: white bg, angular photo right)
# ═══════════════════════════════════════════════════════════════════════════════
s1 = prs.slides.add_slide(blank)
bg(s1, WHITE)

# Full-slide cover illustration (RGBA with transparency for angular cuts)
cover = make_cover_png(2666, 1500)
add_img(s1, cover, 0, 0, 13.33, 7.5)

# Ipsos logo top-left
add_ipsos_svg(s1, l=0.35, t=0.22, w=1.05, h=0.95)

# "QC CENTRAL" title (large, Ipsos navy blue — left panel, matching Elevate style)
tx(s1, "QC CENTRAL", 0.4, 1.45, 5.5, 1.7,
   size=60, bold=True, color=NAVY)

# Subtitle
tx(s1, "Survey Quality Control Platform", 0.4, 3.15, 5.2, 0.55,
   size=18, color=TEAL, bold=True)

# Thin separator
box(s1, 0.4, 3.8, 4.5, 0.04, fill=TEAL)

# Context line
tx(s1, "From raw fieldwork data to a verified,\naudit-ready report — in 30 minutes.",
   0.4, 3.95, 5.0, 0.75, size=13, color=GREY, italic=True)

# Presenter area (matching Elevate style: circle + name + role)
# Circle placeholder
box(s1, 0.42, 5.15, 0.82, 0.82, fill=LIGHT, line_color=TEAL, lw=2.5)
tx(s1, "INSERT\nPHOTO", 0.44, 5.25, 0.78, 0.6, size=7.5,
   color=GREY, align=PP_ALIGN.CENTER)
# Name + role
tx(s1, "Presented by", 1.42, 5.15, 3.5, 0.3, size=10, color=GREY, italic=True)
tx(s1, "QC CENTRAL TEAM", 1.42, 5.42, 3.8, 0.4, size=14, bold=True, color=NAVY_DK)
tx(s1, "Ipsos Quality Control Operations", 1.42, 5.82, 3.8, 0.32,
   size=11, color=GREY)

# Footer (Elevate style)
box(s1, 0, 7.3, 13.33, 0.2, fill=LIGHT)
tx(s1,
   "©2026  |  QC Central  |  Ipsos  |  PRIVATE & CONFIDENTIAL",
   0.4, 7.33, 9, 0.2, size=9, color=TEAL)


# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 2 — THE CHALLENGE
# ═══════════════════════════════════════════════════════════════════════════════
s2 = prs.slides.add_slide(blank)
bg(s2, NAVY_DK)
box(s2, 0, 0, 13.33, 0.07, fill=TEAL)
add_ipsos_svg(s2)

tag(s2, "THE CHALLENGE", 0.5, 0.3, fill=TEAL_DK)
tx(s2, "Two people. Same Monday.\nTwo very different problems.",
   0.5, 0.78, 8.0, 1.1, size=34, bold=True, color=WHITE)

# Analyst card
box(s2, 0.5, 2.05, 5.8, 4.9, fill=CARD_DK)
box(s2, 0.5, 2.05, 5.8, 0.45, fill=TEAL)
tx(s2, "The Analyst", 0.65, 2.1, 5.5, 0.38, size=13, bold=True, color=NAVY_DK)
tx(s2,
   "It's 8am. 1,200 completed interviews just arrived. He opens the file and "
   "starts checking — manually.\n\n"
   "By noon he has reviewed 400 rows. By 3pm, 800. Three logic errors have "
   "slipped past. Two interviewers who completed 40 surveys each in under "
   "90 seconds have not been caught.\n\n"
   "At 4:55pm a client emails: 'Any update on the data?'\n\n"
   "He stares at the screen. He is not even close to done.",
   0.65, 2.65, 5.55, 4.1, size=12, color=BODY_LT)

scene = make_challenge_scene(520, 760)
add_img(s2, scene, 6.45, 1.88, 2.6, 3.8)

# Manager card
box(s2, 9.38, 2.05, 3.8, 4.9, fill=CARD_DK)
box(s2, 9.38, 2.05, 3.8, 0.45, fill=TEAL_DK)
tx(s2, "The Operations Manager", 9.53, 2.1, 3.6, 0.38, size=11, bold=True, color=WHITE)
tx(s2,
   "Across the office, the Operations Manager opens her laptop.\n\n"
   "She needs to know: which of the six active studies are on track? "
   "Which interviewers are causing problems? Is the Beta Survey wave "
   "ready to close?\n\n"
   "She sends four emails. Gets two replies — neither with the answer. "
   "She calls the QC lead. He says he'll check.\n\n"
   "She still doesn't know.\n\n"
   "This is not an information problem.\n"
   "It is a visibility problem.",
   9.53, 2.65, 3.6, 4.1, size=11, color=BODY_LT)

box(s2, 0.5, 7.1, 12.35, 0.04, fill=TEAL)
tx(s2, "QC Central solves both problems — simultaneously.",
   0.5, 7.14, 12.35, 0.3, size=12, bold=True, italic=True, color=TEAL,
   align=PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 3 — THE REAL PICTURE (positive headings + story context)
# ═══════════════════════════════════════════════════════════════════════════════
s3 = prs.slides.add_slide(blank)
bg(s3, LIGHT)
box(s3, 0, 0, 13.33, 0.07, fill=TEAL)
add_ipsos_svg(s3, dark_bg=False) if False else add_ipsos_svg(s3)

tag(s3, "WHAT CHANGES", 0.5, 0.3, fill=NAVY_DK)
tx(s3, "Six things QC Central puts back in your control.",
   0.5, 0.8, 12, 0.65, size=30, bold=True, color=NAVY)

cards = [
    ('time',      "Time Returned to Your Team",
     "QC Central processes a 1,000-row study in 30 minutes. Your analysts "
     "spend that time on insight work, client prep, and the next project.",
     "Manual QC: 4–6 analyst hours lost, per study, every study."),
    ('fraud',     "Fraud Caught Before It Reaches the Client",
     "Every interviewer is automatically scored for fabrication, speed "
     "anomalies, and response patterns. Problems surface while the wave "
     "is still in the field — not after delivery.",
     "Manual QC catches roughly 40% of fraud. The other 60% gets through."),
    ('consistent',"One Standard. Applied Every Time.",
     "The same rule set runs on every file, regardless of who is on shift. "
     "Your QC methodology is no longer dependent on any individual's knowledge.",
     "Without automation: three analysts, three different outputs."),
    ('delivery',  "Data Delivered the Day Fieldwork Closes",
     "QC completes the same day the last interview arrives. Client timelines "
     "stop slipping. You stop apologising for QC delays.",
     "Manual QC bottleneck: data blocked for days waiting for sign-off."),
    ('visible',   "Every Project Visible. In Real Time.",
     "Operations managers see wave status, QC completion rates, and open flags "
     "across all active studies — without sending a single email.",
     "Before: 3–4 hours per week spent chasing status updates by phone."),
    ('audit',     "A Full Audit Trail — Instantly Exportable",
     "Every QC run is timestamped. Every flag, every decision is on record. "
     "Client disputes and compliance reviews are resolved in minutes.",
     "Without this: manual corrections were undocumented and indefensible."),
]

for i, (itype, title, body, contrast) in enumerate(cards):
    row, col = divmod(i, 3)
    x = 0.5 + col*4.28; y = 1.7 + row*2.82
    box(s3, x, y, 4.08, 2.64, fill=RGBColor(0xFF,0xFF,0xFF),
        line_color=RGBColor(0xD0,0xDB,0xE8), lw=0.75)
    box(s3, x, y, 0.08, 2.64, fill=TEAL)
    icon = make_positive_icon(itype, 160, 160)
    add_img(s3, icon, x+0.12, y+0.1, 0.52, 0.52)
    tx(s3, title, x+0.76, y+0.1,  3.2, 0.45, size=12, bold=True, color=NAVY)
    tx(s3, body,  x+0.18, y+0.66, 3.76, 1.28, size=10, color=DIM)
    box(s3, x+0.18, y+2.06, 3.76, 0.46,
        fill=RGBColor(0xF8,0xEB,0xEB), line_color=RGBColor(0xE0,0xC0,0xC0), lw=0.5)
    tx(s3, f"↓  {contrast}", x+0.26, y+2.1, 3.65, 0.38,
       size=9, color=RGBColor(0x9B,0x3A,0x3A), italic=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 4 — THE TIME IMPACT
# ═══════════════════════════════════════════════════════════════════════════════
s4 = prs.slides.add_slide(blank)
bg(s4, NAVY_DK)
box(s4, 0, 0, 13.33, 0.07, fill=TEAL)
add_ipsos_svg(s4)

tag(s4, "THE IMPACT", 0.5, 0.3, fill=TEAL_DK)
tx(s4, "QC checks: from 6 hours to 30 minutes.", 0.5, 0.82, 12, 0.78,
   size=40, bold=True, color=WHITE)
tx(s4, "A 90% reduction in QC cycle time, per study — without changing how your team works.",
   0.5, 1.65, 11.5, 0.5, size=17, italic=True, color=BODY_LT)

box(s4, 0.5, 2.28, 12.33, 0.05, fill=TEAL)

for i, (accent, num, label, body) in enumerate([
    (TEAL,    "30 min", "Full QC cycle",
     "Upload your file, get a complete quality report in 30 minutes. No waiting. No chasing."),
    (TEAL_DK, "90%",    "Time saved per study",
     "Analysts act on findings — they don't produce them. That time returns to your team."),
    (BLUE_LT, "95%+",   "Issues flagged",
     "Ten automated check modules run in parallel. Nothing is missed because someone was tired."),
    (RGBColor(0xA0,0xC8,0xFF), "Same-day", "Data release",
     "QC completes the day fieldwork closes. Client timelines stop slipping."),
]):
    x = 0.5 + i*3.2
    box(s4, x, 2.52, 3.05, 4.62, fill=CARD_DK)
    box(s4, x, 2.52, 3.05, 0.07, fill=accent)
    tx(s4, num,   x+0.12, 2.65, 2.82, 0.82,
       size=36, bold=True, color=accent, align=PP_ALIGN.CENTER)
    tx(s4, label, x+0.12, 3.48, 2.82, 0.42,
       size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    box(s4, x+0.2, 3.96, 2.65, 0.04, fill=RGBColor(0x2A,0x3D,0x58))
    tx(s4, body,  x+0.15, 4.08, 2.8, 2.8, size=11, color=BODY_LT)


# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 5 — THE PLATFORM
# ═══════════════════════════════════════════════════════════════════════════════
s5 = prs.slides.add_slide(blank)
bg(s5, LIGHT)
box(s5, 0, 0, 13.33, 0.07, fill=TEAL)
add_ipsos_svg(s5)

tag(s5, "THE PLATFORM", 0.5, 0.3, fill=NAVY_DK)
tx(s5, "Two tools. One system.", 0.5, 0.8, 12, 0.7, size=34, bold=True, color=NAVY)
tx(s5, "The QC Engine runs the analysis. The Manager Dashboard gives leadership the view.",
   0.5, 1.55, 12, 0.45, size=14, color=DIM, italic=True)

box(s5, 0.5, 2.1, 5.9, 5.05, fill=NAVY_DK)
box(s5, 0.5, 2.1, 5.9, 0.5,  fill=TEAL)
tx(s5, "QC ENGINE", 0.65, 2.15, 5.6, 0.38, size=15, bold=True, color=NAVY_DK)
tx(s5, "qccentral.com", 0.65, 2.72, 5.6, 0.38, size=13, bold=True, color=TEAL)
for i, pt in enumerate([
    "Upload any format — CSV, Excel, SPSS .sav",
    "30 automated checks across 10 modules",
    "Detects missing data, logic errors, and duration fraud",
    "Scores every interviewer for fabrication risk",
    "Compares survey waves to catch data shifts",
    "Downloads a full flagged report, ready to act on",
]):
    tx(s5, f"→  {pt}", 0.65, 3.28+i*0.57, 5.55, 0.48, size=11.5, color=BODY_LT)

box(s5, 7.0, 2.1, 5.9, 5.05, fill=NAVY_DK)
box(s5, 7.0, 2.1, 5.9, 0.5,  fill=TEAL_DK)
tx(s5, "MANAGER DASHBOARD", 7.15, 2.15, 5.6, 0.38, size=15, bold=True, color=WHITE)
tx(s5, "dashboard.qccentral.com", 7.15, 2.72, 5.6, 0.38, size=13, bold=True, color=TEAL)
for i, pt in enumerate([
    "All active projects tracked in one portal",
    "Live QC results — no spreadsheet imports",
    "Backcheck and listen-in logging built in",
    "Interviewer performance history across projects",
    "Role-based access: QC Officers, Supervisors, Managers",
    "Export everything to Excel for client sign-off",
]):
    tx(s5, f"→  {pt}", 7.15, 3.28+i*0.57, 5.55, 0.48, size=11.5, color=BODY_LT)

tx(s5, "QC results\nflow in →", 6.0, 4.1, 1.3, 0.85,
   size=9.5, color=TEAL, align=PP_ALIGN.CENTER, italic=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 6 — HOW IT WORKS
# ═══════════════════════════════════════════════════════════════════════════════
s6 = prs.slides.add_slide(blank)
bg(s6, NAVY_DK)
box(s6, 0, 0, 13.33, 0.07, fill=TEAL)
add_ipsos_svg(s6)

tag(s6, "HOW IT WORKS", 0.5, 0.3, fill=TEAL_DK)
tx(s6, "Three steps. No training required.", 0.5, 0.8, 12, 0.65,
   size=34, bold=True, color=WHITE)
tx(s6, "Your team does not need to change how they work. QC Central fits into your existing process.",
   0.5, 1.5, 12, 0.45, size=13.5, italic=True, color=GREY)

for i, (num, title, body, accent) in enumerate([
    ("1", "Upload",
     "Drag your survey file into QC Central. CSV, Excel, or SPSS — any format works. "
     "The system reads your data automatically.\n\nNo setup. No column mapping. "
     "No templates. Just drop the file.",
     TEAL),
    ("2", "Run",
     "Click Run QC. In 30 minutes the system checks every row, every interviewer, "
     "every logic rule.\n\nIt does not get tired. It does not miss things. "
     "It applies the same standard every time — regardless of who is on shift.",
     TEAL_DK),
    ("3", "Act",
     "Download a clear, colour-coded report of every flagged issue. Review your "
     "interviewer risk rankings. Approve the wave.\n\nPush findings to the Manager "
     "Dashboard so leadership can sign off. Done — in 30 minutes.",
     BLUE_LT),
]):
    x = 0.5+i*4.27; cw = 3.85
    box(s6, x, 2.1, cw, 5.0, fill=CARD_DK)
    box(s6, x, 2.1, cw, 0.07, fill=accent)
    box(s6, x+0.2, 2.25, 0.72, 0.72, fill=accent)
    tx(s6, num, x+0.2, 2.23, 0.72, 0.72,
       size=24, bold=True, color=NAVY_DK, align=PP_ALIGN.CENTER)
    tx(s6, title, x+1.08, 2.3, cw-1.2, 0.55, size=22, bold=True, color=accent)
    tx(s6, body,  x+0.2,  3.12, cw-0.35, 3.7, size=12, color=BODY_LT)
    if i < 2:
        tx(s6, "→", x+cw+0.07, 4.3, 0.28, 0.5,
           size=20, bold=True, color=TEAL, align=PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 7 — INTERVIEWER RISK INTELLIGENCE
# ═══════════════════════════════════════════════════════════════════════════════
s7 = prs.slides.add_slide(blank)
bg(s7, LIGHT)
box(s7, 0, 0, 13.33, 0.07, fill=TEAL)
add_ipsos_svg(s7)

tag(s7, "FRAUD DETECTION", 0.5, 0.3, fill=NAVY_DK)
tx(s7, "Know which interviewers to trust.\nBefore data leaves the field.",
   0.5, 0.8, 9, 1.0, size=32, bold=True, color=NAVY)
tx(s7,
   "Every interviewer receives an automatic risk score based on four signals. "
   "No spreadsheet trawling. No guesswork. A ranked list of who to check first.",
   0.5, 1.92, 12.3, 0.65, size=13.5, color=DIM)

for i, (label, weight, desc, accent) in enumerate([
    ("Fabrication",   "40%",
     "Sequential IDs, identical response patterns, low numeric variance — "
     "the strongest signs of invented data.", TEAL),
    ("Speed Anomaly", "25%",
     "Interviewers completing surveys far faster than peers. "
     "Consistently too fast = not real.", TEAL_DK),
    ("Straightlining","25%",
     "An interviewer's respondents give identical answers across rating "
     "batteries — indicates coaching or fabricated responses.",
     RGBColor(0x00,0x80,0x70)),
    ("Volume Outlier","10%",
     "Unusually high interview counts versus peers — may indicate ghost "
     "interviews inflated to hit daily targets.", BLUE_LT),
]):
    x = 0.5+i*3.2
    box(s7, x, 2.75, 3.05, 2.9, fill=RGBColor(0xFF,0xFF,0xFF),
        line_color=RGBColor(0xD0,0xDB,0xE8), lw=0.75)
    box(s7, x, 2.75, 3.05, 0.06, fill=accent)
    tx(s7, weight, x+0.12, 2.88, 2.82, 0.68,
       size=30, bold=True, color=accent, align=PP_ALIGN.CENTER)
    tx(s7, label,  x+0.12, 3.55, 2.82, 0.38,
       size=12, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    tx(s7, desc,   x+0.15, 4.0,  2.78, 1.5, size=10.5, color=DIM)

tx(s7, "What to do with each risk level", 0.5, 5.82, 5, 0.38, size=12, bold=True, color=NAVY)
for i, (lvl, action, accent) in enumerate([
    ("HIGH  ≥ 60",    "Escalate immediately. Do not release wave data.",              RED_SOFT),
    ("MEDIUM  30–59", "Review closely. Issue a feedback letter to the interviewer.",  ORANGE),
    ("LOW  < 30",     "Standard oversight. No immediate action required.",            TEAL),
]):
    x = 0.5+i*4.27
    box(s7, x, 6.28, 4.08, 0.9, fill=RGBColor(0xFF,0xFF,0xFF), line_color=accent, lw=1.2)
    tx(s7, lvl,    x+0.15, 6.34, 3.8, 0.35, size=12, bold=True, color=accent)
    tx(s7, action, x+0.15, 6.7,  3.8, 0.38, size=11, color=DIM)


# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 8 — MANAGER DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════
s8 = prs.slides.add_slide(blank)
bg(s8, NAVY_DK)
box(s8, 0, 0, 13.33, 0.07, fill=TEAL)
add_ipsos_svg(s8)

tag(s8, "MANAGER DASHBOARD", 0.5, 0.3, fill=TEAL_DK)
tx(s8, "Your command centre.\nEvery project. Live.",
   0.5, 0.8, 8, 1.0, size=36, bold=True, color=WHITE)
tx(s8,
   "Operations managers used to spend 3–4 hours every week chasing QC status. "
   "With QC Central, the data is always current — one login, everything in view.",
   0.5, 1.92, 8.3, 0.65, size=13.5, italic=True, color=BODY_LT)

for i, (title, body) in enumerate([
    ("Project Overview",
     "All active studies at a glance — wave status, QC completion rates, open flag counts, "
     "and interviewer headcount. No emails. No chasing."),
    ("Interviewer Directory",
     "Cross-project performance history for every field agent. A problem interviewer "
     "on Project A is flagged before they are assigned to Project B."),
    ("Quality Sign-Off",
     "QC Executives see the complete quality picture before a wave is released. "
     "Data cannot leave the field without a traceable, timestamped sign-off step."),
]):
    y = 2.82+i*1.52
    box(s8, 0.5, y, 6.3, 1.35, fill=CARD_DK)
    box(s8, 0.5, y, 0.06, 1.35, fill=TEAL)
    tx(s8, title, 0.72, y+0.1,  6.0, 0.4,  size=13, bold=True, color=TEAL)
    tx(s8, body,  0.72, y+0.52, 6.0, 0.72, size=11, color=BODY_LT)

for i, (title, body) in enumerate([
    ("Backcheck Tracking",
     "Log field verification outcomes by interviewer. Errors categorised: "
     "fraudulent, refused, wrong respondent, incomplete."),
    ("Listen-In Logging",
     "Supervisor monitoring sessions logged with pass/fail outcomes — tracked per "
     "interviewer and per supervisor, automatically."),
    ("Cancelled Interviews",
     "Upload cancellation records. Regional and interviewer-level breakdown shows "
     "where dropout rates are abnormally high."),
]):
    y = 2.82+i*1.52
    box(s8, 6.95, y, 6.0, 1.35, fill=CARD_DK)
    box(s8, 6.95, y, 0.06, 1.35, fill=TEAL_DK)
    tx(s8, title, 7.17, y+0.1,  5.7, 0.4,  size=13, bold=True, color=TEAL)
    tx(s8, body,  7.17, y+0.52, 5.7, 0.72, size=11, color=BODY_LT)


# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 9 — THE BUSINESS CASE
# ═══════════════════════════════════════════════════════════════════════════════
s9 = prs.slides.add_slide(blank)
bg(s9, LIGHT)
box(s9, 0, 0, 13.33, 0.07, fill=TEAL)
add_ipsos_svg(s9)

tag(s9, "THE NUMBERS", 0.5, 0.3, fill=NAVY_DK)
tx(s9, "The business case — in plain English.", 0.5, 0.8, 12, 0.65,
   size=30, bold=True, color=NAVY)
tx(s9, "Each row describes what QC Central does and the direct, concrete benefit to your operation.",
   0.5, 1.48, 12, 0.42, size=13, color=DIM, italic=True)

for i, (num, label, accent) in enumerate([
    ("30 min", "QC cycle\n(was 4–6 hrs)", TEAL),
    ("90%",    "Time saved\nper study",   TEAL_DK),
    ("3×",     "More fraud\ndetected",    RGBColor(0x00,0x80,0x70)),
    ("Zero",   "Variation between\nQC runs", RGBColor(0x33,0x99,0xCC)),
]):
    x = 0.5+i*3.2
    box(s9, x, 1.98, 3.05, 1.58, fill=NAVY_DK, line_color=accent, lw=1.5)
    tx(s9, num,   x+0.1, 2.06, 2.85, 0.74, size=28, bold=True,
       color=accent, align=PP_ALIGN.CENTER)
    tx(s9, label, x+0.1, 2.8,  2.85, 0.6,  size=10.5, color=GREY,
       align=PP_ALIGN.CENTER)

col_x = [0.5, 4.0, 8.55];  col_w = [3.45, 4.5, 4.73]
for h, x, w in zip(["What you're measuring","What QC Central does","The gain for your operation"],
                   col_x, col_w):
    box(s9, x, 3.72, w-0.05, 0.44, fill=NAVY_DK)
    tx(s9, h, x+0.12, 3.75, w-0.2, 0.38, size=11, bold=True, color=WHITE)

alt = RGBColor(0xEB, 0xF3, 0xF8)
for r, row in enumerate([
    ("QC cycle time",
     "30 minutes from upload to verified report, every study.",
     "Same-day results. No weekend delays. Client timelines hold."),
    ("Analyst headcount per study",
     "2 analysts handle what previously required 5.",
     "3 people freed per study — redeployed to higher-value work."),
    ("Errors caught",
     "95%+ of issues flagged across 10 automated modules.",
     "Cleaner data delivered. Fewer client callbacks. Less rework."),
    ("Consistency",
     "Identical rules applied to every dataset, regardless of analyst.",
     "Your QC methodology is now a system — not a person."),
    ("Project visibility",
     "Live dashboard: status always current for all projects, all PMs.",
     "No more chasing. Management sees the picture in real time."),
    ("Interviewer oversight",
     "Every interviewer scored automatically, every wave.",
     "Fraud caught while the wave is open — not after delivery."),
]):
    row_bg = RGBColor(0xFF,0xFF,0xFF) if r%2==0 else alt
    for i, (cell, x, w) in enumerate(zip(row, col_x, col_w)):
        box(s9, x, 4.16+r*0.52, w-0.05, 0.48,
            fill=row_bg, line_color=RGBColor(0xD0,0xDB,0xE8), lw=0.5)
        c = TEAL_DK if i==1 else (DIM if i==0 else NAVY)
        tx(s9, cell, x+0.12, 4.19+r*0.52, w-0.2, 0.44,
           size=9.5, color=c, bold=(i==1))


# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 10 — WHAT CHANGES STARTING NOW
# ═══════════════════════════════════════════════════════════════════════════════
s10 = prs.slides.add_slide(blank)
bg(s10, NAVY_DK)
box(s10, 0, 0, 13.33, 0.07, fill=TEAL)
add_ipsos_svg(s10)

tx(s10, "What changes for your team — from day one.",
   0.5, 0.28, 12.3, 0.68, size=34, bold=True, color=WHITE,
   align=PP_ALIGN.CENTER)
tx(s10,
   "No lengthy rollout. No new processes to design. QC Central fits into your existing workflow.",
   0.5, 1.0, 12.3, 0.42, size=13.5, italic=True, color=GREY,
   align=PP_ALIGN.CENTER)

for i, (role, accent, pts) in enumerate([
    ("Operations Manager", TEAL, [
        "Live dashboard — no more chasing analysts for status",
        "All projects and QC completion visible in one view",
        "Interviewer problems surface before data is released",
        "Management reporting takes minutes, not hours",
        "Full audit trail for every wave — disputes resolved fast",
    ]),
    ("QC Officer / Analyst", TEAL_DK, [
        "Upload the file, click Run — 30 min instead of 6 hours",
        "Flagged rows presented clearly — no manual trawling",
        "Consistent rules every time, no second-guessing",
        "Interviewer risk scores calculated automatically",
        "One-click Excel export — share with clients immediately",
    ]),
    ("Field Supervisor", BLUE_LT, [
        "Backcheck and listen-in outcomes logged centrally",
        "Interviewer performance tracked across all projects",
        "Feedback triggered by risk tier — not by gut feel",
        "No spreadsheet submissions — one upload, done",
        "Your own monitoring sessions tracked and visible",
    ]),
]):
    x = 0.5+i*4.27
    box(s10, x, 1.62, 4.07, 5.52, fill=CARD_DK)
    box(s10, x, 1.62, 4.07, 0.5,  fill=accent)
    tx(s10, role, x+0.1, 1.65, 3.87, 0.4,
       size=13, bold=True, color=NAVY_DK, align=PP_ALIGN.CENTER)
    for j, pt in enumerate(pts):
        tx(s10, f"✓  {pt}", x+0.18, 2.35+j*0.92, 3.75, 0.78,
           size=11, color=BODY_LT)

box(s10, 3.17, 7.1, 7.0, 0.3, fill=TEAL)
tx(s10, "Ready to run your first QC in 30 minutes?  →  qccentral.com",
   3.17, 7.1, 7.0, 0.28, size=12, bold=True, color=NAVY_DK,
   align=PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 11 — THANK YOU (MTN-style with Ipsos / QC Central colours)
# ═══════════════════════════════════════════════════════════════════════════════
s11 = prs.slides.add_slide(blank)
bg(s11, NAVY_DK)

ty_bg = make_thank_you_bg(2666, 1500)
add_img(s11, ty_bg, 0, 0, 13.33, 7.5)

box(s11, 0, 0, 13.33, 0.07, fill=TEAL)

tx(s11, "THANK", 0.6, 0.5,  9, 2.1, size=120, bold=True, color=WHITE)
tx(s11, "YOU.",  0.6, 2.3,  9, 1.8, size=120, bold=True, color=TEAL)

tx(s11, "Questions? Let's talk.",
   0.6, 4.5, 7, 0.55, size=22, color=WHITE, italic=True)
tx(s11,
   "QC Central is live and ready for your first study.\nReach us at qccentral.com",
   0.6, 5.2, 7.5, 0.8, size=15, color=BODY_LT)

add_ipsos_svg(s11, l=10.5, t=6.65, w=2.5, h=2.27)
box(s11, 0, 7.42, 13.33, 0.08, fill=TEAL)


# ═══════════════════════════════════════════════════════════════════════════════
OUT = "/home/dvock/QC-Engine-desktop/QC_Central_Presentation.pptx"
prs.save(OUT)
print(f"Saved: {OUT}")
print(f"Slides: {len(prs.slides)}")
import os; print(f"Size: {os.path.getsize(OUT)/1024:.0f} KB")
