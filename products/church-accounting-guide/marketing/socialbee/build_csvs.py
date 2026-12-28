"""Build SocialBee CSVs (one per category) with LinkedIn, Facebook and Instagram versions.

Source: ../social-posts-month-1.md. Run from the marketing/ folder: python3 socialbee/build_csvs.py
"""
import re, csv
md = open('social-posts-month-1.md', encoding='utf-8').read()
WIDE = {'Handbook': 'https://public-files.gumroad.com/ij4jm4v9760o8axvf5bb7rsunypl',
        'Free cheat sheet': 'https://public-files.gumroad.com/qyyefeet87l7e2gb9bzjuejzbpbb'}
TIP_IMG = ['tip-1-housing-allowance.png', 'tip-2-offering-count.png',
           'tip-3-giving-statements.png', 'tip-4-benevolence.png']
IG_IMG = {'Handbook': 'handbook-square.png', 'Free cheat sheet': 'cheat-sheet-square.png'}
IG_TAGS = {
    'Tip': '#church #churchtreasurer #churchadmin #churchfinance #churchleadership #pastors #ministry #stewardship #churchlife #churchtips',
    'Free cheat sheet': '#church #churchtreasurer #churchadmin #churchfinance #ministry #pastors #freeresource #stewardship #churchleadership #churchtips',
    'Handbook': '#church #churchtreasurer #churchadmin #churchfinance #ministry #pastors #churchleadership #stewardship #churchbooks #churchlife',
}
FILES = {'Tip': 'church-tips.csv', 'Free cheat sheet': 'church-free-cheat-sheet.csv', 'Handbook': 'church-handbook-promo.csv'}
URL = r'https?://\S+'

def facebook(text):
    lines = text.split('\n')
    if lines and lines[-1].startswith('#'):
        tags = lines[-1].split()[:2]
        lines[-1] = ' '.join(tags)
    return '\n'.join(lines)

def instagram(text, kind):
    lines = text.split('\n')
    if lines and lines[-1].startswith('#'):
        lines = lines[:-1]
    out = []
    for ln in lines:
        if re.search(URL, ln):
            ln = re.sub(r'👉\s*' + URL, '👉 Link in bio', ln)
            ln = re.sub(URL, 'link in bio', ln)
            ln = ln.replace('(free, enter $0)', '(free)').replace('(20% off with CHURCH20)', '(20% off with code LAUNCH20)')
        out.append(ln)
    return '\n'.join(out).rstrip() + '\n.\n.\n' + IG_TAGS[kind]

rows = {k: [] for k in FILES}
week = None; tip_i = 0
for block in re.split(r'\n(?=## |### )', md):
    m = re.match(r'## WEEK (\d)', block)
    if m:
        week = m.group(1); continue
    m = re.match(r'### (\w+) · ([^(\n]+?)\s*\((.*?)\)', block)
    if not m:
        continue
    day, kind, topic = m.group(1), m.group(2).strip(), m.group(3)
    kind = 'Free cheat sheet' if kind.startswith('Free cheat sheet') else kind
    text = '\n'.join(l[1:].lstrip() for l in block.splitlines() if l.startswith('>')).strip()
    short = re.search(r'\*\*Short version:\*\*\s*(.+)', block).group(1).strip()
    if kind == 'Tip':
        img_wide = ''; img_file = TIP_IMG[tip_i]; tip_i += 1
    else:
        img_wide = WIDE[kind]; img_file = IG_IMG[kind]
    rows[kind].append({
        'Week': week, 'Day': day, 'Topic': topic,
        'LinkedIn': text, 'Facebook': facebook(text), 'Instagram': instagram(text, kind),
        'X/Threads': short,
        'Image URL (LinkedIn/Facebook)': img_wide,
        'Image file (Instagram, upload from instagram-images/)': img_file,
    })
fields = list(next(iter(rows.values()))[0].keys())
for k, f in FILES.items():
    with open('socialbee/' + f, 'w', newline='', encoding='utf-8-sig') as fh:  # BOM so Excel reads it as UTF-8
        w = csv.DictWriter(fh, fieldnames=fields, quoting=csv.QUOTE_ALL)
        w.writeheader(); w.writerows(rows[k])
    print(f, len(rows[k]))
