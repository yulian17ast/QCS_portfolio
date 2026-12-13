/* Просмотр таблиц Excel и документов Word прямо на сайте (без Microsoft Office).
   Библиотеки лежат в assets/vendor и подгружаются только когда нужны. */
window.QCSView = (() => {
  "use strict";
  const loaded = {};
  const loadScript = (src) => loaded[src] || (loaded[src] = new Promise((ok, fail) => {
    const s = document.createElement("script");
    s.src = src; s.onload = ok; s.onerror = () => fail(new Error("Не загрузилась библиотека " + src));
    document.head.appendChild(s);
  }));
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const cache = {};

  async function readBook(url) {
    if (!cache[url]) {
      cache[url] = (async () => {
        await loadScript("assets/vendor/xlsx.full.min.js");
        const res = await fetch(url);
        if (!res.ok) throw new Error("Файл не найден");
        const buf = await res.arrayBuffer();
        return XLSX.read(buf, { cellFormula: true, cellStyles: false, cellDates: true });
      })();
    }
    return cache[url];
  }

  // реальная заполненная область листа (без пустых строк/столбцов по краям)
  function usedRange(ws) {
    if (!ws["!ref"]) return null;
    let r0 = Infinity, c0 = Infinity, r1 = -1, c1 = -1;
    for (const k of Object.keys(ws)) {
      if (k[0] === "!") continue;
      const cell = ws[k];
      if (cell.v === undefined && !cell.f) continue;
      const a = XLSX.utils.decode_cell(k);
      r0 = Math.min(r0, a.r); c0 = Math.min(c0, a.c); r1 = Math.max(r1, a.r); c1 = Math.max(c1, a.c);
    }
    if (r1 < 0) return null;
    return { s: { r: r0, c: c0 }, e: { r: Math.min(r1, r0 + 300), c: Math.min(c1, c0 + 40) } };
  }

  function cellText(cell, showFormulas) {
    if (!cell) return "";
    if (showFormulas && cell.f) return "=" + cell.f;
    if (cell.w !== undefined) return cell.w;
    if (cell.v instanceof Date) return cell.v.toLocaleDateString("ru-RU");
    return cell.v ?? "";
  }

  function tableHtml(ws, showFormulas, opts = {}) {
    const rg = usedRange(ws);
    if (!rg) return `<p class="hint">Лист пустой.</p>`;
    const merges = ws["!merges"] || [];
    const skip = new Set(), span = {};
    for (const m of merges) {
      span[m.s.r + ":" + m.s.c] = { rs: m.e.r - m.s.r + 1, cs: m.e.c - m.s.c + 1 };
      for (let r = m.s.r; r <= m.e.r; r++) for (let c = m.s.c; c <= m.e.c; c++) if (r !== m.s.r || c !== m.s.c) skip.add(r + ":" + c);
    }
    const maxR = opts.rows ? Math.min(rg.e.r, rg.s.r + opts.rows - 1) : rg.e.r;
    const maxC = opts.cols ? Math.min(rg.e.c, rg.s.c + opts.cols - 1) : rg.e.c;
    let h = `<table class="xl${opts.mini ? " mini" : ""}">`;
    if (!opts.mini) {
      h += "<thead><tr><th class='corner'></th>";
      for (let c = rg.s.c; c <= maxC; c++) h += `<th>${XLSX.utils.encode_col(c)}</th>`;
      h += "</tr></thead>";
    }
    h += "<tbody>";
    for (let r = rg.s.r; r <= maxR; r++) {
      h += "<tr>" + (opts.mini ? "" : `<th>${r + 1}</th>`);
      for (let c = rg.s.c; c <= maxC; c++) {
        const key = r + ":" + c;
        if (skip.has(key)) continue;
        const cell = ws[XLSX.utils.encode_cell({ r, c })];
        const sp = span[key];
        const cls = [];
        if (cell && cell.t === "n" && !(showFormulas && cell.f)) cls.push("num");
        if (cell && cell.f) cls.push("f");
        if (cell && cell.t === "e") cls.push("err");
        const title = cell && cell.f && !opts.mini ? ` title="=${esc(cell.f)}"` : "";
        h += `<td${cls.length ? ` class="${cls.join(" ")}"` : ""}${sp ? ` rowspan="${sp.rs}" colspan="${sp.cs}"` : ""}${title}>${esc(cellText(cell, showFormulas))}</td>`;
      }
      h += "</tr>";
    }
    return h + "</tbody></table>";
  }

  async function showSheet(box, url) {
    box.innerHTML = `<p class="hint">Открываю таблицу…</p>`;
    let wb;
    try { wb = await readBook(url); } catch (e) { box.innerHTML = `<p class="hint">${esc(e.message)}. Нажмите «Скачать».</p>`; return; }
    let cur = 0, formulas = false;
    const hasFormulas = wb.SheetNames.some((n) => Object.keys(wb.Sheets[n]).some((k) => k[0] !== "!" && wb.Sheets[n][k].f));
    const draw = () => {
      box.innerHTML = `
        <div class="xl-bar">
          <div class="xl-tabs">${wb.SheetNames.map((n, i) => `<button class="xl-tab${i === cur ? " on" : ""}" data-i="${i}">${esc(n)}</button>`).join("")}</div>
          ${hasFormulas ? `<label class="xl-toggle"><input type="checkbox" ${formulas ? "checked" : ""}> Показать формулы</label>` : ""}
        </div>
        <div class="xl-wrap">${tableHtml(wb.Sheets[wb.SheetNames[cur]], formulas)}</div>
        ${hasFormulas ? `<p class="hint">Ячейки с формулами выделены зелёным. Наведите на ячейку, чтобы увидеть формулу.</p>` : ""}`;
      box.querySelectorAll(".xl-tab").forEach((b) => b.addEventListener("click", () => { cur = +b.dataset.i; draw(); }));
      const t = box.querySelector(".xl-toggle input");
      if (t) t.addEventListener("change", () => { formulas = t.checked; draw(); });
    };
    draw();
  }

  async function thumbSheet(el, url) {
    try {
      const wb = await readBook(url);
      el.innerHTML = tableHtml(wb.Sheets[wb.SheetNames[0]], false, { mini: true, rows: 5, cols: 4 });
      el.classList.add("has-preview");
    } catch (e) { /* оставляем значок */ }
  }

  async function showDocx(box, url) {
    box.innerHTML = `<p class="hint">Открываю документ…</p>`;
    try {
      await loadScript("assets/vendor/mammoth.browser.min.js");
      const buf = await (await fetch(url)).arrayBuffer();
      const res = await mammoth.convertToHtml({ arrayBuffer: buf }, { convertImage: mammoth.images.dataUri });
      box.innerHTML = `<div class="docx">${res.value || "<p class='hint'>Документ пустой.</p>"}</div>`;
    } catch (e) {
      box.innerHTML = `<p class="hint">Не получилось открыть документ. Нажмите «Скачать».</p>`;
    }
  }

  return { showSheet, thumbSheet, showDocx };
})();
