/* The container yard on the homepage. Source for assets/yard.js (see README to rebuild). */
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Mesh, BoxGeometry, PlaneGeometry, CylinderGeometry,
  MeshStandardMaterial, MeshBasicMaterial, ShadowMaterial, CanvasTexture, SRGBColorSpace, HemisphereLight,
  DirectionalLight, Raycaster, Vector2, Vector3, PCFShadowMap
} from 'three';

const L = 6.06, H = 2.6, D = 2.44, ROW = 2.75;
const root = document.querySelector('.yard');
const canvas = root.querySelector('canvas');
const tabs = [...root.querySelectorAll('[data-box]')];
const cards = [...root.querySelectorAll('[data-card]')];
const still = matchMedia('(prefers-reduced-motion: reduce)');

function side(color, label, ink) {
  const c = document.createElement('canvas'); c.width = 1212; c.height = 520;
  const x = c.getContext('2d');
  x.fillStyle = color; x.fillRect(0, 0, c.width, c.height);
  for (let i = 26; i < c.width - 26; i += 29) {            // corrugation: a lit and a shaded edge per rib
    x.fillStyle = 'rgba(255,255,255,.13)'; x.fillRect(i, 22, 7, 476);
    x.fillStyle = 'rgba(0,0,0,.17)'; x.fillRect(i + 14, 22, 8, 476);
  }
  if (label) {
    x.fillStyle = ink; x.textBaseline = 'middle';
    let size = 190; const lines = label.split('|');
    const font = () => { x.font = `800 ${size}px "Schibsted Grotesk", Arial, sans-serif`; };
    font(); while (Math.max(...lines.map(t => x.measureText(t).width)) > 1060 || size * lines.length > 400) { size -= 4; font(); }
    lines.forEach((t, i) => x.fillText(t, 74, 266 + (i - (lines.length - 1) / 2) * size));
  }
  const t = new CanvasTexture(c); t.colorSpace = SRGBColorSpace; t.anisotropy = 8; return t;
}

function container(color, label, ink = '#fff') {
  const g = new Group();
  const plain = new MeshStandardMaterial({ map: side(color), roughness: .7 });
  const front = label ? new MeshStandardMaterial({ map: side(color, label, ink), roughness: .7 }) : plain;
  const body = new Mesh(new BoxGeometry(L - .1, H - .1, D - .1), [plain, plain, plain, plain, front, plain]);
  const frame = new MeshStandardMaterial({ color, roughness: .6 });
  const bar = (w, h, d, px, py, pz) => { const m = new Mesh(new BoxGeometry(w, h, d), frame); m.position.set(px, py, pz); m.castShadow = true; g.add(m); };
  for (const y of [-1, 1]) for (const z of [-1, 1]) bar(L, .16, .16, 0, y * (H / 2 - .08), z * (D / 2 - .08));
  for (const a of [-1, 1]) for (const z of [-1, 1]) bar(.18, H, .18, a * (L / 2 - .09), 0, z * (D / 2 - .09));
  for (const a of [-1, 1]) for (const y of [-1, 1]) bar(.16, .16, D, a * (L / 2 - .08), y * (H / 2 - .08), 0);
  body.castShadow = body.receiveShadow = true; g.add(body); return g;
}

async function start() {
  await document.fonts.load('800 100px "Schibsted Grotesk"').catch(() => {});
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = PCFShadowMap;
  const scene = new Scene(), camera = new PerspectiveCamera(26, 1, .1, 200);
  scene.add(new HemisphereLight('#ffffff', '#e0a800', 2.1));
  const sun = new DirectionalLight('#fff', 2.6); sun.position.set(-9, 20, 15); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -18, right: 18, top: 18, bottom: -18, far: 60 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .03;
  scene.add(sun);
  const floor = new Mesh(new PlaneGeometry(200, 200), new ShadowMaterial({ opacity: .24 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);

  const place = (g, col, level, row) => { g.position.set(col * (L + .35), H / 2 + level * (H + .02), -row * ROW); scene.add(g); return g; };
  // Three project boxes climb back like a staircase, so every label faces the viewer and every lid is free.
  const boxes = tabs.map((t, i) => {
    const g = place(container(t.dataset.color, t.dataset.box), 0, i, i);
    g.userData = { i, home: g.position.clone() }; return g;
  });
  const white = '#f4f1ea', ink = '#22252b', grey = '#9aa0a6';
  const tall = [];
  [[0, 0, 1, ink], [0, 0, 2, white], [0, 1, 2, ink],
   [-1, 0, 0, white], [-1, 0, 1, ink], [-1, 1, 1, grey], [-1, 0, 2, grey],
   [1, 0, 1, white], [1, 0, 2, ink], [1, 1, 2, white], [1, 2, 2, grey], [1, 3, 2, ink],
   [-1, 1, 2, white]].forEach(([c, l, r, col]) => { const g = place(container(col), c, l, r); if (c === 1 && l > 1) tall.push(g); });

  const steel = new MeshStandardMaterial({ color: '#17191d', roughness: .5 });
  const crane = new Group();
  const add = (geo, x, y, z) => { const m = new Mesh(geo, steel); m.position.set(x, y, z); m.castShadow = true; crane.add(m); };
  add(new BoxGeometry(L, .22, .5), 0, .25, 0);
  for (const a of [-1, 1]) { add(new BoxGeometry(.3, .28, D), a * (L / 2 - .15), .2, 0); for (const z of [-1, 1]) add(new BoxGeometry(.16, .4, .16), a * (L / 2 - .12), .05, z * (D / 2 - .1)); }
  add(new BoxGeometry(1.9, .5, 1.2), 0, .6, 0);
  for (const a of [-1, 1]) for (const z of [-1, 1]) add(new CylinderGeometry(.035, .035, 40, 6), a * .8, 20.8, z * .45);
  scene.add(crane);

  let narrow = false, active = -1, busy = false, queued = null, hover = -1, dirty = true, visible = true;
  const look = new Vector3(), base = new Vector3(), pointer = new Vector2(), ease = new Vector2();
  const show = new Vector3();
  function size() {
    root.style.setProperty('--pickh', root.querySelector('.yard-pick').offsetHeight + 44 + 'px');
    const w = root.clientWidth, h = canvas.clientHeight; narrow = w < 760;
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.setSize(w, h, false);
    camera.aspect = w / h;
    if (narrow) { base.set(5.5, 9.5, 27); look.set(.2, 4.9, 0); camera.fov = Math.min(48, 2 * Math.atan(.196 / camera.aspect * 1.13) * 180 / Math.PI); show.set(.3, 7.9, 3); }
    else { base.set(8, 10, 31); look.set(-6.6, 4.8, 0); camera.fov = 28.5; show.set(-.5, 7.3, 5.2); }
    tall.forEach(g => { g.visible = !narrow; });
    camera.updateProjectionMatrix(); dirty = true;
    if (active >= 0 && !busy) { boxes[active].position.copy(show); crane.position.copy(show); crane.position.y += H / 2; }
  }

  // A small tween runner: every move is a promise.
  const tweens = new Set();
  const smooth = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  function move(ms, step) {
    if (still.matches) { step(1); dirty = true; return Promise.resolve(); }
    return new Promise(done => tweens.add({ t: 0, ms, step, done }));
  }
  const to = (ms, objs, target) => {
    const from = objs.map(o => o.position.clone());
    return move(ms, k => objs.forEach((o, i) => o.position.lerpVectors(from[i], target(o), k)));
  };
  const top = v => new Vector3(v.x, v.y + H / 2, v.z);
  const HIGH = 13;

  function mark(i) {
    tabs.forEach((t, n) => t.setAttribute('aria-pressed', String(n === i)));
    cards.forEach((c, n) => { c.hidden = n !== i; });
    root.style.setProperty('--pick', i < 0 ? '#111' : tabs[i].dataset.color);
  }
  async function putBack() {
    const b = boxes[active], home = b.userData.home, turn = b.rotation.y;
    const over = new Vector3(home.x, Math.max(home.y + 2.4, show.y), home.z);
    await Promise.all([to(480, [b], () => over), to(480, [crane], () => top(over)), move(480, k => { b.rotation.y = turn * (1 - k); crane.rotation.y = b.rotation.y; })]);
    await Promise.all([to(330, [b], () => home), to(330, [crane], () => top(home))]);
    active = -1;
  }
  async function pick(i) {
    if (busy) { queued = i; mark(i); return; }
    if (i === active) return;
    busy = true; mark(i);
    if (active >= 0) await putBack();
    const b = boxes[i], home = b.userData.home;
    await to(420, [crane], () => new Vector3(home.x, home.y + H / 2 + 2, home.z));
    await to(260, [crane], () => top(home));
    const up = new Vector3(home.x, Math.max(home.y + 2.4, show.y), home.z);
    await Promise.all([to(480, [b], () => up), to(480, [crane], () => top(up))]);
    await Promise.all([to(620, [b], () => show), to(620, [crane], () => top(show)), move(620, k => { b.rotation.y = .2 * k; crane.rotation.y = .2 * k; })]);
    active = i; busy = false;
    if (queued !== null) { const q = queued; queued = null; pick(q); }
  }

  const ray = new Raycaster(), at = new Vector2();
  function hit(e) {
    const r = canvas.getBoundingClientRect(); at.set((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2);
    ray.setFromCamera(at, camera); const h = ray.intersectObjects(boxes, true)[0];
    if (!h) return -1; let o = h.object; while (o.userData.i === undefined) o = o.parent; return o.userData.i;
  }
  root.addEventListener('pointermove', e => {
    if (e.pointerType !== 'mouse') return;
    pointer.set(e.clientX / innerWidth * 2 - 1, e.clientY / innerHeight * 2 - 1);
    hover = hit(e); canvas.style.cursor = hover >= 0 ? 'pointer' : ''; dirty = true;
  });
  canvas.addEventListener('click', e => {
    const i = hit(e); if (i < 0) return;
    if (i === active && !busy) location.href = cards[i].querySelector('a').href; else pick(i);
  });
  tabs.forEach((t, i) => t.addEventListener('click', () => pick(i)));

  let last = performance.now();
  function frame(now) {
    requestAnimationFrame(frame);
    const dt = Math.min(50, now - last); last = now;
    if (!visible || document.hidden) return;
    for (const t of tweens) { t.t = Math.min(1, t.t + dt / t.ms); t.step(smooth(t.t)); if (t.t === 1) { tweens.delete(t); t.done(); } dirty = true; }
    if (!still.matches) {
      if (ease.distanceTo(pointer) > .002) { ease.lerp(pointer, 1 - Math.exp(-dt / 180)); dirty = true; }
      boxes.forEach((b, i) => { if (busy || i === active) return; const y = b.userData.home.y + (i === hover ? .28 : 0); if (Math.abs(b.position.y - y) > .003) { b.position.y += (y - b.position.y) * (1 - Math.exp(-dt / 70)); dirty = true; } });
    }
    if (!dirty) return; dirty = false;
    camera.position.set(base.x + ease.x * 2.6, base.y - ease.y * 1.2, base.z); camera.lookAt(look);
    renderer.render(scene, camera);
  }
  new ResizeObserver(size).observe(root); size();
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; dirty = true; }).observe(root);
  crane.position.set(0, HIGH, 0);
  root.classList.add('is-live');
  requestAnimationFrame(frame);
  pick(0);
}

try { start().catch(() => root.classList.add('is-flat')); } catch (e) { root.classList.add('is-flat'); }
