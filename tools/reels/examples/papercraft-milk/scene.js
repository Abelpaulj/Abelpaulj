// Money Psychology test reel: "Why is the milk always at the back?" A pop-up supermarket floor.
import * as P2 from 'papercraft/lib/paperkit-2d.js';
import { glideSchedule, polarCameraPos, checkContinuity } from 'papercraft/lib/paper-motion.js';
import { createHarness } from '../templates/popup-3d/harness.js';

// palette: brand navy ink, cream stock, supermarket tile teal, brand gold, alert red for the route
const C = { floor: '#e9dfc6', tileA: '#d8ccae', tileB: '#c9d6c8', ink: '#1f2a44', shelf: '#3d5a80', shelfB: '#5a7d9a',
  wood: '#a86f3e', red: '#c8452d', gold: '#e2a33a', cream: '#f6efe0', milk: '#f4f7fb', fridge: '#8fb8d8', teal: '#2f7f7a',
  prod: ['#d9534f', '#e8a33d', '#4f9d69', '#3f6fb0', '#9b59b6', '#e57e31', '#2aa198', '#d4c24a', '#c0392b', '#7aa34f'] };
const DUR = 19.5;   // seconds, matched to the narration
const H = createHarness({ ground: C.floor, autoOpen: false, roam: true, view: { pitch: 50, dist: 46, target: [4, 1.5, 8] },
  bounds: { x0: -40, x1: 40, z0: -44, z1: 30 } });
const route = [[13, 18], [13, 11], [-14, 11], [-14, 0], [13, 0], [13, -11], [-14, -11], [-14, -21], [6, -21], [6, -25]];
H.printGround(({ g, ppu, X, Z, rnd, washes, torn }) => {
  washes([C.floor, C.tileA, '#efe6cf']);
  for (let x = -40; x < 40; x += 3) for (let z = -44; z < 30; z += 3) {         // printed floor tiles, checkerboard
    if (((x + z) / 3) % 2 === 0) { g.fillStyle = P2.rgba(C.tileB, 0.55 + rnd() * 0.15); g.fillRect(X(x) + 1, Z(z) + 1, 3 * ppu - 2, 3 * ppu - 2); }
  }
  // the route: a torn cream strip with red dashes and arrow heads, entrance to the milk
  for (let i = 0; i < route.length - 1; i++) {
    const [x0, z0] = route[i], [x1, z1] = route[i + 1], w = 0.9;
    const xs = [Math.min(x0, x1) - w, Math.max(x0, x1) + w], zs = [Math.min(z0, z1) - w, Math.max(z0, z1) + w];
    torn([[xs[0], zs[0]], [xs[1], zs[0]], [xs[1], zs[1]], [xs[0], zs[1]]], P2.rgba(C.cream, 0.9));
  }
  g.strokeStyle = C.red; g.lineWidth = 0.32 * ppu; g.setLineDash([0.9 * ppu, 0.6 * ppu]); g.lineCap = 'round';
  g.beginPath(); route.forEach(([x, z], i) => (i ? g.lineTo(X(x), Z(z)) : g.moveTo(X(x), Z(z)))); g.stroke(); g.setLineDash([]);
  g.fillStyle = C.red;
  for (let i = 0; i < route.length - 1; i++) {
    const [x0, z0] = route[i], [x1, z1] = route[i + 1], a = Math.atan2(Z(z1) - Z(z0), X(x1) - X(x0)), mx = X((x0 + x1) / 2), mz = Z((z0 + z1) / 2), s = 0.9 * ppu;
    g.beginPath(); g.moveTo(mx + Math.cos(a) * s, mz + Math.sin(a) * s); g.lineTo(mx + Math.cos(a + 2.5) * s, mz + Math.sin(a + 2.5) * s); g.lineTo(mx + Math.cos(a - 2.5) * s, mz + Math.sin(a - 2.5) * s); g.fill();
  }
});

let rnd = P2.rng(7);
const D = P2.draw2;
// a shelving unit: navy frame, three shelves of seeded products (boxes, cans, bottles), a gold price rail
const shelf = (w, seed) => { const r = P2.rng(seed); return P2.drawnPiece((g, ink) => {
  g.fillStyle = ink(C.shelf); D.rect(g, -w / 2, 0, w, 4.6, 0.12);
  g.fillStyle = ink(C.shelfB); D.rect(g, -w / 2 + 0.25, 0.3, w - 0.5, 4.0, 0.06);
  for (let s = 0; s < 3; s++) {
    const y = 0.45 + s * 1.35;
    g.fillStyle = ink(C.cream); D.rect(g, -w / 2 + 0.2, y - 0.14, w - 0.4, 0.16);
    let x = -w / 2 + 0.45;
    while (x < w / 2 - 0.9) {
      const kind = Math.floor(r() * 3), c = C.prod[Math.floor(r() * C.prod.length)], pw = kind === 1 ? 0.45 : 0.6 + r() * 0.35, ph = kind === 2 ? 1.05 : 0.6 + r() * 0.4;
      g.fillStyle = ink(c);
      if (kind === 2) { D.rect(g, x, y, pw * 0.7, ph * 0.7, 0.08); D.rect(g, x + pw * 0.22, y + ph * 0.65, pw * 0.26, ph * 0.3); }
      else D.rect(g, x, y, pw, ph, kind === 1 ? 0.12 : 0.03);
      g.fillStyle = ink(P2.shade(c, 0.45), 'print'); D.rect(g, x + pw * 0.12, y + ph * 0.3, pw * 0.5, ph * 0.18);
      x += pw + 0.12;
    }
    g.fillStyle = ink(C.gold, 'print'); for (let k = -w / 2 + 0.8; k < w / 2 - 0.5; k += 1.6) D.rect(g, k, y - 0.12, 0.45, 0.1);
  }
}, { w: w + 0.2, h: 4.8, res: 18, name: 'shelf' }); };
const shelves = [];
const row = (z, xs) => xs.forEach((x, i) => { const [pts, paint] = shelf(8.4, Math.round(z * 31 + i * 7 + 99)); shelves.push({ h: H.popup(pts, paint, { x, z, yaw: 0, scale: 1.25 }), z }); });
row(5.5, [-6, 3, 12]);            // gap on the left
row(-5.5, [-14, -5, 4]);          // gap on the right
row(-16.5, [-6, 3, 12]);          // gap on the left
// the back wall: fridges and bread, then the milk fridge (the payoff) rising last
const fridge = (label, body, item, seed) => { const r = P2.rng(seed); const [pts, paint] = P2.drawnPiece((g, ink) => {
  g.fillStyle = ink(body); D.rect(g, -4.2, 0, 8.4, 5.6, 0.25);
  g.fillStyle = ink(P2.shade(body, 0.35)); D.rect(g, -3.8, 0.35, 7.6, 4.1, 0.1);
  for (let s = 0; s < 3; s++) for (let k = 0; k < 7; k++) { g.fillStyle = ink(item[(k + s) % item.length]); D.rect(g, -3.5 + k * 1.02, 0.55 + s * 1.3, 0.72, 0.95 + r() * 0.1, 0.06); g.fillStyle = ink(C.ink, 'print'); D.rect(g, -3.5 + k * 1.02 + 0.12, 0.85 + s * 1.3, 0.48, 0.12); }
  g.fillStyle = ink(C.ink); D.rect(g, -3.0, 4.6, 6.0, 0.9, 0.12);
}, { w: 8.6, h: 5.8, res: 18, name: label });
  const p2 = (P) => { paint(P); P.text(label, 0, 5.05, { size: 0.62, color: C.cream, weight: 800 }); };
  return [pts, p2]; };
const back = [];
back.push(H.popup(...fridge('BREAD', '#b5763f', ['#e8c27a', '#d39a4f', '#f0dcae'], 3), { x: -14, z: -26 }));
back.push(H.popup(...fridge('FROZEN', '#4f7fa8', ['#d9ecf5', '#9cc7df', '#f4f7fb'], 4), { x: -5, z: -26 }));
const milk = H.popup(...fridge('MILK', C.teal, [C.milk, '#ffffff', '#e8eef6'], 5), { x: 6, z: -26 });
// the entrance and checkouts at the front
const counter = (seed) => P2.drawnPiece((g, ink) => { g.fillStyle = ink(C.wood); D.rect(g, -2.2, 0, 4.4, 1.6, 0.1); g.fillStyle = ink(C.ink); D.rect(g, 0.6, 1.5, 1.2, 1.0, 0.1); g.fillStyle = ink(C.gold, 'print'); D.rect(g, 0.75, 1.9, 0.9, 0.4); }, { w: 4.6, h: 2.6, res: 20, name: 'till' });
const front = [-12, -5, 2].map((x, i) => H.popup(...counter(i), { x, z: 16 }));
const door = P2.drawnPiece((g, ink) => { g.fillStyle = ink(C.ink); D.rect(g, -3, 0, 6, 5, 0.3); g.fillStyle = ink(C.fridge); D.rect(g, -2.5, 0.2, 2.3, 4.2, 0.1); D.rect(g, 0.2, 0.2, 2.3, 4.2, 0.1); }, { w: 6.2, h: 5.2, res: 18, name: 'door' });
const entry = H.popup(door[0], (P) => { door[1](P); P.text('IN', 0, 4.65, { size: 0.55, color: C.gold, weight: 800 }); }, { x: 18, z: 20, yaw: -0.5 });

// camera: start high on the entrance, follow the route back, settle on the milk
const glide = glideSchedule({ duration: DUR, fps: 30, holdStart: 2.4, easeIn: 2.5, easeOut: 2.5, holdEnd: 2.6, dips: [{ at: 0.5, amount: 0.25, width: 0.2 }] });
const lerp = (a, b, u) => a + (b - a) * u;
const cam = (t) => { const u = glide(t), tgt = [lerp(6, 5, u), 1.8, lerp(10, -24, u)], dist = lerp(40, 26, u), azim = lerp(-0.25, 0.1, u), pitch = lerp(52, 44, u);
  return { tgt, yaw: azim, dist, pitchDeg: pitch, pos: polarCameraPos({ target: tgt, azim, pitchDeg: pitch, dist, time: t }) }; };
const chk = checkContinuity(cam, { duration: DUR, fps: 30 }); if (!chk.ok) console.warn('camera jumps', JSON.stringify(chk.issues).slice(0, 300));
H.setCameraController((t, dt, ctx) => { const c = cam(t); ctx.target.set(...c.tgt); ctx.camera.position.set(...c.pos); ctx.camera.lookAt(ctx.target); ctx.fitShadow(ctx.lights, ctx.target); });
// rises: front first, then each shelf row as the camera reaches it (timed to the narration), milk last
H.cue(0.3, () => { H.fold(entry); front.forEach((h, i) => H.fold(h, true, 0.1 + i * 0.08)); });
const rows = [5.5, -5.5, -16.5], rowAt = [1.0, 2.0, 3.0];
rows.forEach((z, k) => H.cue(rowAt[k], () => shelves.filter((s) => s.z === z).forEach((s, i) => H.fold(s.h, true, i * 0.12))));
H.cue(5.3, () => back.forEach((h, i) => H.fold(h, true, i * 0.15)));   // "the cold rooms ... are back there"
H.cue(10.2, () => H.fold(milk));                                         // "the one thing you came for"
H.start();
