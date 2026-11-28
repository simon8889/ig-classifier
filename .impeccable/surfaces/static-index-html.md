---
version: 1
slug: "static-index-html"
primary_target: "static/index.html"
related_targets: ["static/style.css","static/app.js"]
---

# Mesa de clasificación (static/index.html)

Scope: the whole single-page app (login, queue, intake, audit). Visitor mode: Operate.
Audience/job: lab analysts triaging fictitious Instagram posts on desktop; jury watching a demo.
Constraints: CSP 'self' (no inline script/style, no CDN), token in memory only, textContent only, Spanish UI, roles viewer/analyst/admin.

## Direction contract

THESIS: The classifier is a night-shift wire desk: every post arrives as a numbered dispatch with a priority code, and the desk's job is triaging what needs human eyes. Refuses the generic dark SaaS dashboard (hero metric cards, neon accent, glowing edges).

OWN-WORLD: Graphite-blue night ground, desk panels one step lighter, hairline rules, 4px corners. Newsprint-ink warm off-white text. Teletype-yellow accent only for primary action, selection and focus. Priority inks: FLASH red (riesgo alto), URGENTE amber (medio), RUTINA muted slate (bajo). A reserved correction cyan marks only the human-review layer and never recolors the machine verdict. Archivo for all UI; Red Hat Mono only for dispatch numbers, slugs, timestamps, hashes.

STORY: Analyst signs in, reads the desk status line (pending, FLASH, reviewed, total), filters the queue, opens a dispatch to read rationale, indicators and confidence, corrects or confirms its category; files new dispatches (text, capture, JSON batch); admin proves the audit chain intact.

FIRST VIEWPORT: Left rail 240px (mark, nav Cola/Ingreso/Auditoría, session block with role and live token-expiry countdown). Main: desk status line across the top, filter bar, dense queue table; selecting a row opens a 400px dispatch pane on the right. Primary action "Nuevo despacho" (yellow) top-right of main.

FORM: candidate 7 of 7 (night-shift newsroom wire desk); seed:40a07bda95e6a3bb. Signature: the dispatch slug line (#0042 · FLASH · post-100 · 27 NOV 22:06) on every row and pane header; the audit chain shown as linked hashes with its verification as proof. Raises: reserved human-review hue that never edits the machine layer (from orienteering); every security claim paired with its proof (from monochrome canon).

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
