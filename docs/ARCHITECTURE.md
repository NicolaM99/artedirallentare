# Technical Architecture — `www.artedirallentare.it`

## 1. System Overview

`www.artedirallentare.it` is a static, bilingual (Italian / English) multi-page editorial website hosted on Vercel with zero frontend frameworks, zero runtime npm dependencies, and zero application build step.

### Core Architectural Goals
1. **Minimal client footprint:** Serve pre-authored semantic HTML5 documents, a single shared stylesheet (`style.css?v=5`), and minimal vanilla JavaScript for navigation and the interactive attention exercise.
2. **Strict edge security:** Enforce `Content-Security-Policy`, `X-Frame-Options: DENY`, `Permissions-Policy`, `X-Content-Type-Options: nosniff`, and `Referrer-Policy` globally via `vercel.json`.
3. **Bilingual parity:** Maintain clean parallel routes (`/` ↔ `/en/`, `/test` ↔ `/en/test`) with consistent canonical URLs, `hreflang` annotations, and localized accessibility labels.
4. **Deterministic verification:** Validate HTML semantics, CSS syntax, internal links, SEO/JSON-LD, live CSP compliance, and interactive flows via Playwright Chromium in CI without modifying runtime behavior.

---

## 2. Routing & Static Asset Separation

Vercel serves static files with `"cleanUrls": true`:

| Public Route | Source File | Language | Indexable | Notes |
| :--- | :--- | :---: | :---: | :--- |
| `/` | `index.html` | `it` | Yes | Italian landing page, synopsis, 10 protocols, event recap, Amazon.it links |
| `/en/` | `en/index.html` | `en` | Yes | English landing page, synopsis, 10 protocols, Amazon.com links |
| `/evento` | `evento.html` | `it` | Yes | Archive of the December 5, 2026 cultural presentation |
| `/test` | `test.html` | `it` | Yes | Non-clinical interactive attention exercise (Italian) |
| `/en/test` | `en/test.html` | `en` | Yes | Non-clinical interactive attention exercise (English) |
| `/soon`, `/en/soon` | `soon.html`, `en/soon.html` | `it` | No (`noindex, follow`) | Legacy pre-launch notification pages (Formspree) |

Repository-only presentation and engineering artifacts (`.github/assets/`, `.github/workflows/`, `docs/`, `tests/`) are stored separately from site assets so production pages remain unaffected.

---

## 3. Security & Privacy Model

- **Edge Headers (`vercel.json`):**
  - `Content-Security-Policy`: `default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self' https://formspree.io; form-action 'self' https://formspree.io; base-uri 'self'; frame-ancestors 'none'; object-src 'none'; upgrade-insecure-requests`
  - `X-Frame-Options: DENY`
  - `Permissions-Policy: camera=(), microphone=(), geolocation=(), interest-cohort=()`
  - `X-Content-Type-Options: nosniff`
  - `Referrer-Policy: strict-origin-when-cross-origin`
- **External Integrations (Minimal Surface):**
  - Google Fonts (`fonts.googleapis.com` / `fonts.gstatic.com`) for `Source Serif 4` and `Inter`.
  - Formspree (`https://formspree.io/f/mnjkrnvj`) on legacy `/soon` pages only.
  - Static outbound links to Amazon.it, Amazon.com, LinkedIn, Instagram, and Google Maps (all `target="_blank"` links enforce `rel="noopener noreferrer"`).
- **Privacy:** Zero cookies, zero analytics scripts, zero third-party trackers.

---

## 4. Accessibility & Interactive State Machine

- **Skip Navigation & Landmarks:** All 7 HTML pages include `<a href="#main-content" class="skip-link">` and `<main id="main-content">`.
- **Mobile Navigation:** Toggle button uses `type="button"`, `aria-expanded`, `aria-controls="primary-nav"`, and closes on `Escape` while returning focus to `.menu-toggle`.
- **Attention Exercise (`/test`, `/en/test`):** Pure client-side state machine (`#screen-intro` → `#screen-silence` → `#screen-silence-fail`/`#screen-reading` → `#screen-quiz` → `#screen-results`) with `aria-live="polite"` feedback and programmatic heading focus management. No user data is transmitted to any backend.

---

## 5. Quality Assurance Pipeline

`.github/workflows/ci.yml` executes `tests/verify_site.py` on every push and pull request to `master`, serving the repository locally with mirrored Vercel `cleanUrls` and `vercel.json` HTTP headers and auditing every route in headless Chromium at desktop (`1440×900`) and mobile (`390×844`) viewports.
