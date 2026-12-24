# Changelog

## [1.4.15] - 2026-12-24
- **STILL WHILE WORKING**: a running turn no longer loops any animation. It used to start about a dozen endless ones at once (status dot pulse, portrait breathe, two spinning rings, two radiating pulse rings, bouncing typing dots, ten pumping waveform bars, a blinking reply cursor, and on T2 a repeating scanline and chrome sweep). iCUE streams the webview to the Edge, so each frame was a full-panel repaint and the whole widget blinked for as long as the turn ran. A turn is now shown by state that changes once and holds: the portrait brightens, the rings and pulse rings light up, the typing dots and waveform show in colour, the status line reads `WORKING… <tool>` and changes per tool. On T2 the scanline and chrome sweep run once per turn. No CSS animation in the widget repeats forever (`tests/test_widget_still_while_working_v1_4_15.py`, checked in real Chromium too).

## [1.4.14] - 2026-12-23
- **LIVE TURN-START SYNC (`WORKING · VIA <SURFACE>`)**: when an owner turn begins on Tower Chat or Discord, `/api/edge/poll` carries an `owner_turn` transition that reloads history immediately with zero grace and lights `WORKING · VIA <SURFACE>` until the turn finishes.
- **COMMONMARK MULTI-BACKTICK & FENCE PARITY**: `renderMarkdown` now supports length-matched N-backtick inline code spans (preserving literal inner triple-backticks without tearing open prose), line-anchored `3+` backtick or tilde fenced code blocks, and word-boundary-guarded `_emphasis_` so `snake_case_identifiers` never italicise mid-word.
- **UNTAGGED & EDITABLE PILL RETIREMENT**: pill labels now match the shared 200-character grammar fixture across Tower, Discord and Edge, and settled `pills_settled` reconciliations cleanly retire untagged `.pills` boxes with a single `✓ choice` chip on the newest box.
- **T2 — JUDGMENT DAY (`skins/t2`)**: adds the built-in `t2` (**T-800**) fan skin — machined chrome, graphite, red optics, startup optic ignition, thinking scanline, and an accessible `INSPECT UNIT` / `RETURN` identity-card diagnostic backplate (`#t2-flip` / `#t2-backplate`) while keeping skins strictly data-only (`skins/SCHEMA.md`) and Still Water idle-repaint guarantees intact.

## [1.4.13] - 2026-11-27
- **NOTHING IN A REPLY BECOMES MARKUP**: the message renderer now escapes raw HTML in prose, headings, list items, blockquotes, table cells and emphasis before it builds blocks, so a reply containing `<img onerror=…>`, `<svg onload=…>` or `<script>` shows as text (Wave 1A / PR #20). Blockquotes still render: their `>` markers are held aside as syntax while the text around them is escaped.
- **PLACEHOLDER SPOOFING CLOSED**: a NUL byte is the renderer's placeholder sentinel, and untrusted text is stripped of it first, so a reply can no longer forge `\x00LK0\x00` and pull a placeholder — or the word "undefined" — into the panel.
- **QUOTED LINKS**: `escapeHtml` now escapes both quote characters and renders a missing value as nothing, and a bare address wrapped in quotes stops at the escaped quote instead of swallowing it and leaving a stray `;` on screen.
- **THE CARD CANNOT BE HIJACKED**: an approval card's Yes/No buttons no longer carry the approval id inside their handler. The id travels on the card itself (`data-approval-id`) and each button reads it back through `this.closest('.msg.approval')`, so a hostile id can no longer break out of the `onclick` attribute and run script.
- **MEDIA URI GUARD**: rendered images and audio accept only `http:`, `https:`, `blob:` and real `data:image/*` payloads. A `javascript:`, `vbscript:` or `data:text/html` URI is left as plain text instead of being handed to the renderer as a live `src`.
- **CONSENT CARD (drone kit)**: a polled approval whose row is `{ kind: 'consent', title, size_bytes, body }` renders as a consent card — what will be installed, how big it is, and why — with the same Allow/Deny buttons as every other card. Its fields are escaped text, never markup.
- **EVEN LONGER PILL LABELS**: a suggested-step button label may now be up to 120 characters (it was 80), matching the shared pills fixture in the body and the Tower.

## [1.4.12] - 2026-10-31
- **PILLS ON STREAMED REPLIES**: suggested-step `[[options: …]]` buttons now render when replies arrive over the live stream, not only on reload.

## [1.4.11] - 2026-10-27
- **LONGER PILL LABELS**: a suggested-step button label may now be up to 80 characters (it was 40), so a reply whose options ran a little long shows its buttons instead of dead `[[options: …]]` text. Same change in all three copies (the body's `harness/pills.py`, the Tower, and this widget); the shared fixture gained the failing lines as cases.

## [1.4.10] - 2026-10-27
- **ESCAPED PILLS**: a reply whose suggested-step line arrived with the brackets backslash-escaped (`\[\[options: … \]\]`, a markdown-safety reflex) now shows its buttons instead of dead text. The same grammar fix landed in all three copies (the body's `harness/pills.py`, the Tower, and this widget); the shared fixture now carries six escaped cases.

All notable changes to the Xeneon Edge Companion widget will be documented in this file.

## [1.4.9] - 2026-10-26
- **THE OPEN DOORS**: bare web addresses in a reply (https://…) become tappable and open the link sheet, like Markdown links already did.

## [1.4.8] - 2026-10-26
- **THE PILLS, FELT**: the suggested-step buttons now sit directly under their reply instead of to the right of its first line, so they stay visible after the widget scrolls to the bottom of a long reply.

## [1.4.7] - 2026-10-26
- **THE PILLS**: when a reply ends with a line of suggested next steps (`[[options: …]]`), the widget shows them as tap buttons; a tap sends that word as your reply. When you have written since, older buttons are retired, including after a history reload.

## [1.4.6] - 2026-10-25
- **STILL WATER restored**: an idle widget writes nothing. The SETTINGS row is no longer rewritten every 2 s when its text, colour and title are unchanged, the clock and session counter now update at most once a minute, and the typing dots animate only while visible.

## [1.4.4] - 2026-10-19
- **Overnight socket starvation fixed**: the trace flush referenced an undefined boot id (throwing every 30 s), and neither the poll loop nor the trace flush guarded against overlapping requests — when the Tower host stopped overnight, thousands of pending fetches piled up until the webview wedged. Both now single-flight, and every request carries an `AbortController` timeout.
- **Self-healing reconnect**: a widget that booted while the Tower was down no longer stays stuck on 'conn ✗' with an empty thread; the poll loop restores the connection state and retries history once the Tower answers again.
- **Live Diag**: opening the Diagnostic re-probes the Tower and reports the current connection state, history load and last error.
- Settings changed after the token arrived reload history when the Tower URL moves.

## [1.4.3] - 2026-10-08
- The Commands rail starts at the top and its buttons share its height, so Diag never falls below the input bar; stat labels no longer wrap.

## [1.4.2] - 2026-10-08
- The SETTINGS readout no longer wraps and pushes the bottom bar out of view; it spans the stats panel on one line.

## [1.4.1] - 2026-10-08
- Settings changed in iCUE after the token arrived now take effect (the Tower URL used to stay at its default).

## [1.4.0] - 2026-10-08
### Added
- **Skins**: the widget now takes its whole look from a skin: colours, fonts, the portrait, the icon and its words. A skin is data only (no script, no CSS text, no SVG), described in `skins/SCHEMA.md`. `build.py --skin <folder>` validates a skin and packs one `.icuewidget` per skin; a skin can live outside this repository.
- **Two skins ship here:** `aedelgard` (gold on dark, the keystone and its kept flame; JetBrains Mono and Schibsted Grotesk when installed, system fonts otherwise) and `galadriel` (the silver look the widget was born with, minus anything personal).
### Changed
- `index.html` is now a neutral template: every tinted colour goes through a skin variable, every name and phrase through a `data-skin` element filled with `textContent`. Rendered with a skin that carries the previous values, the widget is pixel-identical to 1.3.44 outside a recompressed portrait.
- `build.sh` is replaced by `build.py`. The package id is now `com.aedelgard.edge.<skin>`, so iCUE treats each skin as its own widget.

## [1.3.44] - 2026-10-08
Brings this repository level with the reference build (1.3.37–1.3.43 were not published separately). Implements Edge Protocol v1.1; every addition is optional, so v1.0 servers keep working.
### Fixed
- **Turn recovery**: a reply that finishes on the server while the stream hangs or drops (long tool-heavy turns, a suspended webview) is now fetched from history instead of never appearing. The stream names its turn; polls report finished turns.
- **A recovery never blanks the panel**: the reload fetches history first and only replaces the messages when the fetch succeeds; the turn is acknowledged only after a successful render, so a failed reload is retried on the next poll.
- **Reply order**: after a turn that raised approval cards, the finished reply moves below the settled cards (still above any pending card).
### Added
- **Acknowledged turns**: the widget acknowledges each reply it showed; a visible, idle widget picks up finished turns no widget acknowledged (e.g. after the webview was respawned). Hidden webviews never acknowledge.
- **Widget trace**: a bounded event log, sent to the Tower every 30 s (`POST /api/edge/trace`), never containing the token or message text.
- **Folded cards**: a settled approval card folds to one line; click to expand.
- **Message titles**: a queued message may carry a title, shown above it.
- **Tests**: turn recovery, acknowledgement, reload safety and card order.

## [1.3.36] - 2026-10-05
### Fixed
- **Approval cards pinned to the bottom**: a pending approval card now always sits at the end of the thread, so replies, streamed replies, dead drops and knocks render above it instead of hiding it. Opening a card closes any open overlay (Status/Logs/Diag, media, link sheet) so it is never hidden.
- **Non-destructive approval registry**: the widget now consumes the Tower's `approvals` / `approvals_closed` fields on every poll, renders each pending card once, sends a single seen-receipt from a visible (non-preview) panel, and settles closed cards with an honest outcome — a timeout is reported as "timed out, nothing ran", never as denied.

## [1.3.35] - 2026-10-04
### Fixed
- **Late settings injection**: iCUE can inject the Edge Token after every boot-time re-read without firing an event, leaving the widget with an empty token (every request refused). The widget now re-reads its settings every 2 s while the token is missing, and trims whitespace from the token and Tower URL.
- **Connection probe**: the SETTINGS row now probes the Tower (`/api/edge/status`) and reports `conn ✓`, `conn ✗` (rejected) or `conn ✗` (unreachable), instead of only checking that a token is present.
- **Thinking state**: every live stream event (tool progress, text) re-lights the thinking animation if an idle watchdog switched it off mid-turn. The animation itself is unchanged.
### Added
- **Selection copy chip**: iCUE swallows Ctrl+C. Mark text in the chat or in the Status/Diag/Logs panel and a copy chip appears; one click copies it.
- **Diag**: reports whether the OS reduced-motion setting is on.
- **Tests**: `tests/` (pytest + Node.js).

## [1.3.34] - 2026-10-01
### Fixed
- **iCUE delivery diagnostic**: a Diag panel reports exactly what iCUE injected (the token value is never printed); SDK-documented late-load guard; spec-exact single-line property metas; required `min_app_version`.

## [1.3.33] - 2026-10-01
### Fixed
- **Two-pass property read**: a value injected as a top-level lexical global is now found (window property first, then a bare-identifier lookup), with delayed boot re-reads and a visible SETTINGS readout.

## [1.3.32] - 2026-09-18
### Fixed
- **Topbar Clock Layout Containment**: Replaced `contain: strict` with `contain: layout style` and explicit dimensions (`width: 120px; height: 24px; line-height: 24px`) on `#topbar-time`. In Chromium, `contain: strict` enforces size containment without a default height, collapsing the element to 0px height and clipping it under paint containment. The timestamp now renders crisply while remaining isolated from surrounding layouts.

## [1.3.31] - 2026-09-17
### Performance & Stability
- **Multi-Monitor GPU Layer Isolation**: Implemented `contain: layout style`, `transform: translateZ(0)`, and `backface-visibility: hidden` across primary layout panels (`#main`, `#left-panel`, `#chat-panel`, `#footer`). Eliminates periodic webview stutter/flicker caused by Windows DWM and GPU video decode clock transitions when watching video on primary displays.
- **Debounced Textarea Auto-Resize**: Replaced per-keystroke height resets with thresholded recalculations to eliminate synchronous DOM reflows and chat stutter while typing.
- **Clock String Comparison**: Avoids touching DOM innerText if the current second has not rolled over.

## [1.3.30] - 2026-09-15
### Changed
- Enlarged status and log inspection typography for high-DPI ultrawide viewing.
- Restyled command buttons for enhanced visibility.

## [1.3.28] - 2026-09-12
### Added
- 1-click code block and snippet copying with themed notification pill.

## [1.3.27] - 2026-09-10
### Fixed
- Chronological ordering of interactive tool approval cards before in-flight assistant replies.

## [1.3.26] - 2026-09-08
### Fixed
- Streamlined streaming bubble cursor flow and prevented mid-stream poll races from interrupting active replies.

## [1.3.21] - 2026-09-06
### Added
- Text selection and marking enabled inside chat bubbles with themed copy handler.

## [1.3.20] - 2026-09-06
### Performance
- **Still Water**: Portrait breathing animation migrated from CSS drop-shadow filters to GPU opacity/transform; idle rings rest and spin only during active thinking/streaming.
