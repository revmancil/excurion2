"""Build the free "Church Accounting Cheat Sheet" PDF (2 pages).

Run: python3 build_cheatsheet.py  ->  Church-Accounting-Cheat-Sheet.pdf next to this file.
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
OUT = os.path.join(HERE, "Church-Accounting-Cheat-Sheet.pdf")
FULL_URL = "https://techlabber4.gumroad.com/l/mvree/CHURCH20"
FB_URL = "https://frontlinebookkeeping.com"

F = "/usr/share/fonts/truetype/crosextra/"
pdfmetrics.registerFont(TTFont("Body", F + "Carlito-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Body-Bold", F + "Carlito-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Body-Italic", F + "Carlito-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Head", F + "Caladea-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sym", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold", italic="Body-Italic",
                              boldItalic="Body-Bold")

NAVY = colors.HexColor("#3A2A55")  # plum, matching the church handbook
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
    c.setFillColor(colors.HexColor("#C4B4E5"))
    c.setFont("Body-Bold", 8.5)
    c.drawString(0.6 * inch, H - 0.38 * inch, "FREE QUICK REFERENCE  \u2022  2026 EDITION")
    c.setFillColor(colors.white)
    c.setFont("Head", 22)
    c.drawString(0.6 * inch, H - 0.78 * inch, "Church Accounting Cheat Sheet")
    c.setFont("Body", 9)
    c.setFillColor(colors.HexColor("#E6DEF3"))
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
                      title="Church Accounting Cheat Sheet", author="Dr. Mancil Carroll",
                      subject="Free church accounting quick reference")
W = doc.width
doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(doc.leftMargin, doc.bottomMargin, W,
                                                        doc.height, id="f")], onPage=header)])
story = []

# ---------------- Page 1 ----------------
story.append(Paragraph("Core church rules at a glance", h2))
story.append(tbl([
    ["Topic", "Rule of thumb"],
    ["Tax-exempt status", "Automatic for churches; Form 1023 optional; <b>no Form 990</b> required"],
    ["Net asset classes", "<b>Without</b> donor restrictions and <b>with</b> donor restrictions"],
    ["Designated offerings", "Restricted: building, missions, benevolence must be spent as the giver chose"],
    ["Board-designated funds", "Still unrestricted (leaders created the limit, so leaders can lift it)"],
    ["Spending a designated fund", "Record the expense, then \u201crelease\u201d the same amount from restrictions"],
    ["Cash coverage", "Total designated fund balances should always be covered by cash on hand"],
    ["Online giving", "Record the full gift as income and the platform fee as an expense"],
    ["Offering count", "Two unrelated counters, signed count sheet, deposit same or next business day"],
    ["Love offerings via church", "Taxable compensation to the recipient; not a deductible gift if earmarked"],
    ["Benevolence", "Church decides who is helped; gifts can't be earmarked for a named person"],
    ["Mission trip gifts", "Deductible only if the church controls the funds; no refunds to givers"],
], [1.6, 4.6], W))

story.append(Paragraph("Paying your pastor", h2))
story.append(tbl([
    ["Item", "Rule"],
    ["Income tax", "Minister is usually an employee (W-2); withholding is <b>voluntary</b> (Form W-4)"],
    ["Social Security / Medicare", "Self-employed (SECA). Church withholds <b>no FICA</b>; W-2 boxes 3\u20136 blank"],
    ["Housing allowance", "Must be designated <b>in advance</b> by written resolution in the minutes"],
    ["Housing exclusion limit", "Lowest of: amount designated, actual housing costs, fair rental value + utilities"],
    ["Housing and SE tax", "Housing allowance is <b>not</b> excluded from self-employment tax"],
    ["W-2 box 1", "Total pay minus housing allowance and pre-tax 403(b) contributions"],
    ["Accountable plan", "Receipts within 60 days and excess returned = tax-free reimbursements"],
    ["SECA \u201coffset\u201d", "Extra pay to help with SE tax is taxable income"],
], [1.6, 4.6], W))

story.append(Paragraph("Giving statements and IRS essentials", h2))
story.append(tbl([
    ["Item", "Threshold or deadline"],
    ["Written acknowledgment", "Any single gift of <b>$250+</b>; include: \u201cNo goods or services were provided "
     "other than intangible religious benefits\u201d"],
    ["Quid pro quo disclosure", "Payment over <b>$75</b> where the giver receives goods or services"],
    ["Non-cash gifts", "Describe the item, never value it; sign Form 8283 Section B for items over $5,000"],
    ["Donated vehicles", "Form 1098-C within 30 days if claimed value is over $500"],
    ["1099-NEC (guest speakers)", "<b>$2,000+</b> for payments made in 2026 ($600 through 2025)"],
    ["Form 990-T", "Gross unrelated business income of <b>$1,000+</b>"],
    ["Non-itemizer deduction", "From 2026: up to $1,000 single / $2,000 joint for cash gifts"],
], [1.6, 4.6], W))

story.append(PageBreak())

# ---------------- Page 2 ----------------
story.append(Paragraph("Month-end close in 12 steps", h2))
steps = [
    "Match every deposit to a signed count sheet.",
    "Match online giving payouts and fees to bank deposits.",
    "Confirm giving database total equals contribution income.",
    "Enter and pay all bills; code each to a ministry and fund.",
    "Record payroll; deposit withheld taxes on time.",
    "Reconcile every bank, savings, card, and loan account.",
    "Split mortgage payments into interest and principal.",
    "Release designated funds for amounts spent.",
    "Update the designated-funds tracker; check cash covers it.",
    "Prepare budget vs. actual and designated fund reports.",
    "Have a second person review and initial reconciliations.",
    "Send the packet to the finance committee.",
]
half = (len(steps) + 1) // 2
col = lambda items: [Paragraph(s, chk, bulletText="\u2610") for s in items]
two = Table([[col(steps[:half]), col(steps[half:])]], colWidths=[W / 2, W / 2])
two.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                         ("RIGHTPADDING", (0, 0), (-1, -1), 10)]))
story.append(two)

story.append(Paragraph("Annual calendar (calendar-year church)", h2))
story.append(tbl([
    ["When", "Task"],
    ["January 31", "Giving statements; W-2s and 1099-NECs; Form 941 for Q4"],
    ["Quarterly", "Form 941: April 30, July 31, October 31, January 31"],
    ["Quarterly", "Minister's estimated taxes (if no voluntary withholding): Apr 15, Jun 15, Sep 15, Jan 15"],
    ["May 15", "Form 990-T if gross unrelated business income was $1,000 or more"],
    ["Fall", "Ministry budget requests; insurance review"],
    ["Nov\u2013Dec", "Approve budget and pay; <b>adopt next year's housing allowance resolution before Jan 1</b>"],
    ["Annually", "Property tax exemption renewal, state corporate report, internal audit"],
], [1.3, 4.9], W))

story.append(Paragraph("Top 5 mistakes to avoid", h2))
for m in [
    "Adopting the housing allowance <i>after</i> it is paid (it can't be retroactive).",
    "Withholding Social Security and Medicare from the pastor's pay.",
    "Using designated building or missions money for general bills.",
    "Leaving the giving-statement sentence about \u201cintangible religious benefits\u201d off.",
    "Letting one person count, deposit, record, and reconcile the offering.",
]:
    story.append(Paragraph(m, ParagraphStyle("m", parent=body, leftIndent=14, bulletIndent=2),
                           bulletText="\u2022"))

cta_title = ParagraphStyle("ct", fontName="Head", fontSize=14, leading=17, textColor=colors.white)
cta_body = ParagraphStyle("cb", parent=body, textColor=colors.HexColor("#E6DEF3"), fontSize=9.8,
                          leading=13)
cta_link = ParagraphStyle("cl", parent=body, textColor=colors.white, fontName="Body-Bold",
                          fontSize=10.5)
cta = Table([[[
    Paragraph("Want the full playbook?", cta_title),
    Spacer(1, 4),
    Paragraph("<b>The Church Accounting Handbook</b> turns this cheat sheet into 43 pages of "
              "plain-English guidance: a housing allowance worked example, sample entries, "
              "benevolence and mission trip rules, plus a count sheet, housing allowance resolution, "
              "giving statement letter, and more.", cta_body),
    Spacer(1, 4),
    Paragraph('Use code <font color="#E9A23B"><b>CHURCH20</b></font> for 20%% off: '
              '<a href="%s" color="white"><u>techlabber4.gumroad.com/l/mvree</u></a>' % FULL_URL,
              cta_link),
    Spacer(1, 2),
    Paragraph('Rather hand off the books? <a href="%s" color="#C4B4E5"><u>Frontline Bookkeeping '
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
