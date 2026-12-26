#!/usr/bin/env python3
"""Florida Pool Cage Directory (floridapoolcagedirectory.com) static site generator.

Standard library only. Reads data/listings.json and writes HTML pages, assets,
sitemap.xml and robots.txt into the repo root. CNAME is never touched.

  python3 -W error generate.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SITE_NAME = "Florida Pool Cage Directory"
BASE_URL = "https://floridapoolcagedirectory.com/"
CONTACT = "hello@floridapoolcagedirectory.com"
CONTACT_LINK = f'<a href="mailto:{CONTACT}">{CONTACT}</a>'
DBPR = "https://www.myfloridalicense.com/wl11.asp"
UPDATED = "December 24, 2026"
REPO = "https://github.com/markedwards410/fl-pool-cage-directory"
e = html.escape

COUNTIES = [
    ("alachua", "Alachua", "North Central"), ("baker", "Baker", "Northeast"), ("bay", "Bay", "Panhandle"),
    ("bradford", "Bradford", "Northeast"), ("brevard", "Brevard", "Space Coast"), ("broward", "Broward", "South Florida"),
    ("calhoun", "Calhoun", "Panhandle"), ("charlotte", "Charlotte", "Southwest"), ("citrus", "Citrus", "Nature Coast"),
    ("clay", "Clay", "Northeast"), ("collier", "Collier", "Southwest"), ("columbia", "Columbia", "North Central"),
    ("desoto", "DeSoto", "Southwest"), ("dixie", "Dixie", "Nature Coast"), ("duval", "Duval", "Northeast"),
    ("escambia", "Escambia", "Panhandle"), ("flagler", "Flagler", "Northeast"), ("franklin", "Franklin", "Panhandle"),
    ("gadsden", "Gadsden", "Panhandle"), ("gilchrist", "Gilchrist", "North Central"), ("glades", "Glades", "Southwest"),
    ("gulf", "Gulf", "Panhandle"), ("hamilton", "Hamilton", "North Central"), ("hardee", "Hardee", "Central"),
    ("hendry", "Hendry", "Southwest"), ("hernando", "Hernando", "Tampa Bay"), ("highlands", "Highlands", "Central"),
    ("hillsborough", "Hillsborough", "Tampa Bay"), ("holmes", "Holmes", "Panhandle"), ("indian-river", "Indian River", "Treasure Coast"),
    ("jackson", "Jackson", "Panhandle"), ("jefferson", "Jefferson", "Panhandle"), ("lafayette", "Lafayette", "North Central"),
    ("lake", "Lake", "Central"), ("lee", "Lee", "Southwest"), ("leon", "Leon", "Panhandle"),
    ("levy", "Levy", "Nature Coast"), ("liberty", "Liberty", "Panhandle"), ("madison", "Madison", "North Central"),
    ("manatee", "Manatee", "Tampa Bay"), ("marion", "Marion", "North Central"), ("martin", "Martin", "Treasure Coast"),
    ("miami-dade", "Miami-Dade", "South Florida"), ("monroe", "Monroe", "Florida Keys"), ("nassau", "Nassau", "Northeast"),
    ("okaloosa", "Okaloosa", "Panhandle"), ("okeechobee", "Okeechobee", "Central"), ("orange", "Orange", "Central"),
    ("osceola", "Osceola", "Central"), ("palm-beach", "Palm Beach", "South Florida"), ("pasco", "Pasco", "Tampa Bay"),
    ("pinellas", "Pinellas", "Tampa Bay"), ("polk", "Polk", "Central"), ("putnam", "Putnam", "Northeast"),
    ("santa-rosa", "Santa Rosa", "Panhandle"), ("sarasota", "Sarasota", "Southwest"), ("seminole", "Seminole", "Central"),
    ("st-johns", "St. Johns", "Northeast"), ("st-lucie", "St. Lucie", "Treasure Coast"), ("sumter", "Sumter", "Central"),
    ("suwannee", "Suwannee", "North Central"), ("taylor", "Taylor", "North Central"), ("union", "Union", "Northeast"),
    ("volusia", "Volusia", "Central"), ("wakulla", "Wakulla", "Panhandle"), ("walton", "Walton", "Panhandle"),
    ("washington", "Washington", "Panhandle"),
]
COUNTY_NAMES = {s: n for s, n, _ in COUNTIES}

GUIDES = [
    ("fbc-2026", "9th Edition (2026) Florida Building Code & Screen Enclosures"),
    ("rescreen-permit", "Do You Need a Permit to Rescreen a Pool Cage in Florida?"),
    ("pool-safety-act", "Florida Residential Swimming Pool Safety Act & Screen Doors"),
    ("screen-mesh", "Choosing the Right Screen Mesh for Florida Sun & Storms"),
]


def load_listings():
    with open(DATA / "listings.json", encoding="utf-8") as f:
        return json.load(f)["listings"]


def by_county(listings):
    out = {s: [] for s, _, _ in COUNTIES}
    for item in listings:
        for slug in [item["county"]] + item.get("also", []):
            out.setdefault(slug, []).append(item)
    return out


LOGO = ('<svg class="logo" viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="10" fill="#234155"/>'
        '<path d="M7 30V17c0-6 5.8-10 13-10s13 4 13 10v13" fill="none" stroke="#d7f3f1" stroke-width="2.4" stroke-linejoin="round"/>'
        '<path d="M13.5 30V17.5M20 30V7M26.5 30V17.5M7 22h26M9 13.5h22" fill="none" stroke="#8fd3cf" stroke-width="1.3"/>'
        '<path d="M5 33.5c3-2 6-2 9 0s6 2 9 0 6-2 9 0 3 1 3 1" fill="none" stroke="#ffd166" stroke-width="2.2" stroke-linecap="round"/></svg>')

NAV = [("", "Home"), ("#rescreen-estimator", "Cost Estimator"), ("#mesh-finder", "DIY Mesh Finder"),
       ("guides/", "2026 Code & Guides"), ("counties/", "Directory")]


LD_SITE_DESCRIPTION = "Florida pool cage directory with a rescreening cost estimator, screen mesh and DIY repair material finder, 2026 Florida Building Code guides, and pool cage and screen companies in all 67 counties."
LD_ORG_DESCRIPTION = "Independent informational directory of Florida pool cage rescreening, screen enclosure, and screen repair companies, with cost and mesh tools. Not affiliated with or endorsed by Phifer, Super Screen, or the Florida Department of Business and Professional Regulation (DBPR)."
LD_SECTIONS = [
    ("Pool Cage Rescreening Cost Estimator", "#rescreen-estimator"),
    ("Screen Mesh & DIY Repair Material Finder", "#mesh-finder"),
    ("2026 Florida Pool Cage Code & Guides", "guides/"),
    ("Pool Cage & Screen Enclosure Companies by County", "counties/"),
    ("Screen Pros: List Your Business Free", "#list-your-business"),
]
LD_COUNTY_TITLE = "{name} County Pool Cage Rescreening & Screen Enclosure Companies"
LD_COUNTY_DESC = "Pool cage rescreening, screen enclosure, and screen repair companies in {name} County, Florida, with a link to verify Florida DBPR contractor licenses."
LD_COUNTY_LIST = "Pool cage and screen companies listed for {name} County"
LD_HUB_TITLE = "Pool Cage & Screen Companies by County"
LD_GUIDES_TITLE = "2026 Florida Pool Cage Code & Guides"
LD_GUIDES_CRUMB = "2026 Code & Guides"
LD_LLMS_SUMMARY = "Florida pool cage and screen enclosure tools and an independent directory of rescreening, screen enclosure, and screen repair companies, with {listings} listings across {covered} of the 67 Florida counties."
LD_LLMS_NOTE = "Florida Pool Cage Directory is an independent informational directory and is not affiliated with or endorsed by Phifer, Super Screen, or the Florida Department of Business and Professional Regulation (DBPR). Listings describe what each company publicly states on its own website. Always verify a contractor's license on the official Florida DBPR license search (https://www.myfloridalicense.com/wl11.asp). Cost estimates are estimates, not quotes. Guides are general information, not professional advice; confirm requirements with your local building department."
LD_LLMS_TOOLS = [
    ("Homepage", "", "overview of the tools, guides, and county directory", None),
    ("Pool Cage Rescreening Cost Estimator", "#rescreen-estimator", "estimated rescreening cost range by cage size and screen mesh", None),
    ("Screen Mesh & DIY Repair Material Finder", "#mesh-finder", "match a screen repair to mesh and materials", None),
    ("2026 Florida Pool Cage Code & Guides", "guides/", "Florida Building Code, rescreening permits, pool barrier screen doors, and screen mesh", None),
    ("Pool Cage & Screen Companies by County", "counties/", "all 67 Florida county pages", None),
    ("Florida DBPR Contractor License Search", None, "official state license lookup", "https://www.myfloridalicense.com/wl11.asp"),
    ("List Your Business Free", "#list-your-business", "for screen pros who want to be listed", None),
]


# ---------------------------------------------------------------------------
# Schema.org JSON-LD structured data + llms.txt (for Google and AI search)
# ---------------------------------------------------------------------------
def jsonld_script(data):
    """Serialize JSON-LD safely for embedding in HTML (</ becomes backslash-slash)."""
    payload = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    return '<script type="application/ld+json">\n' + payload + "\n</script>"


def _breadcrumb(items, crumb_id):
    return {
        "@type": "BreadcrumbList",
        "@id": crumb_id,
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": item}
            for i, (name, item) in enumerate(items)
        ],
    }


def _listing_item(position, entry):
    item = {"@type": "LocalBusiness", "name": entry["name"]}
    if entry.get("url"):
        item["url"] = entry["url"]
    if entry.get("city"):
        item["address"] = {"@type": "PostalAddress", "addressLocality": entry["city"], "addressRegion": "FL", "addressCountry": "US"}
    if entry.get("phone"):
        item["telephone"] = entry["phone"]
    if entry.get("services"):
        item["description"] = "Services listed: " + ", ".join(entry["services"])
    return {"@type": "ListItem", "position": position, "item": item}


def _home_jsonld():
    org_id = BASE_URL + "#organization"
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": BASE_URL + "#website",
                "url": BASE_URL,
                "name": SITE_NAME,
                "description": LD_SITE_DESCRIPTION,
                "inLanguage": "en-US",
                "publisher": {"@id": org_id},
            },
            {
                "@type": "Organization",
                "@id": org_id,
                "name": SITE_NAME,
                "url": BASE_URL,
                "email": CONTACT,
                "description": LD_ORG_DESCRIPTION,
                "areaServed": {"@type": "State", "name": "Florida"},
                "contactPoint": {"@type": "ContactPoint", "contactType": "customer support", "email": CONTACT},
            },
            {
                "@type": "ItemList",
                "@id": BASE_URL + "#sections",
                "name": "Key sections and tools on " + SITE_NAME,
                "numberOfItems": len(LD_SECTIONS),
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1, "name": name, "url": BASE_URL + p}
                    for i, (name, p) in enumerate(LD_SECTIONS)
                ],
            },
        ],
    }


def _county_jsonld(slug, items):
    name = COUNTY_NAMES[slug]
    page_url = BASE_URL + "counties/" + slug + "/"
    graph = [
        {
            "@type": "CollectionPage",
            "@id": page_url + "#webpage",
            "url": page_url,
            "name": LD_COUNTY_TITLE.format(name=name),
            "description": LD_COUNTY_DESC.format(name=name),
            "inLanguage": "en-US",
            "isPartOf": {"@id": BASE_URL + "#website"},
            "about": {"@type": "AdministrativeArea", "name": f"{name} County, Florida"},
            "breadcrumb": {"@id": page_url + "#breadcrumb"},
        },
        _breadcrumb([
            (SITE_NAME, BASE_URL),
            ("Counties", BASE_URL + "counties/"),
            (f"{name} County", page_url),
        ], page_url + "#breadcrumb"),
    ]
    if items:
        graph[0]["mainEntity"] = {"@id": page_url + "#listings"}
        graph.append({
            "@type": "ItemList",
            "@id": page_url + "#listings",
            "name": LD_COUNTY_LIST.format(name=name),
            "numberOfItems": len(items),
            "itemListElement": [_listing_item(i + 1, x) for i, x in enumerate(items)],
        })
    return {"@context": "https://schema.org", "@graph": graph}


LD_SUBPAGES = {
    "counties/": (LD_HUB_TITLE, "Counties"),
    "guides/": (LD_GUIDES_TITLE, LD_GUIDES_CRUMB),
    "privacy/": ("Privacy Policy", "Privacy Policy"),
    "terms/": ("Terms of Use & Disclaimer", "Terms & Disclaimer"),
    "disclosure/": ("Affiliate & Sponsorship Disclosure", "Affiliate & Sponsorship Disclosure"),
}


def _subpage_jsonld(path, description):
    title, crumb = LD_SUBPAGES[path]
    page_url = BASE_URL + path
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "@id": page_url + "#webpage",
                "url": page_url,
                "name": title,
                "description": description,
                "inLanguage": "en-US",
                "isPartOf": {"@id": BASE_URL + "#website"},
                "breadcrumb": {"@id": page_url + "#breadcrumb"},
            },
            _breadcrumb([(SITE_NAME, BASE_URL), (crumb, page_url)], page_url + "#breadcrumb"),
        ],
    }


def _meta_description(content):
    m = re.search(r'<meta name="description" content="([^"]*)"', content)
    return html.unescape(m.group(1)) if m else ""


_LD_GROUPS = {}


def add_jsonld(path, content):
    """Inject the right JSON-LD block into <head> of a generated page."""
    data = None
    if path == "index.html":
        data = _home_jsonld()
    elif path.startswith("counties/") and path.endswith("/index.html") and path != "counties/index.html":
        slug = path.split("/")[1]
        if slug in COUNTY_NAMES:
            data = _county_jsonld(slug, _LD_GROUPS.get(slug, []))
    elif path.endswith("/index.html") and path[: -len("index.html")] in LD_SUBPAGES:
        data = _subpage_jsonld(path[: -len("index.html")], _meta_description(content))
    if data is None or "application/ld+json" in content:
        return content
    return content.replace("</head>", jsonld_script(data) + "\n</head>", 1)


def build_llms_txt(listings, groups):
    rows = sorted(((len(groups.get(s, [])), n, s) for s, n, _ in COUNTIES), key=lambda r: (-r[0], r[1]))
    covered = sum(1 for r in rows if r[0])
    top = "\n".join(f"- [{n} County]({BASE_URL}counties/{s}/): {k} listing{'s' if k != 1 else ''}" for k, n, s in rows[:12] if k)
    all_counties = ", ".join(f"[{n}]({BASE_URL}counties/{s}/)" for _, n, s in sorted(rows, key=lambda r: r[1]))
    guides = "\n".join(f"- [{t}]({BASE_URL}guides/#{g})" for g, t in GUIDES)
    tools = "\n".join((f"- [{name}]({BASE_URL}{p})" if p is not None else f"- [{name}]({ext})") + (f": {desc}" if desc else "") for name, p, desc, ext in LD_LLMS_TOOLS)
    return f"""# {SITE_NAME}

> {LD_LLMS_SUMMARY.format(listings=len(listings), covered=covered)}

{LD_LLMS_NOTE}

## Key pages and tools

{tools}

## Guides

{guides}

## Counties with the most listings

{top}

## All 67 county pages

{all_counties}

## Legal

- [Privacy Policy]({BASE_URL}privacy/)
- [Terms of Use & Disclaimer]({BASE_URL}terms/)
- [Affiliate & Sponsorship Disclosure]({BASE_URL}disclosure/)

## Contact

- Email: {CONTACT}
- Sitemap: {BASE_URL}sitemap.xml
"""


def layout(path, title, description, body):
    links = []
    for p, label in NAV:
        if p.startswith("#"):
            href = ("/" + p) if path == "" else ("/" + p)
        else:
            href = "/" + p
        current = ' aria-current="page"' if p == path else ""
        links.append(f'<a href="{href}"{current}>{e(label)}</a>')
    nav = "\n".join(links)
    full_title = title if path == "" else f"{title} | {SITE_NAME}"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{e(BASE_URL + path)}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#0b6e8a">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/">{LOGO}<span>{SITE_NAME}</span></a>
    <nav class="nav" aria-label="Main">{nav}</nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <p class="footer-brand">{SITE_NAME}</p>
    <p class="footer-disclaimer">Florida Pool Cage Directory is an independent informational directory and is <strong>not affiliated with or endorsed by</strong> Phifer, Super Screen, or the Florida Department of Business and Professional Regulation (DBPR). Listings describe what each company publicly states on its own website as of {UPDATED}. Always verify a contractor's license on the <a href="{DBPR}" target="_blank" rel="noopener noreferrer">official Florida DBPR license search</a>.</p>
    <p><a href="/counties/">All 67 counties</a> · <a href="/guides/">2026 Florida code &amp; guides</a> · <a href="https://floridasaltwaterpools.com/" rel="noopener">Florida Saltwater Pools (sister site)</a> · <a href="/#list-your-business">List your business free</a> · <a href="mailto:{CONTACT}">{CONTACT}</a></p>
    <p class="footer-legal"><a href="/privacy/">Privacy Policy</a> · <a href="/terms/">Terms &amp; Disclaimer</a> · <a href="/disclosure/">Affiliate &amp; Sponsorship Disclosure</a> · <a href="{REPO}" rel="noopener">Source on GitHub</a></p>
  </div>
</footer>
<script src="/assets/app.js" defer></script>
</body>
</html>
"""


def hero(kicker, title, lead):
    return f"""<section class="page-hero"><div class="wrap">
<p class="kicker">{e(kicker)}</p>
<h1>{e(title)}</h1>
<p class="lead">{lead}</p>
</div></section>"""


def dbpr_note(county_name):
    return f"""<aside class="note note-license" role="note"><strong>Check licensing before you hire.</strong> Licensing rules for screen enclosure and aluminum specialty contractors vary, and new cages or structural work may require a licensed contractor and a permit. Look up any contractor for free on the official Florida DBPR license search: <a href="{DBPR}" target="_blank" rel="noopener noreferrer">myfloridalicense.com license verification</a>. Where a listing shows a license number, it is the number the company displays on its own website. A listing on this {e(county_name)} County page is not a license check or an endorsement.</aside>"""


def listing_card(item, page_slug):
    home = item["county"]
    serves = ""
    if home != page_slug:
        serves = f'<span class="badge badge-muted">Based in {e(COUNTY_NAMES.get(home, home))} County</span>'
    chips = "".join(f"<li>{e(s)}</li>" for s in item.get("services", []))
    city = item["city"]
    meta = [f'<span>{e(city)}</span>' if "County" in city or "area" in city else f'<span>{e(city)}, FL</span>']
    if item.get("phone"):
        tel = "".join(ch for ch in item["phone"] if ch.isdigit())
        meta.append(f'<a href="tel:{tel}">{e(item["phone"])}</a>')
    lic = item.get("license", "")
    if lic:
        meta.append(f"<span>License shown on its site: {e(lic)}</span>")
    search = e(" ".join([item["name"], item["city"], " ".join(item.get("services", [])), item.get("summary", "")]).lower())
    return f"""<article class="card listing" data-search="{search}">
  <div class="card-top"><span class="badge">{e(COUNTY_NAMES.get(home, home))} County</span>{serves}</div>
  <h3>{e(item["name"])}</h3>
  <p class="meta">{" · ".join(meta)}</p>
  <p>{e(item["summary"])}</p>
  <ul class="chips">{chips}</ul>
  <div class="card-actions">
    <a class="btn btn-primary btn-sm" href="{e(item["url"])}" target="_blank" rel="noopener noreferrer">Visit website</a>
    <a class="btn btn-outline btn-sm" href="{DBPR}" target="_blank" rel="noopener noreferrer">Verify FL license</a>
  </div>
</article>"""


def county_options():
    return "\n".join(f'<option value="/counties/{s}/">{e(n)} County</option>' for s, n, _ in sorted(COUNTIES, key=lambda c: c[1]))


def county_grid(groups):
    cards = []
    for s, n, region in sorted(COUNTIES, key=lambda c: c[1]):
        k = len(groups.get(s, []))
        label = f"{k} listing{'s' if k != 1 else ''}" if k else "List your business free"
        cards.append(f'<a class="county-card{" has" if k else ""}" href="/counties/{s}/" data-county="{e(n.lower())}"><span class="county-name">{e(n)}</span><span class="county-count">{label}</span></a>')
    return "\n".join(cards)


ESTIMATOR = """
<section class="section" id="rescreen-estimator"><div class="wrap">
  <div class="tool">
    <div class="tool-head"><p class="kicker">Free tool</p><h2>Pool Cage Rescreening Cost Estimator</h2>
    <p>Pick the job, the screen mesh, and whether a screen door needs attention to see a realistic 2026 Florida cost range for professional rescreening.</p></div>
    <form class="tool-grid" id="est-form" novalidate>
      <div class="fields">
        <label>Job type<select id="est-job">
          <option value="panels">1&ndash;2 torn or damaged panels</option>
          <option value="side">Single side / elevation</option>
          <option value="small">Full rescreen &ndash; small cage</option>
          <option value="average" selected>Full rescreen &ndash; average cage</option>
          <option value="large">Full rescreen &ndash; large cage</option>
          <option value="twostory">Full rescreen &ndash; two-story cage</option>
        </select></label>
        <label>Screen mesh<select id="est-mesh">
          <option value="standard" selected>Standard fiberglass (Phifer 18&times;14)</option>
          <option value="noseeum">20&times;20 No-See-Um</option>
          <option value="pet">Pet-resistant screen</option>
          <option value="super">Polyester Super Screen</option>
          <option value="glass">Florida Glass lower panels</option>
        </select></label>
        <label class="check"><input type="checkbox" id="est-door"> Add screen door rehang, closer, or latch adjustment</label>
        <button type="submit" class="btn btn-primary">Estimate cost</button>
      </div>
      <div class="result" id="est-result" aria-live="polite"></div>
    </form>
    <p class="small muted">Ranges are planning estimates compiled from published 2026 Florida rescreening price guides and contractor pricing pages. They are not quotes. Cage size, height, access, frame condition, and local labor rates all change the price. Get written quotes from local companies and check any required license on the <a href="https://www.myfloridalicense.com/wl11.asp" target="_blank" rel="noopener noreferrer">DBPR license search</a>.</p>
  </div>
</div></section>"""

MESH_FINDER = """
<section class="section section-alt" id="mesh-finder"><div class="wrap">
  <div class="tool">
    <div class="tool-head"><p class="kicker">Free tool</p><h2>Screen Mesh &amp; DIY Repair Material Finder</h2>
    <p>Choose what you need to fix and get the typical spec, a Florida lifespan tip, and a shopping link for the right materials.</p></div>
    <form class="tool-grid" id="mesh-form" novalidate>
      <div class="fields">
        <label>What do you need to fix or buy?<select id="mesh-need">
          <option value="patch" selected>Single panel patch / small tear</option>
          <option value="roll-standard">Full DIY panel roll &ndash; Phifer 18&times;14 fiberglass</option>
          <option value="roll-noseeum">Full DIY panel roll &ndash; 20&times;20 No-See-Um</option>
          <option value="roll-pet">Full DIY panel roll &ndash; pet-resistant</option>
          <option value="spline">Spline &amp; spline roller tool kit</option>
          <option value="closer">Self-closing pool-barrier screen door closer / latch</option>
        </select></label>
        <button type="submit" class="btn btn-primary">Show materials</button>
      </div>
      <div class="result" id="mesh-result" aria-live="polite"></div>
    </form>
    <p class="small muted">Working on a pool cage roof or high panels means ladders and heights. If you are not comfortable or the frame is bent, hire a local rescreening company from the <a href="/counties/">county directory</a>. See our <a href="/disclosure/">affiliate disclosure</a>.</p>
  </div>
</div></section>"""


def sister_card():
    return """<section class="section section-sister"><div class="wrap">
  <aside class="sister" aria-label="Related Florida homeowner resource">
    <div><p class="kicker">Related Florida Homeowner Resource</p>
    <p class="sister-text">Need a Florida saltwater pool pro or salt calculator? Visit <a href="https://floridasaltwaterpools.com/" rel="noopener">Florida Saltwater Pools</a>.</p></div>
    <a class="btn btn-outline btn-sm" href="https://floridasaltwaterpools.com/" rel="noopener">Visit Florida Saltwater Pools</a>
  </aside>
</div></section>"""

# ---- Request Free Local Quotes form (runs in the browser; opens a pre-filled mailto: email to {CONTACT}) ----
QUOTE_SERVICES = [
    'Full pool cage rescreening',
    '1–2 torn panel repair',
    'Screen door / closer / hardware repair',
    'New pool cage or aluminum frame repair',
    'Other screen enclosure project',
]
QUOTE_DETAILS_PLACEHOLDER = 'e.g. cage size, number of panels, city, or what needs repair'
QUOTE_SHORT = 'Pool Cage'


def quote_county_options(selected=None):
    opts = ['<option value="">Choose your Florida county&hellip;</option>']
    for slug, n, _ in sorted(COUNTIES, key=lambda x: x[1]):
        sel = " selected" if slug == selected else ""
        opts.append(f'<option value="{e(n)} County"{sel}>{e(n)} County</option>')
    return "\n        ".join(opts)


def quote_form(slug=None, name=None, heading="h2"):
    """Quote request form. On a county page, pass slug/name to pre-select that county."""
    if slug:
        fid = f"quote-{slug}"
    else:
        fid = "quote-home"
    services = "\n        ".join(f'<option value="{e(sv)}">{e(sv)}</option>' for sv in QUOTE_SERVICES)
    where = f" in {e(name)} County" if slug else " in your Florida county"
    return f"""<section class="section quote-section" id="quote-request"><div class="wrap">
  <div class="quote-card">
    <div class="quote-head"><p class="kicker">Free &middot; No obligation</p>
    <{heading}>Request Free Local Quotes</{heading}>
    <p>Tell us what you need and we will share your request with local Florida companies offering pool cage rescreening, screen repair, or enclosure{where}, so they can send you a quote.</p></div>
    <form class="quote-form" data-quote-to="{CONTACT}" data-quote-kind="{e(QUOTE_SHORT)}" action="mailto:{CONTACT}" method="get">
      <div class="two">
        <label for="{fid}-name">Your name<input type="text" id="{fid}-name" name="name" required autocomplete="name" maxlength="120"></label>
        <label for="{fid}-contact">Email or phone<input type="text" id="{fid}-contact" name="contact" required placeholder="you@email.com or (813) 555-0199" maxlength="160"></label>
      </div>
      <div class="two">
        <label for="{fid}-county">Florida County<select id="{fid}-county" name="county" required>
        {quote_county_options(slug)}
        </select></label>
        <label for="{fid}-service">Service needed<select id="{fid}-service" name="service" required>
        <option value="">Choose a service&hellip;</option>
        {services}
        </select></label>
      </div>
      <label for="{fid}-details">Short project details <span class="muted" style="font-weight:400">(optional)</span><textarea id="{fid}-details" name="details" rows="3" placeholder="{e(QUOTE_DETAILS_PLACEHOLDER)}" maxlength="2000"></textarea></label>
      <p class="small quote-consent">By submitting, you ask us to share your request with local Florida companies serving your county so they can send you a quote. We never sell your information to data brokers. See our <a href="/privacy/">Privacy Policy</a>.</p>
      <button type="submit" class="btn btn-primary quote-submit">Open Pre-Filled Quote Email</button>
      <div class="quote-status" id="{fid}-status" role="status" aria-live="polite" hidden></div>
      <noscript><p class="small quote-noscript">This form needs JavaScript to build your email. You can also email your request directly to {CONTACT_LINK}.</p></noscript>
      <p class="small muted quote-fallback">Prefer to write it yourself? Send your request directly to {CONTACT_LINK}.</p>
    </form>
  </div>
</div></section>"""


def build_thanks():
    body = f"""<section class="page-hero"><div class="wrap">
<p class="kicker">Quote request</p>
<h1>Quote Request Received &mdash; Thanks!</h1>
<p class="lead">We received your request and will match it with local pros serving your Florida county.</p>
<p><a class="btn btn-primary" href="/">Back to {SITE_NAME}</a></p>
<p class="small muted">Questions? Email {CONTACT_LINK}.</p>
</div></section>"""
    page = layout("thanks/", "Quote Request Received", f"Thank you for your quote request to {SITE_NAME}.", body)
    return page.replace('<meta name="viewport" content="width=device-width, initial-scale=1">',
                        '<meta name="viewport" content="width=device-width, initial-scale=1">\n<meta name="robots" content="noindex">', 1)


def guide_cards():
    blurbs = {
        "fbc-2026": "What changes on December 31, 2026: the 6005-T5 spline-groove alloy rule, wind-load engineering, setbacks, and pool bonding within 5 ft.",
        "rescreen-permit": "When replacing mesh and spline needs no permit, when frame, beam, or roof work does, and why rules differ by county.",
        "pool-safety-act": "How a pool cage can serve as a safety barrier, and why screen doors must close and latch by themselves.",
        "screen-mesh": "Phifer 18×14 vs. 20×20 No-See-Um vs. pet-resistant vs. polyester Super Screen vs. Florida Glass lower panels.",
    }
    return "\n".join(
        f'<a class="card guide-card" href="/guides/#{gid}"><h3>{e(t)}</h3><p>{e(blurbs[gid])}</p><span class="more">Read guide &rarr;</span></a>'
        for gid, t in GUIDES)


def list_cta():
    subject = "mailto:hello@floridapoolcagedirectory.com?subject=Free%20Listing%20Request"
    featured = "mailto:hello@floridapoolcagedirectory.com?subject=Featured%20County%20Sponsor%20Inquiry"
    return f"""<section class="section" id="list-your-business"><div class="wrap">
  <div class="callout">
    <div><h2>Screen pros: list your business free</h2>
    <p>Basic listings are free for Florida pool cage, screen enclosure, rescreening, and screen repair companies. Email your business name, website, city, county, and services. Featured county sponsor placements may be offered later and will always be clearly labeled <strong>Sponsored</strong> or <strong>Paid Placement</strong>.</p></div>
    <div class="callout-actions"><a class="btn btn-sun" href="{subject}">Request a free listing</a><a class="btn btn-light" href="{featured}">Ask about featured county spots</a></div>
  </div>
</div></section>"""


def build_index(listings, groups):
    total = len(listings)
    covered = sum(1 for s, _, _ in COUNTIES if groups.get(s))
    body = f"""<section class="hero"><div class="wrap hero-inner">
  <div>
    <p class="kicker kicker-light">Florida's pool cage &amp; screen enclosure directory</p>
    <h1>Find pool cage rescreening pros, estimate costs, and pick the right screen.</h1>
    <p class="lead">Free rescreening cost estimates, DIY screen repair material tips, and plain-English 2026 Florida code guides, plus a county-by-county directory of local pool cage and screen enclosure companies.</p>
    <div class="quick-jumps">
      <a class="btn btn-sun" href="#rescreen-estimator">Rescreen Cost Estimator</a>
      <a class="btn btn-light" href="#mesh-finder">DIY Mesh &amp; Repair Finder</a>
      <a class="btn btn-light" href="/guides/">2026 Florida Code &amp; Guides</a>
      <a class="btn btn-light" href="#counties">Browse Counties</a>
      <a class="btn btn-light" href="#quote-request">Request Free Local Quotes</a>
    </div>
  </div>
  <form class="county-jump" id="county-jump">
    <label for="county-select"><strong>Jump to your county</strong></label>
    <select id="county-select" required>
      <option value="">Choose a Florida county&hellip;</option>
      {county_options()}
    </select>
    <button class="btn btn-primary" type="submit">Go</button>
    <p class="small">{total} verified listings across {covered} counties &middot; <a href="#counties">browse all 67</a></p>
  </form>
</div></section>

{ESTIMATOR}
{MESH_FINDER}

<section class="section" id="guides"><div class="wrap">
  <p class="kicker">2026 Florida Code &amp; Guides</p>
  <h2>Pool cage rules and screen choices, explained</h2>
  <div class="grid grid-4">{guide_cards()}</div>
  <p><a class="btn btn-outline" href="/guides/">See all 2026 Florida pool cage guides</a></p>
</div></section>

<section class="section section-alt" id="counties"><div class="wrap">
  <p class="kicker">Provider Directory</p>
  <h2>Pool cage &amp; screen enclosure companies by county</h2>
  <p>Browse all 67 Florida counties, or check any contractor right away on the <a href="{DBPR}" target="_blank" rel="noopener noreferrer">official Florida DBPR license search</a> before hiring.</p>
  <label class="small" for="county-filter">Filter counties</label>
  <input type="search" id="county-filter" class="search" placeholder="Type a county name, e.g. Hillsborough" autocomplete="off">
  <div class="county-grid" id="county-grid">
  {county_grid(groups)}
  </div>
  <p class="empty" id="county-empty" hidden>No county matches that name.</p>
</div></section>

{sister_card()}
{quote_form()}

{list_cta()}
"""
    return layout("", "Florida Pool Cage Directory | Rescreening Costs, Screen Mesh & County Directory",
                  "Florida pool cage and screen enclosure directory with a rescreening cost estimator, DIY screen mesh and repair finder, 2026 Florida Building Code guides, and pool cage rescreening companies in all 67 counties.", body)


def build_counties_hub(groups):
    body = hero("Provider Directory", "Pool Cage & Screen Companies by Florida County",
                "All 67 Florida counties have a page. Counties without listings yet show a free listing callout.")
    body += f"""<section class="section"><div class="wrap">
  <label class="small" for="county-filter">Filter counties</label>
  <input type="search" id="county-filter" class="search" placeholder="Type a county name" autocomplete="off">
  <div class="county-grid" id="county-grid">
  {county_grid(groups)}
  </div>
  <p class="empty" id="county-empty" hidden>No county matches that name.</p>
</div></section>
{list_cta()}"""
    return layout("counties/", "Pool Cage & Screen Companies by County", "Browse pool cage rescreening, screen enclosure, and screen repair companies in all 67 Florida counties.", body)


def build_county_page(slug, name, region, items):
    n = len(items)
    body = hero(f"{name} County · {region} Florida", f"{name} County Pool Cage & Screen Enclosure Companies",
                e(f"Pool cage rescreening, screen enclosure, and screen repair companies serving {name} County, Florida."))
    if n:
        cards = "\n".join(listing_card(i, slug) for i in items)
        listing_block = f"""<label class="small" for="listing-filter">Search {e(name)} County listings</label>
  <input type="search" id="listing-filter" class="search" placeholder="Search by name, city, or service" autocomplete="off">
  <div class="grid grid-3 listings" id="listing-grid">
  {cards}
  </div>
  <p class="empty" id="listing-empty" hidden>No listings match. Try a different search.</p>"""
    else:
        subj = f"Free%20Listing%20Request%20-%20{name.replace(' ', '%20').replace('.', '')}%20County"
        listing_block = f"""<div class="callout callout-empty">
    <div><h3>List Your Business Free</h3><p>We don't have verified pool cage or screen enclosure listings in {e(name)} County yet. If you rescreen, repair, or build pool cages and screen enclosures here, email {CONTACT_LINK} with your business name, website, city, and services to be added for free.</p></div>
    <a class="btn btn-sun" href="mailto:{CONTACT}?subject={subj}">List Your Business Free</a>
  </div>"""
    nearby = ""
    same = [(s, nm) for s, nm, r in COUNTIES if r == region and s != slug]
    if same:
        nearby = '<p class="nearby">Other counties in ' + e(region) + ' Florida: ' + " · ".join(
            f'<a href="/counties/{s}/">{e(nm)}</a>' for s, nm in sorted(same, key=lambda x: x[1])) + "</p>"
    body += f"""<section class="section"><div class="wrap">
  {dbpr_note(name)}
  <h2>{n} pool cage &amp; screen listing{'s' if n != 1 else ''} in {e(name)} County</h2>
  {listing_block}
  <p class="small muted">Listings summarize what each company states on its own website as of {UPDATED}. We do not verify licenses, insurance, or reviews. Check the DBPR license search above before hiring.</p>
  {nearby}
  <p><a href="/counties/">&larr; All 67 counties</a> · <a href="/#rescreen-estimator">Rescreen cost estimator</a> · <a href="/#mesh-finder">DIY mesh finder</a> · <a href="/guides/">2026 Florida guides</a></p>
</div></section>
{quote_form(slug, name, "h2")}
{sister_card()}
{list_cta()}"""
    return layout(f"counties/{slug}/", f"{name} County Pool Cage Rescreening & Screen Enclosure Companies",
                  f"Pool cage rescreening, screen enclosure, and screen repair companies in {name} County, Florida, with a link to verify Florida DBPR contractor licenses.", body)


GUIDE_BODY = """
<article class="guide" id="fbc-2026">
<h2>9th Edition (2026) Florida Building Code &amp; Screen Enclosures</h2>
<p>The Florida Building Code, 9th Edition (2026) takes effect statewide on <strong>December 31, 2026</strong>. Permit applications submitted on or after that date are reviewed under the new edition; applications submitted before it generally stay under the 8th Edition (2023). If you are planning a new pool cage, a rebuild, or structural repairs, the edition that applies depends on your permit submittal date, so ask your building department.</p>
<h3>New aluminum alloy rule for spline-groove members</h3>
<p>The biggest screen-enclosure change is in <strong>FBC Section 2002.1.1</strong>. Aluminum used for structural members that contain spline grooves (the channels that hold the screen) must be <strong>6005-T5 alloy</strong> or an alloy with a greater standard of performance. The supplier must list the alloy of structural aluminum extrusions on bills of lading, invoices, or other approved documentation, and that documentation must be available to the building official or inspector on request. Stronger alloys were already common engineering practice; the new rule adds a paper trail. If documentation is missing or does not match the approved plans, an inspection can fail.</p>
<h3>Wind-load engineering</h3>
<p>A pool cage is a structure designed for hurricane wind. Screen enclosures are designed under FBC-Building Section 2002, which sets design pressures by wind speed and exposure. For homes, the Residential code allows Section 2002 or the Aluminum Association of Florida (AAF) <em>Guide to Aluminum Construction in High Wind Areas</em>. Site-specific engineering is needed when a design falls outside what the guide covers. In Miami-Dade and Broward (the High-Velocity Hurricane Zone), additional HVHZ provisions apply. Extruded aluminum members also have a minimum wall thickness of 0.040 inch.</p>
<h3>Setbacks</h3>
<p>How close a pool cage can sit to a property line is a local zoning question, and it varies by city and county. Setbacks are often measured to the outside of the screen, and cages are commonly prohibited inside platted drainage or utility easements. Check with your local zoning office and your HOA before signing a contract for a new or expanded enclosure.</p>
<h3>Pool bonding within 5 feet</h3>
<p>Fixed metal parts within 5 feet horizontally of the inside walls of the pool (and within 12 feet vertically above the maximum water level) generally must be connected to the pool's equipotential bonding grid, typically with a solid copper conductor of at least 8 AWG. Aluminum cage posts, frames, and rails in that zone are treated the same way. Bonding is electrical work and should be handled by a qualified, licensed electrical contractor.</p>
<p class="small muted">Sources checked December 2026: 2026 Florida Building Code Section 2002.1.1 (ICC), Pinellas County notice on the December 31, 2026 effective date, and Florida engineering guidance on screen enclosure setbacks, wind design, and bonding. This is general information, not engineering or legal advice.</p>
</article>

<article class="guide" id="rescreen-permit">
<h2>Do You Need a Permit to Rescreen a Pool Cage in Florida?</h2>
<p><strong>Usually not for screen-only work, but always confirm locally.</strong> In most Florida counties, replacing torn screen mesh and spline on an existing pool cage, without changing the frame, does not require a building permit. The answer changes when the work touches the structure.</p>
<h3>Typically no permit (screen and spline only)</h3>
<ul>
  <li>Replacing one or several torn or sun-rotted screen panels</li>
  <li>Rescreening an entire existing cage with the same type of screen</li>
  <li>Replacing old or shrunken spline</li>
</ul>
<h3>Typically a permit (structural or frame work)</h3>
<ul>
  <li>Building a new pool cage or screen room</li>
  <li>Replacing or adding roof beams, columns, purlins, or the super gutter</li>
  <li>Rebuilding a cage after hurricane damage, or extending or raising an enclosure</li>
  <li>Changing the enclosure design, such as adding solid roof panels or converting walls</li>
</ul>
<h3>County-by-county differences</h3>
<p>Florida building departments set their own permitting practices, and some draw the line differently, for example by project value, by whether fasteners or anchors are replaced, or after a declared storm when damaged structures are inspected. Rules can also differ between a county and the cities inside it. Before work starts, call the building department that serves your address (county or city) and describe the job. A reputable contractor will tell you whether a permit is needed and pull it when it is.</p>
<p>Also remember that a pool cage often serves as the required pool safety barrier. If screen doors, latches, or lower panels are replaced, the enclosure should still meet the barrier rules described in the next guide.</p>
</article>

<article class="guide" id="pool-safety-act">
<h2>Florida Residential Swimming Pool Safety Act &amp; Screen Doors</h2>
<p>The Florida Residential Swimming Pool Safety Act (Chapter 515, Florida Statutes) is meant to prevent young children from getting into residential pools unsupervised. Before a new residential pool is filled, it must have at least one approved safety feature, and a screen enclosure around the pool is one common option in Florida.</p>
<h3>What a barrier must do</h3>
<p>Under Section 515.29, a residential swimming pool barrier must be at least 4 feet high on the outside and must not have gaps, openings, or features that would let a young child crawl under, squeeze through, or climb over it. Gates that provide access to the pool must open outward, away from the pool, and be self-closing and equipped with a self-latching locking device. If the release is placed where a young child could reach it over the top or through an opening, it must be on the pool side.</p>
<h3>Screen doors as part of the barrier</h3>
<p>Chapter 515 does not single out screen enclosures by name, but a cage that surrounds the pool can serve as the barrier when it meets these requirements. In practice, that means the screen doors leading into the cage should swing outward (away from the pool), close by themselves, and latch by themselves. The Florida Building Code's residential pool provisions add details such as a maximum gap under the barrier and latch-height rules.</p>
<h3>Quick homeowner check</h3>
<ul>
  <li>Open each screen door a few inches and let go. It should close and latch on its own, every time.</li>
  <li>Check that the door is not sagging, dragging, or leaving a gap at the bottom or sides.</li>
  <li>Make sure the latch or closer was not removed, tied back, or propped open.</li>
  <li>After a rescreen or storm repair, re-test every door before kids or pets use the yard.</li>
</ul>
<p>If a closer or latch no longer works, replace or adjust it promptly. Door closers and latches made for screen doors are widely available, and a rescreening company can rehang and adjust a sagging door.</p>
</article>

<article class="guide" id="screen-mesh">
<h2>Choosing the Right Screen Mesh for Florida Sun &amp; Storms</h2>
<p>Florida sun, humidity, salt air, afternoon storms, and hurricane season are hard on pool cage screens. The mesh you choose affects visibility, airflow, bug protection, pet resistance, and price.</p>
<ul>
  <li><strong>Standard fiberglass (18&times;14):</strong> the most common pool cage screen. Good visibility and airflow, widely available, and usually the lowest cost. A good default for most cages.</li>
  <li><strong>20&times;20 No-See-Um:</strong> a tighter weave that keeps out tiny biting midges (no-see-ums) and more pollen and debris. It lets slightly less air and light through and usually costs a bit more.</li>
  <li><strong>Pet-resistant screen:</strong> thicker, stronger strands designed to stand up to claws and pets pushing against panels. It is heavier-looking and costs more, and is popular on lower panels where dogs and cats reach.</li>
  <li><strong>Polyester Super Screen:</strong> a heavy polyester mesh that is stronger and more tear-resistant than standard fiberglass, often chosen for wind, storms, and high-traffic areas. It costs more and can look slightly darker.</li>
  <li><strong>Florida Glass lower panels:</strong> clear vinyl panels, often installed on the lower wall sections, that block wind and rain and give a clear view. They reduce airflow, can trap heat, and cost more than screen.</li>
</ul>
<h3>Florida lifespan tips</h3>
<ul>
  <li>Rinse screens and frames periodically to remove salt, pollen, and dirt, especially near the coast.</li>
  <li>Trim trees and palms back from the cage so fronds do not rub or fall on panels.</li>
  <li>Check spline: shrunken or brittle spline lets panels loosen and blow out in storms.</li>
  <li>Before a hurricane, follow your local guidance; after a storm, inspect for torn panels, bent framing, and loose anchors before rescreening.</li>
  <li>Many homeowners mix meshes, such as pet-resistant or Florida Glass on lower panels and standard or no-see-um screen above.</li>
</ul>
<p>Use the <a href="/#mesh-finder">DIY Mesh &amp; Repair Finder</a> to match a repair to materials, or the <a href="/#rescreen-estimator">Rescreening Cost Estimator</a> to compare mesh choices for a professional job.</p>
</article>
"""

def build_guides():
    toc = " · ".join(f'<a href="#{gid}">{e(t)}</a>' for gid, t in GUIDES)
    body = hero("2026 Florida Code & Guides", "2026 Florida Pool Cage Code & Guides",
                "Plain-English guides for Florida pool cage owners: the 9th Edition (2026) Florida Building Code, rescreening permits, pool barrier screen doors, and choosing screen mesh.")
    body += f"""<section class="section"><div class="wrap prose">
<p class="toc">{toc}</p>
<div class="note">These guides are general information, not professional advice. Always confirm requirements with your local building department and follow product instructions.</div>
{GUIDE_BODY}
</div></section>"""
    body = body.replace('</div></section>', '</div></section>\n' + sister_card(), 1)
    return layout("guides/", "2026 Florida Pool Cage Code & Guides",
                  "Florida pool cage guides: the 9th Edition (2026) Florida Building Code for screen enclosures, whether rescreening needs a permit, the Residential Swimming Pool Safety Act and screen doors, and choosing screen mesh.", body)


def legal_hero(kicker, title, lead, updated=None):
    return f"""<section class="page-hero"><div class="wrap">
<p class="kicker">{e(kicker)}</p>
<h1>{e(title)}</h1>
<p class="lead">{lead}</p>
<p class="verified">Effective / Last updated: {updated or UPDATED}</p>
</div></section>"""


def build_privacy():
    body = legal_hero("Your privacy", "Privacy Policy", "What information Florida Pool Cage Directory may receive and how we use it.", updated="December 25, 2026")
    body += f"""<section class="section"><div class="wrap prose">
<h2>About this website</h2>
<p>Florida Pool Cage Directory (<a href="{BASE_URL}">floridapoolcagedirectory.com</a>) is a static informational website. It has <strong>no user accounts, no logins, and no payment processing</strong>. The estimator and material finder run entirely in your browser; the choices you make are not sent to us. You can browse every page without signing up or giving us personal information.</p>

<h2>Information we may collect</h2>
<ul>
  <li><strong>Emails you send us.</strong> If you email {CONTACT_LINK}, we receive your email address, anything you write, and any listing details you include (such as a business name, website, location, and services). We use this only to respond and to verify, update, correct, or remove listings.</li>
  <li><strong>Basic technical logs.</strong> Our hosting provider, GitHub Pages, may automatically record basic technical information such as IP addresses, browser type, and pages requested, for security and operations, under GitHub's own privacy practices.</li>
  <li><strong>Quote requests you submit.</strong> If you use the <strong>Request Free Local Quotes</strong> form on our homepage or a county page, the quote form runs locally in your browser and opens a pre-filled email in your own email app, addressed to {CONTACT_LINK}. No third-party form processor receives your data. Nothing reaches us unless you choose to send that email; if you do, we receive the name, email address or phone number, Florida county, service needed, and any project details you entered (plus your email address, which your email app includes as the sender).</li>
  <li><strong>No analytics.</strong> We do not currently use analytics trackers.</li>
</ul>

<h2>How we use quote requests</h2>
<p>We use quote request information only to connect you with local Florida service providers serving your county so they can send you a quote, and to respond to you about your request. We may share the details you submitted with local companies serving your county for that purpose. We <strong>never sell</strong> your information to data brokers. You can email {CONTACT_LINK} anytime to ask us to delete your request, and we will delete it.</p>

<h2>No sale of personal data (Florida Digital Bill of Rights)</h2>
<p>We do <strong>not sell</strong> personal data, and we do <strong>not sell sensitive personal data</strong>, as those terms are used in the Florida Digital Bill of Rights, including Florida Statutes &sect; 501.715. If we add privacy-friendly analytics or advertising in the future, we will update this page to describe them.</p>

<h2>External and affiliate links</h2>
<p>This directory links to third-party websites, including screen companies, retailers such as Amazon (including affiliate links), and the Florida DBPR. Those sites have their own privacy policies and may use cookies, and we are not responsible for their practices.</p>

<h2>Audience &amp; children's privacy</h2>
<p>This site is intended for adults (18 and older), such as homeowners and screen professionals. We do not knowingly collect personal information from children under 13 (COPPA). If you believe a child under 13 has sent us personal information, email {CONTACT_LINK} and we will delete it.</p>

<h2>Corrections and deletion</h2>
<p>You can ask us to correct or delete information you sent us (including a quote request), or to correct or remove a listing, at any time by emailing {CONTACT_LINK}.</p>

<h2>Changes to this policy</h2>
<p>If we change how the site handles information, we will update this page and the date above.</p>

<h2>Contact</h2>
<p>Privacy questions: {CONTACT_LINK}. See also our <a href="/terms/">Terms of Use &amp; Disclaimer</a> and <a href="/disclosure/">Affiliate &amp; Sponsorship Disclosure</a>.</p>
</div></section>"""
    return layout("privacy/", "Privacy Policy", "Privacy Policy for Florida Pool Cage Directory: a static site with no accounts or payments, no sale of personal data under Fla. Stat. 501.715, and contact details.", body)


def build_terms():
    body = legal_hero("Please read", "Terms of Use & Directory Disclaimer", "By using Florida Pool Cage Directory, you agree to these terms.")
    body += f"""<section class="section"><div class="wrap prose">
<h2>Independent informational directory (no affiliation)</h2>
<p>Florida Pool Cage Directory is an independent informational directory. It is <strong>not</strong> affiliated with, endorsed by, or sponsored by Phifer, Super Screen, any screen or aluminum manufacturer, or the Florida Department of Business and Professional Regulation (DBPR). Brand and agency names appear only to help homeowners identify materials and official resources. All trademarks belong to their respective owners.</p>

<h2>Informational only</h2>
<p>Estimators, material suggestions, cost ranges, permit notes, and guides are <strong>general informational content only</strong>. They are not professional, engineering, construction, permitting, or legal advice. Working on pool cage roofs and high panels involves ladders and heights. Building codes, permits, and pool barrier rules vary by location and change over time. Confirm requirements with your local building department and consult a qualified contractor when appropriate.</p>

<h2>No endorsement or license guarantee</h2>
<p>Listings are compiled from public information on each company's own website. We do <strong>not</strong> endorse any listed company, and we do <strong>not</strong> guarantee that any company is licensed, insured, or qualified. Being listed does not mean a company holds a Florida license. Verify licenses yourself on the <a href="{DBPR}" target="_blank" rel="noopener noreferrer">official Florida DBPR license search</a>, and check references and insurance before hiring.</p>

<h2>Prices and third-party details ("AS IS")</h2>
<p>Price ranges, product details, and company details are estimates or summaries as of their review date, may change without notice, and are provided <strong>"AS IS"</strong>. Confirm current details directly with the retailer or contractor.</p>

<h2>Copyright / DMCA &amp; listing takedown</h2>
<ul>
  <li>Businesses that submit a listing confirm they are authorized to represent that business and permit us to display the submitted business information.</li>
  <li><strong>Listing corrections or removal:</strong> any business or trademark holder may email {CONTACT_LINK} at any time to claim, correct, or request prompt removal of a listing.</li>
  <li><strong>Copyright complaints:</strong> if you believe content on this site infringes your copyright, email {CONTACT_LINK} with the URL of the material, a description of the copyrighted work, your contact information, a statement that you have a good-faith belief the use is not authorized, a statement that the information in your notice is accurate, and your physical or electronic signature. We will review and respond promptly, including removing material where appropriate.</li>
  <li>We reserve the right to edit, decline, or remove any listing at our discretion.</li>
</ul>

<h2>External links</h2>
<p>Links to third-party websites are provided for convenience. We do not control and are not responsible for their content, availability, or practices.</p>

<h2>No warranties &amp; limitation of liability</h2>
<p>This website and its content are provided <strong>"AS IS"</strong> and "as available," without warranties of any kind, express or implied, including accuracy, completeness, or fitness for a particular purpose. To the fullest extent permitted by Florida law, Florida Pool Cage Directory and its operators are not liable for any direct, indirect, incidental, special, or consequential loss or damage arising from your use of this site, reliance on its content, or dealings with any listed company or linked website.</p>

<h2>Indemnification</h2>
<p>You agree to indemnify and hold harmless Florida Pool Cage Directory and its operators from any claims, losses, liabilities, and expenses (including reasonable attorneys' fees) arising out of your use of this site, your violation of these terms, or any listing information you submit, to the extent permitted by law.</p>

<h2>Governing law &amp; venue</h2>
<p>These terms are governed by the laws of the State of Florida, without regard to conflict-of-law rules. Any dispute arising out of or relating to this site or these terms shall be brought exclusively in the state or federal courts located in Hillsborough County, Florida, and you consent to the jurisdiction of those courts.</p>

<h2>Changes to these terms</h2>
<p>We may update these terms from time to time. Changes take effect when posted on this page.</p>

<h2>Contact</h2>
<p>Questions: {CONTACT_LINK}. See also our <a href="/privacy/">Privacy Policy</a> and <a href="/disclosure/">Affiliate &amp; Sponsorship Disclosure</a>.</p>
</div></section>"""
    return layout("terms/", "Terms of Use & Disclaimer", "Terms of Use and Directory Disclaimer for Florida Pool Cage Directory: informational only, no endorsement or license guarantee, DMCA takedown, Florida law and Hillsborough County venue.", body)


def build_disclosure():
    body = legal_hero("Transparency", "Affiliate & Sponsorship Disclosure", "How Florida Pool Cage Directory may be supported, explained in plain English.")
    body += f"""<section class="section"><div class="wrap prose">
<div class="note"><strong>As of {UPDATED}:</strong> <strong>As an Amazon Associate I earn from qualifying purchases.</strong> Outbound Amazon links in our Screen Mesh &amp; DIY Repair Material Finder carry our affiliate tag and are marked clearly nearby. No paid or sponsored local directory placements are currently active.</div>

<h2>Free for homeowners and businesses</h2>
<p>The directory, estimator, and guides are free for Florida homeowners, and basic listings are free for pool cage, screen enclosure, and rescreening companies.</p>

<h2>Affiliate links</h2>
<p>To help keep the site free, some outbound product links, such as the Amazon search links in the Screen Mesh &amp; DIY Repair Material Finder, are affiliate links through the Amazon Services LLC Associates Program. <strong>As an Amazon Associate I earn from qualifying purchases.</strong> If you buy through an affiliate link, we may earn a small commission at no extra cost to you. In line with the U.S. Federal Trade Commission (FTC) Endorsement Guides, affiliate links carry a clear nearby disclosure and use <code>rel="sponsored"</code>. Buying is always your choice, and you can go directly to any retailer instead.</p>

<h2>Sponsored and featured placements</h2>
<p>We may offer paid or featured county placements to screen companies in the future. Our labeling policy:</p>
<ul>
  <li>Every paid listing will be clearly labeled <strong>"Sponsored"</strong> or <strong>"Paid Placement"</strong> on the listing itself, not only described as "Featured."</li>
  <li>Paid placement only means a company paid for visibility. It <strong>never</strong> means the company is licensed, insured, vetted, or endorsed by us.</li>
  <li>Payment will not change estimator results, material suggestions, or guide content.</li>
</ul>

<h2>Our approach</h2>
<p>We aim to list companies and describe materials because they are useful to Florida pool cage owners, not because of any payment. If this changes, we will update this page.</p>

<h2>Contact</h2>
<p>Questions: {CONTACT_LINK}. See also our <a href="/privacy/">Privacy Policy</a> and <a href="/terms/">Terms of Use &amp; Disclaimer</a>.</p>
</div></section>"""
    return layout("disclosure/", "Affiliate & Sponsorship Disclosure", "Affiliate and Sponsorship Disclosure for Florida Pool Cage Directory: Amazon Associate statement, FTC affiliate disclosure, and Sponsored / Paid Placement labeling policy.", body)

def build_404():
    body = """<section class="section"><div class="wrap prose"><h1>Page not found</h1><p>That page doesn't exist. Try the <a href="/">homepage</a> or browse <a href="/counties/">all 67 counties</a>.</p></div></section>"""
    return layout("404", "Page not found", "Page not found.", body)


CSS = r""":root{--navy:#1e293b;--navy-2:#334155;--teal:#0f766e;--teal-d:#115e59;--aqua:#e6f5f2;--sun:#f4b942;--sun-d:#dfa12a;--bg:#f6f8f8;--ink:#1f2d33;--muted:#5b6b72;--line:#d9e2e2;--card:#fff;--radius:16px;--shadow:0 1px 2px rgba(30,41,59,.06),0 8px 24px rgba(30,41,59,.07)}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;color:var(--ink);background:var(--bg);line-height:1.6;font-size:16px}
h1,h2,h3{color:var(--navy);line-height:1.2;margin:0 0 .5em;letter-spacing:-.01em}
h1{font-size:clamp(1.9rem,4.6vw,3rem)}h2{font-size:clamp(1.4rem,3vw,1.9rem)}h3{font-size:1.15rem}
a{color:var(--teal-d)}a:hover{color:var(--navy)}
.wrap{max-width:1140px;margin:0 auto;padding:0 18px}
.skip{position:absolute;left:-999px;top:0;background:#fff;padding:8px 12px;z-index:10}.skip:focus{left:8px}
.site-header{background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:5}
.header-inner{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding-top:10px;padding-bottom:10px}
.brand{display:flex;align-items:center;gap:9px;font-weight:800;color:var(--navy);text-decoration:none;font-size:1.12rem}
.logo{width:34px;height:34px;flex:none}
.nav{display:flex;gap:4px 14px;flex-wrap:wrap}
.nav a{color:var(--navy-2);text-decoration:none;font-weight:600;font-size:.94rem;padding:4px 2px;border-bottom:2px solid transparent}
.nav a:hover,.nav a[aria-current=page]{border-bottom-color:var(--teal);color:var(--navy)}
.hero{background:linear-gradient(150deg,#1e293b 0%,#1e3a3f 45%,#0f766e 100%);color:#edf8f6;padding:48px 0 44px}
.hero h1{color:#fff}.hero .lead{color:#d8f1ec}
.hero-inner{display:grid;gap:28px;grid-template-columns:1fr}
@media(min-width:900px){.hero-inner{grid-template-columns:1.6fr 1fr;align-items:center}}
.kicker{text-transform:uppercase;letter-spacing:.08em;font-size:.78rem;font-weight:800;color:var(--teal-d);margin:0 0 8px}
.kicker-light{color:#b9ece3}
.lead{font-size:1.12rem;max-width:60ch}
.quick-jumps{display:flex;gap:10px;flex-wrap:wrap;margin-top:20px}
.county-jump{background:#fff;color:var(--ink);border-radius:var(--radius);padding:20px 22px;box-shadow:var(--shadow);display:grid;gap:10px}
.county-jump label{color:var(--navy)}
.county-jump a{color:var(--teal-d)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:10px 16px;border-radius:11px;font-weight:700;text-decoration:none;border:2px solid transparent;font-size:.95rem;cursor:pointer;font-family:inherit;min-height:44px}
.btn-sm{padding:7px 12px;font-size:.88rem;min-height:38px}
.btn-primary{background:var(--teal);color:#fff}.btn-primary:hover{background:var(--teal-d);color:#fff}
.btn-outline{border-color:var(--teal);color:var(--teal-d);background:#fff}.btn-outline:hover{background:var(--aqua)}
.btn-sun{background:var(--sun);color:#3b2a00}.btn-sun:hover{background:var(--sun-d);color:#3b2a00}
.btn-light{background:rgba(255,255,255,.14);border-color:rgba(255,255,255,.6);color:#fff}.btn-light:hover{background:#fff;color:var(--navy)}
.section{padding:42px 0}.section-alt{background:#fff;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.section[id],section[id]{scroll-margin-top:76px}
.page-hero{background:linear-gradient(160deg,#e6f5f2,#f6f8f8);padding:36px 0 28px;border-bottom:1px solid var(--line)}
.verified{display:inline-block;margin:6px 0 0;font-size:.85rem;color:var(--navy);background:#fff;border:1px solid var(--line);border-radius:999px;padding:2px 10px}
.tool{background:#fff;border:1px solid var(--line);border-radius:20px;padding:24px;box-shadow:var(--shadow)}
.section-alt .tool{background:var(--bg)}
.tool-head p:last-child{color:var(--muted);max-width:70ch}
.tool-grid{display:grid;gap:20px;grid-template-columns:1fr;margin-top:10px}
@media(min-width:820px){.tool-grid{grid-template-columns:1fr 1fr}}
.fields{display:grid;gap:14px;align-content:start}
label{display:grid;gap:5px;font-weight:600;color:var(--navy);font-size:.95rem}
input[type=number],select,input[type=search]{font:inherit;font-weight:400;padding:11px 13px;border:1.5px solid #b9cbc9;border-radius:10px;background:#fff;color:var(--ink);width:100%;min-height:44px}
input:focus,select:focus{outline:3px solid rgba(15,118,110,.25);border-color:var(--teal)}
.two{display:grid;gap:12px;grid-template-columns:1fr 1fr}
.radios{border:1.5px solid var(--line);border-radius:10px;padding:8px 12px 10px;margin:0;display:grid;gap:6px}
.radios legend{font-weight:700;color:var(--navy);font-size:.92rem;padding:0 4px}
.radios label{display:flex;align-items:center;gap:8px;font-weight:500;color:var(--ink)}
.radios.two{grid-template-columns:1fr}
fieldset.two{grid-template-columns:1fr}
.volume-helper{background:var(--aqua);border-radius:10px;padding:8px 12px}
.volume-helper summary{cursor:pointer;font-weight:600;color:var(--teal-d)}
.helper-grid{display:grid;gap:10px;grid-template-columns:repeat(3,1fr);margin-top:10px}
.linklike{background:none;border:0;color:var(--teal-d);font:inherit;font-weight:700;text-decoration:underline;cursor:pointer;padding:0}
.result{background:linear-gradient(160deg,#f1f8f6,#e6f5f2);border:1px solid #c3e4dd;border-radius:14px;padding:18px 20px}
.result h3{margin-bottom:.4em}
.big{font-size:clamp(1.8rem,4vw,2.4rem);font-weight:800;color:var(--teal-d);line-height:1.1;margin:.1em 0}
.result-row{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:8px 0 12px}
.result-box{background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.result-box small{display:block;margin-top:4px;color:var(--muted)}
.result-box span{display:block;font-size:.8rem;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);font-weight:700}
.reminder{background:#fff8e6;border:1px solid #f3d58a;border-radius:10px;padding:10px 12px;font-size:.92rem;margin-top:10px}
.breakdown{width:100%;border-collapse:collapse;font-size:.95rem;background:#fff;border-radius:10px;overflow:hidden}
.breakdown th,.breakdown td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left}
.breakdown td:last-child,.breakdown th:last-child{text-align:right;white-space:nowrap}
.breakdown tfoot td{font-weight:800;color:var(--navy)}
.links-row{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
.grid{display:grid;gap:18px;grid-template-columns:1fr}
@media(min-width:640px){.grid-3,.grid-4{grid-template-columns:repeat(2,1fr)}}
@media(min-width:960px){.grid-3{grid-template-columns:repeat(3,1fr)}.grid-4{grid-template-columns:repeat(4,1fr)}}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:18px;box-shadow:var(--shadow);display:flex;flex-direction:column}
.card h3{margin-bottom:.3em}.card p{margin:.35em 0}
.card-top{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}
.badge{display:inline-block;font-size:.75rem;font-weight:700;padding:2px 9px;border-radius:999px;background:var(--aqua);color:var(--teal-d)}
.badge-muted{background:#eef1f3;color:#5b6b76}
.meta{color:var(--muted);font-size:.9rem}.meta a{color:var(--muted)}
.chips{list-style:none;display:flex;gap:6px;flex-wrap:wrap;padding:0;margin:6px 0 0}
.chips li{font-size:.76rem;background:#f0f6f5;border:1px solid var(--line);border-radius:6px;padding:1px 7px;color:#3f5450}
.card-actions{margin-top:auto;padding-top:12px;display:flex;gap:8px;flex-wrap:wrap}
.guide-card{text-decoration:none;color:var(--ink);border-top:4px solid var(--teal)}
.guide-card:hover{border-color:var(--sun-d)}
.guide-card p{color:var(--muted);font-size:.93rem}
.more{margin-top:auto;font-weight:700;color:var(--teal-d)}
.county-grid{display:grid;gap:10px;grid-template-columns:repeat(2,1fr);margin-top:12px}
@media(min-width:640px){.county-grid{grid-template-columns:repeat(3,1fr)}}
@media(min-width:960px){.county-grid{grid-template-columns:repeat(5,1fr)}}
.county-card{display:flex;flex-direction:column;background:#fff;border:1px dashed #b9cbc9;border-radius:12px;padding:10px 12px;text-decoration:none;color:var(--ink)}
.county-card.has{border:1.5px solid var(--teal);background:#f1f8f6}
.county-card:hover{box-shadow:var(--shadow)}
.county-name{font-weight:700;color:var(--navy)}
.county-count{font-size:.8rem;color:var(--muted)}
.search{max-width:420px;margin:4px 0 10px}
.note{background:#eef4f4;border:1px solid #c8dada;border-radius:12px;padding:12px 16px;margin:0 0 18px}
.note-license{background:#fff8e6;border-color:#f3d58a}
.callout{display:flex;gap:18px;align-items:center;justify-content:space-between;flex-wrap:wrap;background:var(--navy);color:#fff;border-radius:var(--radius);padding:24px 26px}
.callout h2,.callout h3{color:#fff;margin-bottom:.2em}.callout p{margin:0;color:#d9e6e5}
.callout a:not(.btn){color:#b9ece3}
.callout-actions{display:flex;gap:10px;flex-wrap:wrap}
.callout .btn-light{border-color:rgba(255,255,255,.6)}
.callout-empty{margin:8px 0 18px}
.empty{padding:20px;text-align:center;color:var(--muted)}
.nearby{font-size:.93rem}
.prose{max-width:900px}.prose ul,.prose ol{padding-left:1.3em}.prose li{margin:.3em 0}
.guide{padding:18px 0;border-bottom:1px solid var(--line);scroll-margin-top:80px}
.guide:last-child{border-bottom:0}
.toc{background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 14px}
.small{font-size:.88rem}.muted{color:var(--muted)}
.site-footer{background:var(--navy);color:#d9e6e5;padding:30px 0;margin-top:20px;font-size:.92rem}
.site-footer a{color:#ffe08a}.footer-brand{font-weight:800;color:#fff;font-size:1.05rem;margin:0 0 6px}
.footer-legal{margin-top:4px}
[hidden]{display:none!important}

/* Outdoor-living additions */
.kicker{color:var(--teal-d)}
.check{display:flex;align-items:flex-start;gap:10px;font-weight:600;color:var(--navy);background:var(--bg);border:1.5px solid var(--line);border-radius:10px;padding:10px 12px;cursor:pointer}
.check input[type=checkbox]{width:20px;height:20px;margin:2px 0 0;accent-color:var(--teal);flex:none;cursor:pointer}
.check:has(input:checked){border-color:var(--teal);background:var(--aqua)}
.range{letter-spacing:-.01em;font-variant-numeric:tabular-nums}
.spec-block{background:#fff;border:1px solid var(--line);border-left:4px solid var(--teal);border-radius:12px;padding:12px 14px;margin:10px 0}
.spec-block p{margin:.2em 0 0}
.spec-label{display:block;font-size:.76rem;text-transform:uppercase;letter-spacing:.06em;font-weight:800;color:var(--teal-d)}
.section-sister{padding:8px 0 30px}
.sister{display:flex;gap:14px 20px;align-items:center;justify-content:space-between;flex-wrap:wrap;background:linear-gradient(135deg,#f1f8f6,#e6f5f2);border:1px solid #c3e4dd;border-radius:var(--radius);padding:18px 22px}
.sister .kicker{margin-bottom:4px}
.sister-text{margin:0;font-size:1.05rem;color:var(--navy);font-weight:600}
.sister-text a{color:var(--teal-d)}
.quote-card{background:#fff;border:1px solid var(--line);border-radius:var(--radius);box-shadow:var(--shadow);padding:24px 22px;display:grid;gap:18px}
@media(min-width:900px){.quote-card{grid-template-columns:1fr 1.5fr;padding:30px 32px}}
.quote-form{display:grid;gap:14px}
.quote-form input[type=text],.quote-form textarea{font:inherit;font-weight:400;padding:11px 13px;border:1.5px solid #b9cbc9;border-radius:10px;background:#fff;color:var(--ink);width:100%;min-height:44px}
.quote-form textarea{resize:vertical;min-height:90px}
.quote-form .two{display:grid;gap:12px;grid-template-columns:1fr}
@media(min-width:640px){.quote-form .two{grid-template-columns:1fr 1fr}}
.quote-consent{margin:0;color:var(--muted)}
.quote-submit{justify-self:start}
.quote-fallback{margin:0}
.quote-noscript{margin:0}
.quote-status{background:var(--aqua);border:1.5px solid var(--teal);border-radius:12px;padding:14px 16px;color:var(--ink)}
.quote-status[hidden]{display:none}
.quote-status p{margin:0 0 10px}
.quote-status-actions{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.quote-status .quote-copy-done{font-weight:600;color:var(--teal-d)}
.quote-status textarea.quote-copy-fallback{width:100%;margin-top:10px;font:inherit;font-size:.9rem;padding:8px 10px;border:1px solid var(--line);border-radius:8px}

"""

JS = r"""(function(){
  "use strict";
  function $(id){return document.getElementById(id);}
  function num(id){var el=$(id); if(!el) return NaN; var v=parseFloat(el.value); return isFinite(v)?v:NaN;}
  function fmt(n,d){return n.toLocaleString("en-US",{maximumFractionDigits:d===undefined?0:d,minimumFractionDigits:d===undefined?0:d});}
  function money(n){return "$"+fmt(Math.round(n/10)*10);}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}

  // County jump
  var jump=$("county-jump");
  if(jump){jump.addEventListener("submit",function(ev){ev.preventDefault();var v=$("county-select").value; if(v){window.location.href=v;}});}

  // County filter
  var cf=$("county-filter"), grid=$("county-grid");
  if(cf&&grid){cf.addEventListener("input",function(){
    var q=cf.value.trim().toLowerCase(), shown=0;
    grid.querySelectorAll(".county-card").forEach(function(c){var ok=!q||c.getAttribute("data-county").indexOf(q)!==-1; c.hidden=!ok; if(ok) shown++;});
    $("county-empty").hidden=shown>0;
  });}

  // Listing filter
  var lf=$("listing-filter"), lg=$("listing-grid");
  if(lf&&lg){lf.addEventListener("input",function(){
    var q=lf.value.trim().toLowerCase(), shown=0;
    lg.querySelectorAll(".listing").forEach(function(c){var ok=!q||c.getAttribute("data-search").indexOf(q)!==-1; c.hidden=!ok; if(ok) shown++;});
    $("listing-empty").hidden=shown>0;
  });}


  // Rescreening cost estimator
  var JOBS={
    panels:{label:"1–2 torn or damaged panels", r:[100,300]},
    side:{label:"single side / elevation rescreen", r:[350,900]},
    small:{label:"full rescreen, small cage", r:[1200,2200]},
    average:{label:"full rescreen, average cage", r:[1800,3200]},
    large:{label:"full rescreen, large cage", r:[2800,4800]},
    twostory:{label:"full rescreen, two-story cage", r:[3500,6500]}
  };
  var MESH={
    standard:{label:"Standard fiberglass (Phifer 18×14)", m:1, add:[0,0]},
    noseeum:{label:"20×20 No-See-Um", m:1.10, add:[0,0]},
    pet:{label:"Pet-resistant screen", m:1.30, add:[0,0]},
    "super":{label:"Polyester Super Screen", m:1.40, add:[0,0]},
    glass:{label:"Florida Glass lower panels", m:1, add:[500,1500]}
  };
  var ef=$("est-form");
  function renderEst(){
    var out=$("est-result"); if(!out) return;
    var job=JOBS[$("est-job").value], mesh=MESH[$("est-mesh").value], door=$("est-door").checked;
    var baseLo=job.r[0], baseHi=job.r[1];
    var meshLo=Math.round(baseLo*mesh.m)+mesh.add[0], meshHi=Math.round(baseHi*mesh.m)+mesh.add[1];
    var rows='<tr><td>Base: '+esc(job.label)+'<br><small class="muted">Labor and standard screen</small></td><td>'+money(baseLo)+' – '+money(baseHi)+'</td></tr>';
    if(mesh.m!==1){rows+='<tr><td>'+esc(mesh.label)+' upgrade<br><small class="muted">About '+Math.round((mesh.m-1)*100)+'% over standard mesh</small></td><td>+ '+money(meshLo-baseLo)+' – '+money(meshHi-baseHi)+'</td></tr>';}
    if(mesh.add[1]){rows+='<tr><td>Florida Glass lower panels<br><small class="muted">Added to screened upper panels; depends on how many lower panels</small></td><td>+ '+money(mesh.add[0])+' – '+money(mesh.add[1])+'</td></tr>';}
    var lo=meshLo, hi=meshHi;
    if(door){rows+='<tr><td>Screen door rehang, closer, or latch<br><small class="muted">Keeps a pool-barrier door self-closing and self-latching</small></td><td>+ '+money(85)+' – '+money(275)+'</td></tr>'; lo+=85; hi+=275;}
    out.innerHTML='<h3>Estimated 2026 Florida cost</h3><div class="big range">'+money(lo)+' – '+money(hi)+'</div>'+
      '<p class="small muted">'+esc(job.label.charAt(0).toUpperCase()+job.label.slice(1))+' with '+esc(mesh.label)+(door?', plus screen door work':'')+'.</p>'+
      '<table class="breakdown"><thead><tr><th>Item</th><th>Estimate</th></tr></thead><tbody>'+rows+'</tbody><tfoot><tr><td>Estimated total</td><td>'+money(lo)+' – '+money(hi)+'</td></tr></tfoot></table>'+
      '<div class="reminder"><strong>Permit &amp; code reminder:</strong> replacing screen and spline on an existing frame usually does not need a permit in most Florida counties, but frame, beam, roof, or rebuild work usually does, and rules vary by county and city. Check with your local building department. If your cage is the pool safety barrier, make sure screen doors still close and latch by themselves. See our <a href="/guides/#rescreen-permit">permit guide</a> and <a href="/guides/#pool-safety-act">pool safety guide</a>.</div>';
  }
  if(ef){
    ef.addEventListener("submit",function(ev){ev.preventDefault();renderEst();});
    ["est-job","est-mesh","est-door"].forEach(function(id){var el=$(id); if(el) el.addEventListener("change",renderEst);});
    renderEst();
  }

  // DIY mesh & repair material finder
  var NEEDS={
    patch:{title:"Single panel patch / small tear", spec:"For a small hole, a self-adhesive fiberglass screen patch or a small piece of matching 18×14 fiberglass screen. For a tear across a panel, replacing the whole panel with new screen and spline usually looks and lasts better.", tip:"Patch kits are quick, but Florida UV makes patch adhesive fail sooner than a properly splined panel. Match the mesh color (charcoal is common) so the repair blends in.", q:"fiberglass screen repair patch kit"},
    "roll-standard":{title:"Full DIY panel roll – Phifer 18×14 fiberglass", spec:"Standard 18×14 fiberglass insect screen in a roll wide enough for your largest panel (common widths include 36, 48, 60, and 72 inches). Measure each panel opening and add a few inches on every side for the spline groove.", tip:"Standard fiberglass is the most common Florida pool cage screen. Replace brittle or shrunken spline at the same time, or the new panel can loosen and blow out in summer storms.", q:"Phifer 18x14 fiberglass pool screen roll"},
    "roll-noseeum":{title:"Full DIY panel roll – 20×20 No-See-Um", spec:"Tighter 20×20 mesh screen that blocks tiny biting midges (no-see-ums), fine debris, and more pollen. Choose a roll width that covers your largest panel plus spline allowance.", tip:"No-see-um screen is popular near lakes, canals, and wetlands. The tighter weave lets slightly less breeze through, so some owners use it only on sides facing water or woods.", q:"20x20 no see um screen roll"},
    "roll-pet":{title:"Full DIY panel roll – pet-resistant", spec:"Heavy-duty pet-resistant screen with thicker strands that resist claws and pushing. It is stiffer than standard fiberglass, so use the spline size recommended for pet screen.", tip:"Pet screen is most useful on lower panels where dogs and cats reach. Many Florida owners mix pet screen below with standard or no-see-um screen above.", q:"pet resistant screen roll"},
    spline:{title:"Spline & spline roller tool kit", spec:"Screen spline (vinyl cord) sized to your frame's groove, commonly around 0.140 to 0.175 inch for pool cages, plus a spline roller with convex and concave wheels and a utility knife.", tip:"Spline shrinks and hardens in Florida sun. If old spline pulls out easily or looks cracked, replace it rather than reusing it. Measure a piece of old spline or the groove before buying.", q:"screen spline roller tool kit"},
    closer:{title:"Self-closing pool-barrier screen door closer / latch", spec:"A screen door closer (pneumatic or spring) and a self-latching screen door latch or handle kit that fit your door thickness and swing direction.", tip:"If your pool cage is the safety barrier, Florida rules call for doors that open outward away from the pool and close and latch by themselves. Test each door after installing: open it a few inches, let go, and confirm it closes and latches alone.", q:"screen door closer self latching pool"}
  };
  var mf=$("mesh-form");
  function renderMesh(){
    var out=$("mesh-result"); if(!out) return;
    var n=NEEDS[$("mesh-need").value];
    var url="https://www.amazon.com/s?k="+encodeURIComponent(n.q)+"&tag=mefromdm-20";
    out.innerHTML='<h3>'+esc(n.title)+'</h3>'+
      '<div class="spec-block"><span class="spec-label">Typical spec</span><p>'+esc(n.spec)+'</p></div>'+
      '<div class="spec-block"><span class="spec-label">Florida lifespan tip</span><p>'+esc(n.tip)+'</p></div>'+
      '<div class="links-row"><a class="btn btn-primary btn-sm" href="'+url+'" target="_blank" rel="noopener noreferrer sponsored">Search on Amazon</a></div>'+
      '<p class="small muted" style="margin-top:.5rem"><em>Affiliate link: As an Amazon Associate I earn from qualifying purchases, at no extra cost to you.</em></p>';
  }
  if(mf){mf.addEventListener("submit",function(ev){ev.preventDefault();renderMesh();}); $("mesh-need").addEventListener("change",renderMesh); renderMesh();}

  // Quote request form: build a pre-filled mailto: email locally (no third-party form service)
  function qval(form,name){var el=form.elements[name]; return el?String(el.value||"").trim():"";}
  function copyText(text,done,fallbackBox){
    function fallback(){
      var ta=fallbackBox;
      if(ta){ta.hidden=false; ta.value=text; ta.focus(); ta.select();
        try{ if(document.execCommand("copy")){ done("Copied!"); return; } }catch(e){}
        done("Select the text below and copy it.");
      } else { done("Copying isn't available in this browser."); }
    }
    if(navigator.clipboard&&navigator.clipboard.writeText){
      navigator.clipboard.writeText(text).then(function(){done("Copied!");},fallback);
    } else { fallback(); }
  }
  var qforms=document.querySelectorAll("form.quote-form");
  Array.prototype.forEach.call(qforms,function(form){
    form.addEventListener("submit",function(ev){
      ev.preventDefault();
      var missing=null;
      ["name","contact","county","service"].forEach(function(n){
        var el=form.elements[n]; if(!el) return;
        var ok=qval(form,n)!=="";
        if(el.setCustomValidity) el.setCustomValidity(ok?"":"Please fill out this field.");
        if(!ok&&!missing) missing=el;
      });
      if(missing){ if(form.reportValidity) form.reportValidity(); else missing.focus(); return; }
      var to=form.getAttribute("data-quote-to");
      var kind=form.getAttribute("data-quote-kind")||"Quote";
      var name=qval(form,"name"), contact=qval(form,"contact"), county=qval(form,"county"), service=qval(form,"service"), details=qval(form,"details");
      var subj=county+" "+kind+" Quote Request";
      var body="Hello,\n\nI would like to request a free local quote.\n\n"+
        "Name: "+name+"\n"+
        "Contact (email or phone): "+contact+"\n"+
        "County: "+county+"\n"+
        "Service needed: "+service+"\n"+
        "Project details: "+(details||"(none provided)")+"\n\n"+
        "Thank you!";
      var href="mailto:"+to+"?subject="+encodeURIComponent(subj)+"&body="+encodeURIComponent(body);
      var status=form.querySelector(".quote-status");
      if(status){
        status.innerHTML='<p>Your email app should open with your quote request pre-filled to <strong>'+esc(to)+'</strong>. Didn\'t open? <a class="quote-open-link" href="'+esc(href)+'">Open email link</a> or tap <strong>Copy request text</strong> below.</p>'+
          '<div class="quote-status-actions"><button type="button" class="btn btn-primary btn-sm quote-copy">Copy request text</button><span class="quote-copy-done" aria-live="polite"></span></div>'+
          '<textarea class="quote-copy-fallback" rows="7" readonly hidden aria-label="Quote request text"></textarea>';
        status.hidden=false;
        var btn=status.querySelector(".quote-copy");
        var full="To: "+to+"\nSubject: "+subj+"\n\n"+body;
        btn.addEventListener("click",function(){
          copyText(full,function(msg){status.querySelector(".quote-copy-done").textContent=msg;},status.querySelector(".quote-copy-fallback"));
        });
      }
      window.location.href=href;
    });
    form.addEventListener("input",function(ev){ if(ev.target&&ev.target.setCustomValidity) ev.target.setCustomValidity(""); });
    form.addEventListener("change",function(ev){ if(ev.target&&ev.target.setCustomValidity) ev.target.setCustomValidity(""); });
  });
})();
"""

FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><rect width="40" height="40" rx="10" fill="#234155"/>'
           '<path d="M7 30V17c0-6 5.8-10 13-10s13 4 13 10v13" fill="none" stroke="#d7f3f1" stroke-width="2.4" stroke-linejoin="round"/>'
           '<path d="M13.5 30V17.5M20 30V7M26.5 30V17.5M7 22h26M9 13.5h22" fill="none" stroke="#8fd3cf" stroke-width="1.3"/>'
           '<path d="M5 33.5c3-2 6-2 9 0s6 2 9 0 6-2 9 0 3 1 3 1" fill="none" stroke="#ffd166" stroke-width="2.2" stroke-linecap="round"/></svg>')


def write(path, content):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    if path.endswith(".html"):
        content = add_jsonld(path, content)
    p.write_text(content, encoding="utf-8")


def main():
    listings = load_listings()
    groups = by_county(listings)
    _LD_GROUPS.clear()
    _LD_GROUPS.update(groups)
    write("index.html", build_index(listings, groups))
    write("counties/index.html", build_counties_hub(groups))
    for slug, name, region in COUNTIES:
        write(f"counties/{slug}/index.html", build_county_page(slug, name, region, groups.get(slug, [])))
    write("guides/index.html", build_guides())
    write("privacy/index.html", build_privacy())
    write("terms/index.html", build_terms())
    write("disclosure/index.html", build_disclosure())
    write("thanks/index.html", build_thanks())
    write("404.html", build_404())
    write("assets/style.css", CSS)
    write("assets/app.js", JS)
    write("assets/favicon.svg", FAVICON)
    write(".nojekyll", "")

    paths = ["", "counties/", "guides/", "privacy/", "terms/", "disclosure/"]
    paths += [f"counties/{slug}/" for slug, _, _ in COUNTIES]
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + "".join(f"  <url><loc>{html.escape(BASE_URL + p)}</loc></url>\n" for p in paths) + "</urlset>\n")
    write("sitemap.xml", sitemap)
    write("llms.txt", build_llms_txt(listings, groups))
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}sitemap.xml\n")
    covered = sum(1 for slug, _, _ in COUNTIES if groups.get(slug))
    print(f"done: {len(COUNTIES)} county pages, {len(paths) + 1} HTML pages, {len(listings)} listings across {covered} counties")


if __name__ == "__main__":
    main()
