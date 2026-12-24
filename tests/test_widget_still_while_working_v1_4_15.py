"""Edge widget v1.4.15: STILL WATER while working -- a running turn loops nothing.

1.4.6 made the idle widget still, but a running turn still lit about a dozen
endless animations at once: the status dot pulsed, the portrait breathed, two
rings spun, two pulse rings radiated, three typing dots bounced, ten waveform
bars pumped, the reply cursor blinked (and on T2 a scanline swept). iCUE
streams this webview to the Edge, so every animation frame is a full-panel
repaint: on the panel it read as the whole widget blinking madly for as long
as the turn ran (owner report, 2026-12-24).

Rule guarded here: no CSS animation in the widget repeats forever. A turn is
shown by state (glow on, rings lit, dots shown, WORKING… text that changes per
tool), each a single change, not a loop. One-shot effects (fade-in, the T2
boot ignition) stay.
"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "index.html").read_text(encoding="utf-8")


def _css():
    css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", HTML, re.S))
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def test_no_css_animation_repeats_forever():
    loops = [m.group(0) for m in re.finditer(r"animation(?:-iteration-count)?\s*:[^;}]*infinite", _css())]
    assert not loops, f"endless animations repaint the Edge every frame: {loops}"


@pytest.mark.parametrize("skin", ["aedelgard", "t2"])
def test_a_running_turn_starts_no_endless_animation_in_chromium(skin):
    pw = pytest.importorskip("playwright.sync_api")
    with pw.sync_playwright() as p:
        try:
            b = p.chromium.launch(args=["--no-sandbox"])
        except Exception as e:
            pytest.fail(f"chromium is required for this test: {e}")
        pg = b.new_page(viewport={"width": 2560, "height": 720})
        pg.goto((ROOT / "index.html").as_uri())
        pg.wait_for_timeout(300)
        out = pg.evaluate("""(skin)=>{
            if (skin === 't2') document.body.classList.add('t2-mode');
            setThinking(true);
            setStatus('sending', 'WORKING… run shell');
            const w = document.createElement('div');
            w.innerHTML = '<div class="bubble streaming-bubble">x</div>';
            document.getElementById('messages').appendChild(w);
            return document.getAnimations()
              .filter(a => a.effect && a.effect.getComputedTiming().iterations === Infinity)
              .map(a => (a.animationName || '?') + ' on ' +
                   ((a.effect.target && (a.effect.target.id || a.effect.target.className)) || '?'));
        }""", skin)
        b.close()
    assert out == [], f"endless animations while a turn runs: {out}"
