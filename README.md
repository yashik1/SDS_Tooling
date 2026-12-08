# SDS Tooling Inc. - Website Redesign

A fast, modern, SEO-optimized replacement for **sdstooling.com**: custom mold design, CNC programming and tooling in Brampton, Ontario.

- Plain static HTML/CSS/JS: no framework, no database, no plugins. It runs on any web host.
- Responsive (desktop, tablet, mobile) and accessible (skip link, focus states, reduced-motion support).
- Animated "blueprint" hero (a blow-mold section drawing that opens and closes like a production cycle).
- Built around a keyword map for Brampton, GTA and Ontario mold-making searches (see below).

```
site/          <- the finished website: upload the CONTENTS of this folder to the web host
_build/        <- page templates and build script (edit these, then rebuild)
  build.py     <- contact details, page titles, meta descriptions, FAQ, structured data
  partials/    <- shared head, header, footer, call-to-action, page hero
  pages/       <- the body content of each page
```

## Before going live: details to confirm

Contact details live in the `SITE` block at the top of `_build/build.py`. After editing it, run `python _build/build.py`.

The values below were taken from the old sdstooling.com contact page (in search engines' saved copy, since the live contact page is compromised) and match the Yellow Pages and Dun & Bradstreet listings. **Confirm them with the client**, especially that the email inbox is monitored.

| Setting | Current value | Notes |
|---|---|---|
| `phone_display` / `phone_tel` | 905-793-5273 | Shown in the CTA band, footer, contact page and schema |
| `fax_display` / `fax_tel` | 905-793-2719 | Shown in the footer and contact page; leave empty to hide |
| `email` | info@sdstooling.com | Receives quote requests from the form |
| `street`, `postal` | 140 Advance Blvd, Unit 8 · L6T 4Z8 | Used for Google Maps, the footer and local-SEO schema |
| `hours` | empty (hidden) | Optional, e.g. `Mon-Fri, 8:00 am - 5:00 pm` |
| `form_endpoint` | empty | Optional. Without it, the quote form opens the visitor's email app pre-filled. For true form submission, create a free [Formspree](https://formspree.io) form and paste its URL here |

**Content to confirm with the client**
- **Logo**: the header uses a placeholder "mold halves" mark plus an "SDS / Tooling Inc." wordmark. Swap in the official logo if preferred.
- **Machine name**: the old site says "IKIGI TUR15". This was corrected to **Ikegai TUR15** (the Japanese CNC lathe maker). Please confirm.
- **Client list**: "Breyer Castings Technogies" was corrected to "Technologies". Confirm all five clients are still happy to be listed.
- **Rapid prototyping**: the old Aftermarket page contained an unfinished note ("SLS, SLA, FDM - pick the one we use"). The new copy only says *CNC-machined* rapid prototypes. Add 3D printing if SDS offers it.
- **FAQ answers**: each service page, the company page and the contact page now have a short FAQ (defined in `_build/build.py`, e.g. `MOLDS_FAQ`). The answers only restate facts already on the site, but please have the client read them. The contact FAQ says SDS aims to reply **within 48 hours**, taken from the old contact page.
- **Project photos**: the Aftermarket page uses illustrations for "sample → 3D model → mold". Real photos (for example the rubber mold project mentioned on the old site) would strengthen it.
- **Privacy policy**: a plain-language PIPEDA-style policy replaces the old "coming soon" page. Have it reviewed.

## ⚠️ Security issue on the current live site

While reviewing sdstooling.com (December 2026), we found:
- The homepage loads a script from **`stay.linestoget.com`**, a domain associated with injected redirect malware.
- `services.html` redirected to a spam domain, and `contactus.php` redirected to an unrelated software site.
- `index.html` returns a 404 error.

The hosting account appears to be **compromised**. Before uploading the new site:
1. Change the hosting control-panel, FTP and database passwords.
2. Delete **all** old files on the server (including any unknown `.php` files and `.htaccess`), then upload the new `site/` folder.
3. Ask the host to scan the account, and request a review in Google Search Console if Google has flagged the site.

## Keyword strategy

Each page targets its own cluster, so pages don't compete with each other. Keywords appear in the `<title>`, meta description, H1, headings, body copy, image/SVG descriptions and schema.org data.

| Page | Primary keywords | Supporting keywords |
|---|---|---|
| Home `index.html` | mold maker Brampton · custom mold manufacturing Ontario | mold design and CNC programming, plastic mold tooling GTA, blow molds, roto molds, thermoforming molds, prototype molds |
| Services `services.html` | mold making services · tooling services Brampton | turnkey mold projects, onsite engineering consulting, 3D modeling services, CAD conversion |
| Design & Programming `design_programming.html` | mold design services · CNC programming services | product design, surface modeling, reverse engineering, 2D to 3D CAD conversion, blow mold design, vacuum forming design, pattern design |
| Molds & Tooling `molds_tooling.html` | custom molds Ontario · CNC machining Brampton | extrusion blow molds, rotational / roto molds, thermoforming molds, compression molds, stamping dies, prototype molds, aluminum molds, jigs and fixtures |
| Aftermarket `aftermarket.html` | aftermarket plastic parts · reverse engineering services | sample part to 3D model, 2D drawing to 3D model, rapid prototyping, replacement part molds |
| Company `company.html` | family-owned mold shop Brampton · tool and mold maker Ontario | near Toronto Pearson, lean manufacturing, just-in-time delivery |
| Contact `contact.html` | mold quote Brampton · request a tooling quote | contact SDS Tooling |

**Local SEO**: service-area chips and FAQ copy cover Brampton, Mississauga, Toronto, Etobicoke, Vaughan, Woodbridge, Concord, Caledon, Bolton, Milton, Oakville and Halton Hills.

## Technical SEO included
- Unique title, meta description and keywords on every page, plus canonical URLs, Open Graph and Twitter cards (`og-image.png` is 1200×630).
- schema.org JSON-LD: `Organization`/`LocalBusiness` (services, area served, phone, fax, address), `WebSite`, `WebPage` (with publisher, `datePublished` and `dateModified`), `BreadcrumbList`, `Service` on the service pages, and `FAQPage` on every page that shows a FAQ. The FAQ questions are `<h3>` headings so AI answer engines can quote them.
- `llms.txt` (generated by the build) summarises the business and links the key pages for AI assistants.
- `/index.html` redirects permanently to `/`, so the homepage has a single URL.
- `sitemap.xml` and `robots.txt` are generated by the build.
- Exactly one H1 per page, semantic landmarks and descriptive link text.
- **Old URLs are preserved** (`design_programming.html`, `molds_tooling.html`, `aftermarket.html`, `company.html`, `services.html`), so existing rankings and backlinks carry over. `.htaccess` 301-redirects `contactus.php` → `contact.html` and `privacy-policy.htm` → `privacy-policy.html`.
- `.htaccess` also forces HTTPS and www, and adds security headers, compression and caching (Apache hosts).

After launch: submit `https://www.sdstooling.com/sitemap.xml` in Google Search Console and Bing Webmaster Tools, and make sure the **Google Business Profile** uses the same name, address and phone as the website.

## Hosting (Vercel)

The site is hosted on **Vercel** (team "yashik1's projects", project `sds-tooling`), linked to this GitHub repo with **Root Directory = `site`**, Framework "Other" and no build or install command. Vercel serves the static files from its global CDN.

- **Every push to `main` deploys to production automatically.** Other branches get preview URLs.
- `site/vercel.json` holds the Vercel equivalents of `.htaccess`: the `contactus.php` and `privacy-policy.htm` 301 redirects and the security headers. It also sends `X-Robots-Tag: noindex` on `*.vercel.app` addresses, so the Vercel URL isn't indexed as a duplicate of the real domain.
- **Plan**: Vercel's free Hobby plan is for non-commercial use only, so a business site like this one should run on the Pro plan.
- **Connecting sdstooling.com**: in Vercel, open the project → Settings → Domains, add `www.sdstooling.com` and `sdstooling.com` (redirect the apex to www), then set the DNS records Vercel shows at the domain registrar. HTTPS certificates are issued automatically. Once DNS points to Vercel, the compromised old host is no longer serving the site, but still clean up or close that hosting account.
- Because the build runs locally (`python _build/build.py`), commit the regenerated `site/` files along with any template changes.

**Alternative host (Railway or any Docker host).** The `Dockerfile` and `Caddyfile` at the repo root build a small [Caddy](https://caddyserver.com) image that serves `site/` with the same redirects, headers and 404 page (plus `noindex` on `*.up.railway.app`). Vercel ignores them.

## Preview locally

```powershell
python -m http.server 8765 --directory site
```
Then open http://localhost:8765.

## Rebuild after editing

```powershell
python _build/build.py
```
Requires Python 3.9+. Pillow (`pip install pillow`) is optional; it regenerates `og-image.png` and the PNG icons.
