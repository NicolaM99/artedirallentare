# Licensing & Intellectual Property Proposal (Pending Author Approval)

> **Status:** PROPOSAL ONLY — No open-source license has been formally applied to this repository yet. Adoption requires explicit confirmation from the author (Nicola Mastromarino).

## Recommended Structure: Dual Boundary (MIT for Code / All Rights Reserved for Editorial Assets)

Because this repository combines **web engineering source code** with **published literary, visual, and photographic works**, applying a blanket open-source license to the entire repository would inadvertently grant redistribution rights to the book's prose, covers, and event photography.

### 1. Software Source Code — Proposed MIT License
Applies **exclusively** to the technical structure and automation code:
- HTML structural templates and layout markup (excluding literary/editorial text)
- CSS design system and stylesheet (`style.css`)
- Client-side vanilla JavaScript logic (mobile menu, attention test state machine)
- Configuration files (`vercel.json`, `.github/workflows/ci.yml`)
- Automated test scripts (`tests/verify_site.py`)

### 2. Editorial & Creative Assets — Strictly All Rights Reserved (Excluded from MIT)
The following materials remain **Copyright © 2026 Nicola Mastromarino (and respective credited contributors). All Rights Reserved** and may **not** be copied, modified, redistributed, or used commercially without prior written consent:
- **Editorial Content:** All Italian and English book titles, synopses, excerpts, protocol descriptions, author biographies, and event recap text (`index.html`, `en/index.html`, `evento.html`, `test.html`, `en/test.html`, `llms.txt`, `llm.txt`).
- **Book Covers & Brand Assets:** `cover.png`, `en/cover.png`, `favicon.png`, `en/favicon.png`, and repository editorial plates (`.github/assets/*`).
- **Event Posters:** `locandina-evento.jpg`, `locandina-evento.png`, `locandina-evento.webp`, `POSTER_FINALE_v2.png`.
- **Event Photography:** `evento-relatori.jpg`, `evento-pubblico.jpg`, `evento-palco.jpg`.
- **Third-Party & Credited Materials:**
  - Seneca quote (*De Brevitate Vitae*, public domain classical text).
  - Event recap text credited to `@sognidelsottosulo` (Instagram post `DgmYWHciEr8`).
  - Third-party fonts loaded via Google Fonts (`Source Serif 4`, `Inter` — SIL Open Font License 1.1).

---

## Proposed Root `LICENSE` Notice (Ready to Commit Upon Author Sign-Off)

```text
MIT License (Software Source Code Only)

Copyright (c) 2026 Nicola Mastromarino

Permission is hereby granted, free of charge, to any person obtaining a copy
of the software source code in this repository (HTML/CSS structural templates,
vanilla JavaScript logic, configuration files, and automated test scripts —
explicitly excluding all editorial copy, book excerpts, book covers, posters,
event photography, logos, and branding assets) to deal in the Software without
restriction, including without limitation the rights to use, copy, modify,
merge, publish, distribute, sublicense, and/or sell copies of the Software,
and to permit persons to whom the Software is furnished to do so, subject to
the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---

ALL RIGHTS RESERVED — EDITORIAL & CREATIVE CONTENT

All literary text, Italian and English book descriptions and excerpts, book
covers, event posters, event photographs, personal branding, and credited
third-party quotes in this repository are NOT covered by the MIT License above.
All rights to these materials are reserved by Nicola Mastromarino and their
respective owners.
```
