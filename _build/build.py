#!/usr/bin/env python3
"""
SDS Tooling Inc. - static site builder
--------------------------------------
Assembles the pages in _build/pages/ with the shared head, header, footer and
structured data (schema.org JSON-LD), then writes the finished website to ../site/.

1. Check the CONTACT DETAILS in SITE below (phone, fax, email, street address, hours).
2. Run:   python _build/build.py
3. Upload everything inside the  site/  folder to the web host.

Shorthand used inside the page files:
  {{token}}   -> replaced with a value from the page context (see build_page)
  [[i-name]]  -> replaced with an inline SVG icon from the sprite in footer.html
"""
from __future__ import annotations

import datetime as _dt
import html
import json
import re
from urllib.parse import quote_plus
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "site"
TODAY = _dt.date.today().isoformat()

# --------------------------------------------------------------------------- #
#  SETTINGS - edit these, then rebuild                                         #
# --------------------------------------------------------------------------- #
SITE = {
    "name": "SDS Tooling Inc.",
    "url": "https://www.sdstooling.com",
    # Contact details as published on the old sdstooling.com contact page and in
    # business listings (Yellow Pages, Dun & Bradstreet). Confirm with the client.
    "phone_display": "905-793-5273",
    "phone_tel": "+19057935273",
    "fax_display": "905-793-2719",  # leave empty to hide
    "fax_tel": "+19057932719",
    "email": "info@sdstooling.com",
    "street": "140 Advance Blvd, Unit 8",  # shown only when filled in
    "postal": "L6T 4Z8",                   # shown only when filled in
    "city": "Brampton",
    "region": "ON",
    "country": "CA",
    "hours": "",  # e.g. "Mon-Fri, 8:00 am - 5:00 pm" (shown only when filled in)
    "published": "2026-12-07",  # first publication of this site (schema datePublished)
    # Optional form backend (Formspree, Basin, Getform...). Leave empty to use the
    # built-in email fallback, which opens the visitor's mail app with the request.
    "form_endpoint": "",
}

AREAS = [
    "Brampton", "Mississauga", "Toronto", "Etobicoke", "Vaughan", "Woodbridge",
    "Concord", "Caledon", "Bolton", "Milton", "Oakville", "Halton Hills",
]

SERVICES = [
    "Mold Design & CNC Programming",
    "Custom Molds & Tooling",
    "Turnkey Mold Projects & Custom Orders",
    "Onsite Engineering Consulting",
    "3D Modeling & CAD Conversion",
    "Aftermarket Parts & Reverse Engineering",
]

FAQ = [
    (
        "What types of molds does SDS Tooling build?",
        "We build extrusion blow molds, rotational (roto) molds, thermoforming and vacuum forming molds, "
        "compression molds, stamping dies and prototype molds, plus tooling, fixtures, patterns and models. "
        "Molds can be built in aluminum, steel or as aluminum/steel hybrids to suit your process and production volume.",
    ),
    (
        "What is the largest part or mold you can machine?",
        "Our in-house CNC machining envelope is 50 x 20 x 20 inches (X x Y x Z). For larger molds and parts we "
        "work with trusted local partners, so you still get one complete solution from a single supplier.",
    ),
    (
        "Can you make a part if I don't have a drawing or 3D model?",
        "Yes. Send us a sample part and we will reverse engineer it into an accurate 3D CAD model. We can modify "
        "the design to your needs, build a rapid prototype to check fit and function, and then make the production mold.",
    ),
    (
        "Do you offer mold design and CNC programming as standalone services?",
        "Yes. Product design, surface modeling, mold design, 2D-to-3D CAD conversion and CNC programming are all "
        "available on their own as well as part of a complete mold-building project.",
    ),
    (
        "Can you build a prototype mold before production tooling?",
        "Yes. Aluminum and hybrid prototype molds and CNC-machined rapid prototypes let you test a plastic part's "
        "fit and function before you invest in full production tooling.",
    ),
    (
        "Which areas do you serve?",
        "We are based in Brampton, Ontario, close to Toronto Pearson Airport, and work with manufacturers across "
        "the Greater Toronto Area - including Mississauga, Toronto, Vaughan, Caledon, Milton and Oakville - and "
        "throughout Ontario.",
    ),
    (
        "How do I get a quote for a mold or tooling project?",
        "Use the quote request form or email us with your drawings, CAD files or photos of a sample part, along with "
        "the material, process, expected quantities and your target timeline. We will review it and come back to "
        "you with the best approach and a quote.",
    ),
]

# Page-specific questions. Each list is shown on its page as a FAQ section and
# mirrored in FAQPage schema. Answers use only facts stated elsewhere on the site.
SERVICES_FAQ = [
    (
        "What services does SDS Tooling offer?",
        "SDS Tooling offers mold design and CNC programming, custom molds and tooling, turnkey mold projects and "
        "custom orders, onsite engineering consulting, 3D modeling and CAD conversion, and aftermarket parts with "
        "reverse engineering. The work is handled in-house at our shop in Brampton, Ontario.",
    ),
    (
        "Can I order a single service, such as CNC programming or a 3D model?",
        "Yes. Every service is available on its own. Bring SDS Tooling in for exactly the piece you need, such as a "
        "3D model, a set of CNC programs or a custom fixture, or hand over a complete design-to-mold project.",
    ),
    (
        "What is a turnkey mold project?",
        "In a turnkey project, SDS Tooling handles everything from concept and part design through mold design, "
        "CNC programming, mold building and delivery. You get one point of contact and one accountable team, and "
        "larger work is completed with trusted local partners.",
    ),
    (
        "Do you provide onsite engineering consulting?",
        "Yes. SDS Tooling engineers visit customers across Brampton, the GTA and Ontario to review part designs for "
        "manufacturability, plan new tooling, and support new product launches and production challenges.",
    ),
]

DESIGN_FAQ = [
    (
        "What file formats can you work with?",
        "We work from 2D drawings and prints (PDF, DWG/DXF or scanned prints), 3D CAD files (STEP, IGES), sketches "
        "and physical sample parts. If you have something else, send it and we will tell you how we can use it.",
    ),
    (
        "Can you convert 2D drawings into 3D CAD models?",
        "Yes. SDS Tooling converts 2D drawings, prints and sketches into fully detailed 3D models that are ready for "
        "tooling and CNC machining. We also translate and clean up existing 3D models between CAD formats.",
    ),
    (
        "Do you design the plastic part as well as the mold?",
        "Yes. Our engineers design the plastic part with wall thickness, draft and ribs considered from day one, "
        "then design the mold and program the CNC machines that cut it. Because one team does all three, "
        "manufacturability is built in from the first sketch.",
    ),
    (
        "Can you write CNC programs for our own machines?",
        "Yes. CNC programming is available as a standalone service. We create efficient toolpaths for high-speed "
        "machining of molds, parts and fixtures, ready to run on our shop floor or yours.",
    ),
]

MOLDS_FAQ = [
    (
        "Which molding processes do you build molds for?",
        "SDS Tooling builds molds for extrusion blow molding, rotational (roto) molding, thermoforming and vacuum "
        "forming, and compression molding. We also make prototype molds, stamping dies, jigs and fixtures, models "
        "and patterns, and components for special-purpose machinery.",
    ),
    (
        "Should my mold be aluminum, hybrid or steel?",
        "It depends on your production volume, lead time and budget. Aluminum molds are fast to machine and suit "
        "prototypes, blow molds and short-to-medium runs. Hybrid molds add steel where wear matters. Steel molds "
        "give maximum durability for long production runs. We recommend the right construction for each project.",
    ),
    (
        "What CNC equipment does SDS Tooling use?",
        "Our shop runs a HAAS VF4 vertical machining center (3-axis, with provision for a 4th axis) and an Ikegai "
        "TUR15 CNC lathe with C-axis turning, plus a conventional mill and a drill press for secondary and one-off "
        "work. A HAAS VF5 vertical machining center is coming soon.",
    ),
    (
        "What if my mold is bigger than your machines can handle?",
        "Our in-house machining envelope is 50 x 20 x 20 inches. For larger molds and parts, SDS Tooling works with "
        "trusted local partners, so you still get a complete solution from one supplier.",
    ),
]

AFTERMARKET_FAQ = [
    (
        "Can you make a replacement part without the original CAD data?",
        "Yes. Send SDS Tooling a 2D print or a sample part. We convert the print, or reverse engineer the sample, "
        "into an accurate 3D CAD model, build a rapid prototype to check fit and function, then design and machine "
        "the production mold in-house.",
    ),
    (
        "What condition does the sample part need to be in?",
        "Original, worn or broken parts are all welcome. Our engineers reverse engineer the part into a dimensioned "
        "3D CAD model that becomes the basis for the prototype and the production mold.",
    ),
    (
        "Why build a rapid prototype before the production mold?",
        "A rapid prototype costs a fraction of a production mold. It lets you check the part on your actual "
        "assembly with the real mating components, and catch design issues while changes are still quick and "
        "inexpensive in CAD.",
    ),
    (
        "Can the part be changed or improved during reverse engineering?",
        "Yes. If the original part needs changes, SDS Tooling customizes the design to your specific needs while "
        "building the 3D model, before any steel is cut.",
    ),
]

COMPANY_FAQ = [
    (
        "Is SDS Tooling a family-owned business?",
        "Yes. SDS Tooling Inc. is a family-owned and operated custom mold and tooling company. Our in-house "
        "engineers, mold makers and machinists handle everything from single-component projects to multiple-part "
        "programs.",
    ),
    (
        "Where is SDS Tooling located?",
        f"SDS Tooling operates a 5,000 sq. ft. facility at {SITE['street']}, {SITE['city']}, Ontario "
        f"{SITE['postal']}, close to Toronto Pearson Airport, and serves manufacturers across the Greater Toronto "
        "Area and Ontario.",
    ),
    (
        "Which industries does SDS Tooling work with?",
        "Our customers include plastics processors (blow molders, rotomolders, thermoformers and compression "
        "molders), foundries and casting companies, mold and pattern shops, OEMs and product developers, "
        "special-purpose machinery builders, and aftermarket and replacement-part suppliers.",
    ),
    (
        "What does just-in-time delivery mean for my project?",
        "Your tooling is delivered when your production schedule needs it. Lean manufacturing and high-speed CNC "
        "machining keep lead times short and prices competitive.",
    ),
]

CONTACT_FAQ = [
    (
        "What should I include in a quote request?",
        "Send drawings, CAD files or photos of your part, the material and molding process (for example blow "
        "molding, roto molding or thermoforming), estimated quantities or production volume, and your target "
        "delivery date. 2D files can be PDF or DWG/DXF; 3D files can be STEP or IGES.",
    ),
    (
        "What happens after I send a request?",
        "An SDS Tooling engineer reviews your drawings, files or sample details, then contacts you to discuss the "
        "material, molding process, quantities and timeline. We then come back to you with the best approach for "
        "your part and a quote.",
    ),
    (
        "How quickly will SDS Tooling respond?",
        "We aim to contact you within 48 hours of receiving your request to discuss your project. For urgent "
        f"work, call us at {SITE['phone_display']}.",
    ),
    (
        "Can I send a sample part instead of a drawing?",
        "Yes. If you don't have a drawing or 3D model, a sample part is a great starting point. Contact us and we "
        "will arrange how to get the part to our shop in Brampton, then reverse engineer it into a 3D CAD model.",
    ),
    (
        "Will my drawings and designs be kept confidential?",
        "Yes. Drawings, CAD data, sample parts and project details you share with SDS Tooling are treated as "
        "confidential and used only to quote and complete your work. We are happy to sign a non-disclosure "
        "agreement on request.",
    ),
]

NAV_KEYS = ["home", "services", "design", "molds", "aftermarket", "company", "contact", "none"]

PAGES = [
    dict(
        slug="index.html", nav="home", priority="1.0", cta=True, body_class="page-home",
        title="Mold Maker & CNC Tooling in Brampton, ON | SDS Tooling",
        desc="Family-owned mold maker in Brampton, Ontario. Mold design, CNC programming and custom blow, roto, "
             "thermoforming, compression and prototype molds.",
        keywords="mold maker Brampton, custom mold manufacturing Ontario, mold design and CNC programming, "
                 "plastic mold tooling GTA, blow molds, roto molds, thermoforming molds, prototype molds",
        faq=FAQ,
    ),
    dict(
        slug="services.html", nav="services", priority="0.9", cta=True, body_class="page-inner",
        title="Mold Making & Tooling Services, Brampton ON | SDS Tooling",
        desc="Full-service mold shop in Brampton: mold design, CNC programming, custom molds and tooling, "
             "turnkey projects, onsite engineering consulting and 3D modeling.",
        keywords="mold making services, tooling services Brampton, turnkey mold projects, onsite engineering "
                 "consulting, 3D modeling services, CAD conversion, mold shop GTA",
        icon="i-gear", crumb="Services", eyebrow="Services",
        h1="Mold Making, Tooling &amp; Engineering Services",
        lead="One in-house team for product design, mold design, CNC programming and mold manufacturing, "
             "serving plastics processors and manufacturers across Brampton, the GTA and Ontario.",
        service=dict(name="Mold making and tooling services", types=SERVICES),
        faq=SERVICES_FAQ, faq_title="Questions about our mold &amp; tooling services",
    ),
    dict(
        slug="design_programming.html", nav="design", priority="0.9", cta=True, body_class="page-inner",
        title="Mold Design & CNC Programming in Brampton | SDS Tooling",
        desc="Mold design, product design, surface modeling, reverse engineering, 2D-to-3D CAD conversion and "
             "CNC programming for plastic parts and molds. Brampton, Ontario.",
        keywords="mold design services, CNC programming services, plastic product design, surface modeling, "
                 "reverse engineering, 2D to 3D CAD conversion, blow mold design, vacuum forming design, pattern design",
        icon="i-design", crumb="Design &amp; Programming", eyebrow="Design &amp; Programming",
        h1="Mold Design &amp; CNC Programming Services",
        lead="A quality product results from a good design. Our engineers design plastic parts and molds for "
             "manufacturability, then program the CNC toolpaths that bring them to life.",
        service=dict(name="Mold design and CNC programming", types=[
            "Product design", "Surface modeling", "Blow mold and vacuum forming design", "Reverse engineering",
            "Pattern design", "CAD conversion (2D to 3D)", "CNC programming"]),
        faq=DESIGN_FAQ, faq_title="Questions about mold design &amp; CNC programming",
    ),
    dict(
        slug="molds_tooling.html", nav="molds", priority="0.9", cta=True, body_class="page-inner",
        title="Custom Blow, Roto & Thermoforming Molds | SDS Tooling",
        desc="Custom extrusion blow, roto, thermoforming and compression molds, stamping dies and prototype molds "
             "in aluminum or steel. CNC machining to 50 x 20 x 20 in.",
        keywords="custom molds Ontario, extrusion blow molds, rotational molds, roto molds, thermoforming molds, "
                 "compression molds, stamping dies, prototype molds, aluminum molds, CNC machining Brampton, jigs and fixtures",
        icon="i-mold", crumb="Molds &amp; Tooling", eyebrow="Molds &amp; Tooling",
        h1="Custom Molds &amp; Tooling, Machined in Brampton",
        lead="Aluminum, hybrid and steel molds for blow molding, rotational molding, thermoforming and compression "
             "molding, plus prototype molds, stamping dies, fixtures and special-purpose tooling.",
        service=dict(name="Custom mold and tooling manufacturing", types=[
            "Extrusion blow molds", "Rotational molds", "Thermoforming molds", "Compression molds",
            "Stamping dies", "Prototype molds", "Tooling and fixtures", "CNC machining"]),
        faq=MOLDS_FAQ, faq_title="Questions about custom molds &amp; tooling",
    ),
    dict(
        slug="aftermarket.html", nav="aftermarket", priority="0.8", cta=True, body_class="page-inner",
        title="Reverse Engineering & Aftermarket Parts | SDS Tooling",
        desc="No 3D model? Send a 2D print or a sample part. SDS Tooling reverse engineers it to 3D, builds a "
             "rapid prototype and makes the mold for your aftermarket part.",
        keywords="aftermarket plastic parts, reverse engineering services, sample part to 3D model, 2D drawing to "
                 "3D model, rapid prototyping, replacement part molds, Brampton",
        icon="i-scan", crumb="Aftermarket", eyebrow="Aftermarket Parts",
        h1="Aftermarket Parts, Reverse Engineering &amp; Rapid Prototyping",
        lead="Need an aftermarket part made but don't have a 3D model? Send us a 2D print or a sample part and "
             "we'll take it from 3D model to prototype to production mold.",
        service=dict(name="Aftermarket part reverse engineering and tooling", types=[
            "Reverse engineering", "2D to 3D model conversion", "Rapid prototyping", "Aftermarket part molds"]),
        faq=AFTERMARKET_FAQ, faq_title="Questions about aftermarket parts &amp; reverse engineering",
    ),
    dict(
        slug="company.html", nav="company", priority="0.7", cta=True, body_class="page-inner",
        title="About SDS Tooling | Family-Owned Mold Shop, Brampton",
        desc="SDS Tooling Inc. is a family-owned mold and tooling company in Brampton, near Toronto Pearson Airport, "
             "built on quality, reliability and JIT delivery.",
        keywords="about SDS Tooling, family-owned mold shop Brampton, tool and mold maker Ontario, mold makers near "
                 "Toronto Pearson, lean manufacturing, just-in-time delivery",
        icon="i-family", crumb="Company", eyebrow="Company",
        h1="A Family-Owned Mold &amp; Tooling Company in Brampton",
        lead="Customer focus, quality service, reliability and just-in-time delivery: the principles we've built "
             "SDS Tooling Inc. on.",
        faq=COMPANY_FAQ, faq_title="Questions about SDS Tooling",
    ),
    dict(
        slug="contact.html", nav="contact", priority="0.8", cta=False, body_class="page-inner",
        title="Request a Mold or Tooling Quote | Brampton, ON | SDS Tooling",
        desc="Request a quote for mold design, CNC programming or custom tooling. Send drawings, CAD files or a "
             "sample part to SDS Tooling in Brampton, Ontario.",
        keywords="mold quote Brampton, tooling quote Ontario, request a mold quote, contact SDS Tooling",
        icon="i-mail", crumb="Contact", eyebrow="Contact",
        h1="Request a Mold or Tooling Quote",
        lead="Tell us about your part or project. Drawings, CAD files, photos or just an idea are all a "
             "great place to start.",
        faq=CONTACT_FAQ, faq_title="Questions about requesting a quote",
    ),
    dict(
        slug="privacy-policy.html", nav="none", priority="0.2", cta=False, body_class="page-inner",
        title="Privacy Policy | SDS Tooling Inc.",
        desc="How SDS Tooling Inc. collects, uses and protects personal information shared through this website.",
        keywords="SDS Tooling privacy policy",
        icon="i-shield", crumb="Privacy Policy", eyebrow="Legal",
        h1="Privacy Policy",
        lead="How we collect, use and protect the information you share with us.",
    ),
    dict(
        slug="404.html", nav="none", priority=None, cta=False, body_class="page-inner page-404", noindex=True,
        title="Page Not Found | SDS Tooling Inc.",
        desc="The page you were looking for could not be found.",
        keywords="",
        icon="i-target", crumb="Page not found", eyebrow="Error 404",
        h1="This part isn't in our drawings.",
        lead="The page you're looking for has moved or no longer exists. Try one of the links below.",
    ),
]

# --------------------------------------------------------------------------- #
#  Build helpers                                                               #
# --------------------------------------------------------------------------- #
TOKEN = re.compile(r"\{\{\s*([a-z0-9_]+)\s*\}\}")
ICON = re.compile(r"\[\[(i-[a-z0-9-]+)\]\]")


def icon(name: str) -> str:
    return f'<svg class="icon" aria-hidden="true"><use href="#{name}"/></svg>'


def fill(text: str, ctx: dict, where: str) -> str:
    def sub(m: re.Match) -> str:
        key = m.group(1)
        if key not in ctx:
            raise KeyError(f"Unknown token {{{{{key}}}}} in {where}")
        return str(ctx[key])

    text = TOKEN.sub(sub, text)
    return ICON.sub(lambda m: icon(m.group(1)), text)


def read(rel: str) -> str:
    return (HERE / rel).read_text(encoding="utf-8")


def page_url(slug: str) -> str:
    return SITE["url"] + "/" + ("" if slug == "index.html" else slug)


def business_node() -> dict:
    url = SITE["url"]
    address = {
        "@type": "PostalAddress",
        "addressLocality": SITE["city"],
        "addressRegion": SITE["region"],
        "addressCountry": SITE["country"],
    }
    if SITE["street"]:
        address["streetAddress"] = SITE["street"]
    if SITE["postal"]:
        address["postalCode"] = SITE["postal"]
    node = {
        "@type": ["Organization", "LocalBusiness"],
        "@id": url + "/#business",
        "name": SITE["name"],
        "description": "Family-owned custom mold maker in Brampton, Ontario offering mold design, CNC programming "
                       "and custom molds and tooling for the plastics industry.",
        "url": url + "/",
        "logo": url + "/assets/img/logo-512.png",
        "image": url + "/assets/img/og-image.png",
        "email": SITE["email"],
        "address": address,
        "areaServed": [{"@type": "City", "name": a} for a in AREAS] + [{"@type": "State", "name": "Ontario"}],
        "knowsAbout": [
            "Mold design", "CNC programming", "Extrusion blow molds", "Rotational molds", "Thermoforming molds",
            "Compression molds", "Stamping dies", "Prototype molds", "Reverse engineering", "CAD conversion",
            "Surface modeling", "CNC machining",
        ],
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": "Mold & Tooling Services",
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s}} for s in SERVICES
            ],
        },
    }
    if "X" not in SITE["phone_tel"]:
        node["telephone"] = SITE["phone_tel"]
    if SITE.get("fax_tel"):
        node["faxNumber"] = SITE["fax_tel"]
    return node


def schema_for(page: dict) -> str:
    url = SITE["url"]
    graph: list[dict] = [
        business_node(),
        {"@type": "WebSite", "@id": url + "/#website", "url": url + "/", "name": SITE["name"],
         "publisher": {"@id": url + "/#business"}, "inLanguage": "en-CA"},
        {"@type": "WebPage", "@id": page_url(page["slug"]) + "#webpage", "url": page_url(page["slug"]),
         "name": page["title"], "description": page["desc"], "isPartOf": {"@id": url + "/#website"},
         "about": {"@id": url + "/#business"}, "author": {"@id": url + "/#business"},
         "publisher": {"@id": url + "/#business"}, "datePublished": SITE["published"], "dateModified": TODAY,
         "inLanguage": "en-CA"},
    ]
    if page.get("crumb"):
        graph.append({
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": url + "/"},
                {"@type": "ListItem", "position": 2, "name": html.unescape(page["crumb"]),
                 "item": page_url(page["slug"])},
            ],
        })
    if page.get("service"):
        svc = page["service"]
        graph.append({
            "@type": "Service",
            "name": svc["name"],
            "serviceType": svc["types"],
            "description": page["desc"],
            "url": page_url(page["slug"]),
            "provider": {"@id": url + "/#business"},
            "areaServed": [{"@type": "City", "name": a} for a in AREAS[:6]] + [{"@type": "State", "name": "Ontario"}],
        })
    if page.get("faq"):
        graph.append({
            "@type": "FAQPage",
            "@id": page_url(page["slug"]) + "#faq",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in page["faq"]
            ],
        })
    data = {"@context": "https://schema.org", "@graph": graph}
    return json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")


def faq_html(faq: list[tuple[str, str]]) -> str:
    items = []
    for i, (q, a) in enumerate(faq):
        q_html = html.escape(q)
        a_html = (html.escape(a)
                  .replace("50 x 20 x 20 inches (X x Y x Z)", "50&Prime; &times; 20&Prime; &times; 20&Prime; (X &times; Y &times; Z)")
                  .replace("50 x 20 x 20 inches", "50&Prime; &times; 20&Prime; &times; 20&Prime;"))
        items.append(
            f'<details class="reveal"{" open" if i == 0 else ""}>'
            f'<summary><h3 class="faq__q">{q_html}</h3></summary>'
            f'<div class="faq__a"><p>{a_html}</p></div></details>'
        )
    return "\n".join(items)


def areas_html() -> str:
    return "\n".join(f"<li>[[i-pin]]{a}</li>" for a in AREAS) + "\n<li class=\"areas__more\">+ all of Ontario</li>"


def contact_ctx() -> dict:
    street, postal = SITE["street"], SITE["postal"]
    addr_lines = []
    if street:
        addr_lines.append(html.escape(street))
    addr_lines.append(f"{SITE['city']}, Ontario{(' ' + html.escape(postal)) if postal else ''}")
    hours = SITE["hours"]
    fax = SITE.get("fax_display", "")
    address_line = ", ".join([*([street] if street else []), f"{SITE['city']}, ON" + (f" {postal}" if postal else "")])
    return {
        "address_html": "<br>".join(addr_lines),
        "address_line": html.escape(address_line),
        "hours_li": (f'<li>[[i-clock]]<span>{html.escape(hours)}</span></li>' if hours else ""),
        "hours_card": (
            f'<div class="contact-card"><span class="contact-card__icon">[[i-clock]]</span>'
            f'<span><small>Shop hours</small><b>{html.escape(hours)}</b></span></div>' if hours else ""
        ),
        "fax_li": (f'<li>[[i-file]]<span>Fax {html.escape(fax)}</span></li>' if fax else ""),
        "fax_card": (
            f'<div class="contact-card"><span class="contact-card__icon">[[i-file]]</span>'
            f'<span><small>Fax</small><b>{html.escape(fax)}</b></span></div>' if fax else ""
        ),
        "maps_url": "https://www.google.com/maps/search/?api=1&query="
                    + quote_plus(f"{SITE['name']}, {address_line}"),
    }


def build_page(page: dict, parts: dict) -> str:
    slug = page["slug"]
    body = read(f"pages/{slug}")
    hero = ""
    if page.get("h1") and slug != "index.html":
        hero = parts["page_hero"]
    ctx = {
        **{k: (html.escape(v) if isinstance(v, str) else v) for k, v in SITE.items()},
        **contact_ctx(),
        "title": html.escape(page["title"]),
        "desc": html.escape(page["desc"]),
        "keywords": html.escape(page.get("keywords", "")),
        "canonical": page_url(slug),
        "robots": '<meta name="robots" content="noindex, follow">' if page.get("noindex") else
                  '<meta name="robots" content="index, follow, max-image-preview:large">',
        "base": '<base href="/">' if slug == "404.html" else "",
        "schema": schema_for(page),
        "body_class": page["body_class"],
        "year": TODAY[:4],
        "today": TODAY,
        "faq_html": faq_html(page.get("faq") or []),
        "faq_title": page.get("faq_title", ""),
        "faq_section": parts["faq_section"] if page.get("faq") and slug != "index.html" else "",
        "updated_human": f"{_dt.date.fromisoformat(TODAY):%B} {_dt.date.fromisoformat(TODAY).day}, {TODAY[:4]}",
        "areas_html": areas_html(),
        "eyebrow": page.get("eyebrow", ""),
        "h1": page.get("h1", ""),
        "lead": page.get("lead", ""),
        "crumb": page.get("crumb", ""),
        "art_icon": page.get("icon", "i-gear"),
        "cta": parts["cta"] if page.get("cta") else "",
    }
    for key in NAV_KEYS:
        ctx[f"cur_{key}"] = ' aria-current="page"' if page["nav"] == key else ""

    doc = (parts["head"] + parts["header"] + '<main id="main">\n' + hero + body + "{{faq_section}}" + "</main>\n"
           + "{{cta}}" + parts["footer"])
    # two passes: the CTA/hero partials contain tokens of their own
    doc = fill(doc, ctx, slug)
    doc = fill(doc, ctx, slug)
    return doc


def write_sitemap() -> None:
    rows = []
    for p in PAGES:
        if p.get("noindex") or not p.get("priority"):
            continue
        rows.append(
            f"  <url>\n    <loc>{page_url(p['slug'])}</loc>\n    <lastmod>{TODAY}</lastmod>\n"
            f"    <changefreq>monthly</changefreq>\n    <priority>{p['priority']}</priority>\n  </url>"
        )
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(rows) + "\n</urlset>\n")
    (OUT / "sitemap.xml").write_text(xml, encoding="utf-8")
    robots = f"User-agent: *\nAllow: /\nDisallow: /404.html\n\nSitemap: {SITE['url']}/sitemap.xml\n"
    (OUT / "robots.txt").write_text(robots, encoding="utf-8")


LLMS_PAGES = [
    ("index.html", "Home", "Overview of SDS Tooling, its capabilities, equipment and frequently asked questions"),
    ("services.html", "Services", "Mold design, CNC programming, custom molds, turnkey projects, onsite consulting, 3D modeling, aftermarket parts"),
    ("design_programming.html", "Mold Design & CNC Programming", "Product design, surface modeling, mold design, reverse engineering, 2D-to-3D CAD conversion, CNC programming"),
    ("molds_tooling.html", "Custom Molds & Tooling", "Extrusion blow, roto, thermoforming, compression and prototype molds; stamping dies; fixtures; CNC equipment"),
    ("aftermarket.html", "Aftermarket Parts & Reverse Engineering", "From a 2D print or sample part to a 3D model, rapid prototype and production mold"),
    ("company.html", "About SDS Tooling", "Family-owned mold shop in Brampton: mission, facility and clients"),
    ("contact.html", "Request a Quote", "Quote form, phone, email, address and what to include in a request"),
]


def write_llms_txt() -> None:
    """A short Markdown guide for AI assistants (llmstxt.org convention)."""
    lines = [
        f"# {SITE['name']}",
        "",
        "> Family-owned custom mold maker and CNC tooling shop in Brampton, Ontario, Canada. SDS Tooling designs "
        "plastic parts and molds, writes CNC programs, and builds aluminum, hybrid and steel molds for extrusion "
        "blow molding, rotational molding, thermoforming and compression molding, plus prototype molds, stamping "
        "dies, fixtures and patterns.",
        "",
        f"- Address: {SITE['street']}, {SITE['city']}, ON {SITE['postal']}, Canada (near Toronto Pearson Airport)",
        f"- Phone: {SITE['phone_display']}" + (f" | Fax: {SITE['fax_display']}" if SITE.get("fax_display") else ""),
        f"- Email: {SITE['email']}",
        "- Service area: Brampton, the Greater Toronto Area and Ontario",
        "- Facility: 5,000 sq. ft., in-house design, CNC programming and machining",
        "- CNC machining envelope: 50 x 20 x 20 inches (larger work with local partners)",
        "- Equipment: HAAS VF4 vertical machining center, Ikegai TUR15 CNC lathe, conventional milling and drilling",
        "",
        "## Pages",
        "",
    ]
    for slug, name, note in LLMS_PAGES:
        lines.append(f"- [{name}]({page_url(slug)}): {note}")
    lines += ["", "## Optional", "", f"- [Privacy Policy]({page_url('privacy-policy.html')})",
              f"- [Sitemap]({SITE['url']}/sitemap.xml)", ""]
    (OUT / "llms.txt").write_text("\n".join(lines), encoding="utf-8", newline="\n")


# --------------------------------------------------------------------------- #
#  Raster images (Open Graph preview + icons) - needs Pillow                    #
# --------------------------------------------------------------------------- #
def make_images() -> None:
    try:
        from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
    except ImportError:
        print("  ! Pillow not installed - skipped og-image.png and PNG icons (pip install pillow)")
        return

    img_dir = OUT / "assets" / "img"
    img_dir.mkdir(parents=True, exist_ok=True)
    INK, ORANGE, STEEL = (12, 15, 20), (255, 106, 31), (143, 163, 184)

    def font(names: list[str], size: int):
        for n in names:
            for base in (Path("C:/Windows/Fonts"), Path("/Library/Fonts"), Path("/System/Library/Fonts"),
                         Path("/usr/share/fonts/truetype/dejavu")):
                if (base / n).exists():
                    return ImageFont.truetype(str(base / n), size)
        return ImageFont.load_default(size=size)

    bold = ["segoeuib.ttf", "arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf"]
    regular = ["segoeui.ttf", "arial.ttf", "Arial.ttf", "DejaVuSans.ttf"]
    mono = ["consola.ttf", "Menlo.ttc", "DejaVuSansMono.ttf"]

    def cubic(p0, p1, p2, p3, n=18):
        out = []
        for i in range(1, n + 1):
            t = i / n
            a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
            out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
        return out

    bottle = [(262, 80), (262, 128)]
    bottle += cubic((262, 128), (262, 150), (200, 160), (200, 195)) + [(200, 335)]
    bottle += cubic((200, 335), (200, 358), (215, 370), (240, 370)) + [(320, 370)]
    bottle += cubic((320, 370), (345, 370), (360, 358), (360, 335)) + [(360, 195)]
    bottle += cubic((360, 195), (360, 160), (298, 150), (298, 128)) + [(298, 80)]

    # ---- Open Graph image 1200x630 -------------------------------------------
    W, H, SS = 1200, 630, 2
    w, h = W * SS, H * SS
    im = Image.new("RGB", (w, h), INK)
    d = ImageDraw.Draw(im)
    for x in range(0, w, 44 * SS):
        d.line([(x, 0), (x, h)], fill=(22, 27, 35), width=SS)
    for y in range(0, h, 44 * SS):
        d.line([(0, y), (w, y)], fill=(22, 27, 35), width=SS)
    glow = Image.new("RGB", (w, h), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse((1500 * SS // 2, -500 * SS // 2, 2900 * SS // 2, 900 * SS // 2), fill=(110, 42, 8))
    im = ImageChops.add(im, glow.filter(ImageFilter.GaussianBlur(140 * SS)))

    s, ox, oy = 0.78 * SS, 765 * SS, 92 * SS

    def m(pt):
        return (ox + pt[0] * s, oy + pt[1] * s)

    def mr(x0, y0, x1, y1):
        return [m((x0, y0)), m((x1, y1))]

    hatch = Image.new("RGB", (w, h), INK)
    hd = ImageDraw.Draw(hatch)
    for k in range(-h, w, 9 * SS):
        hd.line([(k, h), (k + h, 0)], fill=(44, 53, 64), width=SS)
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.rectangle(mr(100, 80, 460, 400), fill=255)
    md.polygon([m(p) for p in bottle], fill=0)
    im.paste(hatch, (0, 0), mask)

    pglow = Image.new("RGB", (w, h), (0, 0, 0))
    ImageDraw.Draw(pglow).polygon([m(p) for p in bottle], fill=(150, 60, 12))
    im = ImageChops.add(im, pglow.filter(ImageFilter.GaussianBlur(26 * SS)))
    d = ImageDraw.Draw(im)
    d.polygon([m(p) for p in bottle], fill=ORANGE)
    lw = 2 * SS
    for box in [(70, 60, 100, 420), (460, 60, 490, 420), (100, 80, 280, 400), (280, 80, 460, 400)]:
        d.rectangle(mr(*box), outline=STEEL, width=lw)
    d.line([m(p) for p in bottle] + [m(bottle[0])], fill=(255, 190, 120), width=lw)
    for cy in (120, 200, 280, 360):
        for cx in (140, 420):
            c = m((cx, cy))
            r = 7 * s
            d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), outline=STEEL, width=lw)
    for y in range(52 * 1, 440, 14):
        d.line([m((280, y)), m((280, y + 8))], fill=(255, 181, 71), width=SS)

    x0 = 72 * SS
    d.text((x0, 150 * SS), "MOLD DESIGN  \u00b7  CNC PROGRAMMING  \u00b7  TOOLING", font=font(mono, 21 * SS), fill=ORANGE)
    d.text((x0, 192 * SS), "SDS Tooling Inc.", font=font(bold, 78 * SS), fill=(255, 255, 255))
    d.text((x0, 300 * SS), "Custom molds & precision tooling", font=font(regular, 38 * SS), fill=(205, 212, 222))
    d.text((x0, 350 * SS), "Brampton, Ontario, Canada", font=font(regular, 38 * SS), fill=(205, 212, 222))
    d.rectangle((x0, 452 * SS, x0 + 72 * SS, 458 * SS), fill=ORANGE)
    d.text((x0, 482 * SS), "www.sdstooling.com", font=font(mono, 24 * SS), fill=(150, 160, 172))
    im.resize((W, H), Image.LANCZOS).save(img_dir / "og-image.png", optimize=True)

    # ---- square brand mark (apple-touch-icon + schema logo) -------------------
    def mark(size: int, path: Path) -> None:
        f = 8
        n = size * f
        k = n / 40
        icon_im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        g = ImageDraw.Draw(icon_im)
        g.rounded_rectangle((0, 0, n - 1, n - 1), radius=9 * k, fill=ORANGE)
        sw = round(2.2 * k)
        g.rectangle((11 * k, 12 * k, 19 * k, 28 * k), outline=INK, width=sw)
        g.rectangle((21 * k, 12 * k, 29 * k, 28 * k), outline=INK, width=sw)
        r = 3.6 * k
        g.arc((19 * k - r, 20 * k - r, 19 * k + r, 20 * k + r), 90, 270, fill=INK, width=sw)
        g.arc((21 * k - r, 20 * k - r, 21 * k + r, 20 * k + r), 270, 90, fill=INK, width=sw)
        icon_im.resize((size, size), Image.LANCZOS).save(path, optimize=True)

    mark(180, img_dir / "apple-touch-icon.png")
    mark(512, img_dir / "logo-512.png")


# --------------------------------------------------------------------------- #
def main() -> None:
    parts = {name: read(f"partials/{name}.html")
             for name in ("head", "header", "footer", "cta", "page_hero", "faq_section")}
    OUT.mkdir(parents=True, exist_ok=True)
    for page in PAGES:
        out = build_page(page, parts)
        leftovers = TOKEN.findall(out)
        if leftovers:
            raise SystemExit(f"Unfilled tokens in {page['slug']}: {leftovers}")
        (OUT / page["slug"]).write_text(out, encoding="utf-8", newline="\n")
        print(f"  built {page['slug']}")
    write_sitemap()
    print("  built sitemap.xml, robots.txt")
    write_llms_txt()
    print("  built llms.txt")
    make_images()
    print("  built og-image.png, apple-touch-icon.png, logo-512.png")
    print(f"Done -> {OUT}")


if __name__ == "__main__":
    main()
