"use strict";
// El token vive solo en memoria (no en localStorage): se pierde al recargar, lo cual reduce el
// impacto de un XSS. Todo el contenido dinámico se inserta con textContent (nunca innerHTML).
(() => {
  const $ = (id) => document.getElementById(id);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  const CATS = ["informativa", "opinion", "satira", "afirmacion_verificable", "ambigua"];
  const CAT_LABEL = {
    informativa: "Informativa", opinion: "Opinión", satira: "Sátira",
    afirmacion_verificable: "Afirmación verificable", ambigua: "Ambigua",
  };
  const PRIO_LABEL = { alto: "FLASH", medio: "URGENTE", bajo: "RUTINA" };
  const RISK_LABEL = { alto: "Alto", medio: "Medio", bajo: "Bajo" };
  const RISK_RANK = { alto: 3, medio: 2, bajo: 1 };
  const INDICATOR_LABEL = {
    sensacionalismo: "Sensacionalismo", llamado_a_compartir: "Llamado a compartir",
    narrativa_conspirativa: "Narrativa conspirativa", lenguaje_absolutista: "Lenguaje absolutista",
    atribucion_vaga: "Atribución vaga", apelacion_al_miedo: "Apelación al miedo",
    mayusculas_excesivas: "Mayúsculas excesivas",
  };
  const ENGINE_LABEL = { rules: "Reglas", hybrid: "Reglas + IA" };
  const SOURCE_LABEL = { manual: "Texto manual", batch: "Lote JSON", image: "Captura" };
  const ID_RX = /^[A-Za-z0-9_-]{3,64}$/;
  const HANDLE_RX = /^@?[A-Za-z0-9._]{1,30}$/;
  const MAX_TEXT = 2200;

  const S = {
    token: null, role: null, username: null, expiresAt: 0, timer: null,
    posts: [], loaded: false, view: "queue", selectedId: null,
    filter: { q: "", priority: "", category: "", pending: false, reviewed: false },
    sort: { key: null, dir: "desc" },
    file: null, batch: null, audit: [],
  };
  const canWrite = () => S.role === "analyst" || S.role === "admin";

  // ------------------------------------------------------------ utilidades
  function el(tag, opts = {}, ...kids) {
    const n = document.createElement(tag);
    if (opts.cls) n.className = opts.cls;
    if (opts.text !== undefined) n.textContent = opts.text;
    if (opts.attrs) for (const [k, v] of Object.entries(opts.attrs)) n.setAttribute(k, v);
    for (const k of kids) if (k) n.append(k);
    return n;
  }
  function icon(name, cls = "icon") {
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("class", cls); svg.setAttribute("aria-hidden", "true");
    const use = document.createElementNS(ns, "use"); use.setAttribute("href", "#i-" + name);
    svg.append(use); return svg;
  }
  const seq = (id) => "#" + String(id).padStart(4, "0");
  const shortHash = (h) => (h ? h.slice(0, 8) + "…" + h.slice(-4) : "—");
  function parseDate(s) { return new Date(String(s).replace(/(\.\d{3})\d+/, "$1")); }
  const dayFmt = new Intl.DateTimeFormat("es", { day: "2-digit", month: "short" });
  const timeFmt = new Intl.DateTimeFormat("es", { hour: "2-digit", minute: "2-digit", hour12: false });
  const fullFmt = new Intl.DateTimeFormat("es", { dateStyle: "medium", timeStyle: "medium" });
  function stamp(s) {
    const d = parseDate(s);
    if (isNaN(d)) return "—";
    return dayFmt.format(d).replace(".", "").toUpperCase() + " " + timeFmt.format(d);
  }
  const pct = (c) => Math.round(Number(c) * 100) + "%";

  function errText(data) {
    if (!data || !data.detail) return "Error desconocido. Intenta de nuevo.";
    if (typeof data.detail === "string") return data.detail;
    return data.detail.map((e) => `${e.campo}: ${e.error}`).join("; ");
  }
  function formMsg(id, text = "") { $(id).textContent = text; }
  function fieldError(id, text) {
    $(id + "-err").textContent = text;
    if (text) $(id).setAttribute("aria-invalid", "true"); else $(id).removeAttribute("aria-invalid");
  }
  async function readJson(res) { try { return await res.json(); } catch { return null; } }

  function busy(btn, on) {
    btn.disabled = on;
    if (on) btn.setAttribute("aria-busy", "true"); else btn.removeAttribute("aria-busy");
  }

  // ------------------------------------------------------------ avisos
  function toast(text, kind = "ok") {
    const close = el("button", { cls: "btn btn-ghost btn-icon", attrs: { type: "button", "aria-label": "Cerrar aviso" } }, icon("close"));
    const t = el("div", { cls: "toast toast-" + kind, attrs: { role: kind === "error" ? "alert" : "status" } },
      icon(kind === "error" ? "alert" : "check"), el("p", { text }), close);
    const remove = () => { t.classList.add("leaving"); setTimeout(() => t.remove(), 170); };
    close.addEventListener("click", remove);
    $("toasts").append(t);
    if (kind !== "error") setTimeout(remove, 4500);
    const all = $("toasts").children;
    if (all.length > 4) all[0].remove();
  }

  // ------------------------------------------------------------ API
  async function api(path, { method = "GET", json, body } = {}) {
    const headers = {};
    if (S.token) headers.Authorization = "Bearer " + S.token;
    if (json !== undefined) { headers["Content-Type"] = "application/json"; body = JSON.stringify(json); }
    const res = await fetch(path, { method, headers, body });
    if (res.status === 401 && S.token) {
      logout("La sesión expiró o ya no es válida. Inicia sesión de nuevo.");
      throw new Error("401");
    }
    return res;
  }
  const report = (e) => { if (e.message !== "401") toast(e.message || "No se pudo completar la acción.", "error"); };

  // ------------------------------------------------------------ sesión
  $("login-form").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const user = $("username").value.trim(), pass = $("password").value;
    if (!user || !pass) { $("login-msg").textContent = "Escribe tu usuario y contraseña."; return; }
    const btn = $("login-btn"); busy(btn, true); $("login-msg").textContent = "";
    try {
      const res = await fetch("/auth/login", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: user, password: pass }),
      });
      const data = await readJson(res);
      if (!res.ok) throw new Error(errText(data));
      $("password").value = "";
      startSession(data, user);
    } catch (e) {
      $("login-msg").textContent = e.message;
      $("password").select();
    } finally { busy(btn, false); }
  });

  function startSession(data, user) {
    S.token = data.access_token; S.role = data.role; S.username = user;
    S.expiresAt = Date.now() + data.expires_in * 1000;
    $("who").textContent = user;
    $("role").textContent = { viewer: "lector", analyst: "analista", admin: "admin" }[S.role] || S.role;
    for (const n of $$("[data-role='write']")) n.hidden = !canWrite();
    for (const n of $$("[data-role='admin']")) n.hidden = S.role !== "admin";
    tick(); S.timer = setInterval(tick, 1000);
    $("login-view").hidden = true; $("app-view").hidden = false;
    S.loaded = false; S.posts = []; S.selectedId = null;
    showView("queue");
    loadPosts();
  }

  function tick() {
    const left = Math.max(0, Math.round((S.expiresAt - Date.now()) / 1000));
    $("expiry").textContent = String(Math.floor(left / 60)).padStart(2, "0") + ":" + String(left % 60).padStart(2, "0");
    $("expiry").parentElement.classList.toggle("warn", left < 120);
    if (left === 0 && S.token) logout("La sesión expiró. Inicia sesión de nuevo.");
  }

  function logout(message = "") {
    S.token = S.role = S.username = null; S.posts = []; S.audit = []; S.selectedId = null;
    clearInterval(S.timer);
    $("rows").replaceChildren(); $("audit-rows").replaceChildren();
    closeDispatch();
    $("app-view").hidden = true; $("login-view").hidden = false;
    $("password").value = "";
    $("login-msg").textContent = message;
    $("username").focus();
  }
  $("logout-btn").addEventListener("click", () => logout());

  // ------------------------------------------------------------ navegación
  function showView(name) {
    if ((name === "intake" && !canWrite()) || (name === "audit" && S.role !== "admin")) return;
    S.view = name;
    for (const v of ["queue", "intake", "audit"]) $("view-" + v).hidden = v !== name;
    for (const b of $$(".nav-item")) {
      if (b.dataset.view === name) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current");
    }
    if (name === "audit") loadAudit();
  }
  for (const b of $$(".nav-item")) b.addEventListener("click", () => showView(b.dataset.view));
  $("new-dispatch").addEventListener("click", () => { showView("intake"); selectTab("tab-text"); $("ext-id").focus(); });

  // ------------------------------------------------------------ cola: carga
  function skeleton() {
    const body = $("rows"); body.replaceChildren();
    for (let i = 0; i < 8; i++) {
      const tr = el("tr", { cls: "skeleton", attrs: { "aria-hidden": "true" } });
      for (const w of [40, 60, 0, 90, 40, 70, 70]) {
        const bar = el("span", { cls: "bar" });
        if (w) bar.style.width = w + "px";
        tr.append(el("td", {}, bar));
      }
      body.append(tr);
    }
  }

  async function loadPosts({ select } = {}) {
    if (!S.loaded) skeleton();
    try {
      const res = await api("/posts?limit=200");
      const data = await readJson(res);
      if (!res.ok) throw new Error(errText(data));
      S.posts = data; S.loaded = true;
      if (select !== undefined) S.selectedId = select;
      if (S.selectedId !== null && !S.posts.some((p) => p.id === S.selectedId)) S.selectedId = null;
      render();
    } catch (e) { report(e); if (!S.loaded) $("rows").replaceChildren(); }
  }
  $("refresh").addEventListener("click", () => loadPosts());

  // ------------------------------------------------------------ cola: filtros y orden
  const catSelect = $("f-category");
  for (const c of CATS) catSelect.append(el("option", { text: CAT_LABEL[c], attrs: { value: c } }));
  for (const c of CATS) $("r-category").append(el("option", { text: CAT_LABEL[c], attrs: { value: c } }));

  $("f-search").addEventListener("input", (e) => { S.filter.q = e.target.value.trim().toLowerCase(); render(); });
  catSelect.addEventListener("change", (e) => { S.filter.category = e.target.value; render(); });
  for (const b of $$(".segmented [role='radio']")) {
    b.addEventListener("click", () => { S.filter.priority = b.dataset.priority; render(); });
  }
  document.querySelector(".segmented").addEventListener("keydown", (e) => {
    if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
    const btns = $$(".segmented [role='radio']");
    const i = btns.findIndex((b) => b.getAttribute("aria-checked") === "true");
    const next = btns[(i + (e.key === "ArrowRight" ? 1 : btns.length - 1)) % btns.length];
    next.click(); next.focus(); e.preventDefault();
  });
  for (const b of $$(".status-item[data-quick]")) {
    b.addEventListener("click", () => {
      const q = b.dataset.quick;
      if (q === "pending") { S.filter.pending = !S.filter.pending; S.filter.reviewed = false; }
      if (q === "reviewed") { S.filter.reviewed = !S.filter.reviewed; S.filter.pending = false; }
      if (q === "flash") S.filter.priority = S.filter.priority === "alto" ? "" : "alto";
      render();
    });
  }
  for (const b of $$(".sort")) {
    b.addEventListener("click", () => {
      const k = b.dataset.sort;
      if (S.sort.key === k) S.sort.dir = S.sort.dir === "desc" ? "asc" : "desc";
      else { S.sort.key = k; S.sort.dir = k === "category" ? "asc" : "desc"; }
      render();
    });
  }
  function clearFilters() {
    S.filter = { q: "", priority: "", category: "", pending: false, reviewed: false };
    $("f-search").value = ""; render();
  }

  function visiblePosts() {
    const f = S.filter;
    const list = S.posts.filter((p) =>
      (!f.q || p.text.toLowerCase().includes(f.q) || p.external_id.toLowerCase().includes(f.q)) &&
      (!f.priority || p.risk_level === f.priority) &&
      (!f.category || p.final_category === f.category) &&
      (!f.pending || p.needs_review) &&
      (!f.reviewed || !!p.human_category));
    const dir = S.sort.dir === "asc" ? 1 : -1;
    const by = {
      id: (a, b) => a.id - b.id,
      risk: (a, b) => RISK_RANK[a.risk_level] - RISK_RANK[b.risk_level] || a.id - b.id,
      category: (a, b) => CAT_LABEL[a.final_category].localeCompare(CAT_LABEL[b.final_category]) || a.id - b.id,
      confidence: (a, b) => a.confidence - b.confidence || a.id - b.id,
      review: (a, b) => reviewRank(a) - reviewRank(b) || a.id - b.id,
      created: (a, b) => a.id - b.id,
    };
    // Orden por defecto de la mesa: lo que necesita ojos humanos primero, luego por riesgo y lo más reciente.
    const triage = (a, b) => (b.needs_review - a.needs_review) || RISK_RANK[b.risk_level] - RISK_RANK[a.risk_level] || b.id - a.id;
    return list.sort(S.sort.key ? (a, b) => dir * by[S.sort.key](a, b) : triage);
  }
  const reviewRank = (p) => (p.needs_review ? 2 : p.human_category ? 1 : 0);

  // ------------------------------------------------------------ cola: render
  function render() {
    const f = S.filter;
    // métricas de la mesa
    const pending = S.posts.filter((p) => p.needs_review).length;
    $("m-pending").textContent = pending;
    $("m-flash").textContent = S.posts.filter((p) => p.risk_level === "alto").length;
    $("m-reviewed").textContent = S.posts.filter((p) => p.human_category).length;
    $("m-total").textContent = S.posts.length;
    $("nav-pending").textContent = pending || "";
    for (const b of $$(".status-item[data-quick]")) {
      const on = { pending: f.pending, reviewed: f.reviewed, flash: f.priority === "alto" }[b.dataset.quick];
      b.setAttribute("aria-pressed", String(on));
    }
    // controles de filtro
    catSelect.value = f.category;
    for (const b of $$(".segmented [role='radio']")) {
      const on = b.dataset.priority === f.priority;
      b.setAttribute("aria-checked", String(on)); b.tabIndex = on ? 0 : -1;
    }
    for (const b of $$(".sort")) {
      const th = b.parentElement;
      if (S.sort.key === b.dataset.sort) th.setAttribute("aria-sort", S.sort.dir === "asc" ? "ascending" : "descending");
      else th.removeAttribute("aria-sort");
    }

    const list = visiblePosts();
    const filtered = f.q || f.priority || f.category || f.pending || f.reviewed;
    $("f-count").textContent = filtered ? `${list.length} de ${S.posts.length}` : `${S.posts.length} despachos`;

    const body = $("rows"); body.replaceChildren();
    for (const p of list) body.append(row(p));

    const empty = $("queue-empty"), action = $("queue-empty-action");
    empty.hidden = list.length > 0;
    $("queue-table").hidden = !list.length;
    action.hidden = true;
    if (!list.length) {
      if (S.posts.length && filtered) {
        $("queue-empty-title").textContent = "Ningún despacho coincide con los filtros.";
        $("queue-empty-text").textContent = "Prueba con otra prioridad o categoría, o busca por otro término.";
        action.textContent = "Limpiar filtros"; action.hidden = false; action.onclick = clearFilters;
      } else if (canWrite()) {
        $("queue-empty-title").textContent = "La mesa está vacía.";
        $("queue-empty-text").textContent = "Ingresa una publicación o carga data/posts_demo.json desde Lote JSON para poblar la cola.";
        action.textContent = "Nuevo despacho"; action.hidden = false; action.onclick = () => $("new-dispatch").click();
      } else {
        $("queue-empty-title").textContent = "La mesa está vacía.";
        $("queue-empty-text").textContent = "Cuando un analista ingrese publicaciones, aparecerán aquí ordenadas por prioridad.";
      }
    }

    const sel = S.posts.find((p) => p.id === S.selectedId);
    if (sel) fillDispatch(sel); else closeDispatch();
  }

  function row(p) {
    const selected = p.id === S.selectedId;
    const tr = el("tr", { attrs: { "data-id": p.id, tabindex: selected ? "0" : "-1", "aria-selected": String(selected) } });
    tr.append(el("td", {}, el("span", { cls: "seq", text: seq(p.id) })));
    tr.append(el("td", {}, el("span", { cls: "prio prio-" + p.risk_level, text: PRIO_LABEL[p.risk_level] || p.risk_level })));
    tr.append(el("td", { cls: "body-cell" },
      el("span", { cls: "body-slug", text: p.external_id }),
      el("span", { cls: "body-text", text: p.text, attrs: { title: p.text } })));
    const cat = el("span", { cls: p.human_category ? "cat cat-human" : "cat", text: CAT_LABEL[p.final_category] || p.final_category });
    if (p.human_category) { cat.append(icon("check")); cat.title = "Categoría fijada por revisión humana"; }
    tr.append(el("td", {}, cat));
    tr.append(el("td", {}, el("span", { cls: "conf", text: pct(p.confidence) })));
    let rev;
    if (p.needs_review) rev = el("span", { cls: "rev rev-pending", text: "Pendiente" });
    else if (p.human_category) rev = el("span", { cls: "rev rev-done" }, icon("check"), document.createTextNode(p.reviewed_by || "Revisada"));
    else rev = el("span", { cls: "rev rev-none", text: "No requerida" });
    tr.append(el("td", {}, rev));
    tr.append(el("td", {}, el("span", { cls: "time", text: stamp(p.created_at) })));
    tr.addEventListener("click", () => select(p.id));
    return tr;
  }

  function select(id, { focus = false } = {}) {
    S.selectedId = id;
    for (const tr of $$("#rows tr[data-id]")) {
      const on = Number(tr.dataset.id) === id;
      tr.setAttribute("aria-selected", String(on)); tr.tabIndex = on ? 0 : -1;
      if (on) { tr.scrollIntoView({ block: "nearest" }); if (focus) tr.focus({ preventScroll: true }); }
    }
    const p = S.posts.find((x) => x.id === id);
    if (p) fillDispatch(p);
  }
  function move(delta) {
    const rows = $$("#rows tr[data-id]");
    if (!rows.length) return;
    const i = rows.findIndex((r) => Number(r.dataset.id) === S.selectedId);
    const next = rows[Math.min(rows.length - 1, Math.max(0, i === -1 ? 0 : i + delta))];
    select(Number(next.dataset.id), { focus: true });
  }

  // ------------------------------------------------------------ panel de despacho
  function fillDispatch(p) {
    const pane = $("dispatch");
    const fresh = pane.hidden || pane.dataset.id !== String(p.id);
    pane.hidden = false; pane.dataset.id = p.id;
    if (fresh) pane.querySelector(".dispatch-body").scrollTop = 0;

    const slug = $("d-slug"); slug.replaceChildren();
    const parts = [el("span", { cls: "seq", text: seq(p.id) }),
      el("span", { cls: "prio prio-" + p.risk_level, text: PRIO_LABEL[p.risk_level] }),
      el("span", { text: p.external_id }),
      el("span", { cls: "slug-time", text: stamp(p.created_at) })];
    parts.forEach((n, i) => { if (i) slug.append(el("span", { cls: "slug-sep", text: "·", attrs: { "aria-hidden": "true" } })); slug.append(n); });

    const d = parseDate(p.created_at);
    $("d-meta").textContent = `Ingresado por ${p.created_by}`;
    $("d-meta").title = isNaN(d) ? "" : fullFmt.format(d);
    $("d-text").textContent = p.text;
    $("d-category").textContent = CAT_LABEL[p.category] || p.category;
    $("d-confidence").textContent = pct(p.confidence);
    $("d-risk").replaceChildren(el("span", { cls: "prio prio-" + p.risk_level, text: RISK_LABEL[p.risk_level] }));
    $("d-engine").textContent = ENGINE_LABEL[p.engine] || p.engine;
    $("d-source").textContent = SOURCE_LABEL[p.source] || p.source;
    $("d-author").textContent = p.author_handle || "—";

    const ind = $("d-indicators"); ind.replaceChildren();
    if (p.indicators.length) for (const i of p.indicators) ind.append(el("li", { text: INDICATOR_LABEL[i] || i }));
    else ind.append(el("li", { cls: "none", text: "Sin indicadores de riesgo detectados" }));
    renderRationale(p.rationale);

    const state = $("d-review-state"); state.replaceChildren();
    if (p.human_category) {
      const when = p.reviewed_at ? stamp(p.reviewed_at) : "";
      state.append(el("strong", { text: CAT_LABEL[p.human_category] }),
        document.createTextNode(` · fijada por ${p.reviewed_by || "—"} ${when}`));
      if (p.human_notes) state.append(el("br"), document.createTextNode("Nota: " + p.human_notes));
    } else if (p.needs_review) {
      state.textContent = canWrite() ? "Pendiente de revisión: confirma la categoría del motor o corrígela."
        : "Pendiente de revisión por un analista.";
    } else {
      state.textContent = canWrite() ? "Revisión no requerida. Puedes corregir la categoría si no estás de acuerdo."
        : "Revisión no requerida por el motor.";
    }
    if (fresh) {
      $("r-category").value = p.final_category;
      $("r-notes").value = "";
    }
    reviewLabel();
  }
  // El motor de reglas devuelve "Reglas: puntajes {...}; indicadores [...]": se muestra como tabla de puntajes.
  function renderRationale(text) {
    const box = $("d-rationale"); box.replaceChildren();
    const m = /^Reglas: puntajes \{(.*?)\}/.exec(text || "");
    if (!m) { box.append(el("p", { cls: "rationale-prose", text: text || "—" })); return; }
    const scores = [...m[1].matchAll(/'(\w+)':\s*(\d+)/g)].map((x) => [x[1], Number(x[2])]);
    const top = Math.max(...scores.map((x) => x[1]), 1);
    const list = el("ol", { cls: "scores", attrs: { "aria-label": "Puntajes del motor de reglas" } });
    for (const [cat, n] of scores) {
      const bar = el("span", { cls: "score-bar" }); bar.style.width = (n / top) * 100 + "%";
      list.append(el("li", { cls: n === top && n > 0 ? "win" : "" },
        el("span", { cls: "score-cat", text: CAT_LABEL[cat] || cat }),
        el("span", { cls: "score-track" }, bar),
        el("span", { cls: "score-n", text: String(n) })));
    }
    box.append(el("p", { cls: "rationale-prose", text: "Puntaje de cada categoría según las reglas léxicas:" }), list);
  }

  function reviewLabel() {
    const p = S.posts.find((x) => x.id === S.selectedId);
    if (!p) return;
    $("r-submit").querySelector(".btn-label").textContent =
      $("r-category").value === p.final_category ? "Confirmar categoría" : "Guardar corrección";
  }
  $("r-category").addEventListener("change", reviewLabel);

  function closeDispatch() {
    $("dispatch").hidden = true; delete $("dispatch").dataset.id;
    S.selectedId = null;
    for (const tr of $$("#rows tr[aria-selected='true']")) { tr.setAttribute("aria-selected", "false"); tr.tabIndex = -1; }
  }
  $("d-close").addEventListener("click", closeDispatch);

  $("review-form").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const id = S.selectedId; if (id === null) return;
    const btn = $("r-submit"); busy(btn, true);
    const notes = $("r-notes").value.trim();
    try {
      const res = await api(`/posts/${id}/review`, { method: "PATCH", json: { human_category: $("r-category").value, notes: notes || null } });
      const data = await readJson(res);
      if (!res.ok) throw new Error(errText(data));
      const before = visiblePosts().map((p) => p.id);
      S.posts = S.posts.map((p) => (p.id === id ? data : p));
      toast(`Despacho ${seq(id)} revisado: ${CAT_LABEL[data.human_category]}.`);
      // Avanza al siguiente despacho de la cola para encadenar revisiones.
      const after = new Set(visiblePosts().map((p) => p.id));
      const next = before.slice(before.indexOf(id) + 1).find((x) => after.has(x)) ?? (after.has(id) ? id : null);
      S.selectedId = next;
      $("dispatch").dataset.id = "";
      render();
      if (next !== null) select(next, { focus: true });
    } catch (e) { report(e); } finally { busy(btn, false); }
  });

  // ------------------------------------------------------------ exportar
  async function download(fmt, btn) {
    busy(btn, true);
    try {
      const res = await api(`/reports/export?format=${fmt}`);
      if (!res.ok) throw new Error(errText(await readJson(res)));
      const name = (res.headers.get("Content-Disposition") || "").match(/filename="([^"]+)"/);
      const a = document.createElement("a");
      a.href = URL.createObjectURL(await res.blob()); a.download = name ? name[1] : `reporte.${fmt}`;
      a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
      toast(`Reporte ${fmt.toUpperCase()} descargado. La exportación quedó en la auditoría.`);
    } catch (e) { report(e); } finally { busy(btn, false); }
  }
  $("export-csv").addEventListener("click", (e) => download("csv", e.currentTarget));
  $("export-json").addEventListener("click", (e) => download("json", e.currentTarget));

  // ------------------------------------------------------------ ingreso: pestañas
  const tabs = $$("[role='tab']");
  function selectTab(id) {
    for (const t of tabs) {
      const on = t.id === id;
      t.setAttribute("aria-selected", String(on)); t.tabIndex = on ? 0 : -1;
      $(t.getAttribute("aria-controls")).hidden = !on;
    }
  }
  for (const t of tabs) {
    t.addEventListener("click", () => selectTab(t.id));
    t.addEventListener("keydown", (e) => {
      if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
      const i = tabs.indexOf(t), n = tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
      selectTab(n.id); n.focus(); e.preventDefault();
    });
  }

  async function afterCreate(post) {
    toast(`Despacho ${seq(post.id)} clasificado: ${PRIO_LABEL[post.risk_level]} · ${CAT_LABEL[post.category]}.`);
    clearFilters();
    showView("queue");
    await loadPosts({ select: post.id });
    select(post.id, { focus: true });
  }

  // ------------------------------------------------------------ ingreso: texto
  const textArea = $("post-text");
  textArea.addEventListener("input", () => {
    const n = textArea.value.length;
    $("text-count").textContent = `${n} / ${MAX_TEXT}`;
    $("text-count").classList.toggle("near", n > MAX_TEXT * 0.9);
    if (textArea.hasAttribute("aria-invalid")) fieldError("post-text", "");
  });
  for (const id of ["ext-id", "author"]) $(id).addEventListener("input", () => fieldError(id, ""));
  textArea.addEventListener("keydown", (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) $("panel-text").requestSubmit(); });

  $("panel-text").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const extId = $("ext-id").value.trim(), text = textArea.value.trim(), author = $("author").value.trim();
    const checks = [
      ["ext-id", ID_RX.test(extId), "Usa de 3 a 64 letras, números, guiones o guiones bajos, sin espacios."],
      ["author", !author || HANDLE_RX.test(author), "Solo letras, números, punto y guion bajo (máx. 30)."],
      ["post-text", text.length >= 3, "Escribe al menos 3 caracteres."],
    ];
    for (const [id, ok, msg] of checks) fieldError(id, ok ? "" : msg);
    const bad = checks.find((c) => !c[1]);
    formMsg("text-msg");
    if (bad) { $(bad[0]).focus(); return; }
    const btn = $("send-text"); busy(btn, true);
    try {
      const res = await api("/posts", { method: "POST", json: { external_id: extId, text, author_handle: author || null } });
      const data = await readJson(res);
      if (!res.ok) throw new Error(errText(data));
      $("ext-id").value = ""; $("author").value = ""; textArea.value = ""; textArea.dispatchEvent(new Event("input"));
      await afterCreate(data);
    } catch (e) { if (e.message !== "401") formMsg("text-msg", e.message); } finally { busy(btn, false); }
  });

  // ------------------------------------------------------------ ingreso: captura
  let previewUrl = null;
  function setFile(f) {
    if (!f) return;
    if (!["image/png", "image/jpeg", "image/webp"].includes(f.type)) { formMsg("image-msg", "Formato no soportado. Usa PNG, JPG o WEBP."); return; }
    if (f.size > 5 * 1024 * 1024) { formMsg("image-msg", "La imagen supera los 5 MB. Recórtala o comprímela."); return; }
    formMsg("image-msg");
    S.file = f;
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    previewUrl = URL.createObjectURL(f);
    const img = $("preview") || el("img", { attrs: { id: "preview", alt: "Vista previa de la captura" } });
    img.src = previewUrl; $("drop").append(img);
    $("hint").hidden = true; $("send-image").disabled = false;
  }
  function resetImage() {
    S.file = null; $("file").value = "";
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    previewUrl = null; $("preview")?.remove();
    $("hint").hidden = false; $("send-image").disabled = true;
  }
  function wireDrop(zone, onFile) {
    zone.addEventListener("dragover", (e) => { e.preventDefault(); zone.classList.add("over"); });
    zone.addEventListener("dragleave", () => zone.classList.remove("over"));
    zone.addEventListener("drop", (e) => { e.preventDefault(); zone.classList.remove("over"); onFile(e.dataTransfer.files[0]); });
  }
  $("file").addEventListener("change", () => setFile($("file").files[0]));
  wireDrop($("drop"), setFile);

  $("panel-image").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    if (!S.file) return;
    const btn = $("send-image"); busy(btn, true);
    try {
      const form = new FormData(); form.append("image", S.file);
      const res = await api("/posts/image", { method: "POST", body: form });
      const data = await readJson(res);
      if (!res.ok) throw new Error(errText(data));
      resetImage();
      await afterCreate(data);
    } catch (e) { if (e.message !== "401") formMsg("image-msg", e.message); } finally { busy(btn, false); btn.disabled = !S.file; }
  });

  // ------------------------------------------------------------ ingreso: lote JSON
  function normalize(item) {
    if (!item || typeof item !== "object") return null;
    const external_id = String(item.external_id ?? item.id ?? "").trim();
    const text = String(item.text ?? item.caption ?? "").trim();
    let author = item.author_handle ?? item.username ?? null;
    author = author && HANDLE_RX.test(String(author)) ? String(author) : null;
    if (!ID_RX.test(external_id) || text.length < 3 || text.length > MAX_TEXT) return null;
    return { external_id, text, author_handle: author };
  }
  async function setBatch(f) {
    if (!f) return;
    $("batch-results").hidden = true; $("batch-results").replaceChildren();
    const summary = $("batch-summary"); summary.replaceChildren();
    S.batch = null; $("send-batch").disabled = true; formMsg("batch-msg");
    try {
      if (f.size > 2 * 1024 * 1024) throw new Error("El archivo supera los 2 MB.");
      const raw = JSON.parse(await f.text());
      const items = Array.isArray(raw) ? raw : Array.isArray(raw?.posts) ? raw.posts : null;
      if (!items) throw new Error("El JSON debe ser una lista de publicaciones o un objeto con la clave \"posts\".");
      const ok = items.map(normalize).filter(Boolean);
      const ids = new Set(); const unique = ok.filter((p) => !ids.has(p.external_id) && ids.add(p.external_id));
      const dropped = items.length - unique.length;
      $("batch-name").textContent = f.name; $("batch-name").hidden = false; $("batch-hint").hidden = true;
      summary.append(document.createTextNode(`${unique.length} publicaciones listas para clasificar`));
      if (dropped) summary.append(document.createTextNode(" · "), el("span", { cls: "warn", text: `${dropped} descartadas por formato inválido o duplicado` }));
      if (unique.length > 100) summary.append(document.createTextNode(` · se enviarán en ${Math.ceil(unique.length / 100)} partes`));
      if (unique.length) { S.batch = unique; $("send-batch").disabled = false; }
    } catch (e) {
      $("batch-name").hidden = true; $("batch-hint").hidden = false; $("batch-file").value = "";
      summary.append(el("span", { cls: "warn", text: e instanceof SyntaxError ? "El archivo no es un JSON válido." : e.message }));
    }
  }
  $("batch-file").addEventListener("change", () => setBatch($("batch-file").files[0]));
  wireDrop($("batch-drop"), setBatch);

  $("panel-batch").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    if (!S.batch) return;
    const btn = $("send-batch"); busy(btn, true);
    const out = $("batch-results"); out.replaceChildren();
    let created = 0, dup = 0; formMsg("batch-msg");
    try {
      for (let i = 0; i < S.batch.length; i += 100) {
        const res = await api("/posts/batch", { method: "POST", json: { posts: S.batch.slice(i, i + 100) } });
        const data = await readJson(res);
        if (!res.ok) throw new Error(errText(data));
        created += data.creadas; dup += data.duplicadas;
        for (const r of data.resultados) {
          const isNew = r.estado === "creada";
          out.append(el("li", {},
            el("span", { cls: "bid", text: r.external_id }),
            el("span", { text: isNew ? CAT_LABEL[r.category] || r.category : "" }),
            el("span", { cls: isNew ? "st-new" : "st-dup", text: isNew ? seq(r.id) + " creado" : "Duplicada" })));
        }
      }
      out.hidden = false;
      $("batch-summary").textContent = `Lote procesado: ${created} creadas · ${dup} duplicadas omitidas.`;
      toast(`Lote clasificado: ${created} despachos nuevos.`);
      S.batch = null; $("batch-file").value = ""; $("batch-name").hidden = true; $("batch-hint").hidden = false;
      loadPosts();
    } catch (e) { if (e.message !== "401") formMsg("batch-msg", e.message); if (out.children.length) out.hidden = false; }
    finally { busy(btn, false); btn.disabled = !S.batch; }
  });

  // ------------------------------------------------------------ auditoría
  async function loadAudit() {
    try {
      const res = await api("/audit?limit=100");
      const data = await readJson(res);
      if (!res.ok) throw new Error(errText(data));
      S.audit = data; renderAudit();
    } catch (e) { report(e); }
  }
  const GENESIS = "0".repeat(64);
  const catName = (c) => CAT_LABEL[c] || c;
  function auditDetail(d) {
    let m;
    if (!d) return "—";
    if ((m = /^(\w+) -> (\w+)$/.exec(d))) return `${catName(m[1])} → ${catName(m[2])}`;
    if ((m = /^valida=(True|False)$/.exec(d))) return m[1] === "True" ? "Cadena válida" : "Cadena alterada";
    if ((m = /^creadas=(\d+) duplicadas=(\d+)$/.exec(d))) return `${m[1]} creadas · ${m[2]} duplicadas`;
    if ((m = /^categoria=(\w+) motor=(\w+)$/.exec(d))) return `${catName(m[1])} · motor ${ENGINE_LABEL[m[2]] || m[2]}`;
    if ((m = /^categoria=(\w+)$/.exec(d))) return catName(m[1]);
    if ((m = /^rol=(\w+)$/.exec(d))) return `Rol ${m[1]}`;
    if ((m = /^filas=(\d+)$/.exec(d))) return `${m[1]} filas`;
    return d;
  }
  function openDispatch(id) {
    clearFilters(); showView("queue");
    if (S.posts.some((p) => p.id === id)) select(id, { focus: true });
    else loadPosts({ select: id });
  }
  function renderAudit() {
    const body = $("audit-rows"); body.replaceChildren();
    S.audit.forEach((r, i) => {
      const older = S.audit[i + 1];
      const linked = older ? r.prev_hash === older.hash : r.id === 1 ? r.prev_hash === GENESIS : null;
      const link = el("span", { cls: "link " + (linked === true ? "link-ok" : linked === false ? "link-bad" : ""),
        attrs: { title: `anterior ${r.prev_hash}\nactual ${r.hash}` } });
      if (linked !== null) link.append(icon(linked ? "audit" : "alert"));
      link.append(el("span", { text: r.prev_hash.slice(0, 6) }), document.createTextNode("→"), el("span", { cls: "h", text: r.hash.slice(0, 6) }));
      const fail = /FAIL|LOCKED|ERROR|DUPLICATE/.test(r.action);
      body.append(el("tr", {},
        el("td", { cls: "a-id", text: seq(r.id) }),
        el("td", { cls: "a-ts", text: stamp(r.ts) }),
        el("td", { cls: "a-actor", text: r.actor }),
        el("td", {}, el("span", { cls: fail ? "a-action fail" : "a-action", text: r.action })),
        el("td", { cls: "a-target" }, auditTarget(r)),
        el("td", { cls: "a-detail", text: auditDetail(r.detail), attrs: { title: r.detail || "" } }),
        el("td", { cls: "a-ip", text: r.ip || "—" }),
        el("td", {}, link)));
    });
    if (!S.audit.length) body.append(el("tr", {}, el("td", { text: "Sin eventos registrados.", attrs: { colspan: "8" } })));
  }
  function auditTarget(r) {
    if (r.action === "POST_REVIEWED" && /^\d+$/.test(r.target)) {
      const b = el("button", { cls: "target-link", text: seq(r.target), attrs: { type: "button", title: "Abrir despacho en la cola" } });
      b.addEventListener("click", () => openDispatch(Number(r.target)));
      return b;
    }
    return document.createTextNode(r.target || "—");
  }
  $("audit-refresh").addEventListener("click", loadAudit);

  $("verify-audit").addEventListener("click", async (e) => {
    const btn = e.currentTarget; busy(btn, true);
    const proof = $("proof"), text = $("proof-text");
    try {
      const res = await api("/audit/verify"); const d = await readJson(res);
      if (!res.ok) throw new Error(errText(d));
      await loadAudit();
      text.replaceChildren();
      if (d.valid) {
        proof.dataset.state = "ok";
        text.append(el("strong", { text: "Cadena íntegra." }),
          document.createTextNode(` ${d.entries} eventos recalculados desde el génesis · último hash `),
          el("span", { cls: "mono", text: shortHash(S.audit[0]?.hash) }),
          document.createTextNode(` · ${timeFmt.format(new Date())}`));
      } else {
        proof.dataset.state = "bad";
        text.append(el("strong", { text: "Cadena alterada." }),
          document.createTextNode(` Primer registro inválido: `), el("span", { cls: "mono", text: seq(d.first_invalid_id) }),
          document.createTextNode(`. ${d.entries} eventos anteriores son válidos.`));
      }
    } catch (err) { report(err); } finally { busy(btn, false); }
  });

  // ------------------------------------------------------------ teclado
  document.addEventListener("keydown", (e) => {
    if (S.token && (e.ctrlKey || e.metaKey) && e.key === "Enter" && S.view === "queue" && canWrite() && !$("dispatch").hidden) {
      e.preventDefault(); $("review-form").requestSubmit(); return;
    }
    if (!S.token || e.metaKey || e.ctrlKey || e.altKey) return;
    const typing = e.target.closest("input, textarea, select");
    if (e.key === "Escape") {
      if (typing) { e.target.blur(); return; }
      if (S.view === "queue" && !$("dispatch").hidden) closeDispatch();
      return;
    }
    if (typing || e.target.closest("[role='tab']")) return;
    const k = e.key.toLowerCase();
    if (k === "/") { e.preventDefault(); showView("queue"); $("f-search").focus(); }
    else if (k === "r") { e.preventDefault(); S.view === "audit" ? loadAudit() : loadPosts(); }
    else if (k === "n" && canWrite()) { e.preventDefault(); $("new-dispatch").click(); }
    else if (S.view === "queue" && (k === "j" || e.key === "ArrowDown")) { e.preventDefault(); move(1); }
    else if (S.view === "queue" && (k === "k" || e.key === "ArrowUp")) { e.preventDefault(); move(-1); }
  });
})();
