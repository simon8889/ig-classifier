---
name: ODSC · Mesa de clasificación
description: A night-shift wire desk for triaging fictitious Instagram posts, where every post is a numbered dispatch with a priority code.
colors:
  rail: "oklch(0.145 0.014 255)"
  ground: "oklch(0.172 0.015 255)"
  panel: "oklch(0.205 0.016 255)"
  hover: "oklch(0.225 0.017 255)"
  raise: "oklch(0.235 0.017 255)"
  line: "oklch(0.285 0.016 255)"
  line-strong: "oklch(0.36 0.018 255)"
  line-hover: "oklch(0.44 0.02 255)"
  ink: "oklch(0.945 0.012 88)"
  ink-2: "oklch(0.80 0.014 250)"
  ink-3: "oklch(0.68 0.016 250)"
  accent: "oklch(0.87 0.155 94)"
  accent-hover: "oklch(0.91 0.14 96)"
  accent-ink: "oklch(0.2 0.03 90)"
  accent-soft: "oklch(0.87 0.155 94 / 0.11)"
  flash: "oklch(0.70 0.19 26)"
  flash-soft: "oklch(0.70 0.19 26 / 0.14)"
  urgent: "oklch(0.81 0.14 68)"
  urgent-soft: "oklch(0.81 0.14 68 / 0.13)"
  routine: "oklch(0.70 0.035 250)"
  routine-soft: "oklch(0.70 0.035 250 / 0.12)"
  human: "oklch(0.82 0.11 205)"
  human-hover: "oklch(0.87 0.1 205)"
  human-ink: "oklch(0.2 0.04 220)"
  human-soft: "oklch(0.82 0.11 205 / 0.12)"
  ok: "oklch(0.80 0.14 155)"
  ok-soft: "oklch(0.80 0.14 155 / 0.12)"
typography:
  display:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "1.875rem"
    fontWeight: 650
    lineHeight: 1.2
    letterSpacing: "-0.022em"
  headline:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 650
    lineHeight: 1.2
    letterSpacing: "-0.012em"
  title:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 600
    lineHeight: 1.45
  body-reading:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.6
  body:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "\"tnum\" 1"
  body-sm:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 400
    lineHeight: 1.45
  button:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "0.005em"
  label:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "0.04em"
  code-label:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "0.6875rem"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "0.08em"
  mono-seq:
    fontFamily: "Red Hat Mono, ui-monospace, SF Mono, Menlo, monospace"
    fontSize: "0.8125rem"
    fontWeight: 500
    lineHeight: 1
  mono-data:
    fontFamily: "Red Hat Mono, ui-monospace, SF Mono, Menlo, monospace"
    fontSize: "0.75rem"
    fontWeight: 400
    lineHeight: 1.6
rounded:
  hair: "1px"
  sm: "3px"
  md: "4px"
  lg: "6px"
spacing:
  hair: "0.125rem"
  xs: "0.25rem"
  sm: "0.5rem"
  sm-plus: "0.625rem"
  md: "0.75rem"
  lg: "1rem"
  xl: "1.5rem"
  2xl: "2rem"
  3xl: "3rem"
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.accent-ink}"
    typography: "{typography.button}"
    rounded: "{rounded.md}"
    padding: "0 0.875rem"
    height: "2.25rem"
  button-primary-hover:
    backgroundColor: "{colors.accent-hover}"
    textColor: "{colors.accent-ink}"
  button-secondary:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    typography: "{typography.button}"
    rounded: "{rounded.md}"
    padding: "0 0.875rem"
    height: "2.25rem"
  button-secondary-hover:
    backgroundColor: "{colors.hover}"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.ink-2}"
    typography: "{typography.button}"
    rounded: "{rounded.md}"
    padding: "0 0.875rem"
    height: "2.25rem"
  button-ghost-hover:
    backgroundColor: "{colors.hover}"
    textColor: "{colors.ink}"
  button-human:
    backgroundColor: "{colors.human}"
    textColor: "{colors.human-ink}"
    typography: "{typography.button}"
    rounded: "{rounded.md}"
    padding: "0 0.875rem"
    height: "2.25rem"
  button-human-hover:
    backgroundColor: "{colors.human-hover}"
  input:
    backgroundColor: "{colors.rail}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    rounded: "{rounded.md}"
    padding: "0 0.75rem"
    height: "2.25rem"
  nav-item:
    backgroundColor: "transparent"
    textColor: "{colors.ink-2}"
    rounded: "{rounded.md}"
    padding: "0 0.625rem"
    height: "2.25rem"
  nav-item-active:
    backgroundColor: "{colors.raise}"
    textColor: "{colors.ink}"
  segmented-option:
    backgroundColor: "transparent"
    textColor: "{colors.ink-3}"
    typography: "{typography.code-label}"
    rounded: "{rounded.sm}"
    padding: "0 0.625rem"
    height: "1.75rem"
  segmented-option-flash:
    backgroundColor: "{colors.flash-soft}"
    textColor: "{colors.flash}"
  segmented-option-urgent:
    backgroundColor: "{colors.urgent-soft}"
    textColor: "{colors.urgent}"
  chip-indicator:
    backgroundColor: "{colors.raise}"
    textColor: "{colors.ink-2}"
    rounded: "{rounded.sm}"
    padding: "0.25rem 0.5rem"
  role-tag:
    textColor: "{colors.ink-2}"
    rounded: "{rounded.sm}"
    padding: "0.25rem 0.375rem"
  queue-row:
    height: "3.25rem"
    padding: "0.5rem 0.75rem"
  queue-row-selected:
    backgroundColor: "{colors.accent-soft}"
  dispatch-pane:
    backgroundColor: "{colors.panel}"
    width: "26rem"
    padding: "1.25rem 1.5rem 2rem"
  review-block:
    backgroundColor: "{colors.human-soft}"
    rounded: "{rounded.lg}"
    padding: "1rem"
  proof-ok:
    backgroundColor: "{colors.ok-soft}"
    textColor: "{colors.ink-2}"
    rounded: "{rounded.lg}"
    padding: "0.875rem 1rem"
  toast:
    backgroundColor: "{colors.raise}"
    textColor: "{colors.ink}"
    rounded: "{rounded.lg}"
    padding: "0.75rem 0.75rem 0.75rem 0.875rem"
---

# Design System: ODSC · Mesa de clasificación

## Overview

**Creative North Star: "The Night-Shift Wire Desk"**

The interface is a news-agency desk working after midnight. Posts don't show up as cards or as social content. Each one arrives as a dispatch with a four-digit number, a priority code and a time stamp, and the desk's job is to triage which of them need human eyes. The ground is a dark graphite-blue. Panels sit one tonal step above it, and hairline rules divide everything. Text is the warm off-white of newsprint ink. One tape-yellow marks what the operator can act on right now, and the priority inks (red, amber, slate) say how hot each dispatch is.

The density is that of a working desk, not a showcase: 14px body text, 52px queue rows, a 240px rail, and a dispatch pane that opens on the right without leaving the queue. Desk status is set as one line of underlined counts. There are no metric cards. Every security claim on screen sits next to its proof: the login lists the active controls, the rail shows a live token-expiry countdown, and the audit log draws its hash chain link by link. Verifying it turns the proof banner green or red.

Human judgment lives on its own layer. Correction cyan marks only what a person confirmed or changed. The machine's verdict keeps its own neutral ink and is never repainted.

**Key Characteristics:**
- Graphite-blue night ground with tonal panels and 1px hairlines. Depth comes from lightness steps, not shadows.
- One yellow accent, kept for the primary action, selection and focus.
- Priority shown as uppercase wire codes (FLASH / URGENTE / RUTINA), each with a small square ink marker.
- Archivo for everything people read; Red Hat Mono only for strings the desk issues (dispatch numbers, IDs, timestamps, hashes, scores).
- A reserved cyan human-review layer that sits beside the machine verdict.
- Tight 4px corners, dense tables, keyboard-first (`/`, `J`/`K`, `Esc`, `N`, `R` shown as keycaps in the rail).

## Colors

A cold, near-monochrome graphite field carries warm ink, and a few highly saturated signal inks each hold exactly one meaning.

### Primary
- **Teletype Tape Yellow** (`accent`): fill of the single primary action per view ("Nuevo despacho", "Entrar", "Clasificar…", "Verificar cadena"). Also the 2px focus outline, the text caret, the selected row's dispatch number, the active nav icon, the active tab underline and the brand mark. Text set on it uses **Tape Shadow** (`accent-ink`), a near-black olive. **Tape Glow** (`accent-soft`) washes the selected queue row and forms the 3px focus halo on fields.

### Secondary
- **FLASH Red** (`flash`): high-risk priority code and its count in the desk status. The same ink also signals failure: form errors, invalid fields, failed audit actions (`LOGIN_FAIL`, `LOCKED`…), and a broken hash link or chain.
- **URGENTE Amber** (`urgent`): medium-risk priority code. It also marks "waiting on a human": the pending-review ring, the pending count in the desk status and the rail, the expiry countdown when it is close, and a character counter near its limit.
- **RUTINA Slate** (`routine`): low-risk priority code. It is muted on purpose so routine dispatches drop back.

### Tertiary
- **Correction Cyan** (`human`): only the human-review layer. That covers the "Revisión humana" block and its heading, the confirm button, the reviewed count, the "Revisada" state, and a human-fixed category in the queue (with a check icon). Text on it uses **Deep Correction** (`human-ink`). **Correction Wash** (`human-soft`) fills the review block and the review fields' focus halo.
- **Proof Green** (`ok`): only for passed proofs. That means an intact audit chain, a valid hash link, a newly created batch item and a success toast.

### Neutral
- **Night Rail** (`rail`): the deepest layer. Used for the left rail and as the inset fill of inputs, the segmented control and drop zones.
- **Desk Ground** (`ground`): page background, sticky table headers and the filter bar.
- **Desk Panel** (`panel`): the dispatch pane, the proof banner, and skeleton-bar bases.
- **Hover Step** (`hover`) / **Raised Step** (`raise`): hover wash on rows and buttons. Raised is used for the active nav item, the active segment, chips, keycaps and toasts.
- **Hairline** (`line`): every structural rule (rail edge, row dividers, pane edges, section rules).
- **Strong Hairline** (`line-strong`): control borders, keycaps, dashed status underlines and slug separators. **Hover Hairline** (`line-hover`) is the border on hover.
- **Newsprint Ink** (`ink`): primary text, the dispatch body and titles.
- **Wire Grey** (`ink-2`): secondary text, labels, machine category, confidence, rationale.
- **Margin Grey** (`ink-3`): tertiary text, table headers, hints, timestamps, inactive controls.

### Named Rules
**The Teletype Tape Rule.** Yellow is reserved for what the operator can act on, what is selected, and where focus sits. Never use it for status, decoration, charts or headings. One yellow-filled button per view.

**The Correction Layer Rule.** Cyan belongs to people. A human verdict is drawn in cyan *next to* the machine verdict. The machine's category, confidence and risk keep their own inks and are never recolored.

**The Priority Ink Rule.** Red, amber and slate are priority codes first. Their only other jobs are failure (red) and waiting on a human (amber). Don't bring in a fourth heat color.

## Typography

**Display Font:** Archivo (with ui-sans-serif, system-ui, sans-serif), self-hosted variable 400–700
**Body Font:** Archivo
**Label/Mono Font:** Red Hat Mono (with ui-monospace, SF Mono, Menlo, monospace), self-hosted variable 400–500

**Character:** Archivo's slightly condensed grotesque reads like a news agency's house face: firm at 650 for titles and calm at 400 in dense tables. Red Hat Mono is the teletype: it prints only what the machine stamps on a dispatch. Tabular figures are on globally (`font-variant-numeric: tabular-nums`) so counts and times line up in columns.

### Hierarchy
- **Display** (650, 1.875rem, 1.2, −0.022em): only the sign-in title.
- **Headline** (650, 1.25rem, 1.2, −0.012em): one per view ("Cola de despachos", "Nuevo despacho", "Registro de auditoría").
- **Title** (600, 0.9375rem): empty-state titles and drop-zone prompts.
- **Body Reading** (400, 0.9375rem, 1.6): the dispatch text in the pane, the intake textarea and the sign-in lede. Lede and sub-copy stop at 70ch.
- **Body** (400, 0.875rem, 1.45): the default UI text, table cells and inputs.
- **Body Small** (400–500, 0.8125rem): field labels, form notes, the desk status line and toasts.
- **Button** (600, 0.8125rem, 1, +0.005em): all buttons.
- **Label** (600, 0.75rem, +0.04em, UPPERCASE, `ink-3`): section headings inside the pane and views ("Indicadores", "Justificación", "Revisión humana").
- **Code Label** (600, 0.6875rem, +0.06–0.08em, UPPERCASE): priority codes, segmented options and table column heads.
- **Mono Seq** (Red Hat Mono 500, 0.8125rem): dispatch numbers `#0042`.
- **Mono Data** (Red Hat Mono 400, 0.75rem, 1.3–1.6): external IDs, timestamps (`27 NOV 22:06`), hashes, IPs, rationale, audit action codes, role tag and keycaps.

### Named Rules
**The Wire Copy Rule.** Mono only for strings the system issues: sequence numbers, IDs, timestamps, hashes, scores, action codes. Anything a person wrote or reads as prose is set in Archivo.

**The Slug Line Rule.** Every dispatch carries a slug line in the order number · priority code · external ID (· time). The parts are separated by a mid-dot in `line-strong`. It appears on each queue row (number, code, ID over the text) and as the pane header.

## Layout

The app is a fixed-height desk. A two-column grid has a 15rem (240px) rail and a fluid main area, and only the inner regions scroll. In the queue view, the main column stacks a header (headline plus desk-status line on the left, actions on the right), a full-width filter bar between hairlines, and a table that scrolls with a sticky header. Selecting a row adds a 26rem (416px) dispatch pane on the right without leaving the queue. Content views (Ingreso, Auditoría) use 1.5rem/2rem/3rem padding. Intake forms stop at 52rem.

Spacing follows a rem rhythm based on 0.125rem steps. In use: 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1, 1.25, 1.5, 2 and 3rem. Row and table gutters are 1.5rem at the outer edge and 0.75rem between cells. Control height is 2.25rem (2.5rem for sign-in and tabs), queue rows are 3.25rem and audit rows 2.75rem.

Responsive behavior: the queue is a size container, so columns drop out by priority as it narrows (time at 1040px, confidence at 860px, "Nuevo despacho" collapses to an icon at 780px, category at 700px). At ≤1280px the pane narrows to 23rem. At ≤1100px it floats over the queue as a fixed overlay. At ≤860px the rail becomes a top bar, shortcuts and session details hide, and the pane goes full-screen.

## Elevation & Depth

The desk is flat. Depth comes from tonal lightness steps on one blue-graphite hue: rail (darkest) → ground → hover → panel/raise. Each layer is separated by a 1px hairline. Shadows appear only on things that actually float over the desk, and as focus halos.

### Shadow Vocabulary
- **Focus halo** (`box-shadow: 0 0 0 3px var(--accent-soft)`): fields and drop zones with keyboard or pointer focus. In the review form it becomes `0 0 0 3px var(--human-soft)`.
- **Row focus rails** (`box-shadow: inset 0 1px 0 var(--accent), inset 0 -1px 0 var(--accent)`): a yellow hairline above and below the keyboard-focused queue row.
- **Toast lift** (`box-shadow: 0 12px 28px -8px oklch(0.08 0.02 255 / 0.7)`): the only resting shadow, on notifications floating bottom-left.
- **Overlay pane** (`box-shadow: -16px 0 40px -12px oklch(0.08 0.02 255 / 0.8)`): only when the dispatch pane floats over the queue below 1100px.

### Named Rules
**The Flat Desk Rule.** Surfaces never cast shadows at rest. Raise a surface one lightness step and draw a hairline. A shadow means "this is floating above the desk" and nothing else.

## Shapes

Corners are tight and almost all the same. Controls, fields, the selected nav item and the focus outline use 4px (`--r`). Larger containers (review block, proof banner, drop zones, toasts) use 6px. Small marks use 3px: chips, keycaps, the role tag and segment buttons. Priority markers are 8px squares with a 1px radius, set like printed code blocks rather than dots. The only circle is the amber pending-review ring. Borders are always 1px. Dashed hairlines mean "you can drop or filter here" (desk-status underlines, drop zones). Keycaps get a 2px bottom border so they read as physical keys.

**The Four-Pixel Rule.** No radius above 6px, and no pills. The desk is made of cut paper and metal, not bubbles.

## Components

### Buttons
Tactile and restrained. They press 1px down and never glow.
- **Shape:** gently squared (4px), 2.25rem tall, 0.875rem side padding, 0.5rem icon gap with a 16px stroke icon.
- **Primary:** tape yellow fill with dark olive text. One per view, top-right of the view header (or full-width on sign-in). Hover brightens to `accent-hover`.
- **Secondary (outline):** transparent with a `line-strong` border. Hover adds the `hover` wash and a `line-hover` border.
- **Ghost:** borderless `ink-2` text, used for toolbar actions (refresh, CSV, JSON, close, sign out). Hover adds the `hover` wash and `ink` text.
- **Human:** the cyan "Confirmar categoría" button. It appears only inside the review block.
- **States:** transitions run 160ms on `cubic-bezier(0.16, 1, 0.3, 1)`. Active state is `translateY(1px)` over 90ms. Disabled is 45% opacity with a not-allowed cursor. Busy hides pointer events and adds a 0.75em spinning ring after the label (700ms per turn).

### Chips
- **Style:** indicator chips in the dispatch pane. `raise` fill, `line` border, 3px corners, 0.75rem/500 `ink-2` text, 0.25rem × 0.5rem padding.
- **State:** static and not interactive. With no indicators, the chip becomes plain `ink-3` text ("Sin indicadores de riesgo detectados").

### Cards / Containers
- **Corner Style:** 6px for contained blocks. The dispatch pane itself is square-cornered and full-height.
- **Background:** the pane uses `panel`. The review block uses `human-soft` with a 28%-alpha cyan border. The proof banner uses `panel`, then `ok-soft`/green border when the chain is intact and `flash-soft`/red border when it is broken.
- **Shadow Strategy:** none (see The Flat Desk Rule).
- **Border:** 1px hairline. The pane uses a left border only.
- **Internal Padding:** 1rem for blocks, 1.25rem × 1.5rem for the pane body, and 1.5rem between pane sections.

### Inputs / Fields
- **Style:** inset `rail` fill (`ground` inside the review block), 1px `line-strong` border, 4px corners, 2.25rem height, 0.75rem side padding. Labels sit above in 0.8125rem/500 `ink-2`. "opcional" and character counts are right-aligned in `ink-3`. Hints are 0.75rem `ink-3`. ID and handle fields use mono.
- **Focus:** the border turns `accent` and gets a 3px `accent-soft` halo. In the review form both are cyan.
- **Error / Disabled:** `aria-invalid` turns the border `flash`. The message below is 0.8125rem `flash` and collapses when empty.
- **Select:** custom chevron drawn with two gradients in `ink-3`, 2rem right padding.
- **Drop zone:** a dashed `line-strong` border on `rail`, 6px corners, a centered 28px icon, title and constraints. On hover or drag-over it gets an `accent` border and a 4%-yellow wash.

### Navigation
- **Rail:** `rail` fill with a right hairline. Wordmark "ODSC" is 600 weight with 0.12em tracking, next to the yellow shield mark.
- **Items:** 2.25rem rows, 0.875rem/500 `ink-2`, 16px icon, 4px corners. Hover uses `hover` + `ink`. The current page uses `raise` fill, `ink` text and a yellow icon. The pending count is right-aligned in mono amber.
- **Shortcuts:** a definition list of keycaps (mono 0.7rem, `raise` fill, 2px bottom border) with `ink-3` descriptions.
- **Session block:** pinned to the bottom behind a top hairline. It holds the user name, a mono uppercase role tag in a 3px outline, the "Sesión expira en mm:ss" countdown (turns amber near expiry) and a ghost sign-out button.
- **Tabs (intake):** text-and-icon tabs on a bottom hairline. The active tab gets `ink` text, a 2px yellow underline and a yellow icon.
- **Mobile (≤860px):** the rail becomes a horizontal top bar holding only the mark, nav and sign-out.

### Priority Segmented Filter
An inset `rail` track with a 3px inner gap and 4px outer corners. Segments are 1.75rem uppercase code labels in `ink-3`. "Todas" goes active on `raise`. FLASH and URGENTE go active on their own soft wash and ink. RUTINA goes active on the slate wash with `ink` text.

### Desk Status Line (signature)
The queue's headline is followed by an inline row of counts instead of metric cards. Each count is a mono number in its signal ink: amber pendientes, red FLASH, cyan revisadas, and a neutral total. Labels are `ink-3`. Each one is a toggle filter with a dashed `line-strong` underline that turns solid `currentColor` when pressed. The total is static and has no underline.

### Queue Table (signature)
Dense 3.25rem rows with hairline dividers, uppercase `ink-3` column heads on a sticky `ground` header, and sortable columns that show a 4px CSS triangle. Each row prints the slug: mono `ink-3` dispatch number, the priority code with its 8px square marker, then the external ID in small mono above one ellipsized line of the post text. Hover washes the row in `hover`. The selected row is `accent-soft` and its number turns yellow. Keyboard focus draws yellow hairlines above and below the row. Loading shows shimmering skeleton bars (`panel` → `raise`, 1.4s linear).

### Dispatch Pane (signature)
A full-height 26rem `panel` column. It slides in over 220ms (from 40% opacity and 1.5rem to the right). The header is the slug line with a yellow number plus a ghost close button. The body runs in this order: mono meta line, reading-size post text, a two-column facts list between hairlines, indicator chips, mono rationale, then the cyan review block.

### Audit Chain
Audit rows are 2.75rem with mono IDs, timestamps, IPs and action codes. Failed actions are red. The last column draws each link as `prev6 → curr6` in mono, with a green link icon when it matches the previous row and a red alert icon when it doesn't. Above the table, the proof banner reports the verification result with the latest short hash.

### Toasts
They stack bottom-left next to the rail, max 26rem wide, on `raise` with a `line-strong` border, 6px corners and the toast lift shadow. They enter by rising 0.5rem over 220ms and leave over 160ms. The icon is green for success and red for errors (errors also get a red border). Each toast has a ghost close button.

## Do's and Don'ts

### Do:
- **Do** keep exactly one yellow-filled button per view, at the top-right of the view header. Yellow also marks selection, focus and current location.
- **Do** print the slug line (`#0042 · FLASH · post-100`) wherever a dispatch is identified, with mono numbers and mid-dot separators in `line-strong`.
- **Do** separate layers with a one-step lightness change plus a 1px hairline. Inputs sit *below* the surface on `rail`.
- **Do** keep the human verdict in correction cyan next to the machine verdict, which stays in `ink`/`ink-2`.
- **Do** pair every visible security claim with its live proof (countdown, chain link, verification banner).
- **Do** use the house curve `cubic-bezier(0.16, 1, 0.3, 1)` at 160ms for state changes and 220ms for entrances. Honor `prefers-reduced-motion`, which clamps all motion to 1ms.
- **Do** self-host every font and asset. Strict CSP (`default-src 'self'`) rules out font CDNs and inline styles.

### Don't:
- **Don't** build hero metric cards, neon accents or glowing edges. Desk counts stay one inline line of text.
- **Don't** use yellow for status, risk, charts or decoration.
- **Don't** recolor the machine's category, confidence or risk to show a human correction.
- **Don't** set prose, labels or post text in Red Hat Mono, and don't set issued IDs, hashes or times in Archivo.
- **Don't** round corners beyond 6px or use pill shapes.
- **Don't** put shadows on resting surfaces. Shadows are only for floating toasts, the overlay pane and focus halos.
- **Don't** add another heat color beyond FLASH red, URGENTE amber and RUTINA slate.
