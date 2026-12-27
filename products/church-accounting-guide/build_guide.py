"""Build "The Church Accounting Handbook" PDF.

Run: python3 build_guide.py  ->  writes Church-Accounting-Handbook.pdf next to this file.
Edit BRAND below to put your own name/site on the cover and footer.
"""
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                PageBreak, Table, TableStyle, KeepTogether, NextPageTemplate,
                                CondPageBreak)
from reportlab.platypus.tableofcontents import TableOfContents

BRAND = {
    "title": "The Church Accounting Handbook",
    "subtitle": "A Plain-English Guide to Bookkeeping, Clergy Pay, and Compliance for U.S. Churches and Ministries",
    "edition": "2026 Edition",
    "publisher": "Dr. Mancil Carroll",  # author name: cover, footer, copyright, PDF metadata
    "year": "2026",
}

# The author's own businesses, promoted inside the guide.
ML_URL = "https://missionledger.fund"
FB_URL = "https://frontlinebookkeeping.com"
ML = '<a href="%s" color="#1F3A5F"><b>MissionLedger</b></a>' % ML_URL
FB = '<a href="%s" color="#1F3A5F"><b>Frontline Bookkeeping Solutions</b></a>' % FB_URL
ML_LINK = '<a href="%s" color="#2A9D8F"><u>missionledger.fund</u></a>' % ML_URL
FB_LINK = '<a href="%s" color="#2A9D8F"><u>frontlinebookkeeping.com</u></a>' % FB_URL

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Church-Accounting-Handbook.pdf")

# ---------- fonts ----------
FD = "/usr/share/fonts/truetype"
def _find(name):
    for root, _, files in os.walk(FD):
        if name in files:
            return os.path.join(root, name)
    raise FileNotFoundError(name)

pdfmetrics.registerFont(TTFont("Body", _find("Carlito-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Body-Bold", _find("Carlito-Bold.ttf")))
pdfmetrics.registerFont(TTFont("Body-Italic", _find("Carlito-Italic.ttf")))
pdfmetrics.registerFont(TTFont("Body-BoldItalic", _find("Carlito-BoldItalic.ttf")))
pdfmetrics.registerFont(TTFont("Head", _find("Caladea-Bold.ttf")))
pdfmetrics.registerFont(TTFont("Head-Reg", _find("Caladea-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Sym", _find("DejaVuSans.ttf")))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold",
                              italic="Body-Italic", boldItalic="Body-BoldItalic")

# ---------- palette ----------
NAVY = colors.HexColor("#1F3A5F")
TEAL = colors.HexColor("#2A9D8F")
TEAL_LT = colors.HexColor("#E6F4F2")
GOLD = colors.HexColor("#E9A23B")
GOLD_LT = colors.HexColor("#FDF3E3")
RED_LT = colors.HexColor("#FBEAEA")
RED = colors.HexColor("#B5483B")
GRAY = colors.HexColor("#5B6573")
GRID = colors.HexColor("#D5DBE3")
ROW = colors.HexColor("#F4F6F9")
INK = colors.HexColor("#1E2329")
# cover (deep plum, to tell it apart from the nonprofit edition)
COVER_BG = colors.HexColor("#3A2A55")
COVER_LINE = colors.HexColor("#4A3A68")
COVER_MARGIN = colors.HexColor("#5E4A82")
COVER_STRIP = colors.HexColor("#2A1E40")

# ---------- styles ----------
S = {}
S["body"] = ParagraphStyle("body", fontName="Body", fontSize=11, leading=15.5, textColor=INK,
                           spaceAfter=7)
S["small"] = ParagraphStyle("small", parent=S["body"], fontSize=9.5, leading=12.5, spaceAfter=0)
S["cell"] = ParagraphStyle("cell", parent=S["body"], fontSize=9.5, leading=12, spaceAfter=0)
S["cellb"] = ParagraphStyle("cellb", parent=S["cell"], fontName="Body-Bold")
S["cellh"] = ParagraphStyle("cellh", parent=S["cell"], fontName="Body-Bold", textColor=colors.white)
S["cellr"] = ParagraphStyle("cellr", parent=S["cell"], alignment=2)
S["cellrb"] = ParagraphStyle("cellrb", parent=S["cellr"], fontName="Body-Bold")
S["bullet"] = ParagraphStyle("bullet", parent=S["body"], leftIndent=16, bulletIndent=4,
                             spaceAfter=3)
S["check"] = ParagraphStyle("check", parent=S["bullet"], bulletFontName="Sym", bulletFontSize=10.5)
S["h1"] = ParagraphStyle("h1", fontName="Head", fontSize=26, leading=31, textColor=NAVY,
                         spaceAfter=6)
S["h1plain"] = ParagraphStyle("h1plain", parent=S["h1"])  # h1 look, kept out of the TOC
S["kicker"] = ParagraphStyle("kicker", fontName="Body-Bold", fontSize=10.5, leading=13,
                             textColor=TEAL, spaceAfter=2)
S["lede"] = ParagraphStyle("lede", parent=S["body"], fontName="Body-Italic", fontSize=12.5,
                           leading=17, textColor=GRAY, spaceAfter=14)
S["h2"] = ParagraphStyle("h2", fontName="Head", fontSize=16, leading=20, textColor=NAVY,
                         spaceBefore=12, spaceAfter=6)
S["h3"] = ParagraphStyle("h3", fontName="Body-Bold", fontSize=12, leading=15, textColor=TEAL,
                         spaceBefore=8, spaceAfter=3)
S["boxtitle"] = ParagraphStyle("boxtitle", fontName="Body-Bold", fontSize=10.5, leading=13,
                               spaceAfter=3)
S["boxbody"] = ParagraphStyle("boxbody", parent=S["body"], fontSize=10.5, leading=14, spaceAfter=3)
S["toc1"] = ParagraphStyle("toc1", fontName="Body", fontSize=11.5, leading=16, leftIndent=0,
                           textColor=INK)
S["toc0"] = ParagraphStyle("toc0", fontName="Body-Bold", fontSize=12, leading=20, textColor=NAVY)


# ---------- doc template ----------
class GuideDoc(BaseDocTemplate):
    def __init__(self, path):
        super().__init__(path, pagesize=letter, leftMargin=0.9 * inch, rightMargin=0.9 * inch,
                         topMargin=0.9 * inch, bottomMargin=0.85 * inch,
                         title=BRAND["title"], author=BRAND["publisher"] or BRAND["title"],
                         subject="Church accounting guide", creator=BRAND["title"])
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f")
        self.addPageTemplates([
            PageTemplate(id="cover", frames=[frame], onPage=draw_cover),
            PageTemplate(id="plain", frames=[frame], onPage=draw_plain),
            PageTemplate(id="body", frames=[frame], onPageEnd=draw_body),
        ])
        self.chapter = ""

    def afterFlowable(self, f):
        if isinstance(f, Paragraph):
            name = f.style.name
            if name == "h1":
                txt = f.getPlainText()
                self.chapter = getattr(f, "_short", txt)
                key = "ch%d" % id(f)
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(txt, key, level=0)
                self.notify("TOCEntry", (0, txt, self.page, key))
            elif name == "h2":
                key = "s%d" % id(f)
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(f.getPlainText(), key, level=1, closed=True)


def draw_cover(c, doc):
    W, H = letter
    c.saveState()
    c.setFillColor(COVER_BG)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    # decorative ledger lines
    c.setStrokeColor(COVER_LINE)
    c.setLineWidth(0.6)
    for y in range(40, int(H), 22):
        c.line(0, y, W, y)
    c.setStrokeColor(COVER_MARGIN)
    c.line(1.15 * inch, 0, 1.15 * inch, H)
    # accent block
    c.setFillColor(TEAL)
    c.rect(0, H - 3.1 * inch, W, 0.12 * inch, stroke=0, fill=1)
    c.setFillColor(GOLD)
    c.rect(1.4 * inch, 4.95 * inch, 1.1 * inch, 0.07 * inch, stroke=0, fill=1)
    # text
    c.setFillColor(colors.HexColor("#A8C6E5"))
    c.setFont("Body-Bold", 12)
    c.drawString(1.4 * inch, H - 2.6 * inch, BRAND["edition"].upper())
    c.setFillColor(colors.white)
    c.setFont("Head", 46)
    c.drawString(1.4 * inch, H - 4.0 * inch, "The Church")
    c.drawString(1.4 * inch, H - 4.7 * inch, "Accounting")
    c.drawString(1.4 * inch, H - 5.4 * inch, "Handbook")
    sub = Paragraph(BRAND["subtitle"], ParagraphStyle(
        "cs", fontName="Body", fontSize=15, leading=20, textColor=colors.HexColor("#DCE7F3")))
    w, h = sub.wrap(W - 2.8 * inch, 2 * inch)
    sub.drawOn(c, 1.4 * inch, 4.65 * inch - h)
    # feature list
    c.setFont("Body", 11.5)
    c.setFillColor(colors.HexColor("#DCE7F3"))
    feats = ["Offerings, designated funds, and building funds",
             "Pastor pay, housing allowance, and clergy taxes",
             "Giving statements, benevolence, and mission trips",
             "Count sheets, checklists, templates, and glossary"]
    y = 3.35 * inch
    for f in feats:
        c.setFillColor(GOLD)
        c.circle(1.47 * inch, y + 3.5, 2.6, stroke=0, fill=1)
        c.setFillColor(colors.HexColor("#DCE7F3"))
        c.drawString(1.62 * inch, y, f)
        y -= 0.3 * inch
    if BRAND["publisher"]:
        c.setFont("Body", 14)
        c.setFillColor(colors.HexColor("#A8C6E5"))
        c.drawString(1.4 * inch, 1.3 * inch, "By")
        c.setFont("Body-Bold", 17)
        c.setFillColor(colors.white)
        c.drawString(1.4 * inch + c.stringWidth("By ", "Body", 14), 1.3 * inch, BRAND["publisher"])
    # sponsor strip
    c.setFillColor(COVER_STRIP)
    c.rect(0, 0, W, 0.85 * inch, stroke=0, fill=1)
    c.setFont("Body", 10.5)
    c.setFillColor(colors.HexColor("#A8C6E5"))
    c.drawString(1.4 * inch, 0.5 * inch, "Brought to you by")
    c.setFont("Body-Bold", 12)
    c.setFillColor(colors.white)
    x = 1.4 * inch + c.stringWidth("Brought to you by ", "Body", 10.5)
    sponsor = "Frontline Bookkeeping Solutions"
    c.drawString(x, 0.5 * inch, sponsor)
    w1 = c.stringWidth(sponsor, "Body-Bold", 12)
    c.linkURL(FB_URL, (x, 0.45 * inch, x + w1, 0.7 * inch), relative=0)
    c.restoreState()


def draw_plain(c, doc):
    pass


def draw_body(c, doc):
    W, H = letter
    c.saveState()
    c.setStrokeColor(GRID)
    c.setLineWidth(0.6)
    c.line(doc.leftMargin, H - 0.6 * inch, W - doc.rightMargin, H - 0.6 * inch)
    c.setFont("Body", 8.5)
    c.setFillColor(GRAY)
    c.drawString(doc.leftMargin, H - 0.52 * inch, BRAND["title"])
    c.drawRightString(W - doc.rightMargin, H - 0.52 * inch, doc.chapter)
    c.line(doc.leftMargin, 0.6 * inch, W - doc.rightMargin, 0.6 * inch)
    foot = "© %s %s. For educational purposes only; not legal or tax advice." % (
        BRAND["year"], BRAND["publisher"] or BRAND["title"])
    c.drawString(doc.leftMargin, 0.42 * inch, foot)
    c.setFont("Body-Bold", 9)
    c.setFillColor(NAVY)
    c.drawRightString(W - doc.rightMargin, 0.42 * inch, str(doc.page))
    c.restoreState()


# ---------- helpers ----------
story = []
P = lambda t, s="body": story.append(Paragraph(t, S[s]))
H2 = lambda t: story.append(Paragraph(t, S["h2"]))
H3 = lambda t: story.append(Paragraph(t, S["h3"]))
SP = lambda h=6: story.append(Spacer(1, h))


def bullets(items, style="bullet"):
    for it in items:
        story.append(Paragraph(it, S[style], bulletText="•"))
    SP(4)


def numbered(items):
    for i, it in enumerate(items, 1):
        story.append(Paragraph(it, S["bullet"], bulletText="%d." % i))
    SP(4)


def checklist(items):
    for it in items:
        story.append(Paragraph(it, S["check"], bulletText="☐"))
    SP(4)


def box(title, body, kind="tip"):
    bg, edge = {"tip": (TEAL_LT, TEAL), "warn": (RED_LT, RED), "note": (GOLD_LT, GOLD),
                "brand": (colors.HexColor("#EAF0F7"), NAVY)}[kind]
    tstyle = ParagraphStyle("bt", parent=S["boxtitle"], textColor=edge)
    content = [Paragraph(title, tstyle)]
    if isinstance(body, str):
        body = [body]
    for b in body:
        content.append(Paragraph(b, S["boxbody"]))
    t = Table([[content]], colWidths=[doc.width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3.5, edge),
        ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(Spacer(1, 4))
    story.append(t)
    story.append(Spacer(1, 10))


def table(rows, widths, header=True, num_cols=(), bold_rows=(), total_rows=(), zebra=True):
    data = []
    for r_i, r in enumerate(rows):
        line = []
        for c_i, v in enumerate(r):
            if isinstance(v, str):
                if header and r_i == 0:
                    st = S["cellh"]
                elif c_i in num_cols:
                    st = S["cellrb"] if (r_i in bold_rows or r_i in total_rows) else S["cellr"]
                else:
                    st = S["cellb"] if (r_i in bold_rows or r_i in total_rows) else S["cell"]
                v = Paragraph(v, st)
            line.append(v)
        data.append(line)
    tw = sum(widths)
    widths = [w * doc.width / tw for w in widths]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, GRID),
    ]
    if header:
        st += [("BACKGROUND", (0, 0), (-1, 0), NAVY)]
    if zebra:
        for i in range(1 if header else 0, len(rows)):
            if (i % 2 == 0) and i not in total_rows:
                st.append(("BACKGROUND", (0, i), (-1, i), ROW))
    for i in total_rows:
        st += [("LINEABOVE", (0, i), (-1, i), 1, NAVY), ("BACKGROUND", (0, i), (-1, i), TEAL_LT)]
    t.setStyle(TableStyle(st))
    story.append(t)
    story.append(Spacer(1, 10))


def je(title, lines, memo=None):
    """Journal entry: lines = [(account, debit, credit)]"""
    rows = [["Account", "Debit", "Credit"]]
    for a, d, c in lines:
        rows.append([("&nbsp;&nbsp;&nbsp;&nbsp;" + a) if c and not d else a, d, c])
    block = [Paragraph(title, ParagraphStyle("jt", parent=S["cellb"], textColor=NAVY,
                                             spaceAfter=3))]
    data = []
    for r_i, r in enumerate(rows):
        st = S["cellh"] if r_i == 0 else S["cell"]
        stn = S["cellh"] if r_i == 0 else S["cellr"]
        data.append([Paragraph(r[0], st), Paragraph(r[1], stn), Paragraph(r[2], stn)])
    t = Table(data, colWidths=[doc.width * 0.6, doc.width * 0.2, doc.width * 0.2])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TEAL),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, GRID),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    block.append(t)
    if memo:
        block.append(Paragraph("<i>" + memo + "</i>", ParagraphStyle(
            "memo", parent=S["small"], textColor=GRAY, spaceBefore=3)))
    block.append(Spacer(1, 10))
    story.append(KeepTogether(block))


def chapter(num, title, lede, short=None):
    story.append(NextPageTemplate("body"))
    story.append(PageBreak())
    if num:
        story.append(Paragraph(num, S["kicker"]))
    p = Paragraph(title, S["h1"])
    p._short = short or title
    story.append(p)
    rule = Table([[""]], colWidths=[1.0 * inch], rowHeights=[3])
    rule.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), GOLD)]))
    rule.hAlign = "LEFT"
    story.append(rule)
    SP(10)
    if lede:
        P(lede, "lede")


doc = GuideDoc(OUT)


# =====================================================================
# COVER + FRONT MATTER
# =====================================================================
story.append(Spacer(1, 1))
story.append(NextPageTemplate("plain"))
story.append(PageBreak())

SP(200)
P("<b>%s</b>" % BRAND["title"], "body")
P(BRAND["edition"], "small")
SP(14)
P("Copyright © %s %s. All rights reserved. No part of this publication may be reproduced, "
  "distributed, or transmitted in any form without prior written permission of the publisher, "
  "except for the worksheets and templates in the appendices, which the purchaser may copy for "
  "use within their own church or ministry." % (BRAND["year"], BRAND["publisher"]), "small")
SP(10)
P("<b>Disclaimer.</b> This handbook provides general educational information about accounting "
  "and tax rules for U.S. churches and religious organizations. It is not legal, tax, or "
  "accounting advice, and it does not create a professional relationship. Clergy tax rules are "
  "complex and depend on each minister's facts. Laws, IRS rules, dollar thresholds, and accounting "
  "standards change, and state requirements vary. Figures cited reflect the author's "
  "understanding as of late 2026. Before acting, confirm current requirements with the IRS "
  "(see Publication 1828, <i>Tax Guide for Churches &amp; Religious Organizations</i>, and "
  "Publication 517 for clergy), your state, your denomination if you have one, and a qualified "
  "CPA or attorney.", "small")
SP(10)
P("<b>Disclosure.</b> The author, %s, owns" % BRAND["publisher"] + " MissionLedger (%s) and "
  "Frontline Bookkeeping Solutions (%s), which are mentioned in this handbook. The guidance in "
  "this book applies whatever software or bookkeeper you use." % (ML_LINK, FB_LINK), "small")

# TOC
story.append(PageBreak())
P("Contents", "h1plain")
SP(8)
toc = TableOfContents()
toc.levelStyles = [S["toc0"]]
toc.dotsMinLevel = 0
story.append(toc)

# =====================================================================
chapter("", "How to Use This Handbook", None, "Introduction")
P("Most church treasurers never asked for the job. Someone retired, the pastor asked for "
  "volunteers, and now you are the person who counts the offering, pays the bills, writes the "
  "pastor's paycheck, and answers the question every January: \"Where is my giving statement?\"")
P("This handbook is for you, and for the pastors, finance committee members, church "
  "administrators, and bookkeepers who serve alongside you. It explains church accounting in "
  "plain English, with real examples, so you can keep the books with confidence and give your "
  "congregation the transparency it deserves. No accounting degree required. Every technical "
  "term is defined when it first appears and collected in the glossary at the back.")
H2("What you will be able to do")
bullets([
    "Set up a chart of accounts and fund structure designed for a church.",
    "Count, deposit, and record offerings safely, including online and text giving.",
    "Honor designated gifts (building fund, missions, benevolence) and prove you did.",
    "Pay your pastor correctly: housing allowance, dual tax status, and the W-2.",
    "Handle payroll for non-minister staff and 1099s for guest speakers.",
    "Send giving statements that meet IRS rules, including the \"intangible religious benefits\" language.",
    "Run a benevolence fund and mission trip accounts without creating tax problems.",
    "Protect your people with internal controls sized for a small church.",
    "Build a budget, report to leaders and the congregation, and prepare for a review or audit.",
])
H2("How the book is organized")
table([
    ["Part", "Chapters", "Focus"],
    ["Foundations", "1–3", "What makes churches different; funds and designations; chart of accounts"],
    ["Money in", "4, 7", "Offerings and online giving; giving statements and donor rules"],
    ["People", "5–6", "Clergy compensation and housing allowance; staff payroll and contractors"],
    ["Special funds", "8", "Benevolence, missions, mission trips, and love offerings"],
    ["Stewardship", "9–11", "Internal controls; budgets and building funds; reports"],
    ["Compliance", "12–13", "Taxes churches still face; the monthly close, calendar, and audits"],
    ["Toolkit", "Appendices", "Count sheet, housing resolution, letters, forms, cheat sheet, glossary"],
], [1.3, 1, 4])
box("Scope note",
    "This handbook covers U.S. churches, including congregations, their integrated auxiliaries, "
    "and conventions or associations of churches. The financial reporting principles follow U.S. "
    "GAAP for not-for-profit entities (FASB ASC 958), which many smaller churches adapt to a cash "
    "or modified cash basis. Parachurch ministries, Christian schools, and other religious "
    "nonprofits that are not churches generally must file Form 990 and follow the rules in the "
    "companion book, <i>The Nonprofit Accounting Handbook</i>.", "note")

# =====================================================================
chapter("CHAPTER 1", "What Makes Church Accounting Different",
        "A church is a nonprofit, but the tax law treats it as a special kind of nonprofit. "
        "Knowing what is different, and what is not, is the foundation for everything else.",
        "Ch. 1 · What's Different")
H2("Churches get special treatment under federal law")
P("Most nonprofits must apply to the IRS for tax-exempt status and file an annual Form 990. "
  "Churches are different. Under the Internal Revenue Code, a church that meets the requirements "
  "of Section 501(c)(3) is <b>automatically</b> tax-exempt: it does not have to file Form 1023 "
  "to be recognized, and it does not have to file Form 990.")
table([
    ["Requirement", "Typical nonprofit", "Church"],
    ["Apply for exemption (Form 1023)", "Required", "Optional (many apply anyway for donor and bank assurance)"],
    ["Annual Form 990", "Required", "Not required"],
    ["Employer ID number (EIN)", "Required", "Required (for payroll, bank accounts, and filings)"],
    ["Donor acknowledgments for $250+", "Required", "Required"],
    ["Payroll taxes for employees", "Required", "Required for non-minister staff (special rules for clergy)"],
    ["Form 990-T for unrelated business income", "If $1,000+ gross", "If $1,000+ gross"],
    ["Political campaign activity", "Prohibited", "Prohibited (see Chapter 12)"],
    ["IRS examinations", "Standard rules", "Extra procedural protections (IRC §7611)"],
], [2.4, 1.6, 2.8])
box("Not filing a Form 990 does not mean no records",
    "Because churches file so little with the IRS, it is tempting to keep loose books. Don't. You "
    "still need accurate records to issue giving statements, pay staff correctly, honor "
    "designated gifts, satisfy lenders and insurers, answer members' questions, and protect the "
    "church if anything is ever questioned.", "warn")
H2("Five things that are unique to church books")
numbered([
    "<b>Clergy taxes.</b> Ministers have a \"dual tax status\": employees for income tax, but "
    "self-employed for Social Security and Medicare. The church does not withhold FICA from a "
    "minister's pay (Chapter 5).",
    "<b>The housing allowance.</b> A church can designate part of a minister's pay as a housing "
    "allowance that is excluded from federal income tax, but only if it does so in advance.",
    "<b>Designated offerings.</b> Members give to the building fund, missions, the youth trip, "
    "and the benevolence fund. Each gift carries a promise the church must keep (Chapter 2).",
    "<b>Cash in the plate.</b> Many churches still handle loose cash every week, which makes "
    "counting procedures and internal controls essential (Chapters 4 and 9).",
    "<b>Accountability to a congregation.</b> Your \"shareholders\" are the members. Clear, "
    "regular reports build trust and generosity (Chapter 11).",
])
H2("Cash basis or accrual basis?")
P("Most small churches keep their books on a <b>cash basis</b> (record income when deposited "
  "and expenses when paid) or a <b>modified cash basis</b> (cash basis, plus a few accrual items "
  "such as payroll liabilities, fixed assets, and loans). That is acceptable for internal "
  "reporting. If a lender, denomination, or auditor requires statements in accordance with GAAP, "
  "you will need full accrual accounting, which records pledges, unpaid bills, and "
  "depreciation.")
box("Tip: what matters most is consistency",
    "Choose a basis, write it down, and use it every month. Switching between methods makes "
    "year-over-year comparisons meaningless and confuses your finance committee.")
box("Make the system do the work",
    "%s, nonprofit accounting software from the author of this handbook, is built around the "
    "habits this guide teaches: tracking designated funds separately, tagging income and "
    "expenses consistently, and producing clear reports for your leaders. Learn more at %s." % (ML, ML_LINK),
    "brand")

# =====================================================================
chapter("CHAPTER 2", "Funds, Designations, and Restricted Gifts",
        "When a member writes \"missions\" on an offering envelope, the church has made a promise. "
        "Fund accounting is how you keep it.", "Ch. 2 · Funds & Designations")
H2("Two kinds of money")
P("Accounting standards sort a church's net assets (what it owns minus what it owes) into two "
  "classes:")
table([
    ["Class", "What it means", "Church examples"],
    ["<b>Without donor restrictions</b>", "Leaders may use it for any purpose that fits the mission.",
     "General tithes and offerings; facility rental income; interest; reserves your board set aside"],
    ["<b>With donor restrictions</b>", "The giver limited how or when it can be used.",
     "Building fund gifts; missions offerings; benevolence gifts; memorial gifts for a specific item; "
     "an endowment"],
], [1.6, 2.2, 3])
H2("Donor-designated vs. board-designated")
P("This is the distinction church treasurers most often get wrong:")
bullets([
    "<b>Donor-designated (restricted):</b> the <i>giver</i> chose the purpose. A gift marked "
    "\"building fund\" must be spent on the building. Only the donor can release that "
    "restriction.",
    "<b>Board-designated (unrestricted):</b> <i>leaders</i> (the board, session, vestry, deacons, "
    "or elders) set money aside, such as an operating reserve or a \"future roof\" fund. Because "
    "leaders created the limit, leaders can remove it. These funds remain unrestricted.",
])
box("Common mistake",
    "Moving general offering money into the \"building fund\" by board vote and then reporting it "
    "as restricted. It is board-designated, not restricted. Show it separately if you like, but "
    "keep it in the unrestricted column so the congregation sees an accurate picture.", "warn")
H2("Setting up your funds")
P("Keep the number of funds small. Every fund you create is a promise you have to track, report, "
  "and honor. A typical small church needs only these:")
table([
    ["Fund", "Type", "Notes"],
    ["General (operating) fund", "Unrestricted", "Tithes, regular offerings, and everyday expenses"],
    ["Building / capital fund", "Restricted", "Capital campaign gifts and building-fund offerings"],
    ["Missions fund", "Restricted", "Gifts designated for missions, missionaries, and partner ministries"],
    ["Benevolence fund", "Restricted", "Gifts to help people in need, distributed at the church's discretion"],
    ["Special project funds", "Restricted", "Youth camp, organ repair, memorial gifts; close each when complete"],
    ["Operating reserve", "Board-designated", "Unrestricted money leaders set aside, often 3–6 months of expenses"],
], [1.9, 1.3, 3.6])
H2("Accepting designated gifts: the policy that prevents headaches")
P("Adopt a short <b>designated gifts policy</b> and print it on envelopes, giving pages, and in "
  "the bulletin a few times a year. It should say:")
numbered([
    "Which designations the church accepts (list your funds).",
    "That designated gifts for a purpose the church has not approved may be returned or, with the "
    "giver's permission, placed in the general fund.",
    "That if a designated project is completed, oversubscribed, or becomes impossible, leaders "
    "may redirect remaining funds to the most similar purpose. This sentence saves enormous "
    "trouble when the building project comes in under budget.",
    "That the church retains full control and discretion over all gifts (required for "
    "deductibility, especially for benevolence and mission trip gifts).",
])
H2("Spending restricted money: the release")
P("When you spend money for a restricted purpose, you record the expense in the general "
  "(unrestricted) column like any other expense, and you record a matching "
  "<b>release from restriction</b> that moves the same amount from the restricted column to the "
  "unrestricted column. The result: the restricted fund balance goes down by exactly what was "
  "spent.")
je("Example: $1,500 paid to a missionary family from the missions fund", [
    ("Missions support expense", "1,500.00", ""),
    ("Cash — operating account", "", "1,500.00"),
    ("Net assets with donor restrictions — released (missions)", "1,500.00", ""),
    ("Net assets released from restrictions — unrestricted", "", "1,500.00"),
], "Most church software handles the release automatically when an expense is coded to a "
   "restricted fund. On a cash-basis system without fund features, a separate spreadsheet "
   "tracker (below) does the same job.")
H2("The designated-funds tracker")
P("Whatever software you use, keep a one-page tracker and reconcile it to the books every month. "
  "If the ending balances do not match the general ledger, find out why before you report.")
table([
    ["Fund", "Beginning", "Received", "Spent", "Ending"],
    ["Building fund", "84,000", "11,200", "(4,000)", "91,200"],
    ["Missions", "6,300", "4,150", "(3,900)", "6,550"],
    ["Benevolence", "2,850", "1,600", "(2,100)", "2,350"],
    ["Youth camp", "1,200", "3,400", "—", "4,600"],
    ["<b>Total restricted</b>", "94,350", "20,350", "(10,000)", "104,700"],
], [2.4, 1.1, 1.1, 1.1, 1.1], num_cols=(1, 2, 3, 4), total_rows=(5,))
box("Keep enough cash to cover restricted funds",
    "Total restricted fund balances should always be covered by cash (or investments) set aside. "
    "If your restricted balances are $104,700 but the bank shows $80,000, the general fund has "
    "quietly borrowed designated money. Fix it, and tell your leaders.", "warn")

# =====================================================================
chapter("CHAPTER 3", "A Chart of Accounts for Churches",
        "A good chart of accounts lets you answer your leaders' questions in minutes instead of "
        "days. Start simple and add detail only where someone will use it.",
        "Ch. 3 · Chart of Accounts")
P("Use number ranges so every account's type is obvious at a glance. The sample below works for "
  "most churches with a budget under $2 million. Track <b>ministries</b> (children, youth, "
  "worship) with classes, departments, or tags rather than separate accounts for each one, so "
  "your expense list stays short.")
table([
    ["Number", "Account", "Number", "Account"],
    ["<b>1000s</b>", "<b>Assets</b>", "<b>4000s</b>", "<b>Income</b>"],
    ["1010", "Operating checking", "4010", "Tithes and general offerings"],
    ["1020", "Savings / reserve", "4020", "Online and text giving"],
    ["1030", "Building fund account", "4100", "Designated offerings — building"],
    ["1050", "Petty cash", "4110", "Designated offerings — missions"],
    ["1200", "Prepaid expenses", "4120", "Designated offerings — benevolence"],
    ["1500", "Land", "4130", "Designated offerings — special projects"],
    ["1510", "Buildings and improvements", "4300", "Facility use fees"],
    ["1520", "Furniture, equipment, vehicles", "4400", "Event and program fees"],
    ["1590", "Accumulated depreciation", "4800", "Interest and dividends"],
    ["<b>2000s</b>", "<b>Liabilities</b>", "<b>5000s</b>", "<b>Expenses</b>"],
    ["2010", "Accounts payable", "5010", "Pastor salary"],
    ["2100", "Federal income tax withheld", "5020", "Pastor housing allowance"],
    ["2110", "FICA payable (non-minister staff)", "5030", "Staff wages"],
    ["2120", "State tax withheld", "5040", "Payroll taxes (non-minister staff)"],
    ["2150", "Retirement (403(b)) payable", "5050", "Health insurance and benefits"],
    ["2300", "Pass-through gifts payable", "5100", "Ministry programs (by class)"],
    ["2500", "Mortgage / loan payable", "5200", "Missions and denominational support"],
    ["<b>3000s</b>", "<b>Net assets</b>", "5300", "Benevolence assistance"],
    ["3010", "Without donor restrictions", "5400", "Building, utilities, maintenance"],
    ["3020", "Board-designated reserve", "5450", "Mortgage interest"],
    ["3100", "With donor restrictions", "5500", "Office, technology, and administration"],
    ["", "", "5600", "Insurance"],
    ["", "", "5700", "Payment processing fees"],
    ["", "", "5900", "Depreciation"],
], [0.8, 2.6, 0.8, 2.6], bold_rows=(1, 11, 19))
H2("Notes on church-specific accounts")
bullets([
    "<b>Pastor salary and housing allowance (5010/5020)</b> are separate so you can prove the "
    "housing allowance matched the board's resolution and prepare the W-2 correctly.",
    "<b>Pass-through gifts payable (2300)</b> is for money collected on behalf of another "
    "organization, such as a special offering for disaster relief through your denomination. "
    "Because the church is just passing it along, it can be recorded as a liability rather "
    "than income and expense.",
    "<b>Payment processing fees (5700)</b> keep online giving income at the full gift amount. "
    "Never record only the net deposit (see Chapter 4).",
    "<b>Fixed assets.</b> Set a capitalization threshold (for example, $2,500). Items above it "
    "are recorded as assets and depreciated if you use accrual accounting; smaller items are "
    "expensed.",
])
box("Tip: ask before you add",
    "Before adding an account, ask, \"Who will look at this number, and what will they do "
    "differently because of it?\" If there is no good answer, use an existing account or a tag.")

# =====================================================================
chapter("CHAPTER 4", "Counting and Recording Offerings",
        "The Sunday offering is where most church money comes in, and where most church money "
        "goes missing. A simple, consistent counting process protects both the money and the "
        "people who handle it.", "Ch. 4 · Offerings")
H2("The offering-counting procedure")
numbered([
    "<b>Two unrelated people, always.</b> From the moment the plates are collected until the "
    "deposit is sealed, at least two people who are not related or living together keep the "
    "offering in sight. Rotate counting teams on a schedule.",
    "<b>Count in a secure room</b> right after the service, not at someone's kitchen table.",
    "<b>Open envelopes and record each one.</b> Verify the amount inside matches what is written; "
    "note the giver and any designation. Keep loose cash separate.",
    "<b>Complete a count sheet</b> (template in Appendix A-1) listing cash by denomination, checks, "
    "and totals by fund. Both counters sign and date it.",
    "<b>Restrictively endorse checks</b> immediately: \"For deposit only, [Church name], account "
    "ending ____.\"",
    "<b>Seal the deposit</b> in a tamper-evident bag. Deposit the same day if possible, or lock it "
    "in a safe and deposit the next business day.",
    "<b>Separate duties.</b> A different person records individual contributions in the giving "
    "database, and the treasurer or bookkeeper later compares the count sheet, the bank deposit, "
    "and the giving records. All three must agree.",
])
box("What the pastor should not do",
    "The pastor should not count the offering, take it home, or be the only person with access "
    "to giving records. This is not about distrust; it protects the pastor from suspicion if a "
    "discrepancy ever arises.", "warn")
H2("Recording the deposit")
je("Example: Sunday offering of $8,450", [
    ("Cash — operating account", "8,450.00", ""),
    ("Tithes and general offerings (unrestricted)", "", "7,200.00"),
    ("Designated offerings — building (restricted)", "", "900.00"),
    ("Designated offerings — missions (restricted)", "", "350.00"),
], "Totals by fund come straight from the signed count sheet.")
H2("Online, text, and kiosk giving")
P("Giving platforms usually deposit the total minus processing fees. Record the <b>full</b> amount "
  "given as income and the fees as an expense. If you record only the net deposit, your income is "
  "understated and your giving statements will not match your books.")
je("Example: $2,000 given online; platform deposits $1,938 after $62 in fees", [
    ("Cash — operating account", "1,938.00", ""),
    ("Payment processing fees", "62.00", ""),
    ("Online and text giving", "", "2,000.00"),
])
bullets([
    "Download the platform's giving report each time you record a deposit; it shows each "
    "giver, amount, date, and fund.",
    "If givers can choose to \"cover the fees,\" the extra they pay is part of their gift and "
    "belongs on their giving statement.",
    "Reconcile the platform's monthly report to your bank deposits and your giving database.",
])
H2("Other kinds of gifts")
table([
    ["Gift type", "How to handle it"],
    ["Stock and securities", "Record at fair market value on the date received. Many churches sell "
     "immediately. The giving statement describes the stock (e.g., \"50 shares of XYZ Corp.\"), "
     "not its value."],
    ["Non-cash items (furniture, equipment)", "Thank the giver and describe the item. Do not put a "
     "value on the acknowledgment; valuing the gift is the giver's responsibility."],
    ["Vehicles, boats, airplanes", "If the claimed value is over $500, the church must send the "
     "giver Form 1098-C within 30 days of the sale or the gift."],
    ["Donated services and volunteer time", "Not a deductible gift for the volunteer and generally "
     "not recorded as income. Volunteers may deduct unreimbursed out-of-pocket expenses."],
    ["Gifts in memory of someone", "Record to the fund the family or giver chose; send a thank-you to "
     "the giver and a notice (without amounts) to the family."],
    ["Pledges to a capital campaign", "On a cash basis, record when paid. On accrual, record "
     "unconditional pledges as a receivable and restricted income when made."],
], [2.0, 4.8])

# =====================================================================
chapter("CHAPTER 5", "Paying Your Pastor: Clergy Compensation",
        "Clergy pay is the area where churches most often make expensive mistakes. The rules are "
        "unusual, but once you understand them, they are manageable.", "Ch. 5 · Clergy Pay")
H2("Who counts as a \"minister\" for tax purposes?")
P("The special rules in this chapter apply only to a <b>minister of the gospel</b> performing "
  "ministerial services. The IRS generally looks at whether the person is ordained, "
  "commissioned, or licensed by a church or denomination and performs sacerdotal functions, "
  "conducts worship, and is considered a religious leader by the church. A church secretary, "
  "worship leader without credentials, or administrator is usually <b>not</b> a minister for tax "
  "purposes, even if called \"pastor\" informally.")
H2("Dual tax status")
table([
    ["Tax", "How a minister is treated", "What the church does"],
    ["Federal income tax", "Usually an employee (gets a W-2)", "Withholding is <b>voluntary</b>: withhold "
     "only if the minister asks in writing (Form W-4). Otherwise the minister pays quarterly "
     "estimated taxes."],
    ["Social Security and Medicare", "Self-employed for ministerial earnings (SECA, Schedule SE)",
     "Do <b>not</b> withhold FICA and do not pay the employer share. Leave W-2 boxes 3–6 blank."],
    ["State income tax", "Varies by state", "Follow your state's rules; many mirror the federal "
     "voluntary withholding approach."],
], [1.6, 2.2, 3])
box("Tip: offer voluntary withholding",
    "Many ministers are surprised by a large tax bill in April because they owe self-employment "
    "tax of roughly 15.3% on top of income tax. A minister can ask the church to withhold extra "
    "federal income tax to cover it. The church reports it all as income tax withheld (W-2 box 2), "
    "and the minister applies it against both taxes.")
H2("The housing allowance")
P("Section 107 of the tax code lets a church designate part of a minister's compensation as a "
  "<b>housing allowance</b>. The minister can exclude it from federal income tax (though not from "
  "self-employment tax) up to the <b>lowest</b> of:")
numbered([
    "The amount the church officially designated in advance;",
    "The minister's actual housing expenses (rent or mortgage payments, utilities, furnishings, "
    "repairs, insurance, property taxes); and",
    "The fair rental value of the home, furnished, plus utilities.",
])
P("If the church provides a <b>parsonage</b>, the fair rental value of the parsonage is excluded "
  "in the same way, and the church may also designate an allowance for utilities and "
  "furnishings.")
box("The one rule you cannot miss: designate in advance",
    "The housing allowance must be designated <b>before</b> it is paid, in a written resolution "
    "of the board or congregation recorded in the minutes. It cannot be applied retroactively. "
    "Adopt next year's resolution at your November or December meeting, and include language that "
    "the designation continues until changed. A sample resolution is in Appendix A-2.", "warn")
H2("Worked example")
P("Pastor Ruiz's total compensation is $72,000. The board designated $30,000 as housing allowance "
  "in December. During the year, the pastor's actual housing costs were $27,500, and the fair "
  "rental value of the home, furnished, plus utilities was $28,800.")
table([
    ["Item", "Amount"],
    ["Amount designated by the board", "$30,000"],
    ["Actual housing expenses", "$27,500"],
    ["Fair rental value, furnished, plus utilities", "$28,800"],
    ["<b>Excludable housing allowance (lowest of the three)</b>", "<b>$27,500</b>"],
    ["Excess allowance the pastor reports as income on Form 1040", "$2,500"],
    ["W-2 box 1 (total pay minus designated housing allowance)", "$42,000"],
    ["Earnings subject to self-employment tax (salary plus housing)", "$72,000"],
], [5, 1.8], num_cols=(1,), bold_rows=(4,))
P("The church reports the full $30,000 designated allowance outside box 1 (many churches show it "
  "in box 14 or on a separate letter). It is the minister's job, not the church's, to compare it "
  "with actual expenses and report any excess.", "small")
H2("Recording the pastor's payroll")
je("Example: monthly payroll for the pastor", [
    ("Pastor salary", "3,500.00", ""),
    ("Pastor housing allowance", "2,500.00", ""),
    ("Federal income tax withheld (voluntary)", "", "600.00"),
    ("Retirement (403(b)) payable", "", "350.00"),
    ("Cash — operating account", "", "5,050.00"),
], "No FICA is withheld or paid by the church. Deposit the withheld income tax with your other "
   "payroll tax deposits and report it on Form 941.")
H2("Other parts of the compensation package")
table([
    ["Item", "Tax treatment"],
    ["Accountable reimbursement plan", "Reimbursements for documented ministry expenses (mileage, "
     "conferences, books) are tax-free if the plan requires receipts within a reasonable time "
     "(60 days is a safe harbor) and the return of any excess. Adopt it in writing."],
    ["\"Car allowance\" with no receipts", "Taxable income. Convert it to an accountable plan instead."],
    ["SECA reimbursement or \"offset\"", "Paying the minister extra to help with self-employment tax is "
     "taxable income for both income tax and SE tax. Include it in box 1."],
    ["403(b) retirement contributions", "Pre-tax contributions reduce box 1. Many denominations offer "
     "church retirement plans; ask about housing allowance treatment of retirement distributions."],
    ["Health insurance", "Rules depend on plan type and church size; get advice before reimbursing "
     "individual premiums."],
    ["Love offerings and gifts paid through the church", "Taxable compensation. Include in the W-2. "
     "(Gifts given directly by individuals are a personal gift and not deductible to the giver.)"],
    ["Christmas gift card or bonus", "Cash and gift cards are always taxable wages, whatever the amount."],
], [2.2, 4.6])
H2("Opting out of Social Security (Form 4361)")
P("A minister who is opposed, on religious grounds, to accepting public insurance for ministerial "
  "services may apply for exemption from self-employment tax on Form 4361. The deadline is the due "
  "date (including extensions) of the tax return for the second year in which the minister had at "
  "least $400 of net self-employment earnings, part of which came from ministerial services. The "
  "decision is generally irrevocable and cannot be made for financial reasons alone. The church's "
  "role is simply to keep a copy of the approved form.")
box("Getting clergy pay right",
    "Clergy payroll is where small churches most often need a second set of eyes. %s helps "
    "churches keep payroll records, housing allowance designations, and year-end forms organized. "
    "Learn more at %s." % (FB, FB_LINK), "brand")

# =====================================================================
chapter("CHAPTER 6", "Staff Payroll, Contractors, and Guest Speakers",
        "Everyone the church pays who is not a minister follows the ordinary payroll rules, with "
        "one rarely used exception.", "Ch. 6 · Staff & Contractors")
H2("Non-minister employees")
P("Secretaries, custodians, administrators, musicians, and childcare workers who are employees "
  "are paid like employees anywhere else:")
bullets([
    "Collect Form W-4 and Form I-9 when hired, plus any state forms.",
    "Withhold federal income tax, Social Security, and Medicare (FICA), and pay the employer "
    "share of FICA.",
    "Deposit payroll taxes on time and file Form 941 every quarter.",
    "Issue Form W-2 to each employee and file Form W-3 by January 31.",
    "Churches are exempt from federal unemployment tax (FUTA). State unemployment rules vary; "
    "check yours.",
])
box("A rarely used exception: Form 8274",
    "A church opposed for religious reasons to paying Social Security taxes may elect, on Form "
    "8274, to be exempt from the employer's share of FICA. Its non-minister employees then pay "
    "self-employment tax themselves. The election has a strict deadline and real consequences "
    "for staff, so very few churches use it. Get professional advice first.", "note")
H2("Employee or independent contractor?")
P("The label you choose does not decide it; the working relationship does. If the church controls "
  "how, when, and where the work is done, provides the tools, and the relationship is ongoing, the "
  "person is likely an employee. A weekly pianist who follows the church's schedule is often an "
  "employee. A piano tuner who comes twice a year is a contractor.")
H2("Guest speakers, musicians, and other contractors")
table([
    ["Situation", "What to do"],
    ["Before paying anyone who is not an employee", "Collect Form W-9 (name, address, and taxpayer ID number)."],
    ["Payments to an individual or partnership for services", "File Form 1099-NEC if total payments for "
     "the year reach the reporting threshold: $600 for payments through 2025, rising to <b>$2,000 "
     "for payments made in 2026</b> and adjusted for inflation after that. Confirm the current figure "
     "each year."],
    ["Payments to a corporation", "Generally no 1099 required (attorneys are an exception)."],
    ["Guest preacher's honorarium", "Treat as payment for services: W-9, and a 1099-NEC if over the "
     "threshold. Reimbursed, documented travel can be handled under an accountable plan."],
    ["Due date", "Form 1099-NEC goes to the recipient and the IRS by January 31."],
], [2.6, 4.2])
box("Paying someone \"under the table\"",
    "Cash paid to a nursery worker or custodian without payroll or a 1099 creates tax liabilities "
    "for the church and leaves the worker without proper records. Put everyone on payroll or "
    "document them as contractors.", "warn")

# =====================================================================
chapter("CHAPTER 7", "Giving Statements and Donor Rules",
        "For many members, the annual giving statement is the only financial document they ever "
        "receive from the church. Make it accurate, on time, and compliant.",
        "Ch. 7 · Giving Statements")
H2("The $250 rule")
P("A giver cannot deduct any single contribution of <b>$250 or more</b> unless they have a written "
  "acknowledgment from the church. Most churches cover this with an annual giving statement. To "
  "count, the acknowledgment must:")
bullets([
    "Include the church's name;",
    "List the amount of each cash gift (or a description, but <b>not</b> a value, of non-cash gifts);",
    "State whether the church provided any goods or services in return, and if so, a good-faith "
    "estimate of their value; and",
    "Be received by the giver by the earlier of the date they file their return or the return's "
    "due date (including extensions).",
])
box("The special church sentence",
    "Churches can use this phrase: <i>\"No goods or services were provided in exchange for these "
    "contributions other than intangible religious benefits.\"</i> Worship, sacraments, and "
    "spiritual teaching are intangible religious benefits and do not reduce the deductible amount. "
    "Without a sentence like this, the statement may not satisfy the IRS.", "note")
H2("Quid pro quo gifts")
P("When a giver pays <b>more than $75</b> and receives something of value in return, such as a "
  "dinner ticket at a fundraiser or a youth auction item, the church must give a written "
  "disclosure that the deductible amount is limited to the payment minus the fair market value of "
  "what was received, along with a good-faith estimate of that value. The penalty is $10 per "
  "contribution, up to $5,000 per event or mailing.")
H2("Non-cash gifts: forms the church may need to sign")
table([
    ["Situation", "Church's responsibility"],
    ["Giver claims over $500 in non-cash gifts", "Giver files Form 8283 (Section A). No church signature needed."],
    ["Single item or group of similar items over $5,000", "Giver needs a qualified appraisal. The church "
     "signs Form 8283 Section B to confirm receipt, not to agree with the value."],
    ["Church sells or disposes of Section B property within 3 years", "File Form 8282 with the IRS "
     "within 125 days and give a copy to the giver."],
    ["Vehicle, boat, or airplane claimed over $500", "Send Form 1098-C within 30 days."],
], [2.6, 4.2])
H2("Practical tips for giving statements")
numbered([
    "Send statements by <b>January 31</b>. It is not a legal deadline, but givers need them for tax "
    "season, and it is the deadline everyone expects.",
    "Reconcile total contributions in the giving database to total contribution income in the "
    "books before sending. The two must agree.",
    "Send quarterly statements too. They catch errors early and remind people of their giving.",
    "Never include gifts that are not deductible, such as payments for the youth trip by the "
    "participant's own family (see Chapter 8) or event tickets, without the proper disclosure.",
    "Never change the date of a gift. A check dated and mailed December 31 counts for that year; "
    "one dropped in the plate January 3 does not, whatever the giver asks.",
    "Keep giving records confidential. Limit access to the people who need it.",
])
box("Help your givers with 2026 tax changes",
    "Beginning with tax year 2026, federal law lets people who take the standard deduction "
    "deduct up to $1,000 ($2,000 for married couples filing jointly) of cash gifts to qualifying "
    "charities, including churches. Itemizers face a new floor equal to 0.5% of income. A short "
    "note on your giving statement or website encourages giving and helps members claim what "
    "they are entitled to. Confirm current rules and suggest givers consult their tax "
    "preparer.", "tip")

# =====================================================================
chapter("CHAPTER 8", "Benevolence, Missions, and Special Funds",
        "Generosity is at the heart of church life. These funds need clear policies so that "
        "giving stays deductible and helping people does not create tax problems.",
        "Ch. 8 · Special Funds")
H2("The benevolence fund")
P("A benevolence fund helps people facing hardship: rent, utilities, groceries, medical bills. "
  "To keep gifts to the fund deductible and the church protected:")
numbered([
    "<b>Adopt a written policy</b> that describes who may be helped, typical limits, who approves "
    "requests, and how help is delivered.",
    "<b>The church decides.</b> Givers may give to the benevolence fund, but they cannot direct "
    "their gift to a specific person. A gift earmarked for a named individual is a personal gift, "
    "not a deductible contribution.",
    "<b>Document need.</b> Keep a simple request form (Appendix A-4) showing the need, the "
    "decision, and who approved it.",
    "<b>Pay vendors directly</b> when possible (the landlord, utility company, or pharmacy) rather "
    "than giving cash.",
    "<b>Use a committee</b> of at least two people to approve requests, and keep records confidential.",
])
box("Benevolence for church employees",
    "Help given to a church employee, including the pastor, is generally taxable compensation and "
    "should be reported on the W-2, unless it qualifies under a narrow exception such as a "
    "qualified disaster relief payment. Have the benevolence committee, not the employee's "
    "supervisor, make these decisions, and get advice for large amounts.", "warn")
je("Example: $400 paid to a utility company on behalf of a family", [
    ("Benevolence assistance", "400.00", ""),
    ("Cash — operating account", "", "400.00"),
    ("Net assets with donor restrictions — released (benevolence)", "400.00", ""),
    ("Net assets released from restrictions — unrestricted", "", "400.00"),
])
H2("Missions giving")
bullets([
    "Gifts to the church's missions fund are deductible contributions to the church; the church "
    "then sends support to missionaries or partner ministries.",
    "Gifts \"for\" a specific missionary are deductible only if the church has full control and "
    "discretion over how the money is used and the missionary is part of a church-approved "
    "program. State this in your designated gifts policy.",
    "Special offerings collected for another charity (for example, denominational disaster "
    "relief) can be recorded as pass-through gifts payable and sent on promptly.",
])
H2("Mission trips")
P("Mission trips raise two separate questions: Can supporters deduct their gifts? Can participants "
  "deduct what they pay for their own trip?")
table([
    ["Who pays", "Generally deductible?", "Conditions"],
    ["Supporters giving toward a participant's trip", "Yes, if the church controls the funds",
     "The church must have discretion to use the money for the trip program as a whole. Do not "
     "promise refunds to givers, and do not issue receipts that describe the gift as \"for\" a "
     "specific person."],
    ["Participant paying their own way", "Often, yes", "The trip must be church-sponsored with genuine "
     "ministry duties for most of the trip, and no significant element of vacation or personal "
     "recreation."],
    ["Parents paying for their own child's trip", "Usually treated like the participant's own "
     "payment", "Payments primarily benefiting one's own family member are often treated as "
     "non-deductible; get advice before promising deductibility."],
], [2.2, 1.8, 2.8])
box("Tip: what if a participant drops out?",
    "Your trip policy should say that funds raised remain with the church's missions program "
    "and are not refunded to givers or transferred to the participant. This protects the "
    "deductibility of everyone's gifts.")
H2("Love offerings and pastor appreciation")
P("Love offerings for the pastor or a guest speaker collected through the church are "
  "<b>compensation</b>: they go through payroll (or a 1099 for a guest) and are not deductible to "
  "the givers as charitable gifts if they are earmarked for that person. Be honest with the "
  "congregation about this. Members who want to give a personal, non-deductible gift can give "
  "directly to the pastor.")

# =====================================================================
chapter("CHAPTER 9", "Internal Controls for Churches",
        "Studies of church fraud consistently find that most cases involve a trusted, long-serving "
        "person and a church with few controls. Good controls protect your people as much as your "
        "money.", "Ch. 9 · Internal Controls")
H2("The core principle: no one person handles a transaction from start to finish")
P("In a small church you may not have enough people to separate every duty, but you can almost "
  "always separate the most important ones:")
table([
    ["Duty", "Should be done by", "Should NOT also"],
    ["Counting offerings", "Rotating teams of two unrelated people", "Record individual giving or reconcile the bank"],
    ["Recording individual contributions", "Financial secretary or giving clerk", "Count the cash or make deposits"],
    ["Approving bills", "Budget-holder or ministry leader", "Sign the check for their own reimbursement"],
    ["Signing checks / approving payments", "Two authorized signers above a set limit", "Reconcile the bank account"],
    ["Reconciling bank accounts", "Treasurer or bookkeeper", "Be the only check signer"],
    ["Reviewing reconciliations and statements", "Finance committee member", "Have routine access to the checkbook"],
], [2.0, 2.4, 2.4])
H2("Twelve controls every church can adopt")
checklist([
    "Two unrelated people with the offering at all times until deposit.",
    "Pre-numbered count sheets signed by both counters.",
    "Deposits made intact, the same or next business day.",
    "Two signatures (or two approvals online) for payments above a set amount, such as $1,000.",
    "Bank statements delivered to, or viewable by, someone who does not write checks.",
    "Monthly bank reconciliations, reviewed and initialed by a second person.",
    "Receipts required for every reimbursement and credit card charge.",
    "No signing checks for your own reimbursement or payment.",
    "Church credit and debit cards in individual names, with limits, and monthly review.",
    "Never change a vendor's or employee's bank details based on an email alone; call to verify.",
    "Annual review of giving records against deposits by someone independent.",
    "Annual internal audit by a small committee (see Chapter 13).",
])
box("The pastor and the money",
    "The pastor should not be an authorized check signer if avoidable, should not have unmonitored "
    "access to giving records, and should not approve his or her own compensation, expenses, or "
    "housing allowance. Leaders, not the pastor, set and review the pastor's pay.", "warn")
box("Tip: protect against online fraud",
    "Churches are frequent targets of \"pastor impersonation\" emails and texts asking a staff "
    "member to buy gift cards or wire money urgently. Make it a written rule that no payment is "
    "ever made because of an email or text alone.")

# =====================================================================
chapter("CHAPTER 10", "Budgets, Building Funds, and Debt",
        "A budget is a ministry plan expressed in dollars. It should reflect what the church "
        "believes it is called to do this year.", "Ch. 10 · Budgets")
H2("Building the annual budget")
numbered([
    "<b>Start with giving trends,</b> not hopes. Look at the last three years and the current "
    "year to date. Budget giving slightly below the trend; surprises should be pleasant ones.",
    "<b>Fund the people first.</b> Staff compensation, benefits, and payroll taxes are usually "
    "45–60% of a church budget.",
    "<b>Add fixed costs:</b> mortgage or rent, utilities, insurance, maintenance contracts, and "
    "denominational giving.",
    "<b>Then ministries and missions.</b> Ask each ministry leader for a request tied to goals.",
    "<b>Build in a reserve contribution</b> and a line for repairs, even if small.",
    "<b>Approve it</b> by the board and, if your governing documents require, the congregation.",
])
H2("Budget seasonality")
P("Church giving is uneven: strong at Easter and in December, weaker in summer. Spread the annual "
  "budget by month based on last year's actual pattern, not in twelve equal pieces. Otherwise "
  "every July report will look like a crisis and every December report like a windfall.")
H2("Reserves")
P("Aim for an operating reserve of <b>3–6 months</b> of operating expenses held in a separate "
  "savings account and designated by the board. Build it gradually, for example by designating a "
  "percentage of any year-end surplus.")
H2("Capital campaigns and building funds")
bullets([
    "Define the project and the use of funds in writing <b>before</b> asking for gifts, and include "
    "the \"if oversubscribed or not completed\" language from Chapter 2.",
    "Keep building fund money in a separate bank account or clearly tracked fund.",
    "Report campaign progress (pledged, received, spent) to the congregation at least quarterly.",
    "On accrual books, unconditional pledges are recorded when made; on cash books, track pledges "
    "in a separate schedule.",
])
H2("Church mortgages and loans")
P("Split each loan payment between <b>interest</b> (an expense) and <b>principal</b> (a reduction "
  "of the loan liability). Use the lender's statement or an amortization schedule. If building "
  "fund gifts pay the loan, release the restriction for the amount used.")
je("Example: monthly mortgage payment of $3,000 ($1,600 interest, $1,400 principal)", [
    ("Mortgage interest", "1,600.00", ""),
    ("Mortgage / loan payable", "1,400.00", ""),
    ("Cash — operating account", "", "3,000.00"),
])
box("Watch your loan covenants",
    "Many church loans require annual financial statements, minimum cash balances, or a "
    "debt-service coverage ratio. Put the covenant requirements on your annual calendar and check "
    "them before the lender does.", "note")

# =====================================================================
chapter("CHAPTER 11", "Financial Reports for Leaders and the Congregation",
        "Transparency builds trust, and trust builds generosity. Give each audience the "
        "information it needs, in a form it can understand.", "Ch. 11 · Reports")
H2("Who gets what")
table([
    ["Audience", "What they need", "How often"],
    ["Pastor and staff", "Ministry budget vs. actual; cash position", "Monthly"],
    ["Finance committee", "Full statements, bank reconciliations, designated funds, variances", "Monthly"],
    ["Board / elders / council", "One-page summary, budget vs. actual, designated funds, key issues", "Monthly or quarterly"],
    ["Congregation", "Annual report: giving, spending by ministry area, funds, and highlights", "Annually (plus brief updates)"],
], [1.7, 3.6, 1.5])
H2("Sample report 1: General fund budget vs. actual (year to date)")
table([
    ["General fund, January–March", "Budget", "Actual", "Variance"],
    ["Tithes and offerings", "102,000", "96,400", "(5,600)"],
    ["Other income", "2,700", "2,950", "250"],
    ["<b>Total income</b>", "104,700", "99,350", "(5,350)"],
    ["Staff compensation and benefits", "67,250", "66,900", "350"],
    ["Ministries", "9,000", "7,850", "1,150"],
    ["Missions (budgeted)", "2,250", "2,250", "—"],
    ["Facilities and utilities", "14,500", "16,200", "(1,700)"],
    ["Mortgage", "9,000", "9,000", "—"],
    ["Administration", "4,250", "3,980", "270"],
    ["<b>Total expenses</b>", "106,250", "106,180", "70"],
    ["<b>Net income / (loss)</b>", "(1,550)", "(6,830)", "(5,280)"],
], [3, 1.2, 1.2, 1.2], num_cols=(1, 2, 3), total_rows=(3, 10, 11))
P("Positive variances are favorable; numbers in parentheses are unfavorable. Add a two- or "
  "three-sentence explanation: <i>\"Giving is 5.5% below budget, typical for a late Easter. "
  "Facilities are over budget because of a $1,900 furnace repair. We expect giving to recover in "
  "April.\"</i>", "small")
H2("Sample report 2: Designated funds")
P("Present the designated-funds tracker from Chapter 2 with every board report. It shows the "
  "congregation that designated gifts are being used as promised.")
H2("Sample report 3: Annual statement of activities")
table([
    ["Grace Community Church — year ended December 31", "Without donor restrictions",
     "With donor restrictions", "Total"],
    ["Tithes and offerings", "412,000", "—", "412,000"],
    ["Designated gifts (building, missions, benevolence)", "—", "69,500", "69,500"],
    ["Facility use fees", "9,600", "—", "9,600"],
    ["Interest", "1,400", "—", "1,400"],
    ["Net assets released from restrictions", "38,000", "(38,000)", "—"],
    ["<b>Total revenue and support</b>", "461,000", "31,500", "492,500"],
    ["Salaries, housing, and benefits", "269,000", "—", "269,000"],
    ["Missions and benevolence", "31,000", "—", "31,000"],
    ["Ministries (children, youth, worship, adults)", "36,000", "—", "36,000"],
    ["Facilities and utilities", "58,000", "—", "58,000"],
    ["Mortgage interest", "19,000", "—", "19,000"],
    ["Depreciation", "22,000", "—", "22,000"],
    ["Administration and office", "17,000", "—", "17,000"],
    ["<b>Total expenses</b>", "452,000", "—", "452,000"],
    ["<b>Change in net assets</b>", "9,000", "31,500", "40,500"],
], [3.2, 1.3, 1.3, 1], num_cols=(1, 2, 3), total_rows=(6, 14, 15))
H2("The annual report to the congregation")
bullets([
    "Lead with ministry: what the church's giving accomplished (people served, missions "
    "supported, lives changed).",
    "Show a simple pie chart of where each dollar went.",
    "Summarize total giving, total spending, designated fund balances, and debt.",
    "Thank givers and volunteers by group, never by amount.",
    "Never publish individual giving or salaries of individual staff unless your governing "
    "documents require it; show staff costs as a total.",
])

# =====================================================================
chapter("CHAPTER 12", "Taxes and Compliance Churches Still Face",
        "Tax-exempt does not mean tax-free in every respect. Here are the rules that still apply "
        "to churches.", "Ch. 12 · Compliance")
H2("Unrelated business income (UBI)")
P("Income from a trade or business that is regularly carried on and not substantially related to "
  "the church's religious purpose can be taxable. If gross unrelated business income is "
  "<b>$1,000 or more</b>, the church must file Form 990-T, due the 15th day of the 5th month after "
  "year-end (May 15 for calendar-year churches).")
table([
    ["Activity", "Usually unrelated business income?"],
    ["Renting a cell tower site on church property", "Generally no if it is a passive rental of real property (but debt-financed property can change this)"],
    ["Operating a commercial coffee shop open to the public", "Often yes"],
    ["Selling advertising in the church directory or bulletin", "Often yes"],
    ["Bookstore selling Bibles and religious materials", "Usually no"],
    ["Facility rental for weddings or community groups", "Usually no, unless services such as catering are provided"],
    ["Activities run substantially by volunteers", "Generally no (volunteer exception)"],
], [3.2, 3.6])
H2("Political activity")
P("Churches, like all 501(c)(3) organizations, may not participate in political campaigns on "
  "behalf of or in opposition to candidates for public office, and may not let lobbying become a "
  "substantial part of their activities. Churches cannot use the 501(h) lobbying election "
  "available to other charities. Nonpartisan voter registration, candidate forums open to all "
  "candidates, and teaching on moral issues are generally permitted.")
box("An area in flux",
    "In 2025, the IRS stated in a court filing that it would not treat a house of worship's "
    "communications to its congregation, through its usual channels and in connection with "
    "religious services, on matters of faith concerning electoral politics as violating the "
    "campaign prohibition. The scope and permanence of that position may change. Do not spend "
    "church money on campaigns, endorse candidates in paid advertising, or give church resources "
    "to campaigns, and consult legal counsel before any election-related activity.", "warn")
H2("Other taxes and filings")
table([
    ["Item", "What to know"],
    ["Payroll taxes", "Forms 941 quarterly, W-2/W-3 annually (Chapter 6). Penalties for unpaid payroll "
     "taxes can fall personally on the people responsible."],
    ["Information returns", "Form 1099-NEC for contractors; Form 1098-C for donated vehicles; Form 8282 "
     "when selling appraised donated property."],
    ["Property tax", "Most states exempt church-owned property used for religious purposes, but many "
     "require an application or periodic renewal. Parsonages and rented property may be treated differently."],
    ["Sales tax", "Varies by state: some exempt church purchases, some do not, and sales by the church "
     "(bookstore, events) may be taxable. Check your state."],
    ["State registrations", "Most states exempt churches from charitable solicitation registration, "
     "but corporate annual reports to the Secretary of State are still required for incorporated churches."],
    ["Excess benefit / private benefit", "Church assets may not unduly benefit insiders. Compensation "
     "for the pastor and family members should be reasonable, set by independent leaders, and documented."],
], [1.8, 5])
H2("If the IRS contacts your church")
P("Section 7611 of the tax code gives churches extra procedural protections: a church tax inquiry "
  "may begin only if a high-level Treasury official reasonably believes, based on written facts, "
  "that the church may not be exempt or may owe tax, and the church must receive written notice. "
  "These protections do not apply to routine matters such as payroll tax questions or "
  "information returns. Contact a qualified attorney or CPA promptly if you receive a letter.")

# =====================================================================
chapter("CHAPTER 13", "Monthly Close, Annual Calendar, and Audits",
        "Routines turn good intentions into reliable books. A monthly close and an annual "
        "calendar keep the church compliant without last-minute panic.", "Ch. 13 · Close & Calendar")
H2("Month-end close checklist")
P("Aim to close each month within 10–15 business days so leaders see current information.")
checklist([
    "Record all deposits and match them to signed count sheets and online giving reports.",
    "Confirm the giving database total equals contribution income in the books.",
    "Enter and pay all bills; record payroll and payroll tax deposits.",
    "Reconcile every bank, savings, credit card, and loan account.",
    "Review the online giving platform: gifts, fees, and payouts.",
    "Code all expenses to the right ministry and fund; record releases from restriction.",
    "Update the designated-funds tracker and confirm cash covers restricted balances.",
    "Record mortgage payments split between interest and principal.",
    "Review unusual items and large variances; write short explanations.",
    "Prepare the budget-vs-actual, designated funds, and cash reports.",
    "Have a second person review the bank reconciliations and initial them.",
    "Send the finance packet to the finance committee and file supporting documents.",
])
H2("Annual compliance calendar (calendar-year church)")
table([
    ["When", "Task"],
    ["January 15", "Minister's Q4 estimated tax payment (if not using voluntary withholding)"],
    ["January 31", "Giving statements to givers; W-2s and 1099-NECs to recipients and the IRS/SSA; "
     "Form 941 for Q4"],
    ["January–February", "Annual congregational meeting and report (many churches); confirm housing "
     "allowance resolution is in the minutes"],
    ["April 15", "Minister's personal return and Q1 estimated tax"],
    ["April 30", "Form 941 for Q1"],
    ["May 15", "Form 990-T if gross unrelated business income was $1,000 or more"],
    ["June 15", "Minister's Q2 estimated tax"],
    ["July 31", "Form 941 for Q2"],
    ["September 15", "Minister's Q3 estimated tax"],
    ["September–October", "Budget requests from ministries; insurance review"],
    ["October 31", "Form 941 for Q3"],
    ["November–December", "Approve next year's budget and compensation; <b>adopt housing allowance "
     "resolution before January 1</b>; communicate year-end giving deadlines"],
    ["Annually (dates vary)", "Property tax exemption renewals; state corporate report; conflict-of-interest "
     "disclosures; loan covenant reporting; denominational reports; internal audit"],
], [1.7, 5.1])
H2("Audits, reviews, and the internal audit committee")
P("Few small churches need a full audit by a CPA, which can be expensive. Consider which level "
  "fits your size and your lenders' or denomination's requirements:")
table([
    ["Option", "What it is", "Best for"],
    ["Internal audit committee", "Two or three members, independent of the finance staff, review records "
     "using a checklist", "Every church, every year"],
    ["Agreed-upon procedures", "A CPA tests specific areas you choose (e.g., offering counts, payroll)",
     "Smaller churches wanting outside assurance at a lower cost"],
    ["Review", "A CPA provides limited assurance on the financial statements", "Mid-sized churches; some lenders"],
    ["Audit", "A CPA provides reasonable assurance and tests controls", "Larger churches; lender or "
     "denominational requirement"],
], [1.7, 3.3, 1.8])
H3("Internal audit committee checklist")
checklist([
    "Pick two months at random; trace count sheets to bank deposits and giving records.",
    "Confirm bank reconciliations were done monthly and reviewed by a second person.",
    "Test 10 disbursements for approval, receipts, and correct coding.",
    "Confirm the housing allowance resolution was adopted before the year began and matches payroll.",
    "Confirm W-2s, 1099s, and Forms 941 were filed on time.",
    "Compare designated fund balances to the tracker and to available cash.",
    "Review credit card statements for personal or unsupported charges.",
    "Report findings and recommendations in writing to the board.",
])
box("Let a pro handle the close",
    "If the monthly close keeps slipping or the books have fallen behind, %s offers ongoing "
    "bookkeeping, catch-up and cleanup, and monthly reports you can hand straight to your "
    "leaders. Learn more at %s." % (FB, FB_LINK), "brand")

# =====================================================================
chapter("APPENDIX A", "Templates and Forms", "Copy and adapt these for use within your church.",
        "Appendix A · Templates")
H2("A-1. Offering count sheet")
blank = "________"
table([
    ["Date: ____________   Service: ____________", "Count", "Amount"],
    ["Currency: $100 / $50 / $20", blank, blank],
    ["Currency: $10 / $5 / $1", blank, blank],
    ["Coins", "", blank],
    ["<b>Total cash</b>", "", "<b>" + blank + "</b>"],
    ["Checks (attach list or adding-machine tape)", blank, blank],
    ["<b>Total deposit</b>", "", "<b>" + blank + "</b>"],
    ["By fund: General ________  Building ________  Missions ________  Benevolence ________  Other ________", "", ""],
    ["Counter 1 (print and sign): ____________________   Counter 2: ____________________", "", ""],
    ["Deposit bag number: ____________   Deposited by / date: ____________________", "", ""],
], [4.6, 1, 1.2], num_cols=(1, 2), total_rows=(4, 6), zebra=False)
story.append(CondPageBreak(4 * inch))
H2("A-2. Housing allowance resolution")
res = [
    "<b>Resolution of the [Board / Session / Council] of [Church name]</b>",
    "WHEREAS, Section 107 of the Internal Revenue Code permits a minister of the gospel to exclude "
    "from gross income a housing allowance designated in advance by the employing church; and",
    "WHEREAS, [Minister's name] is a minister of the gospel performing ministerial services for "
    "[Church name];",
    "BE IT RESOLVED that, of the total compensation paid to [Minister's name] for calendar year "
    "[year], $[amount] is hereby designated as a housing allowance, to be paid in [monthly / "
    "biweekly] installments; and",
    "BE IT FURTHER RESOLVED that this designation shall continue for subsequent years until "
    "modified by a later resolution; and that the minister is responsible for determining the "
    "amount excludable under Section 107 and for reporting any excess as income.",
    "Adopted on [date, before the start of the year], as recorded in the minutes.",
    "Signed: ______________________  [Title]        Attest: ______________________  [Secretary]",
]
res_p = [Paragraph(a, S["boxbody"]) for a in res]
t = Table([[res_p]], colWidths=[doc.width])
t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, GRID), ("LEFTPADDING", (0, 0), (-1, -1), 16),
                       ("RIGHTPADDING", (0, 0), (-1, -1), 16), ("TOPPADDING", (0, 0), (-1, -1), 12),
                       ("BOTTOMPADDING", (0, 0), (-1, -1), 10)]))
story.append(t)
SP(10)
story.append(CondPageBreak(4 * inch))
H2("A-3. Annual giving statement")
gs = [
    "[Church letterhead]",
    "[Date]",
    "Dear [Giver name],",
    "Thank you for your faithful generosity to [Church name] during [year]. Your gifts made "
    "possible [one or two sentences about ministry impact].",
    "Our records show the following contributions received from you between January 1 and "
    "December 31, [year]: [list of gifts by date and fund, or total by fund, with non-cash gifts "
    "described but not valued]. <b>Total cash contributions: $[amount].</b>",
    "No goods or services were provided in exchange for these contributions other than "
    "intangible religious benefits. [If applicable: except as follows: (event), estimated value "
    "$(value).]",
    "[Church name] is a church described in Section 501(c)(3) of the Internal Revenue Code. "
    "Please keep this statement for your tax records, and contact [name, phone/email] if you "
    "have any questions.",
    "With gratitude,",
    "[Name], [Treasurer / Financial Secretary]",
]
gs_p = [Paragraph(a, S["boxbody"]) for a in gs]
t = Table([[gs_p]], colWidths=[doc.width])
t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, GRID), ("LEFTPADDING", (0, 0), (-1, -1), 16),
                       ("RIGHTPADDING", (0, 0), (-1, -1), 16), ("TOPPADDING", (0, 0), (-1, -1), 12),
                       ("BOTTOMPADDING", (0, 0), (-1, -1), 10)]))
story.append(t)
SP(10)
story.append(CondPageBreak(4 * inch))
H2("A-4. Benevolence request and approval form")
table([
    ["Request", ""],
    ["Date received / received by", "_______________________________"],
    ["Name and contact (kept confidential)", "_______________________________"],
    ["Need described (rent, utilities, food, medical, other)", "_______________________________"],
    ["Amount requested / payee (landlord, utility, etc.)", "_______________________________"],
    ["Other help sought or received", "_______________________________"],
    ["<b>Decision</b>", ""],
    ["Approved / declined / referred", "_______________________________"],
    ["Amount approved and paid to", "_______________________________"],
    ["Approved by (two signatures)", "_______________   _______________"],
    ["Check number / payment date", "_______________________________"],
], [3.2, 3.6], bold_rows=(6,), zebra=False)
H2("A-5. Bank reconciliation worksheet")
blank = "_______________"
table([
    ["Bank reconciliation — Account: ____________   Month ending: ____________", "Amount"],
    ["Balance per bank statement", blank],
    ["Add: deposits in transit (list)", blank],
    ["Less: outstanding checks (list)", "(" + blank + ")"],
    ["<b>Adjusted bank balance</b>", "<b>" + blank + "</b>"],
    ["Balance per general ledger", blank],
    ["Add: interest earned not yet recorded", blank],
    ["Less: bank or platform fees not yet recorded", "(" + blank + ")"],
    ["<b>Adjusted book balance</b>", "<b>" + blank + "</b>"],
    ["Difference (must be zero)", blank],
    ["Prepared by / date: __________________   Reviewed by / date: __________________", ""],
], [5, 1.8], num_cols=(1,), total_rows=(4, 8), zebra=False)
story.append(CondPageBreak(4 * inch))
H2("A-6. Financial policies starter list")
P("Board-approved written policies every church should have:")
checklist([
    "Offering counting and deposit procedures",
    "Designated gifts policy (including redirection of excess funds)",
    "Benevolence policy",
    "Mission trip fundraising policy",
    "Accountable reimbursement plan",
    "Housing allowance resolution (adopted annually before the year begins)",
    "Signing authority and approval limits",
    "Credit card use",
    "Gift acceptance (especially non-cash gifts, real estate, and vehicles)",
    "Operating reserve",
    "Conflict of interest and compensation-setting process",
    "Document retention and destruction",
    "Capitalization threshold (e.g., items over $2,500 are recorded as fixed assets)",
])

# =====================================================================
chapter("APPENDIX B", "Quick-Reference Cheat Sheet", None, "Appendix B · Cheat Sheet")
table([
    ["Topic", "Rule of thumb"],
    ["Exemption", "Churches are automatically exempt; Form 1023 optional; no Form 990"],
    ["Net asset classes", "Without donor restrictions, and with donor restrictions"],
    ["Board-designated funds", "Unrestricted (leaders can undo the designation)"],
    ["Designated offerings", "Restricted; honor the giver's purpose and release when spent"],
    ["Offering count", "Two unrelated people; signed count sheet; deposit same or next day"],
    ["Online giving", "Record gross gifts; record fees as an expense"],
    ["Minister income tax", "Employee (W-2); withholding voluntary"],
    ["Minister Social Security", "Self-employed (SECA); church withholds no FICA; W-2 boxes 3–6 blank"],
    ["Housing allowance", "Designate in advance in writing; exclusion = lowest of designated, actual, fair rental value"],
    ["Housing allowance and SE tax", "Not excluded from self-employment tax"],
    ["Accountable plan", "Receipts within 60 days; return excess; then reimbursements are tax-free"],
    ["Love offerings via church", "Taxable compensation"],
    ["Non-minister staff", "Normal payroll: FICA, Form 941, W-2; churches exempt from FUTA"],
    ["1099-NEC threshold", "$2,000 for payments made in 2026 ($600 through 2025); inflation-adjusted after 2026"],
    ["Written acknowledgment", "Any single gift of $250+; include \"intangible religious benefits\" sentence"],
    ["Quid pro quo disclosure", "Payment over $75 with goods or services received"],
    ["Non-cash gifts", "Describe, never value; sign Form 8283 Section B for items over $5,000"],
    ["Vehicles", "Form 1098-C within 30 days if claimed value over $500"],
    ["Benevolence", "Church controls; no gifts earmarked for specific people; document need"],
    ["Form 990-T", "Gross unrelated business income of $1,000+; due May 15 (calendar year)"],
    ["Non-itemizer deduction (2026+)", "Up to $1,000 single / $2,000 joint for cash gifts"],
    ["Operating reserve target", "3–6 months of operating expenses"],
    ["Close cadence", "Reconcile and close monthly within 10–15 business days"],
], [2.2, 4.6])

# =====================================================================
chapter("APPENDIX C", "Glossary", None, "Appendix C · Glossary")
gloss = [
    ("Accountable plan", "A written reimbursement arrangement requiring business purpose, timely substantiation, and return of excess; reimbursements under it are not taxable."),
    ("Accrual basis", "Recording income when earned or promised and expenses when incurred, regardless of when cash changes hands."),
    ("Benevolence fund", "A fund used to help people in need, with recipients chosen at the church's discretion."),
    ("Board-designated funds", "Unrestricted money leaders have set aside for a purpose; leaders may reverse the designation."),
    ("Cash basis", "Recording income when received and expenses when paid."),
    ("Chart of accounts", "The organized list of every account used to record transactions."),
    ("Church tax inquiry", "An IRS inquiry into a church's exempt status or tax liability, subject to the procedures of IRC §7611."),
    ("Designated gift", "A gift the giver has limited to a specific purpose, such as missions or the building fund."),
    ("Dual tax status", "A minister's treatment as an employee for income tax and as self-employed for Social Security and Medicare."),
    ("Fair rental value", "What a home, furnished, plus utilities would rent for; one of the three limits on the housing allowance exclusion."),
    ("FICA", "Social Security and Medicare taxes withheld from employees and matched by employers; not applied to ministers' ministerial earnings."),
    ("Form 4361", "A minister's application for exemption from self-employment tax on religious grounds."),
    ("Form 8274", "A church's election to be exempt from employer FICA on religious grounds; its non-minister employees then pay SECA."),
    ("Housing allowance", "The part of a minister's pay designated in advance for housing, excludable from income tax within limits (IRC §107)."),
    ("Integrated auxiliary", "An organization closely affiliated with a church (such as a men's or women's ministry) that shares the church's filing exemptions."),
    ("Intangible religious benefit", "A religious benefit not usually sold commercially, such as worship; it does not reduce the deductible amount of a gift."),
    ("Love offering", "A special offering for a person, such as the pastor or a guest; taxable compensation when paid through the church."),
    ("Minister of the gospel", "For tax purposes, an ordained, commissioned, or licensed person performing ministerial services."),
    ("Net assets", "Total assets minus total liabilities; the church equivalent of equity."),
    ("Net assets released from restrictions", "The reclassification recorded when designated money is spent for its purpose."),
    ("Parsonage", "A home owned by the church and provided to the minister."),
    ("Pass-through gift", "Money collected on behalf of another organization and forwarded to it."),
    ("Quid pro quo contribution", "A payment that is partly a gift and partly a purchase of goods or services."),
    ("SECA", "Self-Employment Contributions Act tax: Social Security and Medicare paid by self-employed people, including ministers, on Schedule SE."),
    ("Statement of Activities", "The church income statement, showing income, expenses, and change in net assets."),
    ("Statement of Financial Position", "The church balance sheet."),
    ("UBI", "Unrelated business income: income from a regular business not substantially related to the church's religious purpose."),
]
table([["Term", "Definition"]] + [["<b>%s</b>" % a, b] for a, b in gloss], [1.9, 4.9])

# =====================================================================
chapter("", "Put This Handbook to Work",
        "Two ways to turn what you've learned into books you can trust: the right software, "
        "or a bookkeeper who does it for you.", "Get Expert Help")


def promo_card(kicker, name, url_link, pitch, points, cta, accent):
    head_st = ParagraphStyle("pk", parent=S["kicker"], textColor=accent)
    name_st = ParagraphStyle("pn", parent=S["h2"], spaceBefore=0, spaceAfter=4, fontSize=20,
                             leading=24)
    inner = [Paragraph(kicker, head_st), Paragraph(name, name_st),
             Paragraph(pitch, S["boxbody"]), Spacer(1, 2)]
    for pt in points:
        inner.append(Paragraph(pt, ParagraphStyle("pp", parent=S["boxbody"], leftIndent=14,
                                                  bulletIndent=2), bulletText="•"))
    inner.append(Spacer(1, 6))
    btn = Table([[Paragraph(cta, ParagraphStyle("cta", parent=S["cellh"], fontSize=11,
                                                alignment=TA_CENTER))]],
                colWidths=[3.2 * inch])
    btn.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), accent),
                             ("TOPPADDING", (0, 0), (-1, -1), 7),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    btn.hAlign = "LEFT"
    inner.append(btn)
    t = Table([[inner]], colWidths=[doc.width])
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.8, GRID),
        ("LINEABOVE", (0, 0), (-1, 0), 5, accent),
        ("BACKGROUND", (0, 0), (-1, -1), colors.white),
        ("LEFTPADDING", (0, 0), (-1, -1), 18), ("RIGHTPADDING", (0, 0), (-1, -1), 18),
        ("TOPPADDING", (0, 0), (-1, -1), 14), ("BOTTOMPADDING", (0, 0), (-1, -1), 16),
    ]))
    story.append(KeepTogether([t, Spacer(1, 16)]))


promo_card(
    "DO IT YOURSELF, WITH THE RIGHT TOOL", "MissionLedger", ML_LINK,
    "Nonprofit accounting software from the author of this handbook, built so the practices "
    "in these pages become part of your everyday routine.",
    ["Made for mission-driven organizations, not adapted from small-business software",
     "Supports the habits this guide teaches: tracking designated funds, coding income and "
     "expenses consistently, and clear reports for your leaders",
     "Helps you stay organized for year-end giving statements and reviews"],
    '<a href="%s" color="white">Visit missionledger.fund →</a>' % ML_URL, TEAL)
promo_card(
    "LET A PRO HANDLE IT", "Frontline Bookkeeping Solutions", FB_LINK,
    "Done-for-you bookkeeping from the author of this handbook. If you would rather spend your "
    "time on ministry than on reconciliations, hand the books to us.",
    ["Ongoing monthly bookkeeping and reconciliations",
     "Catch-up and cleanup for books that have fallen behind",
     "Clear monthly reports you can hand straight to your board or finance committee"],
    '<a href="%s" color="white">Visit frontlinebookkeeping.com →</a>' % FB_URL, NAVY)
P("Not sure which fits? Start with MissionLedger if you have a treasurer or administrator to keep "
  "the books, or Frontline Bookkeeping Solutions if you don't.", "small")

# closing page
story.append(NextPageTemplate("plain"))
story.append(PageBreak())
SP(180)
P("Thank you for serving.", "h1plain")
P("Faithful bookkeeping is a form of stewardship. Every count sheet, reconciliation, and giving "
  "statement honors the people who give and protects the people who serve. Keep the books clean, "
  "keep your leaders informed, and keep the mission at the center of every number.", "lede")
SP(10)
P("<b>Next steps</b>", "body")
numbered([
    "Adopt the offering count procedure (Chapter 4) and the count sheet (Appendix A-1) this Sunday.",
    "Check that this year's housing allowance resolution is in the minutes (Chapter 5).",
    "Build your designated-funds tracker and reconcile it to the books (Chapter 2).",
    "Put the annual compliance calendar (Chapter 13) on the treasurer's and pastor's calendars.",
    "Want help? Try %s or %s." % (ML_LINK, FB_LINK),
])

doc.multiBuild(story)
print("Wrote", OUT)
