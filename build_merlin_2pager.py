#!/usr/bin/env python3
"""Merlin 2-pager v4 - fixed spacing + distinct prototype visuals."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def _first_existing(paths: list[Path]) -> Path | None:
    for p in paths:
        if p.exists():
            return p
    return None


def _register_ttfont(name: str, path: Path) -> None:
    # ReportLab raises if the file is missing; keep this isolated so we can
    # gracefully fall back to built-in fonts.
    pdfmetrics.registerFont(TTFont(name, str(path)))


def _configure_fonts() -> dict[str, str]:
    """
    Returns a mapping from the script's logical font keys (Serif/Sans/...) to
    actual ReportLab font names.
    """
    # Linux-friendly (original) and macOS-friendly font locations.
    base_dirs = [
        Path("/usr/share/fonts/truetype/dejavu"),
        Path("/System/Library/Fonts/Supplemental"),
        Path("/Library/Fonts"),
    ]

    def pick(*names: str) -> Path | None:
        candidates: list[Path] = []
        for base in base_dirs:
            for n in names:
                candidates.append(base / n)
        return _first_existing(candidates)

    # Prefer DejaVu (great glyph coverage), else macOS defaults (Georgia/Arial).
    serif = pick("DejaVuSerif.ttf", "Georgia.ttf")
    serif_bd = pick("DejaVuSerif-Bold.ttf", "Georgia Bold.ttf")
    serif_it = pick("DejaVuSerif-Italic.ttf", "Georgia Italic.ttf")
    sans = pick("DejaVuSans.ttf", "Arial.ttf", "Arial Unicode.ttf")
    sans_bd = pick("DejaVuSans-Bold.ttf", "Arial Bold.ttf")

    fonts: dict[str, str] = {
        "Serif": "Times-Roman",
        "SerifBd": "Times-Bold",
        "SerifIt": "Times-Italic",
        "Sans": "Helvetica",
        "SansBd": "Helvetica-Bold",
    }

    try:
        if serif and serif_bd and serif_it and sans and sans_bd:
            _register_ttfont("Serif", serif)
            _register_ttfont("SerifBd", serif_bd)
            _register_ttfont("SerifIt", serif_it)
            _register_ttfont("Sans", sans)
            _register_ttfont("SansBd", sans_bd)
            fonts = {"Serif": "Serif", "SerifBd": "SerifBd", "SerifIt": "SerifIt", "Sans": "Sans", "SansBd": "SansBd"}
    except Exception:
        # Keep going with built-in fonts.
        pass

    return fonts

W, H = A4
CH = HexColor('#2D2926')
WG = HexColor('#5C5650')
SAGE = HexColor('#6B7F5E'); SAGE_LT = HexColor('#eef1ec')
TEAL = HexColor('#5E7F7B'); TEAL_LT = HexColor('#edf2f1')
TERRA = HexColor('#9C6B5A'); TERRA_LT = HexColor('#f5ece8')
SLATE = HexColor('#6B7FA0'); SLATE_LT = HexColor('#edf0f5')
TAUPE = HexColor('#8A8078')
SAND = HexColor('#C8C1B7'); STONE = HexColor('#EDEAE5')
CREAM = HexColor('#F7F5F2'); WW = HexColor('#FDFCFA')
TX = HexColor('#3D3832'); TL = HexColor('#7A7470'); TF = HexColor('#A09A93')
AMBER = HexColor('#C4A265'); AMBER_LT = HexColor('#f5efe3')
WHITE = HexColor('#FFFFFF')
RED_LT = HexColor('#fce8e8'); RED = HexColor('#C25A5A')

LM = 44; RM = W - 44; CW = RM - LM

FONTS = _configure_fonts()


def _f(name: str) -> str:
    return FONTS.get(name, name)


def dt(c,x,y,t,f='Sans',s=9,cl=TX): c.setFont(_f(f),s); c.setFillColor(cl); c.drawString(x,y,t)
def dtc(c,x,y,t,f='Sans',s=9,cl=TX): c.setFont(_f(f),s); c.setFillColor(cl); c.drawCentredString(x,y,t)
def dtr(c,x,y,t,f='Sans',s=9,cl=TX): c.setFont(_f(f),s); c.setFillColor(cl); c.drawRightString(x,y,t)
def R(c,x,y,w,h,fill=None):
    if fill: c.setFillColor(fill); c.rect(x,y,w,h,fill=1,stroke=0)
def RS(c,x,y,w,h,stroke=STONE):
    c.setStrokeColor(stroke); c.setLineWidth(0.5); c.rect(x,y,w,h,fill=0,stroke=1)
def rr(c,x,y,w,h,r=3,fill=None):
    if fill: c.setFillColor(fill); c.roundRect(x,y,w,h,r,fill=1,stroke=0)
def L(c,x1,y1,x2,y2,cl=SAND,w=0.5): c.setStrokeColor(cl); c.setLineWidth(w); c.line(x1,y1,x2,y2)
def P(c,x,y,text,width,f='Sans',s=8.5,cl=TL,ld=13):
    st=ParagraphStyle('p',fontName=_f(f),fontSize=s,textColor=cl,leading=ld)
    p=Paragraph(text,st); pw,ph=p.wrap(width,600); p.drawOn(c,x,y-ph); return ph
def pill(c,x,y,text,bg,fg,fs=5.5):
    font = _f('Sans')
    c.setFont(font,fs); tw=c.stringWidth(text,font,fs)
    w = tw+10
    rr(c,x,y,w,13,r=6,fill=bg); c.setFillColor(fg); c.drawString(x+5,y+3.5,text); return w


def pill_w(c, text, fs=5.5) -> float:
    font = _f('Sans')
    return c.stringWidth(text, font, fs) + 10
def bar(c,x,y,w,h,pct,color):
    rr(c,x,y,w,h,r=2,fill=STONE)
    if pct>0: rr(c,x,y,max(w*pct/100,4),h,r=2,fill=color)
def seclab(c,y,text):
    dt(c,LM,y,text,'SansBd',6.5,TAUPE); R(c,LM-6,y-1,3,10,fill=TAUPE)

def arrow_right(c, x, y, w=18, h=10, cl=SAND, lw=1):
    """Draw a simple right arrow centered at (x, y) to avoid font glyph issues."""
    c.setStrokeColor(cl); c.setLineWidth(lw)
    x0 = x - w/2
    x1 = x + w/2
    c.line(x0, y, x1 - h/2, y)
    c.setFillColor(cl)
    p = c.beginPath()
    p.moveTo(x1 - h/2, y + h/2)
    p.lineTo(x1 - h/2, y - h/2)
    p.lineTo(x1, y)
    p.close()
    c.drawPath(p, stroke=0, fill=1)


def chat_bubble(c, x, y_top, w, text, bg, fg, font='Sans', font_size=6, leading=8.2, pad=5):
    """Draw a wrapped chat bubble; returns the next y cursor below the bubble."""
    style = ParagraphStyle('chat', fontName=_f(font), fontSize=font_size, textColor=fg, leading=leading, alignment=TA_LEFT)
    para = Paragraph(text, style)
    _, ph = para.wrap(w - 2*pad, 10_000)
    h = ph + 2*pad
    R(c, x, y_top - h, w, h, fill=bg)
    para.drawOn(c, x + pad, y_top - pad)
    return y_top - h


def _parse_out_path() -> Path:
    ap = argparse.ArgumentParser(description="Build the Merlin 2-pager PDF.")
    default_out = Path(__file__).resolve().parent / "merlin-2pager.pdf"
    ap.add_argument("--out", default=str(default_out), help="Output PDF path (default: alongside this script).")
    args = ap.parse_args()

    out_path = Path(args.out).expanduser()
    if not out_path.is_absolute():
        out_path = (Path.cwd() / out_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    return out_path


out_path = _parse_out_path()
c = canvas.Canvas(str(out_path), pagesize=A4)

# ===================== PAGE 1 =====================
R(c,0,0,W,H,fill=CREAM)

# Header
y = H - 48
dt(c,LM,y+4,'MERLIN','SerifBd',14,CH)
y -= 8
L(c,LM,y,RM,y,SAND,0.5)

# Headline
y -= 36
ph = P(c,LM,y,'The economics of UK asset management are broken.',CW,'SerifBd',20,CH,25)
y -= (ph + 28)

# Three metrics
sw = CW / 3
stats = [
    ('31% \u2192 18%','Operating margins','2019 to 2024 (IA Survey)',TERRA),
    ('+36%','Operating cost growth','vs 15% revenue growth (IA Survey)',TEAL),
    ('8.9% CAGR','Technology spend growth','18% of total costs (McKinsey)',SLATE),
]
for i,(num,d1,d2,ac) in enumerate(stats):
    sx = LM + i*sw
    R(c,sx+4,y+2,20,2.5,fill=ac)
    dtc(c,sx+sw/2,y-18,num,'SerifBd',17,CH)
    dtc(c,sx+sw/2,y-32,d1,'SansBd',6.5,TL)
    dtc(c,sx+sw/2,y-43,d2,'Sans',5.8,TF)

y -= 58
L(c,LM,y,RM,y,SAND,0.4)

# WHAT WE'RE HEARING
y -= 18
seclab(c,y,'WHAT WE\u2019RE HEARING')
y -= 14
ph = P(c,LM,y,'We speak to COOs, CTOs, and Heads of Operations across UK asset management every week. Two themes come up in every conversation.',CW,'Sans',8,TL,12)
y -= (ph + 12)

# Quotes
qh = 72
qw = CW/2 - 10

# Quote 1
R(c,LM,y-qh,qw,qh,fill=WW)
R(c,LM,y-qh,3,qh,fill=SAGE)
P(c,LM+14,y-6,
    '<i>"The mandate from the board is clear: double AUM without doubling headcount. '
    'But we can\u2019t get there when half our processes are undocumented and our teams '
    'are buried in manual work."</i>',
    qw-28,'SerifIt',8,CH,11.5)
dt(c,LM+14,y-qh+10,'\u2014 COO, top-20 UK asset manager','Sans',6,TF)

# Quote 2
qx = LM + CW/2 + 10
R(c,qx,y-qh,qw,qh,fill=WW)
R(c,qx,y-qh,3,qh,fill=SLATE)
P(c,qx+14,y-6,
    '<i>"We want to adopt AI, but we\u2019re worried about safety, transparency, and '
    'auditability. One careless deployment and it\u2019s a regulatory issue."</i>',
    qw-28,'SerifIt',8,CH,11.5)
dt(c,qx+14,y-qh+10,'\u2014 Head of Technology, UK alternatives firm','Sans',6,TF)

y -= (qh + 16)

# HOW WE WORK
L(c,LM,y,RM,y,SAND,0.4)
y -= 16
seclab(c,y,'HOW WE WORK')
y -= 14
ph = P(c,LM,y,'Practitioners with decades across capital markets, asset management technology, and senior advisory. Structured, repeatable, designed to deliver value fast.',CW,'Sans',8,TL,12)
y -= (ph + 10)

# Diagram
bw = (CW - 40) / 3; bh = 70
steps = [
    ('Diagnose',SAGE,SAGE_LT,'Map your organisation:\nprocesses, systems, people,\nregulatory landscape.\nFind the gaps.'),
    ('Scope',TEAL,TEAL_LT,'Quantify the problems.\nPrioritise by impact.\nDefine remediation paths.\nPrice the fix.'),
    ('Deploy',TERRA,TERRA_LT,'AI-powered teams execute\nthe work. Fixed deliverables.\nOutcomes, not hours.\n80% AI, 20% human.'),
]
for i,(title,color,bg,desc) in enumerate(steps):
    bx = LM + i*(bw+20)
    R(c,bx,y-bh,bw,bh,fill=bg); R(c,bx,y,bw,3,fill=color)
    c.setFillColor(color); c.circle(bx+14,y-14,8,fill=1,stroke=0)
    dtc(c,bx+14,y-17,str(i+1),'SerifBd',9,WHITE)
    dt(c,bx+28,y-17,title,'SerifBd',10,CH)
    for j,ln in enumerate(desc.split('\n')):
        dt(c,bx+8,y-32-(j*11),ln,'Sans',6.5,TL)
    if i<2: arrow_right(c, bx + bw + 10, y - bh/2 + 2, w=18, h=10, cl=SAND, lw=1)

y -= (bh + 8)
R(c,LM,y-14,CW,14,fill=WW)
dtc(c,W/2,y-10,'Fixed-fee diagnostic. No commitment beyond that.','SansBd',7.5,CH)
y -= 22

# WHY NOW
L(c,LM,y,RM,y,SAND,0.4)
y -= 14
seclab(c,y,'WHY NOW')
y -= 10

cw3 = (CW-20)/3
cols = [
    ('Margin squeeze',SAGE,SAGE_LT,'Profits down 33% since 2019. Costs growing 2.4x faster than revenue. Fee compression accelerating.'),
    ('AI is already inside',SLATE,SLATE_LT,'Your employees are downloading AI tools. The gap between what\u2019s possible and what\u2019s governed grows daily.'),
    ('Competitors are moving',TERRA,TERRA_LT,'70% of UK AM professionals now use AI. The top 10% are hiring talent directly. The rest need help.'),
]
ct = y
for i,(t,color,bg,body) in enumerate(cols):
    cx = LM + i*(cw3+10)
    R(c,cx,ct,cw3,3,fill=color); rr(c,cx,ct-48,cw3,48,r=0,fill=bg)
    dt(c,cx+8,ct-13,t,'SerifBd',7.5,CH)
    P(c,cx+8,ct-19,body,cw3-16,'Sans',6.2,TL,8.5)
y = ct - 60

# CTA
L(c,LM,y,RM,y,SAND,0.4)
y -= 14
seclab(c,y,'NEXT STEPS')
y -= 12
P(c,LM,y,'A short conversation to understand your priorities. If there\u2019s a fit, we propose a fixed-fee diagnostic scoped to your highest-value problem. No obligations, no lengthy procurement.',CW*0.8,'Sans',8,TL,12)
y -= 28
dt(c,LM,y,'info@merlinadvisory.com','SansBd',9,CH)

# Footer
L(c,LM,28,RM,28,SAND,0.3)
dt(c,LM,16,'Merlin Advisory','Sans',5.5,TF)
dtr(c,RM,16,'1 / 2','Sans',5.5,TF)

c.showPage()

# ===================== PAGE 2 =====================
R(c,0,0,W,H,fill=CREAM)

y = H - 48
dt(c,LM,y+4,'MERLIN','SerifBd',14,CH)
dtr(c,RM,y+4,'What this could look like for you','SerifIt',8.5,TF)
y -= 8
L(c,LM,y,RM,y,SAND,0.5)

y -= 22
seclab(c,y,'THREE PROTOTYPES')
y -= 14
ph = P(c,LM,y,'Each prototype is a working proof-of-concept. These are examples of what the diagnostic and deployment phases produce.',CW,'Sans',8,TL,12)
y -= (ph + 10)

# ======= PROTO 1: PDF Transformation =======
card_h = 195
R(c,LM,y-card_h,CW,card_h,fill=WW); R(c,LM,y,CW,3,fill=SLATE)

vw = CW * 0.58; rx = LM+vw+14; rw = CW-vw-26
vx = LM + 12; vy = y - 12

dt(c,vx,vy,'Before / After: PDF to structured data','SansBd',7,TAUPE)
vy -= 16

# Before: messy PDF mockup
pdf_w = (vw-36)/2; pdf_h = 130
R(c,vx,vy-pdf_h,pdf_w,pdf_h,fill=WHITE); RS(c,vx,vy-pdf_h,pdf_w,pdf_h,STONE)
R(c,vx,vy,pdf_w,14,fill=HexColor('#e8e5e0'))
dt(c,vx+4,vy+3,'Q4_Report_FundIII.pdf','SansBd',5,WG)

# Fake PDF content - messy
plines = [
    ('Quarterly Report','SansBd',7,CH),
    ('Fund III - Q4 2025','Sans',6,TL),
    ('','Sans',4,TL),
    ('Revenue:  GBP 14,200,432','Sans',5.5,TX),
    ('EBITDA     3,102,887','Sans',5.5,TX),
    ('(21.8% margin)','Sans',5,TF),
    ('','Sans',4,TL),
    ('Net Debt: see appendix B','Sans',5.5,TX),
    ('Headcount: 142 (prev 130)','Sans',5.5,TX),
    ('','Sans',4,TL),
    ('Note: Revenue includes','Sans',5,TF),
    ('one-off adj. of GBP 420K','Sans',5,TF),
    ('per board resolution 12/11','Sans',5,TF),
]
py = vy - 20
for txt,f,s,cl in plines:
    if txt: dt(c,vx+6,py,txt,f,s,cl)
    py -= (s + 3)

# Arrow
ax = vx + pdf_w + 12
arrow_right(c, ax, vy - pdf_h/2 + 2, w=22, h=12, cl=SAGE, lw=1.2)

# After: clean structured output
ax2 = vx + pdf_w + 22
R(c,ax2,vy-pdf_h,pdf_w,pdf_h,fill=WHITE); RS(c,ax2,vy-pdf_h,pdf_w,pdf_h,SAGE)
R(c,ax2,vy,pdf_w,14,fill=SAGE_LT)
dt(c,ax2+4,vy+3,'Extracted & Normalised','SansBd',5,SAGE)

# Clean rows
erows = [
    ('Revenue','\u00a314.2M','+8% YoY','97%'),
    ('EBITDA','\u00a33.1M','21.8%','95%'),
    ('Net Debt','\u00a38.7M','2.8x lev.','93%'),
    ('Headcount','142','+12 vs Q3','99%'),
]
ey = vy - 22
ecw = pdf_w - 12
for field,val,sub,conf in erows:
    dt(c,ax2+6,ey,field,'SansBd',5.5,TAUPE)
    dt(c,ax2+50,ey,val,'SansBd',6,CH)
    if sub: dt(c,ax2+90,ey,sub,'Sans',5,TL)
    # Confidence pill
    pw = pill_w(c, conf, 5)
    pill(c,ax2+ecw-pw-6,ey-2,conf,SAGE_LT,SAGE,5)
    ey -= 16
    L(c,ax2+4,ey+7,ax2+ecw,ey+7,STONE,0.2)

# Flags
ey -= 10
R(c,ax2+4,ey,6,6,fill=SAGE); dt(c,ax2+14,ey+1,'4 fields extracted','Sans',5,TL)
R(c,ax2+80,ey,6,6,fill=AMBER); dt(c,ax2+90,ey+1,'1 flag: one-off adj.','Sans',5,AMBER)

# Right side description
c.setFillColor(SLATE); c.circle(rx+3,y-16,2.5,fill=1,stroke=0)
dt(c,rx+10,y-18,'PROTOTYPE 1 / FRONT OFFICE','SansBd',6,SLATE)
dt(c,rx,y-36,'Private markets','SerifBd',11,CH)
dt(c,rx,y-48,'intelligence','SerifBd',11,CH)

ry = y - 58
ph = P(c,rx,ry,'AI reads portfolio company PDFs and extracts structured data automatically. No manual re-keying. Flags anomalies.',rw,'Sans',7.5,TL,10.5)
ry -= (ph + 10)

dt(c,rx,ry,'WHAT YOU GET','SansBd',5.5,TAUPE)
ry -= 4
items1 = [
    'Automated extraction from any PDF format, 95%+ accuracy',
    'Normalised data across all portfolio companies',
    'ILPA 2.0 compliant LP report generation',
    'Side letter digitisation with MFN tracking',
    'Anomaly flagging (one-off adjustments, missing data)',
]
for item in items1:
    ry -= 10
    c.setFillColor(SLATE); c.circle(rx+3,ry+3,1.5,fill=1,stroke=0)
    ph = P(c,rx+10,ry+6,item,rw-12,'Sans',6.3,TL,9)
    ry -= max(ph-6,0)

y -= (card_h + 6)

# ======= PROTO 2: NL Query Interface =======
R(c,LM,y-card_h,CW,card_h,fill=WW); R(c,LM,y,CW,3,fill=TEAL)

vx = LM+12; vy = y-12

dt(c,vx,vy,'Natural language operations assistant','SansBd',7,TAUPE)
vy -= 16

# Chat interface mockup
chat_w = vw - 24; chat_h = 140
R(c,vx,vy-chat_h,chat_w,chat_h,fill=WHITE); RS(c,vx,vy-chat_h,chat_w,chat_h,STONE)
R(c,vx,vy,chat_w,14,fill=TEAL_LT)
dt(c,vx+4,vy+3,'Merlin Operations Assistant','SansBd',5.5,TEAL)
c.setFillColor(SAGE); c.circle(vx+chat_w-10,vy+7,4,fill=1,stroke=0)

# Chat bubbles
cy = vy - 20

# User message 1 (wrapped)
uw = chat_w * 0.68
cy = chat_bubble(
    c,
    vx + chat_w - uw - 8,
    cy,
    uw,
    "Generate Q4 LP report for Fund III",
    TEAL_LT,
    TEAL,
    font="Sans",
    font_size=6,
    leading=8.0,
    pad=5,
) - 10

# Assistant response 1 (wrapped)
aw = chat_w * 0.78
R(c, vx + 8, cy - 10, aw, 10, fill=CREAM)
dt(c, vx + 14, cy - 7, "Merlin", "SansBd", 4.5, SAGE)
cy = chat_bubble(
    c,
    vx + 8,
    cy - 14,
    aw,
    "Generated. 12 portfolio companies processed.<br/>Revenue: &pound;287M (+12%)&nbsp;&nbsp; EBITDA: &pound;64M (22.3%)",
    CREAM,
    CH,
    font="Sans",
    font_size=5.5,
    leading=7.4,
    pad=6,
) - 10

# User message 2 (wrapped)
cy = chat_bubble(
    c,
    vx + chat_w - uw - 8,
    cy,
    uw,
    "Show me the KYC status for new investors",
    TEAL_LT,
    TEAL,
    font="Sans",
    font_size=6,
    leading=8.0,
    pad=5,
) - 10

# Assistant response 2
R(c, vx + 8, cy - 10, aw, 10, fill=CREAM)
dt(c, vx + 14, cy - 7, "Merlin", "SansBd", 4.5, SAGE)
cy = chat_bubble(
    c,
    vx + 8,
    cy - 14,
    aw,
    "3 onboarding in progress. 2 complete. 1 pending.",
    CREAM,
    CH,
    font="Sans",
    font_size=5.5,
    leading=7.4,
    pad=6,
) - 2

# Input bar
R(c,vx+2,vy-chat_h+2,chat_w-4,16,fill=STONE)
dt(c,vx+8,vy-chat_h+6,'Ask anything about your operations...','Sans',5.5,TF)

# Right side
rx2 = LM+vw+14
c.setFillColor(TEAL); c.circle(rx2+3,y-16,2.5,fill=1,stroke=0)
dt(c,rx2+10,y-18,'PROTOTYPE 2 / OPS & TECH','SansBd',6,TEAL)
dt(c,rx2,y-36,'Operations','SerifBd',11,CH)
dt(c,rx2,y-48,'automation','SerifBd',11,CH)

ry2 = y - 58
ph = P(c,rx2,ry2,'Ask in plain English. The system executes multi-step workflows: reporting, KYC, reconciliation, regulatory returns.',rw,'Sans',7.5,TL,10.5)
ry2 -= (ph + 10)

dt(c,rx2,ry2,'WHAT YOU GET','SansBd',5.5,TAUPE)
ry2 -= 4
items2 = [
    'LP reporting: 42 hrs \u2192 3.8 hrs per quarter',
    'KYC onboarding: 6 weeks \u2192 4 days',
    'NAV reconciliation: 93% auto-matched',
    'Natural language query across all operations data',
    'Full audit trail for every action',
]
for item in items2:
    ry2 -= 10
    c.setFillColor(TEAL); c.circle(rx2+3,ry2+3,1.5,fill=1,stroke=0)
    ph = P(c,rx2+10,ry2+6,item,rw-12,'Sans',6.3,TL,9)
    ry2 -= max(ph-6,0)

y -= (card_h + 6)

# ======= PROTO 3: Compliance Dashboard =======
R(c,LM,y-card_h,CW,card_h,fill=WW); R(c,LM,y,CW,3,fill=SAGE)

vx = LM+12; vy = y-12

dt(c,vx,vy,'Regulatory compliance command centre','SansBd',7,TAUPE)
vy -= 16

# Dashboard mockup
dw = vw-24; dh = 140
R(c,vx,vy-dh,dw,dh,fill=WHITE); RS(c,vx,vy-dh,dw,dh,STONE)
R(c,vx,vy,dw,16,fill=SAGE_LT)
dt(c,vx+6,vy+4,'Compliance Command Centre / Consumer Duty + SM&CR + Op Res','SansBd',5.5,SAGE)

# Score cards
sy = vy - 10
scores = [('72%','Consumer Duty',SAGE),('58%','SM&CR',AMBER),('41%','Op Resilience',TERRA)]
scw = (dw-20)/3
for i,(v,l,sc) in enumerate(scores):
    sx = vx+8+i*scw
    R(c,sx,sy-28,scw-6,28,fill=CREAM); R(c,sx,sy,scw-6,2,fill=sc)
    dtc(c,sx+(scw-6)/2,sy-14,v,'SerifBd',12,sc)
    dtc(c,sx+(scw-6)/2,sy-24,l,'Sans',5,TF)

# Bars
by = sy - 42
bars_data = [
    ('Board report',72,SAGE),('SoR documentation',58,AMBER),
    ('IBS mapping',41,TERRA),('Third-party deps',33,TERRA),
    ('Scenario testing',45,AMBER),
]
baw = dw - 100
for label,pct,color in bars_data:
    dtr(c,vx+72,by+1,label,'Sans',5.5,TL)
    bar(c,vx+76,by,baw-24,8,pct,color)
    dt(c,vx+76+baw-20,by+1,f'{pct}%','SansBd',5.5,color)
    by -= 13

by -= 6
pill(c,vx+6,by,'12 met',SAGE_LT,SAGE,5)
pill(c,vx+50,by,'5 partial',AMBER_LT,AMBER,5)
pill(c,vx+96,by,'3 critical gaps',TERRA_LT,TERRA,5)

# Right side
rx3 = LM+vw+14
c.setFillColor(SAGE); c.circle(rx3+3,y-16,2.5,fill=1,stroke=0)
dt(c,rx3+10,y-18,'PROTOTYPE 3 / OPS & COMPLIANCE','SansBd',6,SAGE)
dt(c,rx3,y-36,'Compliance','SerifBd',11,CH)
dt(c,rx3,y-48,'command centre','SerifBd',11,CH)

ry3 = y - 58
ph = P(c,rx3,ry3,'Aggregates regulatory coverage across Consumer Duty, SM&CR, and Operational Resilience into a single scored dashboard.',rw,'Sans',7.5,TL,10.5)
ry3 -= (ph + 10)

dt(c,rx3,ry3,'WHAT YOU GET','SansBd',5.5,TAUPE)
ry3 -= 4
items3 = [
    'Consumer Duty Board Report generator with MI across 12 FCA areas',
    'SM&CR document manager with real-time gap detection',
    'Op Res mapping: IBSs to people, processes, third parties',
    'Real-time compliance scoring and board reporting',
]
for item in items3:
    ry3 -= 10
    c.setFillColor(SAGE); c.circle(rx3+3,ry3+3,1.5,fill=1,stroke=0)
    ph = P(c,rx3+10,ry3+6,item,rw-12,'Sans',6.3,TL,9)
    ry3 -= max(ph-6,0)

# Footer
L(c,LM,28,RM,28,SAND,0.3)
dt(c,LM,16,'Merlin Advisory','Sans',5.5,TF)
dtr(c,RM,16,'2 / 2','Sans',5.5,TF)

c.save()
print(f"Done: {out_path} ({out_path.stat().st_size} bytes)")
