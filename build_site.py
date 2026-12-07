"""Build the static template site (GitHub Pages) from catalog/*.json.
Only LIVE products (in catalog/PUBLISHED.txt) get pages. Output: site/docs/
Usage: python build_site.py
"""
import json, os, re, glob, shutil, html, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CAT = os.path.join(ROOT, "catalog")
COV = os.path.join(ROOT, "covers")
OUT = os.path.join(HERE, "docs")
BASE = "https://rel8ble.github.io/sheet-templates"
STORE = "https://grich1.gumroad.com"
SITE = "Sheet Templates Shop"
CODE = "LAUNCH40"

GROUPS = [
    ("Budgeting and saving", ["budget", "saving", "envelope", "paycheck", "52-week", "sinking", "emergency", "bill", "christmas", "gift", "allowance", "wedding", "baby", "vacation", "trip", "event", "moving", "subscription", "charitable", "birthday", "couples", "zero-based", "annual"]),
    ("Debt and loans", ["debt", "loan", "mortgage", "credit-card", "student-loan", "car-affordability", "rent-vs-buy"]),
    ("Investing and retirement", ["dividend", "net-worth", "401k", "fire", "compound", "portfolio", "crypto", "529", "options", "futures", "forex", "position-size", "trading"]),
    ("Real estate", ["rental", "house", "property", "airbnb", "flip", "home-renovation", "real-estate", "home-inventory"]),
    ("Small business and side hustles", ["business", "invoice", "freelance", "etsy", "reseller", "amazon", "print-on-demand", "inventory", "bookkeeping", "tax", "mileage", "gig", "side-hustle", "crm", "sales", "client", "affiliate", "content-creator", "restaurant", "bakery", "cleaning", "lawn", "photography", "tutoring", "salon", "trucking", "shift", "purchase-order", "nonprofit", "babysitting", "social-media", "youtube", "podcast", "sneaker", "sports-card"]),
    ("Life, health and school", []),
]


def group_of(slug):
    for name, keys in GROUPS:
        if any(k in slug for k in keys):
            return name
    return GROUPS[-1][0]


def clean_example(text):
    parts = re.split(r"(?<=[.])\s+", text or "")
    keep = [p for p in parts if re.search(r"\d", p) and not re.search(r"get_values|#REF|#DIV|#N/A|error|verif|check|API|chart data|tab", p, re.I)]
    return " ".join(keep[:3])


def esc(s):
    return html.escape(s or "", quote=True)


CSS = """
*{box-sizing:border-box}body{margin:0;font-family:Arial,Helvetica,sans-serif;color:#1b2333;background:#faf7f0;line-height:1.6}
a{color:#1f4fbf}header,footer{background:#14243f;color:#fff;padding:18px 20px}header a,footer a{color:#fff;text-decoration:none}
.wrap{max-width:960px;margin:0 auto;padding:0 20px}h1{font-size:2rem;line-height:1.2;margin:28px 0 10px}h2{margin-top:34px}
.hero img{width:100%;border-radius:14px;display:block}.btn{display:inline-block;background:#f5c518;color:#14243f;font-weight:bold;padding:14px 26px;border-radius:30px;text-decoration:none;font-size:1.1rem}
.price{font-size:1.2rem;margin:14px 0}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:18px}
.card{background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 1px 4px rgba(0,0,0,.08);text-decoration:none;color:#1b2333}
.card img{width:100%;display:block}.card div{padding:10px 12px;font-weight:bold}.card span{display:block;font-weight:normal;color:#555}
ul{padding-left:20px}li{margin:6px 0}.note{background:#fff;border-left:4px solid #f5c518;padding:12px 16px;border-radius:6px}
"""


def page(title, desc, canonical, body, extra_head=""):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{canonical}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:type" content="website">
<meta name="google-site-verification" content="4WwiRJm_PpmF1oBSZ95_xVMR-8oN9wcHsjrx37MdrRE" />
<style>{CSS}</style>{extra_head}</head><body>
<header><div class="wrap"><a href="{BASE}/"><b>{SITE}</b></a> &nbsp;|&nbsp; Google Sheets templates that do the math for you</div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap">Instant copy to your own Google Drive. Works in the free Google Sheets app on desktop and phone. <a href="{STORE}">Browse the store</a></div></footer>
</body></html>"""


def main():
    live = {}
    for ln in open(os.path.join(CAT, "PUBLISHED.txt"), encoding="utf-8-sig"):
        p = ln.split()
        if len(p) >= 2:
            live[p[0]] = p[1]
    items = []
    for f in glob.glob(os.path.join(CAT, "*.json")):
        d = json.load(open(f, encoding="utf-8"))
        if d["slug"] in live:
            d["url"] = live[d["slug"]]
            items.append(d)
    items.sort(key=lambda d: d["title"])

    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "img"))
    open(os.path.join(OUT, ".nojekyll"), "w").close()

    urls = [f"{BASE}/"]
    for d in items:
        s = d["slug"]
        name = d["title"].replace(" (Google Sheets)", "")
        for kind in ("cover", "thumb"):
            src = os.path.join(COV, f"{s}-{kind}.png")
            if os.path.exists(src):
                shutil.copy(src, os.path.join(OUT, "img", f"{s}-{kind}.png"))
        price = d.get("price") or 0
        sale = round(price * 0.6, 2)
        buy = f"{d['url']}/{CODE}"
        ex = clean_example(d.get("verified", ""))
        feats = "".join(f"<li>{esc(x)}</li>" for x in d.get("features", []))
        title = f"{name} Template for Google Sheets (Editable, Instant Copy)"
        desc = f"{d['summary']} Editable {name.lower()} spreadsheet for Google Sheets."[:300]
        faq = [
            (f"Does this {name.lower()} work on my phone?", "Yes. It runs in the free Google Sheets app on iPhone, Android and any computer browser."),
            ("Do I need Excel or any add-ons?", "No. It is a plain Google Sheets file with built-in formulas. No scripts, add-ons or extensions."),
            ("How do I get my copy?", "After checkout you get a link. Click it and Google makes your own private copy in your Google Drive."),
            ("Can I change the categories and labels?", "Yes. Every input cell is editable, and the totals and charts update on their own."),
        ]
        faq_html = "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in faq)
        ld = {
            "@context": "https://schema.org", "@type": "Product", "name": f"{name} (Google Sheets template)",
            "description": d["summary"], "image": f"{BASE}/img/{s}-cover.png",
            "offers": {"@type": "Offer", "price": f"{price:.2f}", "priceCurrency": "USD", "availability": "https://schema.org/InStock", "url": d["url"]},
        }
        ldf = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
        head = f'<script type="application/ld+json">{json.dumps(ld)}</script><script type="application/ld+json">{json.dumps(ldf)}</script>'
        body = f"""
<h1>{esc(name)} Template for Google Sheets</h1>
<p>{esc(d['summary'])}</p>
<div class="hero"><img src="img/{s}-cover.png" alt="{esc(name)} Google Sheets template preview" width="1280" height="720"></div>
<p class="price"><s>${price:.2f}</s> <b>${sale:.2f}</b> with code {CODE} (applied automatically from this link)</p>
<p><a class="btn" href="{buy}">Get the {esc(name)}</a></p>
<h2>What this spreadsheet does</h2><ul>{feats}</ul>
{f'<h2>Example with the sample data</h2><p class="note">{esc(ex)}</p>' if ex else ''}
<h2>How to use it</h2>
<ol><li>Buy and click the copy link on your receipt. Your own copy opens in Google Drive.</li>
<li>Open the How to Use tab for the short setup steps.</li>
<li>Delete or clear the sample rows and enter your own numbers in the blue input cells.</li>
<li>Check the Dashboard tab: totals and charts update as you type.</li></ol>
<h2>Questions</h2>{faq_html}
<p><a class="btn" href="{buy}">Get it for ${sale:.2f}</a></p>
<p><a href="{BASE}/">See all templates</a></p>"""
        os.makedirs(os.path.join(OUT, s))
        open(os.path.join(OUT, s, "index.html"), "w", encoding="utf-8").write(
            page(title, desc, f"{BASE}/{s}/", body.replace('src="img/', f'src="{BASE}/img/'), head))
        urls.append(f"{BASE}/{s}/")

    # index
    sections = ""
    for gname, _ in GROUPS:
        g = [d for d in items if group_of(d["slug"]) == gname]
        if not g:
            continue
        cards = "".join(
            f'<a class="card" href="{BASE}/{d["slug"]}/"><img src="{BASE}/img/{d["slug"]}-thumb.png" alt="{esc(d["title"])}" loading="lazy" width="600" height="600"><div>{esc(d["title"].replace(" (Google Sheets)", ""))}<span>${(d.get("price") or 0):.2f}</span></div></a>'
            for d in g)
        sections += f"<h2>{esc(gname)}</h2><div class='grid'>{cards}</div>"
    body = f"""<h1>Google Sheets Templates for Budgets, Debt, Investing and Small Business</h1>
<p>Editable spreadsheets that do the math for you. Each one comes with sample data, a dashboard and a short How to Use tab. Buy once, get your own copy in Google Drive in seconds. Use code <b>{CODE}</b> for 40% off.</p>{sections}"""
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(
        page("Google Sheets Templates: Budget, Debt, Investing and Business Spreadsheets", "Editable Google Sheets templates for budgeting, debt payoff, investing, real estate and small business. Instant copy to your Google Drive.", f"{BASE}/", body))

    today = datetime.date.today().isoformat()
    sm = "".join(f"<url><loc>{u}</loc><lastmod>{today}</lastmod></url>" for u in urls)
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    key = open(os.path.join(HERE, "indexnow-key.txt")).read().strip()
    open(os.path.join(OUT, f"{key}.txt"), "w").write(key)
    open(os.path.join(HERE, "urls.txt"), "w").write("\n".join(urls))
    print("pages", len(items))


if __name__ == "__main__":
    main()
