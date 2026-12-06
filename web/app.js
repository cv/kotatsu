import { marked } from "marked";
import { el, PanZoom, niceLength, polyD } from "./viewer2d.js";
import { heat, GRADIENT } from "./heat.js";

const $ = (s) => document.querySelector(s);
const state = { data: null, tab: "overview", futon: null, fsize: null, fpz: null, doc: "PLAN.md", v3d: null, part: null, ppz: null, sheet: null, spz: null, tables: null };

// ---------- tabs ----------
function showTab(tab, { focus = true } = {}) {
  if (!document.getElementById("tab-" + tab)) tab = "overview";    // unknown or old link: go home
  state.tab = tab;
  document.querySelectorAll(".tab").forEach((s) => s.classList.toggle("active", s.id === "tab-" + tab));
  document.querySelectorAll("nav a").forEach((a) => a.classList.toggle("active", a.dataset.tab === tab));
  if (tab === "3d") ensure3d();
  if (tab === "sheets" && state.spz && !state.spzFitted) { state.spzFitted = true; requestAnimationFrame(() => state.spz.fit(state.spz.home)); }
  if (tab === "futon" && state.fpz && !state.fpzFitted) { state.fpzFitted = true; requestAnimationFrame(() => state.fpz.fit(state.fpz.home)); }
  if (tab === "frame" && state.ppz && !state.ppzFitted) { state.ppzFitted = true; requestAnimationFrame(() => state.ppz.fit(state.ppz.home)); }
  // The page itself doesn't scroll (each tab scrolls inside a fixed-height box), so focus the tab's
  // scroll box: then Space, Page Down and the arrow keys scroll it without a click first.
  const box = tab === "docs" ? $("#doc") : document.querySelector(`#tab-${tab}.story-tab`);
  if (focus && box) { box.tabIndex = -1; box.focus({ preventScroll: true }); }
}
addEventListener("hashchange", () => showTab(location.hash.slice(1) || "overview"));

// ---------- story pages (Home, Design, Build, Make your own: the README, split up by kotatsu/site.py) ----------
function renderStory(d) {
  const pages = d.pages || [], nav = $("#story-nav"), main = $("main");
  nav.replaceChildren();
  document.querySelectorAll("section.story-tab").forEach((s) => s.remove());
  const before = main.firstElementChild;            // the story tabs go in front of the tool tabs
  pages.forEach((p, i) => {
    const a = document.createElement("a");
    a.href = "#" + p.id; a.dataset.tab = p.id; a.textContent = p.title;
    nav.appendChild(a);
    const sec = document.createElement("section");
    sec.id = "tab-" + p.id; sec.className = "tab story-tab";
    const art = document.createElement("article");
    art.className = "card wide story";
    art.innerHTML = marked.parse(p.md);
    const next = pages[i + 1];
    if (next) {                                     // read on, from the top of the next page
      const n = document.createElement("p"), link = document.createElement("a");
      n.className = "next"; link.href = "#" + next.id; link.textContent = `Next: ${next.title} →`;
      link.onclick = () => requestAnimationFrame(() => { $(`#tab-${next.id}`).scrollTop = 0; });
      n.appendChild(link); art.appendChild(n);
    }
    sec.appendChild(art);
    main.insertBefore(sec, before);
  });
  if (state.data) showTab(state.tab, { focus: false });   // live reload: keep the open tab open
}

// ---------- futon & rug ----------
const FIT = { ideal: ["right size", "ok"], generous: ["roomy", ""], small: ["small for this top", "warn"] };
const sizeTxt = (mm) => { const c = Math.round(mm / 10); return `${c} × ${c} cm`; };
// a centred square, side `s`
const square = (svg, s, cls, rx = 0) => el("rect", { x: -s / 2, y: -s / 2, width: s, height: s, rx, class: cls }, svg);
const cad = (n) => "$" + n.toLocaleString("en-CA");

function renderFutonList(d) {
  const R = d.room, F = R.futons;
  const list = $("#futon-list"); list.replaceChildren();
  const head = document.createElement("div"); head.className = "stats";
  head.innerHTML = `${F.items.length} futons · checked ${F.checked} · ¥→CAD ${F.jpy_cad} · US$→CAD ${F.usd_cad} · totals exclude duty/GST/PST`;
  list.appendChild(head);
  const items = [...F.items].sort((x, y) => (x.fit === "ideal" ? 0 : x.fit === "generous" ? 1 : 2) - (y.fit === "ideal" ? 0 : y.fit === "generous" ? 1 : 2) || /SOLD/.test(x.status) - /SOLD/.test(y.status) || x.total_cad - y.total_cad);
  for (const f of items) {
    const div = document.createElement("div");
    div.className = "opt futon" + (f.url === state.futon ? " active" : "");
    const [fitTxt, fitCls] = FIT[f.fit] || [f.fit, ""];
    const sold = /SOLD/.test(f.status);
    const price = f.currency === "JPY" ? `¥${f.price.toLocaleString()}${f.ship ? ` + ¥${f.ship.toLocaleString()} ship` : ""} ≈ <b>${cad(f.total_cad)}</b>` : f.currency === "USD" ? `US${f.price} ≈ <b>${cad(f.total_cad)}</b> + shipping` : `<b>${cad(f.price)}</b> CAD${f.ship ? ` + ${cad(f.ship)}` : " (free shipping)"}`;
    div.innerHTML = `<img class="fimg" src="${f.img}" alt="" loading="lazy" referrerpolicy="no-referrer">
      <div class="name">${sizeTxt(f.size_cm * 10)} <span class="badge ${fitCls}">${fitTxt}</span>${sold ? '<span class="badge warn">sold out</span>' : ""}</div>
      <div class="label">${f.name}</div>
      <div class="stats">${price}<br>${f.store}${f.rating ? " · " + f.rating : ""}<br>${f.status}<br><i>${f.notes}</i><br>
      floor footprint ≈ ${sizeTxt(f.footprint_d)} · rug ring ≈ ${Math.round(f.rug_ring / 10)} cm · <a href="${f.url}" target="_blank" rel="noopener">open store ↗</a></div>`;
    div.onclick = (e) => { if (e.target.tagName === "A") return; state.futon = f.url; state.fsize = f.size_cm * 10; renderFutonList(d); renderFutonPlan(d); };
    list.appendChild(div);
  }
}

// the futon's floor footprint for a size the page offers (kotatsu/room.py footprint_d computes them all)
function footprint(R, fd) {
  const s = R.plan_sizes.find(([x]) => x === fd) || R.futons.items.map((f) => [f.size_cm * 10, f.footprint_d]).find(([x]) => x === fd);
  return s ? s[1] : R.footprint_d;
}

function renderFutonPlan(d, refit = false) {
  const R = d.room, fd = state.fsize || R.spread_d, fp = footprint(R, fd);   // default: the quilt as it drapes
  $("#futon-btns").replaceChildren(btnGroup(R.plan_sizes.map(([x]) => [x, `${x / 10} cm`]), fd, (x) => { state.fsize = x; state.futon = null; renderFutonList(d); renderFutonPlan(d); }));
  $("#futon-summary").textContent = `futon ${sizeTxt(fd)} → floor ≈ ${sizeTxt(fp)} · rug showing ≈ ${Math.round((R.rug_d - fp * Math.SQRT2) / 20)}–${Math.round((R.rug_d - fp) / 20)} cm · top ${sizeTxt(R.top_d)}`;
  const host = $("#fviewer");
  let svg = host.querySelector("svg");
  const r0 = R.rug_d / 2 + 80, home = { x: -r0, y: -r0, w: 2 * r0, h: 2 * r0 };
  if (!svg) {
    svg = el("svg", { preserveAspectRatio: "xMidYMid meet" }, host);
    const bar = document.createElement("div"); bar.className = "scalebar"; host.appendChild(bar);
    state.fpz = new PanZoom(svg, home, (pz) => { const k = pz.scale(), L = niceLength(120 / k); bar.innerHTML = `<div style="width:${L * k}px"></div>${L} mm`; });
    refit = true;
  }
  state.fpz.home = home;
  svg.replaceChildren();
  el("circle", { r: R.rug_d / 2, class: "rug" }, svg);
  el("circle", { r: R.rug_d / 2 - 60, class: "rug-border" }, svg);
  square(svg, fp, "futon-floor", 60);
  square(svg, fd, "futon-flat", 60);
  if ($("#chk-fzab").checked) {
    for (const s of R.seats_plan) {             // the floor seating, placed in Python (room.seats)
      const [x, y] = s.center, [w, d] = s.size;
      el("rect", { x: x - w / 2, y: y - d / 2, width: w, height: d, rx: 40, class: "zabuton" }, svg);
    }
  }
  el("path", { d: "M" + R.top_outline.map((q) => q.join(" ")).join("L") + "Z", class: "top-disc" }, svg);
  for (const ring of R.frame_plan)            // the deck and the legs under the top, a dashed ghost (room.frame_plan)
    el("path", { d: "M" + ring.map((q) => q.join(" ")).join("L") + "Z", class: "frame-ghost" }, svg);
  if (R.knees) {                              // owner's cross-legged knee zone at each side
    const K = R.knees, y0 = R.top_d / 2 - K.reach;
    for (const ang of [0, 90, 180, 270]) {
      const g = el("g", { transform: `rotate(${ang})` }, svg);
      el("rect", { x: -K.knee_w / 2, y: y0, width: K.knee_w, height: K.reach + 260, class: "knee-zone" }, g);
    }
    const t = el("text", { x: 0, y: y0 + 60, class: "plan-label knee-label" }, svg);
    t.textContent = `knees 30″ × 12.5″: up to ${Math.round(K.reach)} mm under the edge`;
  }
  const lab = (txt, y) => { const t = el("text", { x: 0, y, class: "plan-label" }, svg); t.textContent = txt; };
  lab(`rug Ø ${R.rug_d / 10} cm`, -R.rug_d / 2 + 40);
  lab(`futon on the floor ≈ ${sizeTxt(Math.round(fp / 10) * 10)}`, -fp / 2 + 45);
  lab(`top ${sizeTxt(R.top_d)}`, 15);
  if (refit || !state.fpzFitted) requestAnimationFrame(() => requestAnimationFrame(() => state.fpz.fit(home)));
}

// ---------- frame parts ----------
const partFlip = (p) => p.bounds[3];            // svg y = top - v
function partSvg(p, pad = 8) {
  const [x0, y0, x1, y1] = p.bounds;
  const svg = el("svg", { viewBox: `${x0 - pad} ${-pad} ${x1 - x0 + 2 * pad} ${y1 - y0 + 2 * pad}` });
  el("path", { d: polyD(p.shape, partFlip(p)), class: "part board0" }, svg);
  return svg;
}

function renderPartList(d) {
  const F = d.table.frame;
  if (!F.parts.some((p) => p.name === state.part)) state.part = F.parts[0].name;
  const list = $("#part-list"); list.replaceChildren();
  const head = document.createElement("div"); head.className = "stats";
  head.textContent = `${F.parts.reduce((n, p) => n + p.qty, 0)} pieces · frame ≈ ${F.total_kg} kg`;
  list.appendChild(head);
  for (const p of F.parts) {
    const div = document.createElement("div");
    div.className = "opt" + (p.name === state.part ? " active" : "");
    div.innerHTML = `<div class="name">${p.name} <span class="badge">×${p.qty}</span>${p.spares ? `<span class="badge warn">incl. ${p.spares} spare</span>` : ""}</div>`;
    const th = document.createElement("div"); th.className = "thumb"; th.appendChild(partSvg(p)); div.appendChild(th);
    const st = document.createElement("div"); st.className = "stats";
    st.textContent = `${p.size[0]} × ${p.size[1]} mm · ${p.kg} kg each · cut ${p.cut_m} m`;
    div.appendChild(st);
    div.onclick = () => { state.part = p.name; renderPartList(d); renderPartViewer(d, true); };
    list.appendChild(div);
  }
}

function renderPartViewer(d, refit = false) {
  const p = d.table.frame.parts.find((x) => x.name === state.part);
  const host = $("#pviewer");
  let svg = host.querySelector("svg");
  const [x0, y0, x1, y1] = p.bounds, top = partFlip(p);
  const home = { x: x0 - 30, y: -30, w: x1 - x0 + 60, h: y1 - y0 + 60 };
  if (!svg) {
    svg = el("svg", { preserveAspectRatio: "xMidYMid meet" }, host);
    const bar = document.createElement("div"); bar.className = "scalebar"; host.appendChild(bar);
    state.ppz = new PanZoom(svg, home, (pz) => {
      const k = pz.scale(), L = niceLength(120 / k);
      bar.innerHTML = `<div style="width:${L * k}px"></div>${L} mm`;
    });
    svg.addEventListener("pointermove", (e) => {
      const q = state.ppz.toSvg(e.clientX, e.clientY), cur = state.data.table.frame.parts.find((x) => x.name === state.part);
      $("#preadout").textContent = `u ${q.x.toFixed(1)}  v ${(partFlip(cur) - q.y).toFixed(1)} mm`;
    });
    refit = true;
  }
  state.ppz.home = home;
  svg.replaceChildren();
  if ($("#chk-pgrid").checked) {
    const g = el("g", { class: "grid" }, svg);
    for (let u = Math.floor(x0 / 50) * 50; u <= x1; u += 50) el("line", { x1: u, y1: -10, x2: u, y2: y1 - y0 + 10 }, g);
    for (let v = Math.floor(y0 / 50) * 50; v <= y1; v += 50) el("line", { x1: x0 - 10, y1: top - v, x2: x1 + 10, y2: top - v }, g);
  }
  el("path", { d: polyD(p.shape, top), class: "part board0" }, svg);
  partFea(p, svg, top);
  if (refit) requestAnimationFrame(() => state.ppz.fit(home));
}

// FEA heat map on the part (kotatsu/fea_view.py computes it; this only draws). One path per colour band:
// each triangle takes the mean of its corners' share of strength, so it stays crisp at any zoom.
async function partFea(p, svg, top) {
  const sel = $("#sel-pfea"), leg = $("#pfea-legend");
  if (!state.data?.fea) { sel.parentElement.hidden = true; return; }
  if (!state.fea && state.wantFea) {
    const q = state.data.fea.key ? `?v=${state.data.fea.key}` : "";
    state.fea = await (state.v3d?.feaLoad?.() ?? fetch(`fea.json${q}`).then((r) => r.json()));
  }
  const cases = (state.fea?.cases || []).filter((c) => c.part === p.name);
  const want = sel.value;
  const opt = (value, text) => { const o = document.createElement("option"); o.value = value; o.textContent = text; sel.appendChild(o); };
  sel.replaceChildren();
  opt("", state.fea ? (cases.length ? "off" : "no case for this part") : "off");
  for (const c of cases) opt(c.label, c.label.replace(/^[^:]*: /, ""));
  if (!state.fea) opt("__load", "load the FEA cases…");
  sel.value = cases.some((c) => c.label === want) ? want : "";
  sel.onchange = () => { if (sel.value === "__load") { state.wantFea = true; sel.value = ""; } renderPartViewer(state.data); };
  const c = cases.find((x) => x.label === sel.value);
  leg.innerHTML = "";
  if (!c) return;
  const me = state.fea.meshes[c.mesh], xy = me.xy, tri = me.tri;
  const data = c.senses ? c.senses[c.on?.[0]?.sense ?? 0] : c;          // leg cases: a plate as placed
  const bands = new Map();
  for (let e = 0; e < tri.length / 3; e++) {
    const a = tri[3 * e], b = tri[3 * e + 1], d = tri[3 * e + 2];
    const loc = data.local[a] + data.local[b] + data.local[d] >= 2;
    const u = (data.util[a] + data.util[b] + data.util[d]) / 3;
    const key = loc ? "local" : Math.min(30, Math.round(u / 0.05));
    const pt = (i) => `${xy[2 * i].toFixed(1)},${(top - xy[2 * i + 1]).toFixed(1)}`;
    bands.set(key, (bands.get(key) || "") + `M${pt(a)}L${pt(b)}L${pt(d)}Z`);
  }
  const g = el("g", { class: "fea" }, svg);
  for (const [k, d] of bands) {
    const rgb = k === "local" ? [0.59, 0.59, 0.59] : heat(k * 0.05);
    const col = `rgb(${rgb.map((x) => Math.round(x * 255)).join(",")})`;
    el("path", { d, fill: col, stroke: col, "stroke-width": 0.3, "vector-effect": "non-scaling-stroke" }, g);
  }
  el("path", { d: polyD(p.shape, top), class: "part", fill: "none" }, svg);   // the outline on top
  const extra = c.sag_mm != null ? `, sags ${c.sag_mm} mm` : c.sway_mm != null ? `, sways ${c.sway_mm} mm` : "";
  leg.innerHTML = `worst <b>${Math.round(c.worst * 100)} %</b>${extra}
    <span class="bar" style="background:${GRADIENT}"></span><span class="ticks">0 · 50 · 100 · 150 %</span>
    ${state.data.fea.stale ? '<b style="color:#b00">stale (make fea)</b>' : ""}`;
}

// ---------- cut sheets ----------
function btnGroup(items, current, onPick) {
  const span = document.createElement("span"); span.className = "btn-group";
  for (const [key, label] of items) {
    const b = document.createElement("button"); b.textContent = label;
    b.className = key === current ? "on" : ""; b.onclick = () => onPick(key);
    span.appendChild(b);
  }
  return span;
}

function renderSheets(d, refit = false) {
  const S = d.sheets, tablesKeys = Object.keys(S);
  if (!tablesKeys.includes(state.tables)) state.tables = tablesKeys[0];
  const opts = S[state.tables], names = Object.keys(opts);   // sorted by plywood, least first
  if (!names.includes(state.sheet)) state.sheet = names[0];
  $("#sheet-btns").replaceChildren(
    btnGroup(tablesKeys.map((k) => [k, k === "1" ? "1 set" : `${k} sets`]), state.tables, (k) => { state.tables = k; state.sheet = null; renderSheets(d, true); }),
    btnGroup(names.map((n) => [n, `${n} · ${opts[n].material_m2} m²`]), state.sheet, (n) => { state.sheet = n; renderSheets(d, true); }));
  const N = opts[state.sheet], k = +state.tables;
  $("#sheet-summary").textContent = `${N.sizes.join(" + ")} · ${N.material_m2} m²${k > 1 ? ` (${(N.material_m2 / k).toFixed(2)} m² per set)` : ""} · parts use ${Math.round(N.util * 100)}% · gap ${N.gap} mm`;
  const host = $("#sviewer");
  let svg = host.querySelector("svg");
  const offs = []; let y = 0;
  for (const sh of N.sheets) { offs.push(y); y += sh.h + 160; }
  const maxW = Math.max(...N.sheets.map((sh) => sh.w));
  const home = { x: -60, y: -120, w: maxW + 120, h: y + 60 };
  if (!svg) {
    svg = el("svg", { preserveAspectRatio: "xMidYMid meet" }, host);
    const bar = document.createElement("div"); bar.className = "scalebar"; host.appendChild(bar);
    state.spz = new PanZoom(svg, home, (pz) => {
      const kk = pz.scale(), L = niceLength(120 / kk);
      bar.innerHTML = `<div style="width:${L * kk}px"></div>${L} mm`;
    });
    svg.addEventListener("pointermove", (e) => {
      const q = state.spz.toSvg(e.clientX, e.clientY);
      $("#sreadout").textContent = `x ${q.x.toFixed(0)} mm`;
    });
    refit = true;
  }
  state.spz.home = home;
  svg.replaceChildren();
  N.sheets.forEach((sh, i) => {
    const g = el("g", { transform: `translate(0 ${offs[i]})` }, svg);
    el("rect", { x: 0, y: 0, width: sh.w, height: sh.h, class: "sheet" }, g);
    el("rect", { x: N.margin, y: N.margin, width: sh.w - 2 * N.margin, height: sh.h - 2 * N.margin, class: "sheet-margin" }, g);
    const lab = el("text", { x: 0, y: -24, class: "sheet-label" }, g);
    lab.textContent = `sheet ${i + 1} of ${N.count} · ${N.sizes[i].replace("in", '"').replace("x", "×")}`;
    for (const p of sh.parts) {
      const path = el("path", { d: polyD(p.shape, sh.h), class: `part grp-${p.group}` }, g);
      const t = el("title", {}, path); t.textContent = `${p.name} (rotated ${p.angle}°)`;
      const xs = p.shape.ext.map((q) => q[0]), ys = p.shape.ext.map((q) => q[1]);
      const w = Math.max(...xs) - Math.min(...xs), h = Math.max(...ys) - Math.min(...ys);
      if (w > 200 && h > 100) {
        const tx = el("text", { x: Math.min(...xs) + 14, y: sh.h - Math.max(...ys) + 30, class: "part-label" }, g);
        tx.textContent = p.name;
      }
    }
  });
  if (refit) requestAnimationFrame(() => state.spz.fit(home));
}

// ---------- 3-D (lazy: only load three.js when the tab is opened) ----------
async function ensure3d() {
  if (state.v3d || !state.data) return;
  const { Viewer3D } = await import("./viewer3d.js");
  state.v3d = new Viewer3D($("#viewer3d"));
  state.v3d.setData(state.data);
}

// ---------- docs ----------
function docTitle(name, md) {
  const m = (md || "").match(/^#\s+(.+)$/m);
  return m ? m[1].trim() : name;
}

function renderDocs(d) {
  const names = Object.keys(d.docs);
  $("#doc-list").replaceChildren(...names.map((n) => {
    const a = document.createElement("a"); a.href = "#docs"; a.textContent = docTitle(n, d.docs[n]); a.title = n;
    a.className = n === state.doc ? "active" : ""; a.onclick = () => { state.doc = n; renderDocs(d); };
    return a;
  }));
  const elDoc = $("#doc");
  elDoc.innerHTML = marked.parse(d.docs[state.doc] || "");
  elDoc.querySelectorAll("a[href]").forEach((a) => {       // turn relative doc links into tab switches instead of 404s
    const href = a.getAttribute("href");
    if (!href || /^(https?:|#|mailto:)/.test(href)) return;
    const target = names.find((n) => n === href || n === "docs/" + href || n.endsWith("/" + href));
    if (target) a.onclick = (e) => { e.preventDefault(); state.doc = target; renderDocs(d); elDoc.scrollTop = 0; };
  });
}

// ---------- data + live reload ----------
function renderAll(d) {
  state.data = d;
  $("#meta").innerHTML = `<span class="dot"></span>built ${d.generated} · ${d.git}`;
  renderStory(d); renderDocs(d); renderFutonList(d); renderFutonPlan(d);
  renderPartList(d); renderPartViewer(d); renderSheets(d);
  state.v3d?.setData(d);
}

async function load() {
  const r = await fetch("data.json", { cache: "no-store" });
  return r.json();
}

async function poll() {
  try {
    const d = await load();
    if (d.generated !== state.data?.generated) renderAll(d);
    if (!d.dev) return;
  } catch { /* server restarting */ }
  setTimeout(poll, 1500);
}

// ---------- wiring ----------
$("#chk-pgrid").onchange = () => renderPartViewer(state.data);
$("#btn-pfit").onclick = () => state.ppz.fit(state.ppz.home);
$("#btn-ffit").onclick = () => state.fpz.fit(state.fpz.home);
$("#chk-fzab").onchange = () => renderFutonPlan(state.data);
$("#btn-sfit").onclick = () => state.spz.fit(state.spz.home);
addEventListener("keydown", (e) => {
  if (state.tab === "frame" && (e.key === "f" || e.key === "F")) state.ppz.fit(state.ppz.home);
});

window.kotatsu = state; // debug handle (console / screenshots)
renderAll(await load());
showTab(location.hash.slice(1) || "overview");
if (state.data?.dev) setTimeout(poll, 1500);
