"""Deterministic static site quality gate for www.artedirallentare.it.

Runs locally and in GitHub Actions with zero frontend build dependencies:
- Validates vercel.json security headers, robots.txt, sitemap.xml, llms.txt, and style.css syntax.
- Serves the repository locally mirroring Vercel cleanUrls and global HTTP headers.
- Runs Playwright Chromium across desktop (1440x900) and mobile (390x844) viewports:
  HTTP 200, internal link & asset integrity, 0 console/CSP/page errors, 0 horizontal overflow,
  WCAG landmarks/headings/skip-link focus, SEO/canonical/hreflang/JSON-LD, mobile menu Escape,
  and end-to-end IT/EN interactive attention tests (never submitting external forms).
"""

from __future__ import annotations

import http.server
import json
import re
import socketserver
import sys
import threading
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

REPO_DIR = Path(__file__).resolve().parent.parent

PAGES = [
    {"path": "/", "lang": "it", "indexable": True, "canonical": "https://www.artedirallentare.it/"},
    {"path": "/en/", "lang": "en", "indexable": True, "canonical": "https://www.artedirallentare.it/en/"},
    {"path": "/evento", "lang": "it", "indexable": True, "canonical": "https://www.artedirallentare.it/evento"},
    {"path": "/test", "lang": "it", "indexable": True, "canonical": "https://www.artedirallentare.it/test"},
    {"path": "/en/test", "lang": "en", "indexable": True, "canonical": "https://www.artedirallentare.it/en/test"},
    {"path": "/soon", "lang": "it", "indexable": False, "canonical": None},
    {"path": "/en/soon", "lang": "it", "indexable": False, "canonical": None},
]

VIEWPORTS = [
    ("desktop", {"width": 1440, "height": 900}),
    ("mobile", {"width": 390, "height": 844}),
]

REQUIRED_SECURITY_HEADERS = {
    "content-security-policy",
    "x-frame-options",
    "permissions-policy",
    "x-content-type-options",
    "referrer-policy",
}


def load_global_vercel_headers() -> list[tuple[str, str]]:
    cfg = json.loads((REPO_DIR / "vercel.json").read_text(encoding="utf-8"))
    for block in cfg.get("headers", []):
        if block.get("source") == "/(.*)":
            return [(h["key"], h["value"]) for h in block.get("headers", [])]
    return []


def check_static_files() -> list[str]:
    issues: list[str] = []

    # 1. vercel.json
    vercel_cfg = json.loads((REPO_DIR / "vercel.json").read_text(encoding="utf-8"))
    if not vercel_cfg.get("cleanUrls"):
        issues.append("vercel.json: cleanUrls must be true")
    global_headers = {k.lower(): v for k, v in load_global_vercel_headers()}
    missing = REQUIRED_SECURITY_HEADERS - set(global_headers.keys())
    if missing:
        issues.append(f"vercel.json: missing security headers {sorted(missing)}")
    if global_headers.get("x-frame-options") != "DENY":
        issues.append(f"vercel.json: X-Frame-Options expected DENY, got {global_headers.get('x-frame-options')}")
    if "noindex" in json.dumps(vercel_cfg).lower():
        issues.append("vercel.json: must not emit noindex globally")

    # 2. style.css basic brace-balance check
    css_text = (REPO_DIR / "style.css").read_text(encoding="utf-8")
    css_no_comments = re.sub(r"/\*.*?\*/", "", css_text, flags=re.DOTALL)
    if css_no_comments.count("{") != css_no_comments.count("}"):
        issues.append("style.css: unbalanced curly braces")

    # 3. robots.txt
    robots = (REPO_DIR / "robots.txt").read_text(encoding="utf-8")
    if "https://www.artedirallentare.it/sitemap.xml" not in robots:
        issues.append("robots.txt: missing canonical sitemap URL")

    # 4. sitemap.xml
    tree = ET.parse(REPO_DIR / "sitemap.xml")
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = {el.text.strip() for el in tree.getroot().findall(".//sm:loc", ns) if el.text}
    expected_locs = {p["canonical"] for p in PAGES if p["indexable"]}
    if locs != expected_locs:
        issues.append(f"sitemap.xml: URLs mismatch expected={sorted(expected_locs)} got={sorted(locs)}")

    # 5. llms.txt / llm.txt parity
    if (REPO_DIR / "llms.txt").read_text(encoding="utf-8") != (REPO_DIR / "llm.txt").read_text(encoding="utf-8"):
        issues.append("llms.txt and llm.txt differ")

    return issues


def start_local_server() -> tuple[socketserver.TCPServer, int]:
    global_headers = load_global_vercel_headers()

    class VercelMirrorHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(REPO_DIR), **kwargs)

        def translate_path(self, path: str) -> str:
            parsed = urlparse(path).path
            candidate = Path(super().translate_path(parsed))
            if not candidate.exists() and not parsed.endswith("/"):
                html_alt = Path(str(candidate) + ".html")
                if html_alt.is_file():
                    return str(html_alt)
            return str(candidate)

        def end_headers(self) -> None:
            for key, value in global_headers:
                # Strip upgrade-insecure-requests on local HTTP so http://127.0.0.1 assets load cleanly
                if key.lower() == "content-security-policy":
                    value = value.replace("; upgrade-insecure-requests", "")
                self.send_header(key, value)
            super().end_headers()

        def log_message(self, format: str, *args) -> None:  # noqa: A002
            return

    httpd = socketserver.TCPServer(("127.0.0.1", 0), VercelMirrorHandler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def run_browser_checks(base_url: str) -> list[str]:
    issues: list[str] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        for vp_name, vp_size in VIEWPORTS:
            ctx = browser.new_context(viewport=vp_size)
            page = ctx.new_page()

            for spec in PAGES:
                console_errors: list[str] = []
                page_errors: list[str] = []
                failed_local: list[str] = []

                def on_console(msg, _ce=console_errors):
                    if msg.type == "error":
                        _ce.append(msg.text)

                def on_pageerror(err, _pe=page_errors):
                    _pe.append(str(err))

                def on_response(resp, _fl=failed_local):
                    if resp.url.startswith(base_url) and resp.status >= 400:
                        _fl.append(f"{resp.status} {resp.url}")

                page.on("console", on_console)
                page.on("pageerror", on_pageerror)
                page.on("response", on_response)

                resp = page.goto(base_url + spec["path"], wait_until="load", timeout=20000)
                page.keyboard.press("Tab")
                skip_focused = page.evaluate("""() => {
                    const el = document.activeElement;
                    if (!el || !el.classList.contains('skip-link')) return false;
                    const r = el.getBoundingClientRect();
                    return r.top >= 0 && r.width > 0 && r.height > 0;
                }""")

                page.evaluate("""async () => {
                    const imgs = Array.from(document.querySelectorAll('img'));
                    for (const img of imgs) {
                        img.scrollIntoView({ behavior: 'instant', block: 'center' });
                        if (!img.complete || img.naturalWidth === 0) {
                            await new Promise((resolve) => {
                                const timer = setTimeout(resolve, 4000);
                                img.addEventListener('load', () => { clearTimeout(timer); resolve(); }, { once: true });
                                img.addEventListener('error', () => { clearTimeout(timer); resolve(); }, { once: true });
                            });
                        }
                    }
                    window.scrollTo(0, 0);
                }""")
                page.wait_for_timeout(150)

                data = page.evaluate("""() => {
                    const lang = document.documentElement.getAttribute('lang');
                    const overflow = document.documentElement.scrollWidth > document.documentElement.clientWidth;
                    const hasMain = !!document.querySelector('main#main-content');
                    const h1Count = document.querySelectorAll('h1').length;
                    const visibleHeadings = Array.from(document.querySelectorAll('h1,h2,h3,h4,h5,h6'))
                        .filter(el => el.offsetParent !== null)
                        .map(el => parseInt(el.tagName.slice(1), 10));
                    let headingSkips = 0;
                    for (let i = 1; i < visibleHeadings.length; i++) {
                        if (visibleHeadings[i] > visibleHeadings[i - 1] + 1) headingSkips++;
                    }
                    const imgs = Array.from(document.querySelectorAll('img'));
                    const brokenImgs = imgs.filter(i => !i.complete || i.naturalWidth === 0).map(i => i.getAttribute('src'));
                    const missingAlt = imgs.filter(i => !i.hasAttribute('alt')).map(i => i.getAttribute('src'));
                    const missingDims = imgs.filter(i => !i.hasAttribute('width') || !i.hasAttribute('height')).map(i => i.getAttribute('src'));
                    const unsafeBlank = Array.from(document.querySelectorAll('a[target="_blank"]'))
                        .filter(a => {
                            const rel = (a.getAttribute('rel') || '').toLowerCase();
                            return !rel.includes('noopener') || !rel.includes('noreferrer');
                        }).map(a => a.getAttribute('href'));
                    const canonical = document.querySelector('link[rel="canonical"]')?.getAttribute('href') || null;
                    const metaRobots = document.querySelector('meta[name="robots"]')?.getAttribute('content') || null;
                    const hreflangs = Array.from(document.querySelectorAll('link[rel="alternate"][hreflang]')).map(l => l.getAttribute('hreflang'));
                    const jsonLdRaw = Array.from(document.querySelectorAll('script[type="application/ld+json"]')).map(s => s.textContent || '');
                    const localLinks = Array.from(document.querySelectorAll('a[href]'))
                        .map(a => a.getAttribute('href'))
                        .filter(h => h && !h.startsWith('http') && !h.startsWith('mailto:') && !h.startsWith('#'));
                    return { lang, overflow, hasMain, h1Count, headingSkips, brokenImgs, missingAlt, missingDims, unsafeBlank, canonical, metaRobots, hreflangs, jsonLdRaw, localLinks };
                }""")

                tag = f"{vp_name} {spec['path']}"
                if (resp.status if resp else 0) != 200:
                    issues.append(f"{tag}: HTTP {resp.status if resp else 0}")
                if console_errors:
                    issues.append(f"{tag}: console errors {console_errors}")
                if page_errors:
                    issues.append(f"{tag}: page errors {page_errors}")
                if failed_local:
                    issues.append(f"{tag}: failed local requests {failed_local}")
                if data["lang"] != spec["lang"]:
                    issues.append(f"{tag}: lang={data['lang']} expected={spec['lang']}")
                if data["overflow"]:
                    issues.append(f"{tag}: horizontal overflow")
                if not data["hasMain"] or not skip_focused:
                    issues.append(f"{tag}: landmark/skip-link check failed")
                if data["h1Count"] != 1 or data["headingSkips"] > 0:
                    issues.append(f"{tag}: h1Count={data['h1Count']} headingSkips={data['headingSkips']}")
                if data["brokenImgs"] or data["missingAlt"] or data["missingDims"]:
                    issues.append(f"{tag}: image issues broken={data['brokenImgs']} alt={data['missingAlt']} dims={data['missingDims']}")
                if data["unsafeBlank"]:
                    issues.append(f"{tag}: unsafe target=_blank links {data['unsafeBlank']}")

                if spec["indexable"]:
                    if data["canonical"] != spec["canonical"]:
                        issues.append(f"{tag}: canonical={data['canonical']} expected={spec['canonical']}")
                    if data["metaRobots"] and "noindex" in data["metaRobots"].lower():
                        issues.append(f"{tag}: unexpected noindex on indexable page")
                    for raw in data["jsonLdRaw"]:
                        try:
                            json.loads(raw)
                        except json.JSONDecodeError as exc:
                            issues.append(f"{tag}: invalid JSON-LD ({exc})")
                    if spec["path"] in ("/", "/en/", "/test", "/en/test"):
                        if not {"it", "en", "x-default"}.issubset(set(data["hreflangs"])):
                            issues.append(f"{tag}: incomplete hreflang {data['hreflangs']}")

                # Verify all internal local links resolve with HTTP 200
                if vp_name == "desktop":
                    for href in sorted(set(data["localLinks"])):
                        check_url = base_url + (href if href.startswith("/") else "/" + href)
                        r_link = ctx.request.get(check_url)
                        if r_link.status != 200:
                            issues.append(f"{tag}: broken internal link {href} -> HTTP {r_link.status}")

                page.remove_listener("console", on_console)
                page.remove_listener("pageerror", on_pageerror)
                page.remove_listener("response", on_response)

            # Mobile menu Escape check
            if vp_name == "mobile":
                page.goto(base_url + "/", wait_until="domcontentloaded")
                page.click("button.menu-toggle")
                opened = page.locator("button.menu-toggle").get_attribute("aria-expanded") == "true"
                page.keyboard.press("Escape")
                closed = page.locator("button.menu-toggle").get_attribute("aria-expanded") == "false"
                if not (opened and closed):
                    issues.append("mobile /: menu-toggle Escape close failed")

            # Interactive attention tests IT & EN (no form submissions)
            if vp_name == "desktop":
                for test_path in ("/test", "/en/test"):
                    page.goto(base_url + test_path, wait_until="domcontentloaded")
                    page.locator("#btn-start").focus()
                    page.keyboard.press("Enter")
                    page.locator("#screen-silence").wait_for(state="visible", timeout=5000)
                    page.wait_for_timeout(1300)
                    page.keyboard.press("Space")
                    page.locator("#screen-silence-fail").wait_for(state="visible", timeout=5000)
                    page.locator("#btn-skip-to-reading").click()
                    page.locator("#screen-reading").wait_for(state="visible", timeout=5000)
                    page.locator("#screen-quiz").wait_for(state="visible", timeout=10000)
                    opt = page.locator('.quiz-option[data-correct="true"]')
                    opt.focus()
                    page.keyboard.press("Enter")
                    page.locator("#screen-results").wait_for(state="visible", timeout=5000)
                    title = page.locator("#results-title").inner_text().strip()
                    if not title:
                        issues.append(f"desktop {test_path}: empty results title")

            ctx.close()
        browser.close()

    return issues


def main() -> int:
    issues = check_static_files()
    httpd, port = start_local_server()
    try:
        issues.extend(run_browser_checks(f"http://127.0.0.1:{port}"))
    finally:
        httpd.shutdown()

    if issues:
        print(f"FAILED ({len(issues)} issues):")
        for item in issues:
            print(f"  - {item}")
        return 1

    print("PASS: Static validation, security headers, SEO, accessibility, internal links, and desktop/mobile Playwright E2E all succeeded (0 issues).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
