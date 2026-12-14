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
    return {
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
    version = "20261214b"  # bump when assets/bmp-pages.css or bmp-enquiry.js changes
    gaw = ('<aside class="gaw" role="note"><b>General advice only.</b> <!-- include:general-advice-warning --><!-- /include:general-advice-warning -->'
           " Cover and pricing depend on the insurer's assessment and the policy wording, and we cannot promise a lower premium.</aside>")
    page_tpl, form_tpl = read("templates/product-page.html"), read("templates/enquiry-form.html")
    link = lambda p: f'<a href="/{p["slug"]}/">{esc(p["nav"])}</a>'
    nav_links = "".join(link(p) for p in products)
    foot_b = "".join(link(p) for p in products if p["group"] == "business")
    foot_p = "".join(link(p) for p in products if p["group"] == "property")
    shell = dict(version=version, nav_links=nav_links, footer_business=foot_b, footer_property=foot_p)

    def mcta(href): return f'<a class="mcta" href="{href}">Try to beat my premium</a>'

    def write(slug, title, meta, body, jsonld, cta, robots="", cta_href="#enquire", out=None):
        doc = fill(page_tpl, dict(shell, seo_title=esc(title), meta_description=esc(meta), slug=slug,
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

    urls = [""] + ["insurance"] + [p["slug"] for p in products] + ["guides"] + ["guides/" + g["slug"] for g in guides] + ["contact", "complaints"]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{SITE}/{u + '/' if u else ''}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>\n" for u in urls) + "</urlset>\n"
    (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")
    print("wrote sitemap.xml")
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "tools" / "build.py")], check=True)

if __name__ == "__main__":
    main()
