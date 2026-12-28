// Motion, theme, menu and video. All the words are in the HTML; the pages read fine without this file.
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const root = document.documentElement;
const clamp = x => Math.min(1, Math.max(0, x));

// ---- Theme: follows the device until the visitor chooses
$$('.theme').forEach(b => b.onclick = () => {
  const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
  const set = () => { root.dataset.theme = next; try { localStorage.theme = next; } catch {} };
  if (calm || !document.startViewTransition) return set();
  const r = b.getBoundingClientRect(), x = r.x + r.width / 2, y = r.y + r.height / 2;
  document.startViewTransition(set).ready.then(() => root.animate(
    { clipPath: [`circle(0 at ${x}px ${y}px)`, `circle(${Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y))}px at ${x}px ${y}px)`] },
    { duration: 550, easing: 'ease-in-out', pseudoElement: '::view-transition-new(root)' })).catch(() => {});
});

// ---- Menu and languages (privacy.html has one header per language)
$$('.open-menu').forEach(b => {
  const menu = b.closest('.bar').nextElementSibling;
  b.onclick = () => menu.showModal();
  $('.close-menu', menu).onclick = () => menu.close();
  $$('a', menu).forEach(a => a.addEventListener('click', () => menu.close()));
});
$$('.lang').forEach(d => {
  addEventListener('click', e => { if (!d.contains(e.target) || e.target.closest('a')) d.open = false; });
  d.addEventListener('keydown', e => { if (e.key === 'Escape') { d.open = false; $('summary', d).focus(); } });
});
if ($('.policies')) {
  const say = () => {
    const p = document.getElementById(location.hash.slice(1))?.closest('.policy') || $('.policy');
    root.lang = p.lang; root.dir = p.dir; document.title = p.dataset.title;
  };
  addEventListener('hashchange', say);
  if (location.hash) say();
}

// ---- Video
$$('.video').forEach(box => {
  const film = $('video', box);
  film.controls = false;
  $('.play', box).onclick = () => { film.controls = true; film.play(); film.focus(); };
  film.addEventListener('play', () => box.classList.add('playing'));
});

// ---- Scroll
const onScroll = [];
let queued = false;
const run = () => { queued = false; onScroll.forEach(f => f()); };
const ask = () => { if (!queued) { queued = true; requestAnimationFrame(run); } };
addEventListener('scroll', ask, { passive: true });
addEventListener('resize', ask);
const bar = $('.home .bar');
if (bar) onScroll.push(() => bar.classList.toggle('solid', scrollY > 60));

// Gold dust. Draws only while it is on screen; burst() throws a handful from a point.
let paused = calm;
function dust(canvas) {
  const c = canvas.getContext('2d');
  let W, H, on = false, bits = [], frame;
  const size = () => { W = canvas.width = canvas.clientWidth; H = canvas.height = canvas.clientHeight; };
  size();
  addEventListener('resize', size);
  for (let i = 0; i < canvas.dataset.dust; i++)
    bits.push({ x: Math.random() * W, y: Math.random() * H, r: .5 + Math.random() * 1.6, vx: (Math.random() - .5) * .25, vy: -.12 - Math.random() * .4, t: Math.random() * 9 });
  function draw() {
    c.clearRect(0, 0, W, H);
    bits = bits.filter(b => b.life === undefined || b.life-- > 0);
    for (const b of bits) {
      b.x += b.vx; b.y += b.vy; b.t += .03;
      if (b.life !== undefined) { b.vx *= .975; b.vy = b.vy * .975 - .008; }
      else if (b.y < -5) { b.y = H + 5; b.x = Math.random() * W; }
      c.fillStyle = `rgba(255,214,140,${(.35 + .35 * Math.sin(b.t)) * (b.life < 60 ? b.life / 60 : 1)})`;
      c.beginPath(); c.arc(b.x, b.y, b.r, 0, 7); c.fill();
    }
    frame = on && !paused && bits.length ? requestAnimationFrame(draw) : 0;
  }
  const wake = () => { if (!frame && on && !paused) draw(); };
  new IntersectionObserver(([e]) => { on = e.isIntersecting; wake(); }).observe(canvas);
  return { wake, burst(x, y) {
    if (calm) return;
    for (let i = 0; i < 150; i++) {
      const a = Math.random() * 6.28, s = 1 + Math.random() * 8;
      bits.push({ x, y, r: .8 + Math.random() * 2.2, vx: Math.cos(a) * s, vy: Math.sin(a) * s, t: Math.random() * 9, life: 90 + Math.random() * 150 });
    }
    if (!frame) draw();
  } };
}

// ---- Hero: day, sunset, night, dawn. The other three pictures load after the page is ready.
const hero = $('.hero');
if (hero) {
  const lights = $$('.light', hero), pause = $('.pause', hero), gold = dust($('canvas', hero));
  let at = 0;
  const next = () => {
    if (paused || document.hidden || scrollY > innerHeight) return;
    const img = lights[(at + 1) % lights.length];
    if (img.dataset.src) { img.src = img.dataset.src; delete img.dataset.src; }
    img.decode().then(() => { lights[at].classList.remove('on'); at = (at + 1) % lights.length; img.classList.add('on'); }).catch(() => {});
  };
  addEventListener('load', () => setInterval(next, 8000));
  const show = () => { pause.classList.toggle('off', paused); pause.setAttribute('aria-label', paused ? pause.dataset.play : pause.dataset.pause); };
  pause.onclick = () => { paused = !paused; show(); gold.wake(); };
  show();
}

// ---- The book opens with the scroll, then the app rises out of it
const opening = $('.opening');
if (opening) {
  const stage = $('.stage'), canvas = $('canvas', stage), gold = dust(canvas);
  let burst = false;
  onScroll.push(() => {
    const r = opening.getBoundingClientRect();
    const p = calm ? 1 : clamp((innerHeight * .35 - r.top) / (r.height - innerHeight * .75)), open = clamp(p / .55), up = clamp((p - .42) / .38);
    stage.style.setProperty('--o', (open * open * (3 - 2 * open)).toFixed(4));
    stage.style.setProperty('--u', (1 - (1 - up) ** 3).toFixed(4));
    if (up > .1 && !burst) { burst = true; gold.burst(canvas.width * .54, canvas.height / 2); }
    if (up === 0) burst = false;
  });
}

// ---- Books open once, phones drift, the gate comes closer
const seen = new IntersectionObserver(all => all.forEach(e => { if (e.isIntersecting) { e.target.classList.add('seen'); seen.unobserve(e.target); } }), { threshold: .6 });
$$('.vol').forEach(v => seen.observe(v));
if (!calm) $$('.phones,.end').forEach(e => onScroll.push(() => {
  const r = e.getBoundingClientRect();
  if (r.bottom > 0 && r.top < innerHeight) e.style.setProperty('--y', e.matches('.end') ? (1 - clamp((innerHeight - r.top) / r.height)).toFixed(3) : ((r.top + r.height / 2 - innerHeight / 2) / innerHeight).toFixed(3));
}));

// ---- Pictures and videos: no save menu and no dragging. This only discourages; whatever a browser shows can be copied.
// The files stay open on purpose, so that image search can find them.
for (const type of ['contextmenu', 'dragstart']) addEventListener(type, e => { if (e.target.closest?.('img,video,canvas,.video,.phone,.lights,.vol,.stage')) e.preventDefault(); });
run();
