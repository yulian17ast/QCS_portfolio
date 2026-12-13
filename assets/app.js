(() => {
  "use strict";

  const app = document.getElementById("app");
  const search = document.getElementById("search");
  let DATA = { classes: [] };
  const WORKS = {};
  // перезапуск анимации появления страницы
  const replay = () => { app.classList.remove("enter"); void app.offsetWidth; app.classList.add("enter"); };

  const ICONS = {
    scratch: "🐱", link: "🐱", slides: "📊", pdf: "📕", doc: "📄",
    image: "🖼️", video: "🎬", code: "💻", web: "🌐", file: "📁",
  };
  const LABELS = {
    scratch: "Scratch", link: "Scratch / ссылка", slides: "Презентация", pdf: "PDF",
    doc: "Документ", image: "Картинка", video: "Видео", code: "Программа",
    web: "Веб-страница", file: "Файл",
  };
  const COLORS = ["#2c5f8f", "#1fb3d1", "#e5232a", "#f5a800", "#22a06b", "#a35cf0", "#e86a2c", "#5b6b8c"];
  const SUBJECTS = {
    "информатика": "🖥️", "программирование": "💻", "ap computer science": "☕",
    "цифровая грамотность": "🤖", "основы программирования": "🧩",
    "вайб кодинг": "✨", "жетілдірілген бағдарламалау": "🚀",
  };
  const subjIcon = (s) => SUBJECTS[String(s).toLowerCase()] || "📘";
  const subjTag = (s) => `<span class="tag">${subjIcon(s)} ${esc(s)}</span>`;
  let classFilter = "";

  // ---------- helpers ----------
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const encPath = (p) => p.split("/").map(encodeURIComponent).join("/");
  const absUrl = (p) => new URL(encPath(p), location.href).href;
  const isLocal = () => ["localhost", "127.0.0.1", ""].includes(location.hostname) || location.protocol === "file:";
  const plural = (n, one, few, many) => {
    const m10 = n % 10, m100 = n % 100;
    const w = m10 === 1 && m100 !== 11 ? one : m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14) ? few : many;
    return `${n} ${w}`;
  };
  const fmtDate = (d) => {
    if (!d) return "";
    const [y, m, day] = d.split("-");
    return `${day}.${m}.${y}`;
  };
  const colorFor = (name) => {
    let h = 0;
    for (const ch of name) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
    return COLORS[h % COLORS.length];
  };
  const initials = (name) => name.split(/\s+/).filter(Boolean).slice(0, 2).map((w) => w[0]).join("").toUpperCase();
  const route = (...parts) => "#/" + parts.map(encodeURIComponent).join("/");
  const toast = (msg) => {
    const t = document.getElementById("toast");
    t.textContent = msg; t.hidden = false;
    clearTimeout(toast._t); toast._t = setTimeout(() => (t.hidden = true), 2200);
  };
  const lastDate = (works) => works.reduce((a, w) => (w.date > a ? w.date : a), "");

  // ---------- views ----------
  // карточка работы (у ученика и в образцах)
  let cardIndex = 0;
  const workCard = (w) => {
    WORKS[w.file] = w;
    const thumb = w.type === "image"
      ? `<div class="work-icon t-image" style="background:#fff url('${encPath(w.file)}') center/contain no-repeat"></div>`
      : `<div class="work-icon t-${w.type}"><span>${w.ext === "txt" ? "📝" : ICONS[w.type] || "📁"}</span></div>`;
    return `<button class="card work" data-f="${esc(w.file)}" style="--i:${cardIndex++}">
      ${thumb}
      <h3>${esc(w.title)}</h3>
      <div class="meta"><span class="tag">${w.ext === "txt" ? "Текст" : LABELS[w.type] || "Файл"}</span>${fmtDate(w.date)}</div>
    </button>`;
  };
  const bindWorks = () => app.querySelectorAll("button.work").forEach((b) =>
    b.addEventListener("click", () => openWork(WORKS[b.dataset.f])));
  const studentCount = (c) => c.students.length;
  const workCount = (c) => c.students.reduce((n, s) => n + s.works.length, 0);

  function viewHome() {
    if (!DATA.classes.length) {
      app.innerHTML = `<div class="empty">Пока нет классов. Добавьте папки в <b>works/</b> — см. инструкцию.</div>`;
      return;
    }
    cardIndex = 0;
    app.innerHTML = `
      <h1>Классы</h1>
      <p class="lead">Выберите класс: там темы, которые мы проходим сейчас, образцы заданий и работы учеников.</p>
      <div class="grid">
        ${DATA.classes.map((c) => `<a class="card class-card" href="${route(c.name)}" style="--i:${cardIndex++}">
            <div class="big">${esc(c.name)}</div>
            <div class="meta">${plural(studentCount(c), "ученик", "ученика", "учеников")} · ${plural(workCount(c), "работа", "работы", "работ")}</div>
            <div class="subjects">${(c.subjects || []).map((s) => subjTag(s.name)).join("")}</div>
          </a>`).join("")}
      </div>`;
  }

  function viewClass(cls) {
    cardIndex = 0;
    const subjects = cls.subjects || [];
    if (classFilter && !subjects.some((s) => s.name === classFilter)) classFilter = "";
    const shown = classFilter ? subjects.filter((s) => s.name === classFilter) : subjects;
    const students = classFilter ? cls.students.filter((s) => (s.subjects || []).includes(classFilter)) : cls.students;
    app.innerHTML = `
      <div class="crumbs"><a href="#/">Все классы</a> / ${esc(cls.name)}</div>
      <h1>${esc(cls.name)}</h1>
      ${cls.note ? `<p class="lead">${esc(cls.note)}</p>` : ""}
      ${subjects.length > 1 ? `<div class="chips">
        <button class="chip ${classFilter ? "" : "on"}" data-s="">Все предметы</button>
        ${subjects.map((s) => `<button class="chip ${classFilter === s.name ? "on" : ""}" data-s="${esc(s.name)}">${subjIcon(s.name)} ${esc(s.name)}</button>`).join("")}
      </div>` : ""}

      <h2 class="section-title">📚 Что проходим сейчас</h2>
      <div class="topics">
        ${shown.map((s) => `
          <section class="topic" style="--i:${cardIndex++}">
            <div class="topic-head"><span class="topic-icon">${subjIcon(s.name)}</span><h3>${esc(s.name)}</h3></div>
            ${s.note ? `<p class="topic-note">${esc(s.note)}</p>` : `<p class="topic-note muted">Описание темы скоро появится.</p>`}
            ${s.examples && s.examples.length ? `<div class="ex-label">Образец задания</div>
              <div class="works small">${s.examples.map(workCard).join("")}</div>` : ""}
          </section>`).join("")}
      </div>

      <h2 class="section-title">👩‍🎓 Ученики <span class="muted">· ${students.length}</span></h2>
      ${students.length ? `<div class="grid">
        ${students.map((s) => {
          const n = classFilter ? s.works.filter((w) => w.subject === classFilter).length : s.works.length;
          return `<a class="card" href="${route(cls.name, s.name)}" style="--i:${cardIndex++}">
            <div class="avatar" style="background:${colorFor(s.name)}">${esc(initials(s.name))}</div>
            <h3>${esc(s.name)}</h3>
            <div class="meta">${n ? plural(n, "работа", "работы", "работ") + " · " + fmtDate(lastDate(s.works)) : "Работ пока нет"}</div>
          </a>`;
        }).join("")}
      </div>` : `<div class="empty">Учеников пока нет.</div>`}`;
    app.querySelectorAll(".chip[data-s]").forEach((b) =>
      b.addEventListener("click", () => { classFilter = b.dataset.s; viewClass(cls); replay(); }));
    bindWorks();
  }

  function viewStudent(cls, st) {
    cardIndex = 0;
    const groups = {};
    st.works.forEach((w) => (groups[w.subject] = groups[w.subject] || []).push(w));
    const order = (cls.subjects || []).map((s) => s.name).filter((n) => (st.subjects || []).includes(n) || groups[n]);
    app.innerHTML = `
      <div class="crumbs"><a href="#/">Все классы</a> / <a href="${route(cls.name)}">${esc(cls.name)}</a> / ${esc(st.name)}</div>
      <div class="row">
        <div class="who">
          <div class="avatar big-avatar" style="background:${colorFor(st.name)}">${esc(initials(st.name))}</div>
          <div>
            <h1>${esc(st.name)}</h1>
            <div class="muted">${esc(cls.name)} · ${plural(st.works.length, "работа", "работы", "работ")}</div>
          </div>
        </div>
        <button class="btn ghost" id="copy-link">🔗 Ссылка для родителя</button>
      </div>
      ${order.map((subj) => {
        const ws = groups[subj] || [];
        const topic = (cls.subjects.find((s) => s.name === subj) || {}).note;
        return `<section class="subject-block">
          <h2>${subjIcon(subj)} ${esc(subj)} <span class="muted">· ${ws.length}</span></h2>
          ${topic ? `<p class="topic-line">${esc(topic)}</p>` : ""}
          ${st.notes && st.notes[subj] ? `<p class="lead teacher-note">💬 ${esc(st.notes[subj])}</p>` : ""}
          ${ws.length ? `<div class="works">${ws.map(workCard).join("")}</div>` : `<p class="muted soon">Работы скоро появятся.</p>`}
        </section>`;
      }).join("")}`;
    bindWorks();
    document.getElementById("copy-link").addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(location.href); toast("Ссылка скопирована — отправьте её родителю"); }
      catch { prompt("Скопируйте ссылку:", location.href); }
    });
  }

  function viewSearch(q) {
    cardIndex = 0;
    const ql = q.toLowerCase();
    const hits = [];
    DATA.classes.forEach((c) => c.students.forEach((s) => {
      if (s.name.toLowerCase().includes(ql)) hits.push([c, s]);
    }));
    app.innerHTML = `
      <div class="crumbs"><a href="#/">Все классы</a> / Поиск</div>
      <h1>Поиск: «${esc(q)}»</h1>
      ${hits.length ? `<div class="grid">${hits.map(([c, s]) => `
        <a class="card" href="${route(c.name, s.name)}" style="--i:${cardIndex++}">
          <div class="avatar" style="background:${colorFor(s.name)}">${esc(initials(s.name))}</div>
          <h3>${esc(s.name)}</h3>
          <div class="meta">${esc(c.name)} · ${plural(s.works.length, "работа", "работы", "работ")}</div>
        </a>`).join("")}</div>` : `<div class="empty">Никого не нашли.</div>`}`;
    replay();
  }

  // ---------- viewer ----------
  const modal = document.getElementById("modal");
  const mBody = document.getElementById("modal-body");

  function scratchIdFrom(url) {
    const m = String(url).match(/scratch\.mit\.edu\/projects\/(\d+)/) || String(url).match(/turbowarp\.org\/(\d+)/);
    return m ? m[1] : null;
  }

  async function openWork(w) {
    document.getElementById("modal-title").textContent = w.title;
    const dl = document.getElementById("modal-download");
    dl.href = encPath(w.file);
    dl.hidden = w.type === "link";
    mBody.innerHTML = "";
    const src = absUrl(w.file);

    switch (w.type) {
      case "scratch":
        mBody.innerHTML = `
          <iframe class="frame-scratch" src="https://turbowarp.org/embed?project_url=${encodeURIComponent(src)}"
            allowtransparency="true" scrolling="no" allowfullscreen style="color-scheme:auto"></iframe>
          <p class="hint">Нажмите зелёный флажок ▶, чтобы запустить проект.
          <a href="https://turbowarp.org/editor?project_url=${encodeURIComponent(src)}" target="_blank" rel="noopener">Открыть с кодом (блоками)</a></p>`;
        break;
      case "link": {
        const id = scratchIdFrom(w.url);
        if (id) {
          mBody.innerHTML = `
            <iframe class="frame-scratch" src="https://turbowarp.org/${id}/embed" allowtransparency="true" scrolling="no" allowfullscreen style="color-scheme:auto"></iframe>
            <p class="hint"><a href="https://scratch.mit.edu/projects/${id}/" target="_blank" rel="noopener">Открыть на сайте Scratch</a></p>`;
        } else if (w.url) {
          mBody.innerHTML = `<p><a class="btn" href="${esc(w.url)}" target="_blank" rel="noopener">Открыть работу ↗</a></p><p class="hint">${esc(w.url)}</p>`;
        } else {
          mBody.innerHTML = `<p class="hint">В файле-ссылке нет адреса.</p>`;
        }
        break;
      }
      case "slides":
      case "doc":
        if (isLocal()) {
          mBody.innerHTML = `<p class="hint">Просмотр презентаций и документов работает после публикации сайта в интернете. Сейчас можно скачать файл.</p>`;
        } else {
          mBody.innerHTML = `
            <iframe class="frame-doc" src="https://view.officeapps.live.com/op/embed.aspx?src=${encodeURIComponent(src)}"></iframe>
            <p class="hint">Если не открывается — нажмите «Скачать».</p>`;
        }
        break;
      case "pdf":
        mBody.innerHTML = `<iframe class="frame-doc" src="${encPath(w.file)}"></iframe>`;
        break;
      case "image":
        mBody.innerHTML = `<img src="${encPath(w.file)}" alt="${esc(w.title)}">`;
        break;
      case "video":
        mBody.innerHTML = `<video src="${encPath(w.file)}" controls></video>`;
        break;
      case "web":
        mBody.innerHTML = `
          <iframe class="frame-doc" sandbox="allow-scripts" src="${encPath(w.file)}"></iframe>
          <p class="hint"><a href="${encPath(w.file)}" target="_blank" rel="noopener">Открыть в новой вкладке</a></p>`;
        break;
      case "code":
        mBody.innerHTML = `<p class="hint">Загрузка кода…</p>`;
        try {
          const txt = (await (await fetch(encPath(w.file))).text()).replace(/\s+$/, "");
          mBody.innerHTML = `<pre class="code">${txt.split("\n").map((l) => `<span>${esc(l) || " "}</span>`).join("")}</pre>`;
        } catch {
          mBody.innerHTML = `<p class="hint">Не удалось загрузить код. Нажмите «Скачать».</p>`;
        }
        break;
      default:
        mBody.innerHTML = `<p class="hint">Этот тип файла нельзя показать на сайте. Нажмите «Скачать».</p>`;
    }
    modal.hidden = false;
    document.body.style.overflow = "hidden";
  }

  function closeModal() {
    modal.hidden = true;
    mBody.innerHTML = "";
    document.body.style.overflow = "";
  }
  document.getElementById("modal-close").addEventListener("click", closeModal);
  modal.addEventListener("click", (e) => { if (e.target === modal) closeModal(); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !modal.hidden) closeModal(); });

  // ---------- router ----------
  function render() {
    closeModal();
    const parts = location.hash.replace(/^#\/?/, "").split("/").filter(Boolean).map(decodeURIComponent);
    const cls = parts[0] && DATA.classes.find((c) => c.name === parts[0]);
    const st = cls && parts[1] && cls.students.find((s) => s.name === parts[1]);
    if (st) viewStudent(cls, st);
    else if (cls) viewClass(cls);
    else viewHome();
    replay();
    window.scrollTo(0, 0);
  }

  let searchTimer;
  search.addEventListener("input", () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
      const q = search.value.trim();
      if (q) viewSearch(q); else render();
    }, 150);
  });
  let lastClass = "";
  window.addEventListener("hashchange", () => {
    search.value = "";
    const c = decodeURIComponent((location.hash.replace(/^#\/?/, "").split("/")[0]) || "");
    if (c !== lastClass) { classFilter = ""; lastClass = c; }
    render();
  });

  // ---------- load ----------
  async function load() {
    try {
      const site = await (await fetch("site.json", { cache: "no-store" })).json();
      document.getElementById("site-title").textContent = site.title || "QCS — Портфолио учеников";
      document.getElementById("site-subtitle").textContent = site.subtitle || "";
      document.getElementById("site-teacher").textContent = [site.teacher, site.school].filter(Boolean).join(" · ");
      document.title = site.title || document.title;
      if (window.QCSNewYear) window.QCSNewYear(site.newYear);
      if (window.QCSSnow && site.newYear && site.newYear.enabled) window.QCSSnow();
    } catch { /* site.json не обязателен */ }
    try {
      DATA = await (await fetch("works.json", { cache: "no-store" })).json();
      document.getElementById("site-updated").textContent = DATA.generated ? `Обновлено: ${DATA.generated}` : "";
    } catch {
      app.innerHTML = `<div class="empty">Не найден файл works.json. Запустите <code>python3 scripts/build_index.py</code>.</div>`;
      return;
    }
    render();
  }
  load();
})();
