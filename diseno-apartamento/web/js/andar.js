// La cámara: recorrido a la altura de los ojos por los espacios libres y vista de maqueta girando alrededor.
import * as THREE from 'three';
import { b64 } from './datos.js';

const RAD = Math.PI / 180, V3 = THREE.Vector3, lim = (v, a, b) => Math.max(a, Math.min(b, v)), suave = t => t * t * (3 - 2 * t), giro = a => ((a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
// p: dónde se para la persona, m: a dónde mira, h: ángulo horizontal
export const ESPACIOS = [
  { id: 'sala', nombre: 'Sala', area: 31.5, vistas: [{ t: 'Sofá, televisor y terraza', p: [5.3, 1.58, 4.78], m: [1.2, 1.0, 6.25], h: 80 }, { t: 'La ciudad desde la sala', p: [5.0, 1.58, 5.35], m: [-3, 1.12, 4.35], h: 78 }, { t: 'El televisor', p: [2.62, 1.55, 3.62], m: [2.22, 1.12, 7.8], h: 78 }, { t: 'Sentado en el sofá', p: [2.35, 1.14, 4.72], m: [2.0, 1.16, 7.7], h: 84 }, { t: 'Desde el ventanal hacia adentro', p: [.42, 1.6, 7.25], m: [4.9, 1.0, 3.1], h: 80 }] },
  { id: 'comedor', nombre: 'Comedor', area: 17.6, vistas: [{ t: 'La mesa y la bahía', p: [5.15, 1.58, 3.25], m: [1.2, 1.0, 1.25], h: 76 }, { t: 'Mesa, cuadros y aparador', p: [4.45, 1.58, 4.15], m: [2.5, .98, .55], h: 78 }] },
  { id: 'cocina', nombre: 'Cocina', area: 16.5, vistas: [{ t: 'Cocina completa', p: [6.2, 1.6, 3.98], m: [8.85, 1.02, .85], h: 82 }, { t: 'La isla', p: [5.35, 1.52, 4.0], m: [7.7, .86, 1.9], h: 66 }, { t: 'De frente al mesón', p: [7.9, 1.55, 3.45], m: [8.1, 1.2, .2], h: 84 }, { t: 'Desde la nevera hacia la bahía', p: [9.55, 1.6, 3.35], m: [6.7, 1.05, .9], h: 82 }] },
  { id: 'estudio', nombre: 'Estudio', area: 6.9, vistas: [{ t: 'Escritorio', p: [7.95, 1.58, 4.95], m: [7.25, 1.05, 7.2], h: 82 }, { t: 'Biblioteca y vidrio', p: [8.28, 1.58, 7.1], m: [6.55, 1.02, 5.1], h: 82 }] },
  { id: 'entrada', nombre: 'Entrada', area: 6.0, vistas: [{ t: 'Al entrar', p: [10.05, 1.6, 4.35], m: [9.0, 1.15, 7.3], h: 84 }, { t: 'La primera vista del apartamento', p: [9.9, 1.6, 4.1], m: [3.5, 1.05, 4.0], h: 74 }, { t: 'Puerta principal', p: [9.2, 1.6, 6.85], m: [9.85, 1.12, 3.9], h: 82 }, { t: 'Clóset de abrigos', p: [9.6, 1.55, 5.6], m: [9.75, 1.12, 7.6], h: 80, abre: ['abrigos_1', 'abrigos_2'] }] },
  { id: 'habitacion', nombre: 'Habitación', area: 27.5, vistas: [{ t: 'Cama y ciudad', p: [3.55, 1.6, 8.75], m: [-1.1, .92, 11.35], h: 80 }, { t: 'El televisor desde la cama', p: [.2, 1.08, 11.75], m: [.2, 1.26, 8.1], h: 84 }, { t: 'La cama de frente', p: [.15, 1.58, 8.55], m: [.2, .82, 12.3], h: 84 }, { t: 'Hacia el clóset', p: [-1.6, 1.6, 8.5], m: [2.3, .95, 11.7], h: 80 }, { t: 'Clóset por dentro', p: [2.45, 1.55, 10.2], m: [4.1, 1.1, 11.0], h: 84, abre: ['closet_1'] }] },
  { id: 'bano', nombre: 'Baño', area: 16.1, vistas: [{ t: 'Al entrar', p: [3.2, 1.6, 12.95], m: [.1, .98, 14.6], h: 80 }, { t: 'Tina con vista', p: [1.35, 1.6, 13.3], m: [-1.7, .72, 14.4], h: 78 }, { t: 'Lavamanos y espejo', p: [-.5, 1.58, 13.05], m: [1.7, 1.08, 15.2], h: 82 }] },
  { id: 'pasillo', nombre: 'Pasillo', area: 2.9, vistas: [{ t: 'Hacia la habitación', p: [5.05, 1.6, 7.4], m: [5.08, 1.2, 10.2], h: 74 }] },
  { id: 'social', nombre: 'Baño social', area: 3.6, vistas: [{ t: 'Al entrar', p: [4.78, 1.6, 10.62], m: [5.65, 1.02, 12.2], h: 86, abre: ['puerta_social'] }] },
  { id: 'ropas', nombre: 'Ropas', area: 4.2, vistas: [{ t: 'Lavado', p: [5.95, 1.6, 8.3], m: [6.95, 1.02, 9.75], h: 88, abre: ['puerta_lav'] }, { t: 'Tablero y calentador', p: [6.55, 1.58, 9.35], m: [6.5, 1.35, 8.0], h: 82, abre: ['tablero'] }] },
  { id: 'balcon', nombre: 'Terraza', area: 22.5, vistas: [{ t: 'La vista', p: [-1.5, 1.62, 4.4], m: [-40, -7.5, -4], h: 84 }, { t: 'Terraza y bahía', p: [-.95, 1.6, 7.1], m: [-1.95, .85, 2.0], h: 82 }, { t: 'Hacia el sur', p: [-.9, 1.6, .5], m: [-1.7, .8, 5.6], h: 82 }] },
];
// En qué espacio cae un punto, según los rectángulos de cada cuarto
let CUARTOS = null; const NOMBRE = { lav: 'ropas', abrigos: 'entrada', closet: 'habitacion', hab: 'habitacion' };
export function cuartoEn(x, z) {
  for (const k in CUARTOS) for (const [x0, x1, z0, z1] of CUARTOS[k]) if (x > x0 && x < x1 && z > z0 && z < z1) return k === 'sala' ? z < 3.75 && x < 5.9 ? 'comedor' : x > 8.67 ? 'entrada' : 'sala' : NOMBRE[k] || k;
  return x < 0 && z < 7.9 ? 'balcon' : 'sala';
}

// Celdas por donde se puede pasar (ok) y a cuántas celdas queda el estorbo más cercano (lib)
export function despeja(n, tapa = []) {
  const b = b64(n.bits), N = n.w * n.h; n.ok = new Uint8Array(N); for (let i = 0; i < N; i++) n.ok[i] = b[i >> 3] >> (7 - (i & 7)) & 1;
  for (const [x0, x1, z0, z1] of tapa) for (let j = Math.max(0, Math.floor((z0 - n.z0) / n.paso)); j <= Math.min(n.h - 1, Math.floor((z1 - n.z0) / n.paso)); j++) for (let i = Math.max(0, Math.floor((x0 - n.x0) / n.paso)); i <= Math.min(n.w - 1, Math.floor((x1 - n.x0) / n.paso)); i++) n.ok[j * n.w + i] = 0;
  const D = n.lib = new Uint8Array(N).fill(255), q = []; for (let i = 0; i < N; i++) if (!n.ok[i]) { D[i] = 0; q.push(i); } for (let k = 0; k < q.length; k++) { const i = q[k], x = i % n.w, d = D[i] + 1; if (d > 12) continue; for (const [a, o] of [[x > 0, -1], [x < n.w - 1, 1], [true, -n.w], [true, n.w]]) { const j = i + o; if (a && j >= 0 && j < N && D[j] > d) { D[j] = d; q.push(j); } } } return n;
}

export class Camara {
  constructor(J, piezas) {
    CUARTOS = J.cuartos; this.pasos = J.pasos; this.pz = piezas; this.cam = new THREE.PerspectiveCamera(60, 1, .045, 70); this.lejos = new THREE.PerspectiveCamera(60, 1, 4, 60000); this.modo = 'pie'; this.pos = new V3(5.3, 1.58, 4.78); this.yaw = 0; this.pit = 0; this.hf = 78; this.zoom = 1; this.vy = this.vp = 0; this.asp = 1; this.vw = this.vh = 1; this.tecla = new Set(); this.vel = new V3();
    this.orb = { t: new V3(3.6, 0, 7.75), az: 0, el: 90, d: 23, f: 47, r: .92, min: 6 }; this.vaz = this.vel_ = this.desp = 0; this.viaje = null; this.reducido = matchMedia('(prefers-reduced-motion: reduce)').matches;
    this.nav = despeja(J.nav);
    this.mira(...ESPACIOS[0].vistas[0].m);
  }
  mira(x, y, z) { const d = new V3(x, y, z).sub(this.pos); this.yaw = Math.atan2(-d.x, -d.z); this.pit = Math.atan2(d.y, Math.hypot(d.x, d.z)); }
  static rumbo(p, m) { const d = [m[0] - p[0], m[1] - p[1], m[2] - p[2]]; return [Math.atan2(-d[0], -d[2]), Math.atan2(d[1], Math.hypot(d[0], d[2]))]; }
  // ángulo vertical a partir del horizontal que se quiere ver en la parte libre de la pantalla (vw, vh = fracción sin paneles)
  vfov(h) { const t = Math.min(Math.tan(h * RAD / 2) / (this.asp * this.vw), Math.tan((this.asp * this.vw < this.vh ? 84 : 78) * RAD / 2) / this.vh); return 2 * Math.atan(t) / RAD; }
  forb(f) { const a = this.asp * this.vw / this.vh; return 2 * Math.atan(Math.tan(f * RAD / 2) * Math.max(1, this.orb.r / a) / this.vh) / RAD; }
  celda(x, z) { const n = this.nav, i = Math.floor((x - n.x0) / n.paso), j = Math.floor((z - n.z0) / n.paso); return i < 0 || j < 0 || i >= n.w || j >= n.h ? -1 : j * n.w + i; }
  libre(x, z) { const c = this.celda(x, z); return c >= 0 && !!this.nav.ok[c]; }
  cerca(x, z, R = 1.2) { if (this.libre(x, z)) return [x, z]; const n = this.nav; let m = null, d = R; for (let r = 1; r * n.paso < R && !m; r++) for (let a = 0; a < 8 * r; a++) { const t = a / (8 * r) * 2 * Math.PI, u = x + Math.cos(t) * r * n.paso, v = z + Math.sin(t) * r * n.paso; if (this.libre(u, v)) { m = [u, v]; break; } } return m; }
  camino(a, b) {
    const n = this.nav, s = this.cerca(...a), f = this.cerca(...b); if (!s || !f) return null; const S = this.celda(...s), F = this.celda(...f), N = n.w * n.h, G = new Float32Array(N).fill(1e9), P = new Int32Array(N).fill(-1), H = []; const h = i => Math.hypot(i % n.w - F % n.w, (i / n.w | 0) - (F / n.w | 0));
    const mete = (i, c) => { let k = H.length; H.push([c, i]); while (k > 0) { const p = k - 1 >> 1; if (H[p][0] <= H[k][0]) break; [H[p], H[k]] = [H[k], H[p]]; k = p; } }, saca = () => { const t = H[0], u = H.pop(); if (H.length) { H[0] = u; let k = 0; for (;;) { let c = 2 * k + 1; if (c >= H.length) break; if (c + 1 < H.length && H[c + 1][0] < H[c][0]) c++; if (H[k][0] <= H[c][0]) break; [H[k], H[c]] = [H[c], H[k]]; k = c; } } return t[1]; };
    G[S] = 0; mete(S, 0); while (H.length) { const i = saca(); if (i === F) break; const x = i % n.w; for (let dz = -1; dz <= 1; dz++) for (let dx = -1; dx <= 1; dx++) { if (!dx && !dz || x + dx < 0 || x + dx >= n.w) continue; const j = i + dx + dz * n.w; if (j < 0 || j >= N || !n.ok[j]) continue; const c = G[i] + Math.hypot(dx, dz) * (1 + 2.2 / (n.lib[j] + .5)); if (c < G[j] - 1e-4) { G[j] = c; P[j] = i; mete(j, c + h(j)); } } }
    if (P[F] < 0 && S !== F) return null; let L = []; for (let i = F; i >= 0; i = P[i]) L.push([n.x0 + (i % n.w + .5) * n.paso, n.z0 + ((i / n.w | 0) + .5) * n.paso]); L.reverse();
    const ve = (p, q) => { const d = Math.hypot(q[0] - p[0], q[1] - p[1]), k = Math.ceil(d / .03); for (let i = 1; i < k; i++) { const c = this.celda(p[0] + (q[0] - p[0]) * i / k, p[1] + (q[1] - p[1]) * i / k); if (c < 0 || n.lib[c] < 2) return false; } return true; };
    const C = [a.slice()]; let i = 0; while (i < L.length - 1) { let j = L.length - 1; while (j > i + 1 && !ve(L[i], L[j])) j--; C.push(L[j]); i = j; } C[C.length - 1] = f; if (this.libre(...b)) C[C.length - 1] = b.slice(); else C.push(b.slice()); let Q = C; for (let k = 0; k < 4; k++) { const R = [Q[0]]; for (let i = 0; i < Q.length - 1; i++) { const p = Q[i], q = Q[i + 1]; if (i > 0) R.push([p[0] * .75 + q[0] * .25, p[1] * .75 + q[1] * .25]); if (i < Q.length - 2) R.push([p[0] * .25 + q[0] * .75, p[1] * .25 + q[1] * .75]); } R.push(Q[Q.length - 1]); Q = R; }
    return Q;
  }

  // ------------------------------------------------------------- viajes
  // Como en la fotografía de interiores: al mirar un poco hacia abajo o hacia arriba se desplaza el encuadre en vez de
  // inclinar la cámara, y así las paredes se ven derechas. «d» es ese desplazamiento, en fracción del alto de la pantalla.
  estado() { const q = new THREE.Quaternion(), e = new THREE.Euler(0, 0, 0, 'YXZ'); if (this.modo === 'pie') { const f = this.vfov(this.hf * this.zoom), s = .235 * Math.tanh(this.pit / .235); q.setFromEuler(e.set(this.pit - s, this.yaw, 0)); return { p: this.pos.clone(), q, f, d: -Math.tan(s) / Math.tan(f * RAD / 2) / 2 }; } const o = this.orb; q.setFromEuler(e.set(-o.el * RAD, o.az * RAD, 0)); return { p: new V3(0, 0, 1).applyQuaternion(q).multiplyScalar(o.d).add(o.t), q, f: this.forb(o.f), d: 0 }; }
  // Camina hasta un punto y termina mirando a «m»
  camina(p, m, h = 78, alLlegar) {
    if (this.modo !== 'pie' || this.reducido) return this.vuela(() => { this.modo = 'pie'; this.pos.set(...p); this.hf = h; this.zoom = 1; if (m) this.mira(...m); }, alLlegar);
    const C = this.camino([this.pos.x, this.pos.z], [p[0], p[2]]); if (!C) return this.vuela(() => { this.pos.set(...p); this.hf = h; this.zoom = 1; if (m) this.mira(...m); }, alLlegar);
    const S = [0]; for (let i = 1; i < C.length; i++) S.push(S[i - 1] + Math.hypot(C[i][0] - C[i - 1][0], C[i][1] - C[i - 1][1])); const L = S[S.length - 1], fin = m ? Camara.rumbo(p, m) : null, dg = fin ? Math.abs(giro(fin[0] - this.yaw)) : 0;
    for (const [id, x0, x1, z0, z1] of this.pasos) if (!this.pz.abierta(id) && C.some((c, i) => { const b = C[i + 1] || c; for (let k = 0; k < 1; k += .1) { const x = c[0] + (b[0] - c[0]) * k, z = c[1] + (b[1] - c[1]) * k; if (x > x0 - .08 && x < x1 + .08 && z > z0 - .08 && z < z1 + .08) return true; } return false; })) this.pz.abre(id);
    this.viaje = { tipo: 'pie', C, S, L, t: 0, T: lim(L / 2.1 + .45, Math.max(.7, dg * .55), 5.6), fin, h0: this.hf, z0: this.zoom, h, y0: this.pos.y, y1: p[1], yaw0: this.yaw, pit0: this.pit, alLlegar }; this.vy = this.vp = 0;
  }
  // Vuelo directo entre dos estados cualesquiera
  vuela(cambia, alLlegar, T) { const a = this.estado(); cambia(); const b = this.estado(), d = a.p.distanceTo(b.p); this.vy = this.vp = this.vaz = 0; if (this.reducido) { this.viaje = null; alLlegar?.(); this.corte?.(); return; } this.viaje = { tipo: 'vuelo', a, b, t: 0, T: T || lim(.7 + d * .13, .8, 2.6), alLlegar }; }
  llega() { const v = this.viaje; this.viaje = null; v?.alLlegar?.(); }
  paso(dt) {
    let mov = false; const v = this.viaje; let s = null;
    if (v) {
      mov = true; v.t = Math.min(1, v.t + dt / v.T);
      if (v.tipo === 'vuelo') { const k = v.t < .5 ? 4 * v.t ** 3 : 1 - (2 - 2 * v.t) ** 3 / 2; s = { p: v.a.p.clone().lerp(v.b.p, k), q: v.a.q.clone().slerp(v.b.q, k), f: v.a.f + (v.b.f - v.a.f) * k, d: v.a.d + (v.b.d - v.a.d) * k }; }
      else { const k = v.L > .05 ? suave(v.t) : 1, d = k * v.L, pt = d => { let i = 1; while (i < v.S.length - 1 && v.S[i] < d) i++; const u = v.S[i] > v.S[i - 1] ? lim((d - v.S[i - 1]) / (v.S[i] - v.S[i - 1]), 0, 1) : 1; return [v.C[i - 1][0] + (v.C[i][0] - v.C[i - 1][0]) * u, v.C[i - 1][1] + (v.C[i][1] - v.C[i - 1][1]) * u]; }; const p = pt(d), e = suave(v.t); this.pos.set(p[0], v.y0 + (v.y1 - v.y0) * e + (v.L > 1 ? Math.sin(d * 4.4) * .008 * Math.sin(v.t * Math.PI) : 0), p[1]); this.hf = v.h0 + (v.h - v.h0) * e; this.zoom = v.z0 + (1 - v.z0) * e;
        let y1, p1; const q = pt(Math.min(v.L, d + .8)), qx = q[0] - p[0], qz = q[1] - p[1], ad = v.L > .9 && Math.hypot(qx, qz) > .25 ? Math.atan2(-qx, -qz) : null; if (ad !== null) { v.yd = v.yd === undefined ? ad : v.yd + giro(ad - v.yd) * (1 - Math.exp(-dt * 7)); }
        const w = v.fin ? suave(lim((v.t - (v.L > .9 ? .45 : 0)) / (v.L > .9 ? .55 : 1), 0, 1)) : 0, w0 = v.L > .9 ? suave(lim(v.t / .4, 0, 1)) : 0, base = v.yd !== undefined ? v.yaw0 + giro(v.yd - v.yaw0) * w0 : v.yaw0, pb = v.pit0 * (1 - w0) + -.09 * w0; y1 = v.fin ? base + giro(v.fin[0] - base) * w : base; p1 = v.fin ? pb + (v.fin[1] - pb) * w : pb; this.yaw = y1; this.pit = p1; }
      if (v.t >= 1) { if (v.tipo === 'vuelo') s = null; this.llega(); }
    } else if (this.modo === 'pie') {
      const T = this.tecla, f = (T.has('w') ? 1 : 0) - (T.has('s') ? 1 : 0), l = (T.has('d') ? 1 : 0) - (T.has('a') ? 1 : 0), r = (T.has('q') ? 1 : 0) - (T.has('e') ? 1 : 0), u = this.vel, k = 1 - Math.exp(-dt * 9), sp = T.has('shift') ? 2.6 : 1.5, sy = Math.sin(this.yaw), cy = Math.cos(this.yaw), n = Math.hypot(f, l) || 1;
      u.x += ((-sy * f + cy * l) / n * sp - u.x) * k; u.z += ((-cy * f - sy * l) / n * sp - u.z) * k; if (r) { this.yaw += r * 1.5 * dt; mov = true; }
      if (Math.hypot(u.x, u.z) > .01) { const x = this.pos.x + u.x * dt, z = this.pos.z + u.z * dt; if (this.libre(x, z)) this.pos.set(x, this.pos.y, z); else if (this.libre(x, this.pos.z)) this.pos.x = x; else if (this.libre(this.pos.x, z)) this.pos.z = z; else if (!this.libre(this.pos.x, this.pos.z)) { const c = this.cerca(this.pos.x, this.pos.z); if (c) { this.pos.x += (c[0] - this.pos.x) * k; this.pos.z += (c[1] - this.pos.z) * k; } } this.pos.y += (1.58 - this.pos.y) * k; mov = true; } else u.set(0, 0, 0);
      if (Math.abs(this.vy) + Math.abs(this.vp) > .002) { this.yaw += this.vy * dt; this.pit = lim(this.pit + this.vp * dt, -1.35, 1.2); const e = Math.exp(-dt * 7); this.vy *= e; this.vp *= e; mov = true; }
    } else if (Math.abs(this.vaz) + Math.abs(this.vel_) > .05) { const o = this.orb, e = Math.exp(-dt * 6); o.az += this.vaz * dt; o.el = lim(o.el + this.vel_ * dt, o.min, 90); this.vaz *= e; this.vel_ *= e; mov = true; }
    s ||= this.estado(); { const u = this.ult; if (!u || u.p.distanceToSquared(s.p) > 1e-9 || Math.abs(u.q.dot(s.q)) < 1 - 1e-9 || Math.abs(u.f - s.f) > 1e-4 || Math.abs(u.d - s.d) > 1e-5) mov = true; this.ult = { p: s.p.clone(), q: s.q.clone(), f: s.f, d: s.d }; } this.desp = s.d; for (const c of [this.cam, this.lejos]) { c.position.copy(s.p); c.quaternion.copy(s.q); c.fov = s.f; c.aspect = this.asp; c.updateProjectionMatrix(); c.updateMatrixWorld(); } this.cam.near = this.modo === 'pie' && !v ? .045 : .2; return mov;
  }
  // ------------------------------------------------------------- gestos
  arrastra(dx, dy, alto, dt) {
    if (this.viaje?.tipo === 'vuelo') return; if (this.viaje) { this.viaje = null; }
    if (this.modo === 'pie') { const k = this.vfov(this.hf * this.zoom) * RAD / alto * 1.05; this.yaw += dx * k; this.pit = lim(this.pit + dy * k, -1.35, 1.2); if (dt > 0) { this.vy = this.vy * .6 + dx * k / dt * .4; this.vp = this.vp * .6 + dy * k / dt * .4; } }
    else { const o = this.orb, k = 200 / alto; o.az -= dx * k; o.el = lim(o.el + dy * k * .7, o.min, 90); if (dt > 0) { this.vaz = this.vaz * .6 - dx * k / dt * .4; this.vel_ = this.vel_ * .6 + dy * k * .7 / dt * .4; } }
  }
  desplaza(dx, dy, alto) { if (this.modo === 'pie') return; const o = this.orb, k = 2 * o.d * Math.tan(this.forb(o.f) * RAD / 2) / alto, a = o.az * RAD, s = Math.sin(o.el * RAD) * .7 + .3; o.t.x = lim(o.t.x - (dx * Math.cos(a) + dy * Math.sin(a) / s) * k, -3.2, 10.4); o.t.z = lim(o.t.z - (-dx * Math.sin(a) + dy * Math.cos(a) / s) * k, 0, 15.5); }
  acerca(f) { if (this.viaje) return; if (this.modo === 'pie') this.zoom = lim(this.zoom * f, .38, 1.22); else this.orb.d = lim(this.orb.d * f, 3, 90); }
}
