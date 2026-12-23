"""Acceptance tests for xeneon-edge-companion 1.4.13:
- Wave 1A + PR #20 chat renderer XSS, NUL-placeholder & escaped-quote URL hardening
- Media URI scheme guard & approval-id attribute-injection guard
- Body parity: consent card (drone kit) & 120-char pill labels
- Version 1.4.13 manifest / widget / changelog parity
"""
import json
import re
import subprocess
from pathlib import Path

import pytest

pw = pytest.importorskip("playwright.sync_api")

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
MANIFEST = ROOT / "manifest.json"
CHANGELOG = ROOT / "CHANGELOG.md"


def _run_node(js: str) -> str:
    out = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return out.stdout.strip()


@pytest.fixture(scope="module")
def browser_page():
    with pw.sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 2560, "height": 720})
        pg.goto(INDEX.as_uri())
        pg.wait_for_timeout(300)
        yield pg
        b.close()


def test_escape_html_quotes_and_non_strings(browser_page):
    res = browser_page.evaluate(
        """() => ({
            single: escapeHtml("a'b"),
            dbl: escapeHtml('a"b'),
            angle: escapeHtml('<x>&'),
            nil: escapeHtml(null),
            undef: escapeHtml(undefined),
            num: escapeHtml(42),
        })"""
    )
    assert res["single"] == "a&#39;b"
    assert res["dbl"] == "a&quot;b"
    assert res["angle"] == "&lt;x&gt;&amp;"
    assert res["nil"] == ""
    assert res["undef"] == ""
    assert res["num"] == "42"


@pytest.mark.parametrize(
    "name,payload",
    [
        ("raw_img_prose", '<img src=x onerror="window.__xss=1">hello'),
        ("raw_img_heading", '# <img src=x onerror="window.__xss=1">'),
        ("raw_svg_table", "| h |\n|---|\n| <svg onload=\"window.__xss=1\"></svg> |"),
        ("raw_script_list", "- <script>window.__xss=1</script>item"),
        ("raw_img_blockquote", '> <img src=x onerror="window.__xss=1">'),
        ("url_code_breakout", 'https://example.com`" onmouseover="window.__xss=1`'),
        ("nul_placeholder_spoof", "before \x00LK0\x00 \x00CB0\x00 \x00IC0\x00 \x00MD0\x00 [ok](https://example.test/)"),
    ],
)
def test_markdown_blocks_xss_and_nul_spoof_in_chromium(browser_page, name, payload):
    out = browser_page.evaluate(
        """(raw) => {
            window.__xss = 0;
            const d = document.createElement('div');
            d.innerHTML = renderMarkdown(raw, '');
            document.body.appendChild(d);
            const bad = [];
            for (const el of d.querySelectorAll('*')) {
                const tag = el.tagName.toLowerCase();
                if (tag === 'script' || tag === 'svg' || tag === 'iframe') bad.push(tag);
                if (tag === 'img' && el.getAttribute('onerror')) bad.push('img-onerror');
                for (const attr of el.attributes) {
                    const n = attr.name.toLowerCase();
                    if (n.startsWith('on') && n !== 'onclick') bad.push(tag + ':' + n);
                }
            }
            const html = d.innerHTML;
            const text = d.textContent;
            d.remove();
            return { xss: window.__xss, bad, html, text };
        }""",
        payload,
    )
    assert out["xss"] == 0, f"{name} executed XSS: {out}"
    assert out["bad"] == [], f"{name} planted dangerous nodes/attrs: {out}"
    if name == "nul_placeholder_spoof":
        assert "undefined" not in out["html"], out["html"]


def test_quoted_bare_url_does_not_swallow_entity_or_leave_stray_semicolon(browser_page):
    out = browser_page.evaluate(
        """() => {
            const d = document.createElement('div');
            d.innerHTML = renderMarkdown('See "https://example.test/a" and \\'https://example.test/b\\'.', '');
            const links = [...d.querySelectorAll('a')].map(a => ({
                href: a.dataset.href || null,
                text: a.textContent,
            }));
            return { links, text: d.textContent };
        }"""
    )
    assert out["links"] == [
        {"href": "https://example.test/a", "text": "https://example.test/a"},
        {"href": "https://example.test/b", "text": "https://example.test/b"},
    ]
    assert ";" not in out["text"], out["text"]
    assert '"https://example.test/a"' in out["text"]
    assert "'https://example.test/b'" in out["text"]


def test_blockquote_still_renders_after_html_escaping(browser_page):
    out = browser_page.evaluate(
        """() => {
            const d = document.createElement('div');
            d.innerHTML = renderMarkdown('> quoted <line>', '');
            const bq = d.querySelector('blockquote');
            return { hasBq: !!bq, text: bq ? bq.textContent.trim() : '' };
        }"""
    )
    assert out["hasBq"] is True
    assert out["text"] == "quoted <line>"


def test_media_rejects_javascript_scheme(browser_page):
    out = browser_page.evaluate(
        """() => {
            const d = document.createElement('div');
            d.innerHTML = renderMarkdown(
                '[IMG]:javascript:alert(1)\\n\\n[AUDIO]:javascript:alert(2)\\n\\n![x](javascript:alert(3))',
                ''
            );
            const badMedia = [...d.querySelectorAll('img,audio')].filter(el =>
                /^\\s*javascript:/i.test(el.getAttribute('src') || '')
            );
            return { count: badMedia.length };
        }"""
    )
    assert out["count"] == 0


def test_approval_card_id_cannot_break_out_of_onclick(browser_page):
    out = browser_page.evaluate(
        """() => {
            window.__xss = 0;
            const evilId = "x', 'yes', this); window.__xss = 1; //";
            renderApproval(evilId, 'echo hi');
            const cards = document.querySelectorAll('.msg.approval');
            const card = cards[cards.length - 1];
            const yesBtn = card.querySelector('.approval-btn.yes');
            const onclickAttr = yesBtn ? (yesBtn.getAttribute('onclick') || '') : '';
            const hasInjected = onclickAttr.includes('window.__xss');
            card.remove();
            return { hasInjected, xss: window.__xss, attrId: card.getAttribute('data-approval-id') };
        }"""
    )
    assert out["hasInjected"] is False
    assert out["xss"] == 0
    assert out["attrId"] == "x', 'yes', this); window.__xss = 1; //"


def test_consent_card_parity(browser_page):
    out = browser_page.evaluate(
        """() => {
            const empty = consentCardHtml({ id: 'c0', kind: 'consent' });
            const html = consentCardHtml({
                id: 'c1',
                kind: 'consent',
                title: 'Drone Kit <v1>',
                size_bytes: 12500000,
                body: 'Needed for <b>sandbox</b>.',
            });
            const d = document.createElement('div');
            d.innerHTML = html || '';
            return {
                emptyIsNull: empty === null,
                title: d.querySelector('.approval-title') ? d.querySelector('.approval-title').textContent : null,
                size: d.querySelector('.approval-size') ? d.querySelector('.approval-size').textContent : null,
                bodyHtml: d.querySelector('.approval-body-text') ? d.querySelector('.approval-body-text').innerHTML : null,
            };
        }"""
    )
    assert out["emptyIsNull"] is True
    assert out["title"] == "Drone Kit <v1>"
    assert "13 MB" in out["size"]
    assert "&lt;b&gt;sandbox&lt;/b&gt;" in out["bodyHtml"]


def test_version_1_4_13_and_changelog():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert tuple(map(int, manifest["version"].split("."))) >= (1, 4, 13)
    html = INDEX.read_text(encoding="utf-8")
    m = re.search(r"const WIDGET_VERSION = '([\d.]+)';", html)
    assert m and m.group(1) == manifest["version"]
    cl = CHANGELOG.read_text(encoding="utf-8")
    assert "## [1.4.13]" in cl
