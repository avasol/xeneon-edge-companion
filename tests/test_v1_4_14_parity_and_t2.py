"""Edge widget v1.4.14 parity + T2 (T-800) 3-skin & Chromium geometry gate."""
import importlib.util
import json
import re
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
MANIFEST = ROOT / "manifest.json"
CHANGELOG = ROOT / "CHANGELOG.md"

spec = importlib.util.spec_from_file_location("xec_builder", ROOT / "build.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def test_version_1_4_14_and_three_canonical_skins():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert tuple(map(int, manifest["version"].split("."))) >= (1, 4, 14)
    html = INDEX.read_text(encoding="utf-8")
    m = re.search(r"const WIDGET_VERSION = '([\d.]+)';", html)
    assert m and m.group(1) == manifest["version"]
    assert "## [1.4.14]" in CHANGELOG.read_text(encoding="utf-8")
    shipped = sorted(p.name for p in (ROOT / "skins").iterdir() if p.is_dir())
    assert shipped == ["aedelgard", "galadriel", "t2"]


@pytest.mark.parametrize("skin_id", ["aedelgard", "galadriel", "t2"])
@pytest.mark.parametrize("viewport", [(2560, 720), (1920, 550)])
def test_all_three_skins_chromium_geometry_and_markdown_v1_4_14(tmp_path, skin_id, viewport):
    playwright = pytest.importorskip("playwright.sync_api")
    pkg = builder.build(ROOT / "skins" / skin_id, tmp_path / "dist")
    extract_dir = tmp_path / f"unpack_{skin_id}_{viewport[0]}x{viewport[1]}"
    with zipfile.ZipFile(pkg) as zf:
        zf.extractall(extract_dir)

    index_url = (extract_dir / "index.html").as_uri()
    w, h = viewport

    with playwright.sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": w, "height": h})
            page.goto(index_url, wait_until="load")
            res = page.evaluate(
                """() => {
                // Render both roles with long prose, multi-backtick spans, snake_case, wide code & table
                renderMsg('usr', 'Check snake_case_token and ``inline ```triple``` span`` across all 3 screens.', '10:30:00');
                renderMsg('gal', [
                  'Long prose verification across the full Xeneon Edge canvas with snake_case_identifier_intact and ``literal ```fence``` inside inline code``.',
                  '',
                  '```python',
                  'def verify_matrix(alpha_beta_gamma_delta_epsilon_zeta_eta_theta_iota_kappa_lambda_mu):',
                  '    return alpha_beta_gamma_delta_epsilon_zeta_eta_theta_iota_kappa_lambda_mu * 42',
                  '```',
                  '',
                  '| Skin | Package ID | Resolution | Status | Notes |',
                  '|---|---|---|---|---|',
                  '| Aedelgard | com.aedelgard.edge.aedelgard | 2560x720 / 1920x550 | GREEN | Gold & obsidian |',
                  '| Galadriel | com.aedelgard.edge.galadriel | 2560x720 / 1920x550 | GREEN | Silver & starlight |',
                  '| T2 (T-800) | com.aedelgard.edge.t2 | 2560x720 / 1920x550 | GREEN | Chrome & red optics |',
                  '',
                  '[[options: Inspect Unit | Run Gate]]'
                ].join('\\n'), '10:30:05');

                const img = document.getElementById('mirror-img');
                const mainRect = document.getElementById('main').getBoundingClientRect();
                const lp = document.getElementById('left-panel').getBoundingClientRect();
                const cp = document.getElementById('chat-panel').getBoundingClientRect();
                const msgs = document.getElementById('messages');
                const msgsRect = msgs.getBoundingClientRect();
                const flip = document.getElementById('t2-flip');
                const ident = document.getElementById('ident').getBoundingClientRect();
                const flipRect = flip ? flip.getBoundingClientRect() : null;
                const galBubble = document.querySelector('.msg.gal .bubble');
                const galRect = galBubble.getBoundingClientRect();

                let t2BackOk = true;
                if (document.body.classList.contains('t2-mode')) {
                  // Front face must not collide with the pinned INSPECT UNIT button
                  if (ident.bottom > flipRect.top + 1) t2BackOk = false;
                  flip.click();
                  const back = document.getElementById('t2-backplate');
                  const br = back.getBoundingClientRect();
                  const fr2 = flip.getBoundingClientRect();
                  if (back.hidden || br.height <= 0 || br.bottom > fr2.top + 2 || br.top < lp.top - 1) {
                    t2BackOk = false;
                  }
                  flip.click();
                  if (!back.hidden) t2BackOk = false;
                }

                return {
                  t2Mode: document.body.classList.contains('t2-mode'),
                  portraitNaturalWidth: img.naturalWidth,
                  mainFits: mainRect.left >= -1 && mainRect.right <= window.innerWidth + 1 && mainRect.bottom <= window.innerHeight + 1,
                  panelsFit: lp.left >= -1 && cp.right <= window.innerWidth + 1 && cp.bottom <= window.innerHeight + 1,
                  noMessagesOverflowX: msgs.scrollWidth <= msgs.clientWidth + 1,
                  bubbleFitsMessages: galRect.right <= msgsRect.right + 1,
                  galHtml: galBubble ? galBubble.innerHTML : '',
                  galText: galBubble ? galBubble.textContent : '',
                  pillCount: document.querySelectorAll('.pills .pill').length,
                  t2BackOk,
                };
                }"""
            )
        finally:
            browser.close()

    assert res["t2Mode"] is (skin_id == "t2")
    assert res["portraitNaturalWidth"] > 0, f"{skin_id} portrait failed to load"
    assert res["mainFits"] and res["panelsFit"]
    assert res["noMessagesOverflowX"] and res["bubbleFitsMessages"]
    assert res["t2BackOk"], f"T2 identity card / backplate overlapped flip button at {viewport}"
    assert "snake_case_identifier_intact" in res["galText"]
    assert "<em>case</em>" not in res["galHtml"]
    assert "literal ```fence``` inside inline code" in res["galText"]
    assert res["pillCount"] == 2
