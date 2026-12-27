"""Build the free "Nonprofit Accounting Cheat Sheet" PDF (2 pages).

Run: python3 build_cheatsheet.py  ->  Nonprofit-Accounting-Cheat-Sheet.pdf next to this file.
"""
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, KeepTogether)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Nonprofit-Accounting-Cheat-Sheet.pdf")
FULL_URL = "https://techlabber4.gumroad.com/l/nfujtp/LAUNCH20"
FB_URL = "https://frontlinebookkeeping.com"

F = "/usr/share/fonts/truetype/crosextra/"
pdfmetrics.registerFont(TTFont("Body", F + "Carlito-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Body-Bold", F + "Carlito-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Body-Italic", F + "Carlito-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Head", F + "Caladea-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sym", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold", italic="Body-Italic",
                              boldItalic="Body-Bold")

NAVY = colors.HexColor("#1F3A5F")
TEAL = colors.HexColor("#2A9D8F")
TEAL_LT = colors.HexColor("#E6F4F2")
GOLD = colors.HexColor("#E9A23B")
GRID = colors.HexColor("#D5DBE3")
ROW = colors.HexColor("#F4F6F9")
INK = colors.HexColor("#1E2329")
GRAY = colors.HexColor("#5B6573")

cell = ParagraphStyle("cell", fontName="Body", fontSize=9.2, leading=11.4, textColor=INK)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Body-Bold")
cellh = ParagraphStyle("cellh", parent=cell, fontName="Body-Bold", textColor=colors.white)
h2 = ParagraphStyle("h2", fontName="Head", fontSize=13.5, leading=16, textColor=NAVY,
                    spaceBefore=8, spaceAfter=5)
body = ParagraphStyle("body", fontName="Body", fontSize=9.6, leading=12.6, textColor=INK,
                      spaceAfter=4)
chk = ParagraphStyle("chk", parent=body, leftIndent=14, bulletIndent=0, bulletFontName="Sym",
                     bulletFontSize=9, spaceAfter=2)
small = ParagraphStyle("small", parent=body, fontSize=7.8, leading=9.6, textColor=GRAY)


def header(c, doc):
    W, H = letter
    c.saveState()
    c.setFillColor(NAVY)
    c.rect(0, H - 1.05 * inch, W, 1.05 * inch, stroke=0, fill=1)
    c.setFillColor(TEAL)
    c.rect(0, H - 1.11 * inch, W, 0.06 * inch, stroke=0, fill=1)
    c.setFillColor(colors.HexColor("#A8C6E5"))
    c.setFont("Body-Bold", 8.5)
    c.drawString(0.6 * inch, H - 0.38 * inch, "FREE QUICK REFERENCE  \u2022  2026 EDITION")
    c.setFillColor(colors.white)
    c.setFont("Head", 22)
    c.drawString(0.6 * inch, H - 0.78 * inch, "Nonprofit Accounting Cheat Sheet")
    c.setFont("Body", 9)
    c.setFillColor(colors.HexColor("#DCE7F3"))
    c.drawRightString(W - 0.6 * inch, H - 0.78 * inch, "By Dr. Mancil Carroll  \u2022  page %d of 2" % doc.page)
    # footer
    c.setFillColor(GRAY)
    c.setFont("Body", 7.5)
    c.drawString(0.6 * inch, 0.4 * inch,
                 "\u00a9 2026 Dr. Mancil Carroll. Educational only; not legal or tax advice. "
                 "Confirm current rules with the IRS or a CPA.")
    c.restoreState()


def tbl(rows, widths, total_w):
    data = [[Paragraph(v, cellh if i == 0 else (cellb if j == 0 else cell)) for j, v in enumerate(r)]
            for i, r in enumerate(rows)]
    s = sum(widths)
    t = Table(data, colWidths=[w * total_w / s for w in widths], repeatRows=1)
    st = [("BACKGROUND", (0, 0), (-1, 0), NAVY), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LINEBELOW", (0, 0), (-1, -1), 0.4, GRID),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
          ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    for i in range(2, len(rows), 2):
        st.append(("BACKGROUND", (0, i), (-1, i), ROW))
    t.setStyle(TableStyle(st))
    return t


doc = BaseDocTemplate(OUT, pagesize=letter, leftMargin=0.6 * inch, rightMargin=0.6 * inch,
                      topMargin=1.3 * inch, bottomMargin=0.65 * inch,
                      title="Nonprofit Accounting Cheat Sheet", author="Dr. Mancil Carroll",
                      subject="Free nonprofit accounting quick reference")
W = doc.width
doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(doc.leftMargin, doc.bottomMargin, W,
                                                        doc.height, id="f")], onPage=header)])
story = []

# ---------------- Page 1 ----------------
story.append(Paragraph("Core rules at a glance", h2))
story.append(tbl([
    ["Topic", "Rule of thumb"],
    ["Net asset classes", "Two: <b>without</b> donor restrictions and <b>with</b> donor restrictions"],
    ["Board-designated funds", "Still <i>without</i> donor restrictions (the board can undo it)"],
    ["Restriction met", "Reclassify via \u201cnet assets released from restrictions\u201d"],
    ["Contribution vs. exchange", "Did the payer get commensurate value? Yes = exchange (ASC 606)"],
    ["Conditional gift", "Barrier + right of return/release: don't record revenue until the barrier is met"],
    ["Unconditional pledge", "Record revenue and a receivable now; future years are time-restricted"],
    ["In-kind gifts", "Separate line item; services only if specialized or they create an asset"],
    ["General volunteer time", "Not recorded as revenue (track hours for reports)"],
    ["Processing fees", "Record the full gift as revenue and the fee as an expense; never net them"],
    ["Functional expenses", "Program, management &amp; general, fundraising"],
    ["Shared costs", "Allocate with a documented method: time, square footage, or headcount"],
], [1.6, 4.6], W))

story.append(Paragraph("IRS essentials", h2))
story.append(tbl([
    ["Item", "Threshold or deadline"],
    ["Written donor receipt", "Any single gift of <b>$250+</b>"],
    ["Quid pro quo disclosure", "Payment over <b>$75</b> where the donor gets goods or services"],
    ["Form 990-N", "Gross receipts normally <b>$50,000 or less</b>"],
    ["Form 990-EZ", "Gross receipts under $200,000 <b>and</b> total assets under $500,000"],
    ["Form 990 due", "15th day of the 5th month after year-end (May 15 for calendar years); +6 months with Form 8868"],
    ["Automatic revocation", "Three consecutive years of not filing"],
    ["Form 990-T", "Gross unrelated business income of <b>$1,000+</b>"],
    ["Single Audit", "<b>$1,000,000+</b> in federal award spending (fiscal years beginning on/after 10/1/2024)"],
    ["Public support test", "Generally 33\u2153% public support over five years"],
], [1.6, 4.6], W))

story.append(Paragraph("Health check ratios", h2))
story.append(tbl([
    ["Ratio", "Formula", "Watch for"],
    ["Months of cash", "Unrestricted cash \u00f7 average monthly expenses", "Target 3\u20136 months"],
    ["Program ratio", "Program expenses \u00f7 total expenses", "Report honestly; overhead is real"],
    ["Current ratio", "Current assets \u00f7 current liabilities", "Aim above 1.5"],
    ["Revenue concentration", "Largest source \u00f7 total revenue", "Risky above ~25%"],
], [1.5, 2.9, 1.8], W))

story.append(PageBreak())

# ---------------- Page 2 ----------------
story.append(Paragraph("Month-end close in 12 steps", h2))
steps = [
    "Record all deposits and match online-giving payouts to bank deposits.",
    "Enter all bills; accrue significant unbilled expenses.",
    "Record payroll and tie liabilities to the payroll provider's reports.",
    "Code credit card charges and collect missing receipts.",
    "Reconcile every bank, savings, and credit card account.",
    "Reconcile donor database totals to contribution revenue.",
    "Reconcile grants and pledges receivable to the detail schedule.",
    "Reconcile the restricted-funds tracker to net assets with donor restrictions.",
    "Post releases from restriction, depreciation, and deferred revenue.",
    "Check that every expense has a function tag and grant code.",
    "Prepare statements, budget vs. actual, and a cash forecast.",
    "Lock the period and send the package to the director and treasurer.",
]
half = (len(steps) + 1) // 2
col = lambda items: [Paragraph(s, chk, bulletText="\u2610") for s in items]
two = Table([[col(steps[:half]), col(steps[half:])]], colWidths=[W / 2, W / 2])
two.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                         ("RIGHTPADDING", (0, 0), (-1, -1), 10)]))
story.append(two)

story.append(Paragraph("Annual calendar (calendar-year organizations)", h2))
story.append(tbl([
    ["When", "Task"],
    ["January", "Donor giving statements; W-2s and 1099-NECs due January 31"],
    ["Quarterly", "Form 941 payroll returns: April 30, July 31, October 31, January 31"],
    ["May 15", "Form 990 / 990-EZ / 990-N and 990-T due (or extend with Form 8868)"],
    ["Spring", "Board reviews the 990 and audit; annual conflict-of-interest disclosures"],
    ["Fall", "Draft next year's budget; review insurance"],
    ["November 15", "Extended Form 990 deadline"],
    ["December", "Board adopts the budget; year-end giving campaign"],
], [1.3, 4.9], W))

story.append(Paragraph("Top 5 mistakes to avoid", h2))
for m in [
    "Putting board-designated reserves in the <i>restricted</i> column.",
    "Spending restricted grant money on general operating costs.",
    "Netting credit card fees against donations instead of recording them separately.",
    "Creating separate expense accounts per program instead of using class/function tags.",
    "Letting one person approve, pay, and reconcile without board review.",
]:
    story.append(Paragraph(m, ParagraphStyle("m", parent=body, leftIndent=14, bulletIndent=2),
                           bulletText="\u2022"))

cta_title = ParagraphStyle("ct", fontName="Head", fontSize=14, leading=17, textColor=colors.white)
cta_body = ParagraphStyle("cb", parent=body, textColor=colors.HexColor("#DCE7F3"), fontSize=9.8,
                          leading=13)
cta_link = ParagraphStyle("cl", parent=body, textColor=colors.white, fontName="Body-Bold",
                          fontSize=10.5)
cta = Table([[[
    Paragraph("Want the full playbook?", cta_title),
    Spacer(1, 4),
    Paragraph("<b>The Nonprofit Accounting Handbook</b> turns this cheat sheet into 42 pages of "
              "plain-English guidance: sample journal entries, fully worked financial statements, "
              "grant and Form 990 rules, plus templates for budgets, gift receipts, and bank "
              "reconciliations.", cta_body),
    Spacer(1, 4),
    Paragraph('Use code <font color="#E9A23B"><b>LAUNCH20</b></font> for 20%% off: '
              '<a href="%s" color="white"><u>techlabber4.gumroad.com/l/nfujtp</u></a>' % FULL_URL,
              cta_link),
    Spacer(1, 2),
    Paragraph('Rather hand off the books? <a href="%s" color="#A8C6E5"><u>Frontline Bookkeeping '
              'Solutions</u></a> can help.' % FB_URL, cta_body),
]]], colWidths=[W])
cta.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY),
                         ("LINEABOVE", (0, 0), (-1, 0), 4, GOLD),
                         ("LEFTPADDING", (0, 0), (-1, -1), 16), ("RIGHTPADDING", (0, 0), (-1, -1), 16),
                         ("TOPPADDING", (0, 0), (-1, -1), 12), ("BOTTOMPADDING", (0, 0), (-1, -1), 12)]))
story.append(Spacer(1, 10))
story.append(KeepTogether([cta]))

doc.build(story)
print("Wrote", OUT)
