![L'Arte di Rallentare — Official Website Repository Cover](.github/assets/cover.png)

# L'Arte di Rallentare — Official Website

**Live Website:** [https://www.artedirallentare.it/](https://www.artedirallentare.it/)

---

## Project Overview

This repository contains the source code and editorial assets for the official bilingual website of *L'Arte di Rallentare nell'Era dell'Iper-Velocità* (English edition: *The Art of Slowing Down in the Age of Hyper-Velocity*), a non-fiction essay by Nicola Mastromarino.

The site is designed and operated as a zero-framework, zero-build-step static web platform deployed on Vercel, combining book presentation, an archived cultural presentation page, and a non-clinical interactive attention exercise in both Italian and English.

---

## Project Motivation and Objectives

A website dedicated to protecting human attention and deliberate pacing should reflect those principles in its engineering:

- **Editorial clarity over visual noise:** Typography, generous spacing, and restrained color tokens carry the reading experience without trackers, cookie banners, pop-ups, or third-party analytics.
- **Longevity and zero maintenance churn:** Pure HTML5, CSS3, and vanilla JavaScript eliminate framework upgrade cycles, hydration overhead, and client-side bundler complexity.
- **Production-grade baseline:** Despite its static simplicity, the site enforces strict HTTP security headers, WCAG 2.1 AA accessibility practices, structured bilingual SEO, and automated Playwright regression testing.

---

## Technical Architecture

The platform follows a multi-page static document architecture served directly from the repository root via Vercel's edge network with clean URLs (`cleanUrls: true` in `vercel.json`):

```
Browser (Desktop / Mobile)
   │
   ▼ HTTPS + Edge Security Headers (vercel.json)
Vercel Static Hosting (www.artedirallentare.it)
   ├── /                → index.html        (Italian landing page)
   ├── /en/             → en/index.html     (English landing page)
   ├── /evento          → evento.html       (Dec 5, 2026 event archive)
   ├── /test            → test.html         (Italian attention exercise)
   ├── /en/test         → en/test.html      (English attention exercise)
   ├── /style.css?v=5   → Shared editorial stylesheet
   └── /robots.txt, /sitemap.xml, /llms.txt
```

For a detailed architectural breakdown, see [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## Technology Stack

- **Markup:** Semantic HTML5 with ARIA landmarks and JSON-LD structured data.
- **Styling:** Shared CSS3 design system (`style.css`) using CSS custom properties, fluid `clamp()` typography, and responsive grid/flexbox layouts.
- **Interactivity:** Vanilla JavaScript (no runtime libraries) for accessible mobile navigation and the timed attention exercise state machine.
- **Hosting & Edge Headers:** Vercel static deployment configured via `vercel.json`.
- **Quality Assurance:** Deterministic Python + Playwright Chromium CI suite (`tests/verify_site.py`).

---

## Bilingual Content Strategy

The website serves parallel Italian (default) and English editions with consistent structure and terminology:

- **Italian routes:** `/`, `/evento`, `/test` (`lang="it"`, EUR pricing, Amazon.it links).
- **English routes:** `/en/`, `/en/test` (`lang="en"`, USD pricing, Amazon.com links).
- **Cross-language discovery:** Bidirectional `<link rel="alternate" hreflang="it|en|x-default">` annotations, localized Open Graph locales (`it_IT` / `en_US`), and root-relative language switcher links (`/en/` and `/`) that work identically across local development, Vercel Previews, and production.

---

## Accessibility Implementation

Accessibility is implemented directly in semantic markup, CSS, and keyboard handlers:

- **Landmarks & Skip Navigation:** Every page includes a localized `<a href="#main-content" class="skip-link">` that becomes visible on keyboard `Tab` focus, alongside `<header>`, `<nav>`, `<main id="main-content">`, and `<footer>` landmarks.
- **Heading & Reading Order:** Single `<h1>` per page with sequential heading levels (no skipped heading tiers).
- **Keyboard & Focus Management:** Mobile navigation supports `aria-expanded`, `aria-controls`, and `Escape`-to-close with focus restoration; the interactive attention test supports keyboard activation (`Enter`/`Space`), `aria-live="polite"` status announcements, and programmatic focus transitions between screens.
- **Color Contrast:** Foreground/background color pairs on both light paper (`#faf8f2`) and dark slate (`#292e28`) surfaces, including status badges and dark-theme step indicators, are calibrated to meet WCAG 2.1 AA contrast ratios.

---

## Security Architecture

Static hosting minimizes the server-side attack surface, complemented by edge HTTP headers configured in `vercel.json`:

- **`Content-Security-Policy`:** Restricts scripts, styles, fonts, images, connections, and form targets (`default-src 'self'`, `frame-ancestors 'none'`, `object-src 'none'`, `base-uri 'self'`, `upgrade-insecure-requests`), permitting only Google Fonts and Formspree where explicitly required.
- **`X-Frame-Options: DENY`:** Prevents clickjacking and unauthorized framing.
- **`Permissions-Policy`:** Disables `camera`, `microphone`, `geolocation`, and `interest-cohort`.
- **`X-Content-Type-Options: nosniff`** and **`Referrer-Policy: strict-origin-when-cross-origin`**.
- **External Link Hygiene:** All external `target="_blank"` links include `rel="noopener noreferrer"`.
- **Privacy by Design:** Zero analytics scripts, zero tracking cookies, and zero third-party ad networks.

---

## SEO and Discoverability

- **Canonical & Hreflang:** Explicit canonical URLs pointing to `https://www.artedirallentare.it/` and bidirectional `it` / `en` / `x-default` alternates.
- **Structured Data (JSON-LD):** `WebSite`, `Book` (with verified eBook/Paperback offers), `Event` (archived December 5, 2026 cultural presentation), and `WebApplication` (`EducationalApplication`, explicitly non-clinical) schemas.
- **Crawling & AI Indexing:** Validated `robots.txt`, `sitemap.xml` (5 indexable canonical URLs), and `llms.txt` / `llm.txt` summary files.
- **Preview Isolation:** Vercel Preview deployments automatically carry `X-Robots-Tag: noindex`, while production pages emit no `noindex` directive.

---

## Performance Considerations

- **Zero JavaScript Bundle:** No framework runtime, hydration cost, or third-party tag managers.
- **CLS Prevention:** Explicit `width` and `height` attributes on hero covers, event gallery photographs, and poster images.
- **Progressive Media Loading:** `loading="eager"` with `fetchpriority="high"` on the above-the-fold book cover; `loading="lazy"` and `decoding="async"` on below-the-fold gallery imagery, with WebP `<picture>` delivery for the event poster.
- **Font Preconnect:** `preconnect` hints for `fonts.googleapis.com` and `fonts.gstatic.com` with `display=swap`.

---

## Repository Structure

```text
.
├── .github/
│   ├── assets/                 # Repository-only cover & 1280x640 social preview (separated from site)
│   └── workflows/ci.yml        # Deterministic HTML/CSS/Playwright quality gate
├── docs/
│   ├── ARCHITECTURE.md         # Technical architecture & trade-offs
│   └── LICENSE_PROPOSAL.md     # Source-code MIT vs. editorial copyright separation proposal
├── en/
│   ├── index.html              # English landing page
│   ├── test.html               # English interactive attention exercise
│   ├── soon.html               # Legacy pre-launch page (noindex)
│   ├── cover.png               # English book cover
│   └── favicon.png
├── tests/
│   └── verify_site.py          # Automated HTML, CSS, SEO, CSP & Playwright E2E suite
├── index.html                  # Italian landing page
├── evento.html                 # Cultural presentation archive (Dec 5, 2026)
├── test.html                   # Italian interactive attention exercise
├── soon.html                   # Legacy pre-launch page (noindex)
├── style.css                   # Shared editorial stylesheet
├── vercel.json                 # Clean URLs & HTTP security headers
├── robots.txt                  # Crawler directives
├── sitemap.xml                 # Canonical bilingual sitemap
├── llms.txt / llm.txt          # Machine-readable site overview
├── cover.png                   # Italian book cover
├── evento-*.jpg                # Event photography
└── locandina-evento.*          # Event poster assets
```

---

## Local Development

No Node build step or frontend framework is required.

### Option 1 — Vercel CLI (replicates clean URLs and headers)

```bash
npx vercel dev
```

### Option 2 — Python Static Server

```bash
python -m http.server 8000
```

> Note: `python -m http.server` serves files directly (e.g., `/test.html`) and does not replicate Vercel's `cleanUrls` rewrites or `vercel.json` HTTP headers. The automated test runner in `tests/verify_site.py` includes a lightweight local server that mirrors both `cleanUrls` and `vercel.json` headers.

---

## Testing and Quality Assurance

The repository includes a deterministic verification suite (`tests/verify_site.py`) executed locally and in GitHub Actions:

```bash
python -m pip install playwright
python -m playwright install chromium
python tests/verify_site.py
```

The suite verifies:
- Static configuration (`vercel.json` security headers, `robots.txt`, `sitemap.xml`, `llms.txt` consistency, CSS brace balance).
- Internal link and asset integrity across all routes.
- Bilingual IT/EN route parity, `canonical`, `hreflang`, Open Graph, and parseable JSON-LD.
- Playwright Chromium rendering across desktop (`1440×900`) and mobile (`390×844`) viewports with live `vercel.json` CSP headers injected (zero console errors, zero CSP violations, zero broken images, zero horizontal overflow).
- Keyboard accessibility (`Tab` skip-link focus, mobile menu `Escape`, single `<h1>`, no heading skips) and end-to-end completion of `/test` and `/en/test` without submitting external forms.

---

## Deployment Workflow

- **Production:** Managed automatically by Vercel from the `master` branch and served at [https://www.artedirallentare.it/](https://www.artedirallentare.it/).
- **Pull Requests:** Every branch pushed to a PR generates an isolated, non-indexed Vercel Preview deployment alongside the GitHub Actions CI workflow.
- **Rollback:** Instant rollback to any prior validated Vercel Production deployment or `git revert` on `master`.

---

## Engineering Decisions and Trade-Offs

- **Static HTML/CSS/JS over a SPA/SSR framework:** Chosen for near-zero latency, direct auditability, and long-term stability. Trade-off: shared header/footer markup is duplicated across static HTML pages rather than templated at build time, mitigated by automated parity checks in `tests/verify_site.py`.
- **Inline page scripts and CSP `'unsafe-inline'`:** Preserves the zero-build architecture for the small menu toggle and attention test scripts. Trade-off: requires `'unsafe-inline'` in `script-src`/`style-src`; moving scripts to external `.js` files would allow stricter hash/nonce-free CSP in a future iteration.
- **No analytics or consent banners:** Eliminates tracking scripts and cookie prompts in alignment with the book's philosophy. Trade-off: no client-side behavioral funnels.

---

## License and Intellectual Property

Please note the strict separation between **software source code** and **editorial/creative assets**:

- **Editorial Content, Book Covers, Event Photography & Branding:** All Rights Reserved by Nicola Mastromarino (and respective credited contributors). These materials may **not** be reproduced, redistributed, or used commercially without explicit written permission.
- **Software Source Code (HTML/CSS/JS templates, configuration, test scripts):** A source-code-only MIT License proposal is documented in [`docs/LICENSE_PROPOSAL.md`](docs/LICENSE_PROPOSAL.md) pending formal adoption by the author.

---

## Author

**Nicola Mastromarino** — AI Engineer & Author  
Website: [https://www.artedirallentare.it/](https://www.artedirallentare.it/) · GitHub: [github.com/NicolaM99](https://github.com/NicolaM99)
