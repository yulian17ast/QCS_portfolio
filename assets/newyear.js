/* Новогодняя заставка QCS.
   Включается/выключается в site.json: "newYear": { "enabled": true, "year": 2027 }
   Показывается один раз за посещение (пока открыта вкладка). */
window.QCSNewYear = function (cfg) {
  "use strict";
  if (!cfg || !cfg.enabled) return;
  try { if (sessionStorage.getItem("qcs-ny-seen")) return; } catch (e) { /* ignore */ }

  const year = cfg.year || new Date().getFullYear() + 1;
  const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const colors = ["#1fb3d1", "#e5232a", "#f5a800"];

  // Гирлянда: провод + лампочки цветов QCS
  const bulbs = Array.from({ length: 15 }, (_, i) => {
    const x = 40 + i * 70, y = 34 + Math.sin(i * 0.9) * 10 + (i % 2 ? 14 : 0);
    return `<g class="ny-bulb" style="animation-delay:${(i % 3) * 0.4}s">
      <rect x="${x - 4}" y="${y - 10}" width="8" height="8" rx="1" fill="#3a4660"/>
      <ellipse cx="${x}" cy="${y + 6}" rx="8" ry="12" fill="${colors[i % 3]}"/></g>`;
  }).join("");

  const el = document.createElement("div");
  el.className = "ny";
  el.innerHTML = `
    <canvas class="ny-snow"></canvas>
    <svg class="ny-garland" viewBox="0 0 1080 80" preserveAspectRatio="none" aria-hidden="true">
      <path d="M0 20 Q 70 60 140 28 T 280 28 T 420 28 T 560 28 T 700 28 T 840 28 T 980 28 T 1080 30" stroke="#3a4660" stroke-width="3" fill="none"/>
      ${bulbs}
    </svg>
    <div class="ny-card">
      <div class="ny-logo-wrap">
        <img class="ny-logo" src="assets/logo.png" alt="QCS">
        <svg class="ny-hat" viewBox="0 0 100 80" aria-hidden="true">
          <path d="M10 66 Q40 0 88 10 Q70 30 80 62 Z" fill="#e5232a"/>
          <circle cx="90" cy="12" r="10" fill="#fff"/>
          <rect x="2" y="58" width="86" height="18" rx="9" fill="#fff"/>
        </svg>
      </div>
      <h1 class="ny-title">С наступающим Новым ${year} годом!</h1>
      <p class="ny-kz">Келе жатқан Жаңа жылыңызбен!</p>
      <p class="ny-sub">QCS · Портфолио учеников</p>
      <button class="ny-btn" type="button">Открыть портфолио →</button>
    </div>`;
  document.body.appendChild(el);
  document.body.style.overflow = "hidden";

  // Снег
  let raf = 0;
  if (!reduce) {
    const cv = el.querySelector(".ny-snow"), ctx = cv.getContext("2d");
    let W, H, flakes;
    const resize = () => {
      W = cv.width = window.innerWidth; H = cv.height = window.innerHeight;
      flakes = Array.from({ length: Math.min(160, Math.round(W / 8)) }, () => ({
        x: Math.random() * W, y: Math.random() * H, r: 1 + Math.random() * 3,
        s: 0.4 + Math.random() * 1.2, d: Math.random() * Math.PI * 2,
      }));
    };
    resize();
    window.addEventListener("resize", resize);
    const draw = () => {
      ctx.clearRect(0, 0, W, H);
      ctx.fillStyle = "rgba(255,255,255,.9)";
      for (const f of flakes) {
        f.y += f.s; f.d += 0.01; f.x += Math.sin(f.d) * 0.5;
        if (f.y > H + 5) { f.y = -5; f.x = Math.random() * W; }
        ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2); ctx.fill();
      }
      raf = requestAnimationFrame(draw);
    };
    draw();
  }

  let closed = false;
  const close = () => {
    if (closed) return;
    closed = true;
    try { sessionStorage.setItem("qcs-ny-seen", "1"); } catch (e) { /* ignore */ }
    el.classList.add("ny-out");
    setTimeout(() => { cancelAnimationFrame(raf); el.remove(); document.body.style.overflow = ""; }, 700);
  };
  el.querySelector(".ny-btn").addEventListener("click", close);
  document.addEventListener("keydown", function onKey(e) {
    if (e.key === "Escape" || e.key === "Enter") { close(); document.removeEventListener("keydown", onKey); }
  });
  setTimeout(close, (cfg.seconds || 7) * 1000);
};

/* Лёгкий снег на фоне сайта (пока включена новогодняя тема) */
window.QCSSnow = function () {
  "use strict";
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const cv = document.createElement("canvas");
  cv.className = "snow-bg";
  document.body.prepend(cv);
  const ctx = cv.getContext("2d");
  let W, H, flakes;
  const resize = () => {
    W = cv.width = window.innerWidth; H = cv.height = window.innerHeight;
    flakes = Array.from({ length: Math.min(60, Math.round(W / 22)) }, () => ({
      x: Math.random() * W, y: Math.random() * H, r: 1 + Math.random() * 2.2, s: 0.3 + Math.random() * 0.7, d: Math.random() * 6,
    }));
  };
  resize();
  window.addEventListener("resize", resize);
  (function draw() {
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = "rgba(44, 95, 143, .28)";
    for (const f of flakes) {
      f.y += f.s; f.d += 0.01; f.x += Math.sin(f.d) * 0.4;
      if (f.y > H + 5) { f.y = -5; f.x = Math.random() * W; }
      ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2); ctx.fill();
    }
    requestAnimationFrame(draw);
  })();
};
