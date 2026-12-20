#!/usr/bin/env python3
"""Generate Beat My Premium product landing pages.

Run from the repo root:  python3 tools/build_pages.py
Reads content/products.json and templates/, writes /<slug>/index.html for every product,
/insurance/index.html (hub) and sitemap.xml, then runs tools/build.py to stamp the shared
disclosure partials (site.json + partials/) into every page.

Pages never contain the licensee name: disclosures come only from the include regions.
It refuses to write a page containing an absolute or saving claim (see BANNED).
Output is committed, so Netlify needs no build step.
"""
import datetime, html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://beatmypremium.com.au"
PHONE_TEL = json.loads((pathlib.Path(__file__).resolve().parent.parent / "site.json").read_text(encoding="utf-8"))["phone_tel"]
BANNED = [r"\bcheapest\b", r"\bguarantee(d)?\b", r"beat any", r"\bbest price\b", r"\bwe will beat\b", r"\bsave \$", r"—"]

def read(p): return (ROOT / p).read_text(encoding="utf-8")
def esc(s): return html.escape(s, quote=True)
def fill(tpl, ctx):
    out = re.sub(r"\{\{(\w+)\}\}", lambda m: ctx[m.group(1)] if m.group(1) in ctx else m.group(0), tpl)
    left = re.findall(r"\{\{(\w+)\}\}", out)
    if left: sys.exit(f"Unfilled placeholders: {sorted(set(left))}")
    return out

def info_pages(products):
    """Contact, complaints and 404. Licensee details come only from include regions."""
    links = "".join(f'<li><a href="/{p["slug"]}/">{esc(p["nav"])}</a></li>' for p in products)
    contact = f'''<div class="info-grid">
<div class="info-card"><h2>Get a quote or review your renewal</h2><p>The fastest way is the enquiry form. Tell us what you have now and attach your schedule or renewal notice if you have it. An authorised representative replies within one business day by the method you choose.</p><p><a class="btn btn-amber" href="/#quote">Try to beat my premium</a></p></div>
<div class="info-card"><h2>Call us</h2><p><!-- include:phone-link --><!-- /include:phone-link --></p><p>Calls are answered by our team at Layden Insurance. If we miss you, leave a message or use the enquiry form and we will call you back.</p></div>
<div class="info-card"><h2>Email us</h2><p>New quotes and renewals: <a href="mailto:quotes@beatmypremium.com.au">quotes@beatmypremium.com.au</a></p><p>General questions: <a href="mailto:info@beatmypremium.com.au">info@beatmypremium.com.au</a></p><p class="note">Please do not email card or bank details.</p></div>
<div class="info-card"><h2>Already insured through us?</h2><p>For a claim, call the insurer on the number in your policy schedule first, then email us at <a href="mailto:info@beatmypremium.com.au">info@beatmypremium.com.au</a> so we can help you with it.</p></div>
<div class="info-card"><h2>Something not right?</h2><p>See our <a href="/complaints/">complaints process</a>. Making a complaint is free.</p></div>
</div>
<h2>Insurance we arrange</h2><ul class="related">{links}</ul>'''
    complaints = '''<h2>1. Tell us first</h2>
<p>If you are unhappy with our website, a quote, how we handled your enquiry or how we dealt with you, tell us. Most problems can be fixed quickly.</p>
<ul><li>Email <a href="mailto:info@beatmypremium.com.au?subject=Complaint">info@beatmypremium.com.au</a> with "Complaint" in the subject</li></ul>
<p>Please include your name, the type of insurance, what happened and what you would like us to do.</p>
<h2>What we will do</h2>
<ul><li>Acknowledge your complaint within one business day.</li><li>Look into it fairly and keep you updated.</li><li>Give you our response in writing within 30 calendar days. If we need longer, we will tell you why and when to expect it.</li></ul>
<p>Making a complaint is free.</p>
<h2>2. Our licensee</h2>
<!-- include:complaints-licensee --><!-- /include:complaints-licensee -->
<h2>3. If you are still not satisfied</h2>
<p>You can take your complaint to the Australian Financial Complaints Authority (AFCA). AFCA provides fair and independent financial services complaint resolution that is free to consumers. Time limits may apply, so act promptly.</p>
<ul><li>Website <a href="https://www.afca.org.au" target="_blank" rel="noopener">www.afca.org.au</a></li><li>Email <a href="mailto:info@afca.org.au">info@afca.org.au</a></li><li>Phone 1800 931 678 (free call)</li><li>Post: Australian Financial Complaints Authority, GPO Box 3, Melbourne VIC 3001</li></ul>
<h2>4. Complaints about an insurer or a claim</h2>
<p>If your complaint is about a claim decision or the policy itself, the insurer has its own complaints process, set out in the policy wording. We can help you put your complaint to the insurer.</p>
<h2>5. Privacy complaints</h2>
<p>See the <!-- include:privacy-link --><!-- /include:privacy-link -->. If you are not satisfied with the response, you can contact the Office of the Australian Information Commissioner at <a href="https://www.oaic.gov.au" target="_blank" rel="noopener">www.oaic.gov.au</a>.</p>'''
    nf = f'''<p>Here are the pages most people are looking for.</p>
<p><a class="btn btn-amber" href="/#quote">Try to beat my premium</a></p>
<h2>Insurance we arrange</h2><ul class="related">{links}<li><a href="/insurance/">All insurance</a></li></ul>
<p><a href="/contact/">Contact us</a> · <a href="/complaints/">Complaints</a></p>'''
    terms = '''<h2>1. About these terms</h2>
<p>This website, beatmypremium.com.au, is operated by Beat My Premium ("we", "us"). <!-- include:licence-line --><!-- /include:licence-line --> By using the website you agree to these terms. If you do not agree, please do not use the website.</p>
<h2>2. General information only</h2>
<p>The website gives general information about insurance and lets you ask us to review your cover. It does not take your objectives, financial situation or needs into account, and nothing on it is a recommendation that a product suits you. Read the <!-- include:fsg-link --><!-- /include:fsg-link --> and the policy documents before you decide, and speak with an authorised representative about your situation.</p>
<h2>3. Quotes and cover</h2>
<ul><li>Sending an enquiry does not put any cover in place. Your current policy stays in force until it ends or you cancel it.</li>
<li>Any cover and price depends on the insurer's assessment and the policy wording. We will try to beat your current premium, but we cannot promise a lower premium.</li>
<li>Cover starts only when the insurer confirms it in writing.</li></ul>
<h2>4. Your information</h2>
<p>Please give us full and accurate information. Wrong or missing information can affect the cover an insurer offers and whether a claim is paid. We handle your personal information in line with the <!-- include:privacy-link --><!-- /include:privacy-link -->. Please do not send card or bank details through the website or by email.</p>
<h2>5. Contact and follow-up</h2>
<p>We contact you about your enquiry by the method you chose on the form. You can unsubscribe from follow-up emails and SMS at any time using the link or instructions in the message.</p>
<h2>6. Using the website</h2>
<ul><li>Do not misuse the website, try to break its security, or submit false or automated enquiries.</li>
<li>Content on the website, including text, graphics and logos, belongs to us or our licensors. You may view and print it for your own use only.</li>
<li>Links to other websites, including insurers and our licensee, are for convenience. We are not responsible for their content.</li>
<li>The website chat collects your details and answers general questions. It does not give advice or prices.</li></ul>
<h2>7. Our responsibility</h2>
<p>We work to keep the website accurate and available, but we cannot promise it will always be error-free or uninterrupted. To the extent the law allows, we are not liable for loss arising from your use of the website. Nothing in these terms excludes, restricts or modifies any right or remedy you have under the Australian Consumer Law that cannot be excluded.</p>
<h2>8. Complaints</h2>
<p>See our <a href="/complaints/">complaints page</a>.</p>
<h2>9. Changes and governing law</h2>
<p>We may update these terms from time to time. The version on this page applies when you use the website. These terms are governed by the laws of New South Wales.</p>
<p class="note">Last updated 20/12/2026.</p>'''
    return {
        "terms": dict(crumb="Website terms", eyebrow="Terms", h1="Website terms of use",
                      lead="The rules for using beatmypremium.com.au. Any policy you take out has its own terms, set out in the policy wording.",
                      title="Website Terms of Use | Beat My Premium",
                      meta="Terms of use for the Beat My Premium website: general information only, how quotes and cover work, your information, and complaints.",
                      body=terms),
        "contact": dict(crumb="Contact", eyebrow="Contact", h1="Contact Beat My Premium",
                        lead="Send us your renewal, ask a question or get help with a policy you hold through us.",
                        title="Contact Beat My Premium | Business and Home Insurance",
                        meta="Contact Beat My Premium for business, property and home insurance quotes and renewals. Call 02 9320 2050, email quotes@beatmypremium.com.au or use the enquiry form.",
                        body=contact),
        "complaints": dict(crumb="Complaints", eyebrow="Complaints", h1="Complaints and dispute resolution",
                           lead="How to raise a complaint, what we will do, and where to go if you are not satisfied.",
                           title="Complaints and Dispute Resolution | Beat My Premium",
                           meta="How to make a complaint to Beat My Premium, our response times, our licensee's complaints officer and the Australian Financial Complaints Authority (AFCA).",
                           body=complaints),
        "404": dict(crumb="Page not found", eyebrow="Page not found", h1="We couldn't find that page",
                    lead="It may have moved.", title="Page not found | Beat My Premium",
                    meta="This page could not be found.", body=nf),
    }


def main():
    products = json.loads(read("content/products.json"))
    by_slug = {p["slug"]: p for p in products}
    version = "20261220b"  # bump when assets/bmp-pages.css or bmp-enquiry.js changes
    gaw = ('<aside class="gaw" role="note"><b>General advice only.</b> <!-- include:general-advice-warning --><!-- /include:general-advice-warning -->'
           " Cover and pricing depend on the insurer's assessment and the policy wording, and we cannot promise a lower premium.</aside>")
    page_tpl, form_tpl = read("templates/product-page.html"), read("templates/enquiry-form.html")
    link = lambda p: f'<a href="/{p["slug"]}/">{esc(p["nav"])}</a>'
    nav_links = "".join(link(p) for p in products)
    foot_b = "".join(link(p) for p in products if p["group"] == "business")
    foot_p = "".join(link(p) for p in products if p["group"] == "property")
    shell = dict(version=version, nav_links=nav_links, footer_business=foot_b, footer_property=foot_p)

    def mcta(href): return f'<a class="mcta" href="{href}">Try to beat my premium</a>'

    def write(slug, title, meta, body, jsonld, cta, robots="", cta_href="#enquire", out=None, scripts=""):
        doc = fill(page_tpl, dict(shell, seo_title=esc(title), meta_description=esc(meta), slug=slug, page_scripts=scripts,
                                  body=body, jsonld=json.dumps(jsonld, ensure_ascii=False), nav_cta=cta,
                                  robots=("\n" + robots) if robots else "", mobile_cta=mcta(cta_href)))
        if cta_href != "#enquire":
            # no form on this page: header button goes to the homepage form
            doc = doc.replace('href="#enquire" class="btn btn-amber btn-sm"', f'href="{cta_href}" class="btn btn-amber btn-sm"')
        for pat in BANNED:
            m = re.search(pat, doc, re.I)
            if m: sys.exit(f"{slug}: banned phrase '{m.group(0)}' found")
        if out == "404.html":
            doc = re.sub(r'<link rel="canonical"[^>]*>\n|<meta property="og:url"[^>]*>\n', "", doc)
        out = ROOT / (out or (slug + "/index.html"))
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(doc, encoding="utf-8")
        print("wrote", out.relative_to(ROOT))

    guides = json.loads(read("content/guides.json"))
    states = json.loads(read("content/states.json"))
    ST, state_pages = states["states"], states["pages"]
    trades = json.loads(read("content/trades.json"))["trades"]
    trade_slug = lambda t: "public-liability-insurance-" + t["slug"]
    def trade_links(skip=None):
        return ("<h2>Public liability by trade or activity</h2><ul class=\"related\">" + "".join(
            f'<li><a href="/{trade_slug(t)}/">{esc(t["title"])}</a></li>' for t in trades if t["slug"] != skip) + "</ul>")
    state_slug = lambda base, code: f"{base}-{code}"
    def state_links(base, skip=None):
        codes = [c for c in state_pages.get(base, []) if c != skip]
        if not codes: return ""
        label = by_slug[base]["nav"]
        return ("<h2>" + esc(label) + " by state</h2><ul class=\"related\">" + "".join(
            f'<li><a href="/{state_slug(base, c)}/">{esc(label)} {ST[c]["short"]}</a></li>' for c in codes) + "</ul>")
    reviewed = datetime.date.today().strftime("%d/%m/%Y")

    for p in products:
        pg = [g for g in guides if p["slug"] in g["products"]]
        guide_links = ("<h2>Guides</h2><ul class=\"related\">" + "".join(f'<li><a href="/guides/{g["slug"]}/">{esc(g["nav"])}</a></li>' for g in pg) + "</ul>") if pg else ""
        company = '<label>Business or company name<input name="company" autocomplete="organization"></label>' if p["company"] else '<input type="hidden" name="company" value="">'
        form = fill(form_tpl, dict(form_heading=esc(p["form_heading"]), product_type=esc(p["product_type"]),
                                   company_field=company, message_label=esc(p["msg"]), message_placeholder=esc(p["ph"])))
        ul = lambda xs: "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in xs) + "</ul>"
        cards = "".join(f'<div class="card"><h3>{esc(a)}</h3><p>{esc(b)}</p></div>' for a, b in p["covers"])
        faqs = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in p["faqs"])
        related = "".join(f'<li><a href="/{s}/">{esc(by_slug[s]["nav"])}</a></li>' for s in p["related"])
        name = p["nav"].lower()
        body = f'''<section class="hero"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/insurance/">Insurance</a> / <span aria-current="page">{esc(p["nav"])}</span></nav>
<span class="eyebrow">{esc(p["nav"])}</span>
<h1>{esc(p["h1"])}</h1>
<p class="lead">{esc(p["lead"])}</p>
<div class="hero-actions"><a href="#enquire" class="btn btn-amber">Try to beat my premium</a><a href="#how" class="btn btn-ghost">How it works</a></div>
<ul class="ticks">{"".join(f"<li>{esc(t)}</li>" for t in p["ticks"])}</ul>
</div></section>
<div class="wrap grid">
<div class="content">
<h2>Who it is for</h2>{ul(p["who"])}
<h2>What {esc(name)} can cover</h2><div class="cards">{cards}</div><p class="note">{esc(p["cover_note"])}</p>
<h2>What to check in your current policy</h2><p>These are common areas where policies differ. An authorised representative will go through them with you.</p>{ul(p["check"])}
<h2 id="how">{"How it works"}</h2>
<ol class="steps"><li><b>Send us your current cover.</b> Use the form on this page, and reply to our email with your schedule or renewal notice if you have it.</li><li><b>An authorised representative reviews it.</b> They contact you by the method you choose, ask what they need to know about your situation, and approach insurers.</li><li><b>You decide.</b> If they can offer an alternative, you get the details and the policy documents to read. If they cannot beat your current premium, they will tell you. No obligation either way.</li></ol>
<h2>What to have ready</h2>{ul(p["need"])}
<h2>Common questions</h2><div class="faq">{faqs}</div>
<h2>Other insurance we arrange</h2><ul class="related">{related}<li><a href="/insurance/">All insurance</a></li></ul>
{guide_links}
{state_links(p["slug"])}
{trade_links() if p["slug"] == "public-liability-insurance" else ""}
{gaw}
</div>
{form}
</div>'''
        jsonld = [
            {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "Insurance", "item": SITE + "/insurance/"},
                {"@type": "ListItem", "position": 3, "name": p["nav"], "item": f"{SITE}/{p['slug']}/"}]},
            {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faqs"]]},
            {"@context": "https://schema.org", "@type": "Service", "name": p["nav"], "serviceType": p["product_type"],
             "description": p["meta"], "url": f"{SITE}/{p['slug']}/",
             "provider": {"@type": "InsuranceAgency", "name": "Beat My Premium", "url": SITE + "/", "telephone": PHONE_TEL},
             "areaServed": {"@type": "Country", "name": "Australia"}},
        ]
        write(p["slug"], p["seo_title"], p["meta"], body, jsonld, "Enquire")

    # state pages (content/states.json): same form and disclosures, content specific to each state
    for base, codes in state_pages.items():
        p = by_slug[base]
        for code in codes:
            st = ST[code]
            slug = state_slug(base, code)
            company = '<label>Business or company name<input name="company" autocomplete="organization"></label>' if p["company"] else '<input type="hidden" name="company" value="">'
            form = fill(form_tpl, dict(form_heading=esc(p["form_heading"]) + " in " + st["short"], product_type=esc(p["product_type"]),
                                       company_field=company, message_label=esc(p["msg"]), message_placeholder=esc(p["ph"])))
            cards = "".join(f'<div class="card"><h3>{esc(a)}</h3><p>{esc(b)}</p></div>' for a, b in p["covers"])
            ul = lambda xs: "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in xs) + "</ul>"
            if base == "public-liability-insurance":
                h1 = f"Public liability insurance in {st['name']}"
                title = f"Public Liability Insurance {st['short']} | Quotes Reviewed | Beat My Premium"
                meta = (f"Public liability insurance for {st['short']} businesses and sole traders. Send your current policy and an authorised "
                        f"representative will try to beat your premium. Cover across {st['name']}. No obligation.")
                lead = (f"For businesses, trades and sole traders in {st['name']}. Tell us what you do and send your current policy, "
                        "and an authorised representative will approach insurers and try to beat your premium. No obligation.")
                faqs = [
                    (f"Is public liability insurance compulsory in {st['short']}?", "For most businesses there is no general law that makes it compulsory. In practice it is often required by a contract, lease, licence, council permit or venue booking, so many businesses cannot trade without it."),
                    (f"Does public liability cover my workers in {st['short']}?", st["wc"] + " Public liability is for injury to other people and damage to their property, not your own staff."),
                    (f"Is the price different in {st['short']}?", "Insurers price each business on its own details: what you do, turnover, where you work, claims history and the limit you choose. Location is one factor among several."),
                    ("Am I covered if I work in another state?", "Many policies cover your business activities across Australia, but each policy sets its own territorial limits. Tell the insurer where you work and check the wording."),
                ]
                body_mid = f'''<h2>Public liability in {esc(st["short"])}: the short version</h2>
<p>Public liability insurance is designed for claims that your business activities injured someone or damaged their property. The cover works the same way across Australia, but each insurer prices your business on its own details, including where you work.</p>
<p>We arrange cover for businesses across {esc(st["towns"])}. An authorised representative reviews your current policy and approaches insurers for you.</p>
<h2>What public liability can cover</h2><div class="cards">{cards}</div><p class="note">{esc(p["cover_note"])}</p>
<h2>What it does not cover: your own workers</h2>
<p>Public liability is for people outside your business. Injury to your employees is a workers compensation matter. {esc(st["wc"])} If you employ staff, you need both.</p>
<h2>When {esc(st["short"])} businesses are asked for public liability</h2>
<ul><li>Head contractors and builders before you start on site.</li><li>Landlords and shopping centres under your lease.</li><li>Councils for market stalls, events, footpath trading and work in public places.</li><li>Venues, schools and community groups before you run an activity.</li><li>Government and corporate clients in their supplier contracts.</li></ul>
<p>Each one sets its own minimum limit, so check the paperwork before you choose one. Common limits are $5 million, $10 million and $20 million.</p>
<h2>Working across state borders</h2>
<p>If you also work outside {esc(st["name"])}, tell the insurer. Many policies cover activities anywhere in Australia, but each policy sets its own territorial limits and some exclude work overseas.</p>'''
            else:
                h1 = f"Landlord insurance in {st['name']}"
                title = f"Landlord Insurance {st['short']} | Rental Property Cover Reviewed | Beat My Premium"
                meta = (f"Landlord insurance for rental properties in {st['name']}: building, contents, loss of rent and tenant damage. "
                        "Send your current policy and an authorised representative will try to beat your premium. No obligation.")
                lead = (f"For houses, units and townhouses you rent out in {st['name']}. Send your current renewal and an authorised "
                        "representative will approach insurers and try to beat your premium. No obligation.")
                faqs = [
                    (f"Is landlord insurance compulsory in {st['short']}?", f"No law requires it, but a lender may require building cover on a mortgaged property, and units in a strata scheme are insured by the {st['strata']}."),
                    (f"Does a landlord policy cover the building in a {st['short']} unit?", f"Usually not. In {st['short']} the {st['strata']} insures the building. A landlord policy for a unit is generally for your contents, loss of rent and tenant risks."),
                    ("What do insurers ask about the tenancy?", f"Usually whether the lease is in writing, whether the bond was lodged with {st['bond']}, whether a property manager looks after it, and the weekly rent."),
                    (f"Is landlord insurance more expensive in some parts of {st['short']}?", "Insurers rate each address for risks such as storm, flood and bushfire, so premiums can differ between suburbs and towns."),
                ]
                body_mid = f'''<h2>Landlord insurance in {esc(st["short"])}: the short version</h2>
<p>Landlord insurance is designed for a home you rent to tenants. Depending on the policy, it can cover the building, your contents in the property, loss of rent, damage by tenants and your legal liability. We arrange cover for rental properties across {esc(st["towns"])}.</p>
<h2>What a landlord policy can cover</h2><div class="cards">{cards}</div><p class="note">{esc(p["cover_note"])}</p>
<h2>Renting out in {esc(st["short"])}: rules that affect your cover</h2>
<ul><li>Residential tenancies in {esc(st["short"])} are governed by the {esc(st["act"])}.</li><li>Bonds are lodged with {esc(st["bond"])}.</li><li>Disputes between landlords and tenants go to {esc(st["tribunal"])}.</li></ul>
<p>Many landlord policies require a written lease and a bond lodged as the law requires, and some require regular inspections. If those are missing, a claim for rent default or tenant damage may be refused. Check your policy wording.</p>
<h2>Units and townhouses in a strata scheme</h2>
<p>In {esc(st["short"])} the building in a strata scheme is insured by the {esc(st["strata"])}. Your landlord policy then covers the parts the strata policy does not, such as your contents, loss of rent and tenant risks. Check both policies so nothing falls between them.</p>
<h2>Weather and location</h2>
<p>{esc(st["weather"])}</p>'''
            guides_for = [g for g in guides if base in g["products"]]
            glinks = ("<h2>Guides</h2><ul class=\"related\">" + "".join(f'<li><a href="/guides/{g["slug"]}/">{esc(g["nav"])}</a></li>' for g in guides_for) + "</ul>") if guides_for else ""
            faq_html = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs)
            body = f'''<section class="hero"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/{base}/">{esc(p["nav"])}</a> / <span aria-current="page">{esc(st["short"])}</span></nav>
<span class="eyebrow">{esc(p["nav"])} · {esc(st["short"])}</span>
<h1>{esc(h1)}</h1>
<p class="lead">{esc(lead)}</p>
<div class="hero-actions"><a href="#enquire" class="btn btn-amber">Try to beat my premium</a><a href="#how" class="btn btn-ghost">How it works</a></div>
<ul class="ticks">{"".join(f"<li>{esc(t)}</li>" for t in p["ticks"])}</ul>
</div></section>
<div class="wrap grid">
<div class="content">
{body_mid}
<h2 id="how">How it works</h2>
<ol class="steps"><li><b>Send us your current cover.</b> Use the form on this page and attach your schedule or renewal notice if you have it.</li><li><b>An authorised representative reviews it.</b> They contact you by the method you choose and approach insurers.</li><li><b>You decide.</b> If they can offer an alternative, you get the details and the policy documents to read. If they cannot beat your current premium, they will tell you. No obligation either way.</li></ol>
<h2>What to have ready</h2>{ul(p["need"])}
<h2>Common questions</h2><div class="faq">{faq_html}</div>
{state_links(base, skip=code)}
<h2>Related</h2><ul class="related"><li><a href="/{base}/">{esc(p["nav"])}: all of Australia</a></li>{"".join(f'<li><a href="/{s}/">{esc(by_slug[s]["nav"])}</a></li>' for s in p["related"])}</ul>
{glinks}
{gaw}
</div>
{form}
</div>'''
            url = f"{SITE}/{slug}/"
            jsonld = [
                {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                    {"@type": "ListItem", "position": 2, "name": p["nav"], "item": f"{SITE}/{base}/"},
                    {"@type": "ListItem", "position": 3, "name": st["short"], "item": url}]},
                {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
                {"@context": "https://schema.org", "@type": "Service", "name": h1, "serviceType": p["product_type"], "description": meta, "url": url,
                 "provider": {"@type": "InsuranceAgency", "name": "Beat My Premium", "url": SITE + "/", "telephone": PHONE_TEL},
                 "areaServed": {"@type": "State", "name": st["name"]}},
            ]
            write(slug, title, meta, body, jsonld, "Enquire")

    # trade pages (content/trades.json): public liability for a specific trade
    pl = by_slug["public-liability-insurance"]
    for t in trades:
        slug = trade_slug(t)
        h1 = t.get("h1") or f"Public liability insurance for {t['plural']}"
        title = f"Public Liability Insurance for {t.get('title_tag') or t['title']} | Quotes Reviewed | Beat My Premium"
        meta = (f"Public liability insurance for {t['plural']} in Australia: the claims it is designed for, what insurers ask, "
                "and the limits clients, venues and councils require. Send your policy and we will try to beat your premium.")
        form = fill(form_tpl, dict(form_heading="Get your public liability reviewed", product_type=esc(pl["product_type"]),
                                   company_field='<label>Business or company name<input name="company" autocomplete="organization"></label>',
                                   message_label=esc(pl["msg"]), message_placeholder=esc(t["title"] + ": your work, turnover, limit required")))
        ul = lambda xs: "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in xs) + "</ul>"
        also = "".join(f'<div class="card"><h3><a href="/{l}/">{esc(a)}</a></h3><p>{esc(b)}</p></div>' for a, b, l in t["also"])
        faq_html = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in t["faqs"])
        guides_for = [g for g in guides if "public-liability-insurance" in g["products"]]
        body = f'''<section class="hero"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/public-liability-insurance/">Public liability</a> / <span aria-current="page">{esc(t["title"])}</span></nav>
<span class="eyebrow">Public liability · {esc(t["title"])}</span>
<h1>{esc(h1)}</h1>
<p class="lead">{esc(t["lead"])}</p>
<div class="hero-actions"><a href="#enquire" class="btn btn-amber">Try to beat my premium</a><a href="#how" class="btn btn-ghost">How it works</a></div>
<ul class="ticks">{"".join(f"<li>{esc(x)}</li>" for x in pl["ticks"])}</ul>
</div></section>
<div class="wrap grid">
<div class="content">
<h2>Claims public liability is designed for</h2>
<p>Public liability is designed for claims that your business activities injured someone or damaged their property. For {esc(t["plural"])}, common examples are:</p>{ul(t["risks"])}
<p class="note">Whether a claim is covered depends on the policy wording. Injury to your own workers is a workers compensation matter, not public liability.</p>
<h2>What an insurer will ask {esc(t["plural"])}</h2>{ul(t["asks"])}
<p>The more accurately you describe what you do, the better the comparison. Leaving out work you do can affect a claim.</p>
<h2>Limits and contracts</h2>
<p>{esc(t.get("limits") or "Builders, head contractors, councils and commercial clients usually set a minimum limit, commonly $5 million, $10 million or $20 million, and may ask for a certificate of currency before you start. Check your contracts before you choose a limit.")}</p>
<h2>Other cover {esc(t["plural"])} often hold</h2><div class="cards">{also}</div>
<h2 id="how">How it works</h2>
<ol class="steps"><li><b>Send us your current cover.</b> Use the form on this page and attach your schedule or renewal notice if you have it.</li><li><b>An authorised representative reviews it.</b> They contact you by the method you choose and approach insurers.</li><li><b>You decide.</b> If they can offer an alternative, you get the details and the policy documents to read. If they cannot beat your current premium, they will tell you. No obligation either way.</li></ol>
<h2>Common questions</h2><div class="faq">{faq_html}</div>
{trade_links(skip=t["slug"])}
{state_links("public-liability-insurance")}
<h2>Guides</h2><ul class="related">{"".join(f'<li><a href="/guides/{g["slug"]}/">{esc(g["nav"])}</a></li>' for g in guides_for)}</ul>
{gaw}
</div>
{form}
</div>'''
        url = f"{SITE}/{slug}/"
        jsonld = [
            {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "Public liability", "item": SITE + "/public-liability-insurance/"},
                {"@type": "ListItem", "position": 3, "name": t["title"], "item": url}]},
            {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faqs"]]},
            {"@context": "https://schema.org", "@type": "Service", "name": h1, "serviceType": pl["product_type"], "description": meta, "url": url,
             "provider": {"@type": "InsuranceAgency", "name": "Beat My Premium", "url": SITE + "/", "telephone": PHONE_TEL},
             "areaServed": {"@type": "Country", "name": "Australia"}},
        ]
        write(slug, title, meta, body, jsonld, "Enquire")

    # hub
    tiles = "".join(f'<a href="/{p["slug"]}/"><h2>{esc(p["nav"])}</h2><p>{esc(p["meta"].split(". ")[0])}.</p></a>' for p in products)
    hub_body = f'''<section class="hero"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <span aria-current="page">Insurance</span></nav>
<span class="eyebrow">Insurance we arrange</span>
<h1>Business, property and home insurance, reviewed by an authorised representative</h1>
<p class="lead">Choose your cover. Send us your current policy or renewal notice and an authorised representative will try to beat your premium. No obligation.</p>
</div></section>
<div class="wrap"><div class="hub">{tiles}</div>{gaw}<p style="height:56px"></p></div>'''
    hub_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Insurance", "item": SITE + "/insurance/"}]}
    write("insurance", "Business, Property and Home Insurance | Beat My Premium",
          "Business packs, public liability, professional indemnity, truck, commercial property, landlord, home, strata and trade insurance, reviewed by an authorised representative.",
          hub_body.replace('href="#enquire"', 'href="/#quote"'), hub_ld, "Get a quote", cta_href="/#quote")

    # contact, complaints and 404 pages (same shell, no form)
    for slug, page in info_pages(products).items():
        crumbs = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / '
                  f'<span aria-current="page">{esc(page["crumb"])}</span></nav>') if slug != "404" else ""
        body = (f'<section class="hero"><div class="wrap">{crumbs}<span class="eyebrow">{esc(page["eyebrow"])}</span>'
                f'<h1>{esc(page["h1"])}</h1><p class="lead">{esc(page["lead"])}</p></div></section>'
                f'<div class="wrap info">{page["body"]}{gaw}<p style="height:56px"></p></div>')
        ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": page["crumb"], "item": f"{SITE}/{slug}/"}]}
        if slug == "404":
            write("404", page["title"], page["meta"], body, ld, "Get a quote", robots='<meta name="robots" content="noindex">',
                  cta_href="/#quote", out="404.html")
        else:
            write(slug, page["title"], page["meta"], body, ld, "Get a quote", cta_href="/#quote")


    # guides hub and articles (general information only, no figures, no advice)
    def guide_body(g):
        out = []
        for heading, items in g["sections"]:
            out.append(f"<h2>{esc(heading)}</h2>")
            if len(items) >= 3:
                out.append("<ul>" + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul>")
            else:
                out.extend(f"<p>{esc(i)}</p>" for i in items)
        return "".join(out)
    for g in guides:
        rel = "".join(f'<li><a href="/{s}/">{esc(by_slug[s]["nav"])}</a></li>' for s in g["products"])
        others = "".join(f'<li><a href="/guides/{o["slug"]}/">{esc(o["nav"])}</a></li>' for o in guides if o is not g)
        faqs = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in g["faqs"])
        first = by_slug[g["products"][0]]
        body = (f'<section class="hero"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/guides/">Guides</a> / '
                f'<span aria-current="page">{esc(g["nav"])}</span></nav><span class="eyebrow">Guide</span><h1>{esc(g["h1"])}</h1>'
                f'<p class="lead">{esc(g["lead"])}</p></div></section>'
                f'<div class="wrap info"><p class="note">General information only, last reviewed {reviewed}. It is not advice about your situation. The policy wording decides what is covered.</p>'
                f'{guide_body(g)}<h2>Common questions</h2><div class="faq">{faqs}</div>'
                f'<h2>Want your current cover looked at?</h2><p>Send us your schedule or renewal notice and an authorised representative will try to beat your current premium, with no obligation.</p>'
                f'<p><a class="btn btn-amber" href="/{first["slug"]}/#enquire">Try to beat my premium</a></p>'
                f'<h2>Related insurance</h2><ul class="related">{rel}</ul><h2>More guides</h2><ul class="related">{others}</ul>'
                f'{gaw}<p style="height:56px"></p></div>')
        url = f"{SITE}/guides/{g['slug']}/"
        ld = [
            {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "Guides", "item": SITE + "/guides/"},
                {"@type": "ListItem", "position": 3, "name": g["nav"], "item": url}]},
            {"@context": "https://schema.org", "@type": "Article", "headline": g["h1"], "description": g["meta"], "url": url,
             "dateModified": datetime.date.today().isoformat(), "inLanguage": "en-AU",
             "author": {"@type": "Organization", "name": "Beat My Premium", "url": SITE + "/"},
             "publisher": {"@type": "Organization", "name": "Beat My Premium", "url": SITE + "/"}},
            {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in g["faqs"]]},
        ]
        write("guides/" + g["slug"], g["seo_title"], g["meta"], body, ld, "Get a quote", cta_href="/#quote")
    gtiles = "".join(f'<a href="/guides/{g["slug"]}/"><h2>{esc(g["nav"])}</h2><p>{esc(g["lead"])}</p></a>' for g in guides)
    ghub = (f'<section class="hero"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <span aria-current="page">Guides</span></nav>'
            f'<span class="eyebrow">Guides</span><h1>Insurance guides for Australian businesses and property owners</h1>'
            f'<p class="lead">Plain explanations of common covers and how to get a renewal reviewed. General information only, not advice.</p></div></section>'
            f'<div class="wrap"><div class="hub">{gtiles}</div>{gaw}<p style="height:56px"></p></div>')
    write("guides", "Insurance Guides for Business and Property Owners | Beat My Premium",
          "Plain guides to public liability, professional indemnity, contract works and insurance renewals for Australian businesses and property owners. General information only.",
          ghub, {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Guides", "item": SITE + "/guides/"}]}, "Get a quote", cta_href="/#quote")

    # FAQ hub: general questions in one place (content/faq.json), with FAQPage schema
    faq = json.loads(read("content/faq.json"))
    anchor = lambda t: re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
    toc = '<ul class="faq-toc">' + "".join(f'<li><a href="#{anchor(sec)}">{esc(sec)}</a></li>' for sec, _ in faq) + "</ul>"
    def faq_answer(a):
        a = esc(a).replace("quotes@beatmypremium.com.au", '<a href="mailto:quotes@beatmypremium.com.au">quotes@beatmypremium.com.au</a>')
        a = a.replace("info@beatmypremium.com.au", '<a href="mailto:info@beatmypremium.com.au">info@beatmypremium.com.au</a>')
        a = a.replace("all insurance we arrange", '<a href="/insurance/">all insurance we arrange</a>')
        a = a.replace("complaints page", '<a href="/complaints/">complaints page</a>')
        return a
    fbody = "".join(f'<h2 id="{anchor(sec)}">{esc(sec)}</h2><div class="faq">' + "".join(
        f"<details><summary>{esc(q)}</summary><p>{faq_answer(a)}</p></details>" for q, a in qs) + "</div>" for sec, qs in faq)
    fpage = (f'<section class="hero"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <span aria-current="page">FAQ</span></nav>'
             f'<span class="eyebrow">FAQ</span><h1>Frequently asked questions</h1>'
             f'<p class="lead">How Beat My Premium works, what it costs, your documents and information, and help with claims and complaints. Questions about a type of cover are answered on each insurance page and in our <a href="/guides/">guides</a>.</p></div></section>'
             f'<div class="wrap info">{toc}{fbody}<h2>Still have a question?</h2><p>Open the chat, <a href="/contact/">contact us</a>, or <a href="/search/">search the site</a>.</p>'
             f'<p><a class="btn btn-amber" href="/#quote">Try to beat my premium</a></p>{gaw}<p style="height:56px"></p></div>')
    write("faq", "FAQ: How Beat My Premium Works | Beat My Premium",
          "Answers about Beat My Premium: how a premium review works, cost and obligation, documents and privacy, claims and complaints. General information only.",
          fpage, [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": "FAQ", "item": SITE + "/faq/"}]},
              {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                  {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for _, qs in faq for q, a in qs]}],
          "Get a quote", cta_href="/#quote")

    # site search page (the index is written after build.py has stamped every page)
    spage = ('<section class="hero"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <span aria-current="page">Search</span></nav>'
             '<h1>Search Beat My Premium</h1>'
             '<form class="sr-form" role="search" action="/search/" method="get" onsubmit="return false"><label for="sr-q" class="sr-only">Search this site</label>'
             '<input type="search" id="sr-q" name="q" placeholder="Try: public liability, landlord, excess, renewal, complaint" autocomplete="off" autofocus></form></div></section>'
             '<div class="wrap info"><p id="sr-status" role="status" aria-live="polite">Type a word above. Results appear as you type.</p><ol id="sr-list" class="sr-list"></ol>'
             '<noscript><p>Search needs JavaScript. You can also browse the <a href="/faq/">FAQ</a>, the <a href="/guides/">guides</a> or <a href="/insurance/">all insurance</a>.</p></noscript>'
             f'<p style="height:56px"></p></div>')
    write("search", "Search | Beat My Premium", "Search the Beat My Premium website for insurance types, guides, FAQs and contact details.",
          spage, {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Search", "item": SITE + "/search/"}]},
          "Get a quote", cta_href="/#quote", robots='<meta name="robots" content="noindex, follow">',
          scripts=f'\n<script src="/assets/bmp-search.js?v={version}" defer></script>')

    urls = [""] + ["insurance"] + [p["slug"] for p in products] + [state_slug(b, c) for b, cs in state_pages.items() for c in cs] + [trade_slug(t) for t in trades] + ["guides"] + ["guides/" + g["slug"] for g in guides] + ["faq", "contact", "complaints", "terms"]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{SITE}/{u + '/' if u else ''}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>\n" for u in urls) + "</urlset>\n"
    (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")
    print("wrote sitemap.xml")
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "tools" / "build.py")], check=True)
    build_search_index(urls)


def build_search_index(urls):
    """assets/search-index.json: one entry per page section (split at h2), from the stamped pages."""
    from html.parser import HTMLParser
    class P(HTMLParser):
        SKIP = {"script", "style", "nav", "header", "footer", "noscript", "form", "svg", "aside"}
        def __init__(self):
            super().__init__(); self.depth = 0; self.title = ""; self.in_title = False; self.in_h = None
            self.secs = [["", []]]; self.h1 = ""
        def handle_starttag(self, tag, a):
            if tag in self.SKIP: self.depth += 1
            if tag == "title": self.in_title = True
            if tag in ("h1", "h2") and not self.depth: self.in_h = tag; self.hbuf = []
        def handle_endtag(self, tag):
            if tag in self.SKIP and self.depth: self.depth -= 1
            if tag == "title": self.in_title = False
            if tag == self.in_h:
                h = " ".join("".join(self.hbuf).split())
                if self.in_h == "h1": self.h1 = h
                else: self.secs.append([h, []])
                self.in_h = None
        def handle_data(self, d):
            if self.in_title: self.title += d
            elif self.in_h: self.hbuf.append(d)
            elif not self.depth: self.secs[-1][1].append(d)
    out = []
    for u in urls:
        f = ROOT / (u + "/index.html" if u else "index.html")
        pr = P(); pr.feed(f.read_text(encoding="utf-8"))
        page = pr.h1 or pr.title.split("|")[0].strip()
        for h, parts in pr.secs:
            t = " ".join(" ".join(parts).split())
            if len(t) < 40: continue
            out.append({"u": "/" + (u + "/" if u else ""), "p": page, "h": h or page, "t": t[:1500]})
    (ROOT / "assets" / "search-index.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"wrote assets/search-index.json ({len(out)} entries)")

if __name__ == "__main__":
    main()
