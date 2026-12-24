// Partes móviles (puertas, cajones, gavetas): animación, reglas para que no se estorben, selección con el puntero y resaltado.
import * as THREE from 'three';
import { U, GLSL_NODO } from './sombreado.js';
import { posa } from './motor.js';

const V3 = THREE.Vector3, PASA = new Set(['lux', 'vidrio_baranda', 'velo']), TIRADOR = new Set(['acero', 'acero_osc', 'acero_mate', 'laton', 'negro', 'hierro']);
// reflejos que cambian cuando se mueve algo: los de su cuarto, y los de los dos lados si es una puerta entre espacios
const SONDA = { sala: 'sala', comedor: 'sala', cocina: 'cocina', estudio: 'estudio', entrada: 'entrada', pasillo: 'lav', habitacion: 'hab', bano: 'bano', balcon: 'balcon' }, REFLEJA = { puerta_balcon: ['sala', 'balcon'], vent_com_n: ['sala', 'balcon'], vent_com_s: ['sala', 'balcon'], puerta_hab: ['pasillo', 'hab'], puerta_bano: ['hab', 'bano'], puerta_lav: ['pasillo', 'lav'], puerta_social: ['pasillo', 'social'], puerta_estudio: ['estudio'], sanitario_social: ['social'] };
export class Piezas {
  constructor(J, motor) {
    this.J = J; this.motor = motor; const n = this.n = J.nodos.length; this.ix = Object.fromEntries(J.nodos.map((q, i) => [q.id, i])); this.it = Object.fromEntries(J.items.map((q, i) => [q.id, i]));
    this.t = new Float32Array(n); this.a = new Float32Array(n); this.meta = new Float32Array(n); this.ini = new Float32Array(n); this.fase = new Float32Array(n).fill(1); this.M = Array.from({ length: n + 1 }, () => new THREE.Matrix4()); this.inv = Array.from({ length: n + 1 }, () => new THREE.Matrix4()); this.cola = [];
    J.nodos.forEach((q, i) => { this.t[i] = this.a[i] = this.meta[i] = q.ini || 0; q.hijos = J.nodos.filter(z => z.req?.includes(q.id)).map(z => z.id); q.anti = J.choques.filter(c => c.includes(q.id)).map(c => c[0] === q.id ? c[1] : c[0]); q.piezas = []; });
    this.P = J.piezas.map(([g, i, n, k, it, cfg, ...b]) => { const p = { g: J.grupos[g], i0: i * 3, n: n * 3, k, it, cfg, lo: b.slice(0, 3), hi: b.slice(3, 6) }; if (k) J.nodos[k - 1].piezas.push(p); return p; });
    this.pone(true); this.creaMarca(); this.creaPuntos(); this.alCambiar = null;
  }
  matriz(i, t, m) { return posa(this.J.nodos[i], t, m); }
  pone(todo) { const D = this.motor.nodoD; for (let i = 0; i < this.n; i++) { if (!todo && this.fase[i] >= 1 && !this._u?.has(i)) continue; const m = this.matriz(i, this.t[i], this.M[i + 1]); m.toArray(D, (i + 1) * 16); this.inv[i + 1].copy(m).invert(); } this.motor.apertura.set(this.t); this.motor.nodoT.needsUpdate = true; this.motor.sucio.sombra = true; this.motor.n = 0; }
  abierta(id) { return this.meta[this.ix[id]] > .5; }
  mueve(id, v, espera = 0) {
    const i = this.ix[id]; if (i === undefined || (this.meta[i] === v && !this.cola.some(c => c.i === i))) return; this.cola = this.cola.filter(c => c.i !== i); this.meta[i] = v; const ya = () => { this.a[i] = this.t[i]; this.fase[i] = 0; }; if (espera > 0) this.cola.push({ i, s: espera, ya }); else ya(); this.alCambiar?.(id, v);
  }
  // Abre respetando lo que estorba y lo que tiene que estar abierto antes
  abre(id) { const q = this.J.nodos[this.ix[id]]; let e = 0; for (const a of q.anti) if (this.abierta(a)) { this.cierra(a); e = .55; } for (const r of q.req || []) if (!this.abierta(r)) { this.abre(r); e = Math.max(e, .7); } this.mueve(id, 1, e); }
  cierra(id) { const q = this.J.nodos[this.ix[id]]; let e = 0; for (const h of q.hijos) if (!h.startsWith('brk_') && this.abierta(h)) { this.cierra(h); e = .6; }   // cerrar la puerta del tablero no baja los breakers
    this.mueve(id, 0, e); }
  cambia(id) { this.abierta(id) ? this.cierra(id) : this.abre(id); return this.abierta(id); }
  // «todo»: abre lo que cabe abierto al mismo tiempo; de dos que se estorban gana la primera
  todo(si, filtro = () => true) { const L = this.J.nodos.filter(filtro); if (!si) { for (const q of L) if (this.abierta(q.id)) this.cierra(q.id); return; } const ya = new Set(); for (const q of [...L].sort((a, b) => (a.req ? 1 : 0) - (b.req ? 1 : 0))) { if (q.anti.some(a => ya.has(a) || (this.abierta(a) && !filtro(this.J.nodos[this.ix[a]])))) continue; if (q.req?.some(r => !ya.has(r) && !this.abierta(r))) continue; ya.add(q.id); } let k = 0; for (const id of ya) if (!this.abierta(id)) { const q = this.J.nodos[this.ix[id]]; for (const a of q.anti) if (this.abierta(a)) this.cierra(a); this.mueve(id, 1, .04 * k++ + (q.req ? .7 : 0)); } }
  inicio() { this.J.nodos.forEach(q => { const v = q.ini || 0; if (v > .5) this.mueve(q.id, v); else this.cierra(q.id); }); }
  paso(dt) {
    for (const c of this.cola) c.s -= dt; const l = this.cola.filter(c => c.s <= 0); if (l.length) { this.cola = this.cola.filter(c => c.s > 0); l.forEach(c => c.ya()); }
    let mueve = this.cola.length > 0; const u = this._u = new Set(); for (let i = 0; i < this.n; i++) if (this.fase[i] < 1) { const q = this.J.nodos[i], T = this.brusco ? .001 : q.tipo === 'desliza' ? .62 : Math.abs(q.eje[1]) > .5 && q.piezas.length && q.id.startsWith('puerta') ? .95 : .72; this.fase[i] = Math.min(1, this.fase[i] + dt / T); const f = this.fase[i], s = f < .5 ? 4 * f * f * f : 1 - (2 - 2 * f) ** 3 / 2; this.t[i] = this.a[i] + (this.meta[i] - this.a[i]) * s; u.add(i); mueve = true; }
    if (u.size) { this.pone(); for (const i of u) if (this.fase[i] >= 1) { const q = this.J.nodos[i]; for (const s of REFLEJA[q.id] || [SONDA[q.hab] || 'sala']) this.motor.sondaS[this.J.sondas.indexOf(s)].sucia = true; } } return mueve;
  }

  // ------------------------------------------------------------- selección con rayo
  rayo(o, d, { corte = 99, techo = true, lejos = 60, pasa = null } = {}) {
    let mejor = null, T = lejos, bi = 0, bu = 0, bv = 0; const O = new V3(), D = new V3(), e = 1e-9;
    for (const p of this.P) {
      const g = p.g; if (PASA.has(g.m) || g.z === 'losa' || (!techo && (g.z === 'cielo' || g.z === 'corredor')) || (g.m.startsWith('vidrio') && !p.k) || (pasa && p.k && pasa.has(this.J.nodos[p.k - 1].id))) continue; const inv = this.inv[p.k]; if (p.k) { O.copy(o).applyMatrix4(inv); D.copy(d).transformDirection(inv); } else { O.copy(o); D.copy(d); }
      let a = 0, b = T; for (let i = 0; i < 3; i++) { const q = D.getComponent(i), w = O.getComponent(i), x = (p.lo[i] - .002 - w) / (Math.abs(q) < e ? e : q), y = (p.hi[i] + .002 - w) / (Math.abs(q) < e ? e : q); a = Math.max(a, Math.min(x, y)); b = Math.min(b, Math.max(x, y)); } if (a > b) continue;
      const V = g.geo.attributes.position.array, I = g.geo.index.array, ox = O.x, oy = O.y, oz = O.z, dx = D.x, dy = D.y, dz = D.z;
      for (let i = p.i0, f = p.i0 + p.n; i < f; i += 3) {
        const A = I[i] * 3, B = I[i + 1] * 3, C = I[i + 2] * 3, ax = V[A], ay = V[A + 1], az = V[A + 2], ux = V[B] - ax, uy = V[B + 1] - ay, uz = V[B + 2] - az, vx = V[C] - ax, vy = V[C + 1] - ay, vz = V[C + 2] - az, px = dy * vz - dz * vy, py = dz * vx - dx * vz, pz = dx * vy - dy * vx, det = ux * px + uy * py + uz * pz; if (det > -1e-12 && det < 1e-12) continue;
        const k = 1 / det, tx = ox - ax, ty = oy - ay, tz = oz - az, u = (tx * px + ty * py + tz * pz) * k; if (u < 0 || u > 1) continue; const qx = ty * uz - tz * uy, qy = tz * ux - tx * uz, qz = tx * uy - ty * ux, v = (dx * qx + dy * qy + dz * qz) * k; if (v < 0 || u + v > 1) continue; const t = (vx * qx + vy * qy + vz * qz) * k; if (t < .02 || t >= T) continue;
        const y = o.y + d.y * t; if (y > corte) continue; T = t; mejor = p; bi = i; bu = u; bv = v;
      }
    }
    return mejor && { p: mejor, i: bi, u: bu, v: bv, d: T, x: o.clone().addScaledVector(d, T), nodo: mejor.k ? this.J.nodos[mejor.k - 1] : null, item: mejor.it ? this.J.items[mejor.it - 1] : null };
  }

  // en qué parte del mapa de luz cayó un rayo
  luzEn(r) { const g = r.p.g.geo, L = g.attributes.luz.array, I = g.index.array, a = I[r.i] * 2, b = I[r.i + 1] * 2, c = I[r.i + 2] * 2, w = 1 - r.u - r.v; return [0, 1].map(k => (L[a + k] * w + L[b + k] * r.u + L[c + k] * r.v) / 65536); }

  // ------------------------------------------------------------- resaltado
  creaMarca() {
    this.gan = { value: 1 }; this.fz = { value: 0 }; const mat = c => new THREE.ShaderMaterial({ uniforms: { uNodos: U.uNodos, uCorte: U.uCorte, uGan: this.gan, uFz: this.fz, uC: { value: new THREE.Color(c) } }, vertexShader: `attribute vec4 tinte; ${GLSL_NODO} varying vec3 vN, vP; void main(){ mat4 m = nodo(tinte.a); vec4 w = m * vec4(position, 1.); vP = w.xyz; vN = mat3(m) * normal; gl_Position = projectionMatrix * viewMatrix * vec4(w.xyz + (cameraPosition - w.xyz) * .0016, 1.); }`, fragmentShader: 'uniform vec3 uC; uniform float uGan, uFz, uCorte; varying vec3 vN, vP; void main(){ if (vP.y > uCorte) discard; float f = 1. - abs(dot(normalize(vN), normalize(cameraPosition - vP))); gl_FragColor = vec4(uC * uGan * uFz * (.075 + .55 * f * f * f), 0.); }', transparent: true, premultipliedAlpha: true, forceSinglePass: true, depthWrite: false, side: THREE.DoubleSide }); // alfa 0: solo suma luz, no tapa lo de atrás
    this.marcaG = new THREE.Group(); this.marcaM = mat('#ff9a4a'); this.motor.encima.add(this.marcaG); this.clave = null;
  }
  // piezas de una parte móvil o de un objeto completo
  marca(q) { const c = q ? q.id : null; if (c === this.clave) return false; this.clave = c; this.marcaG.clear(); if (q) { const i = q.piezas ? null : this.it[q.id] + 1; for (const p of q.piezas || this.P.filter(p => p.it === i)) { if (p.g.m === 'lux') continue; if (!p.marca) { const s = p.g.geo, g = new THREE.BufferGeometry(); g.setAttribute('position', s.attributes.position); g.setAttribute('normal', s.attributes.normal); g.setAttribute('tinte', s.attributes.tinte); g.setIndex(s.index); g.setDrawRange(p.i0, p.n); p.marca = new THREE.Mesh(g, this.marcaM); p.marca.frustumCulled = false; } this.marcaG.add(p.marca); } } this.motor.n = 0; return true; }
  caja(q) { const b = new THREE.Box3(), i = q.piezas ? null : this.it[q.id] + 1, v = new V3(); for (const p of q.piezas || this.P.filter(p => p.it === i)) { if (p.g.m === 'lux') continue; for (let k = 0; k < 8; k++) b.expandByPoint(v.set(k & 1 ? p.hi[0] : p.lo[0], k & 2 ? p.hi[1] : p.lo[1], k & 4 ? p.hi[2] : p.lo[2]).applyMatrix4(this.M[p.k])); } return b; }

  // ------------------------------------------------------------- puntos sobre lo que se abre
  creaPuntos() {
    const n = this.n, P = new Float32Array(n * 3), K = new Float32Array(n * 4); this.J.nodos.forEach((q, i) => {
      const vol = p => p.hi.reduce((s, h, j) => s * (h - p.lo[j] + .004), 1), t = q.piezas.filter(p => TIRADOR.has(p.g.m) && Math.max(...p.hi.map((h, j) => h - p.lo[j])) < .62).sort((a, b) => vol(a) - vol(b)), L = t.length ? t.slice(0, 1) : q.piezas, lo = [9, 9, 9], hi = [-9, -9, -9]; for (const p of L) for (let j = 0; j < 3; j++) { lo[j] = Math.min(lo[j], p.lo[j]); hi[j] = Math.max(hi[j], p.hi[j]); } q.punto = lo.map((v, j) => (v + hi[j]) / 2); P.set(q.punto, i * 3); K.set([0, 0, 0, i + 1], i * 4); });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('tinte', new THREE.BufferAttribute(K, 4)); this.uP = { uNodos: U.uNodos, uCorte: U.uCorte, uGan: this.gan, uTam: { value: 14 }, uOp: { value: 0 } };
    const m = new THREE.ShaderMaterial({ uniforms: this.uP, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, vertexShader: `attribute vec4 tinte; ${GLSL_NODO} uniform float uTam, uCorte; varying float vA; void main(){ vec4 w = nodo(tinte.a) * vec4(position, 1.); vec3 c = cameraPosition - w.xyz; float d = length(c); w.xyz += c / d * min(.09, d * .3); vA = smoothstep(6.5, 4.2, d) * step(w.y, uCorte); gl_Position = projectionMatrix * viewMatrix * w; gl_PointSize = uTam * clamp(2.4 / d, .62, 1.15); if (vA < .01) gl_Position = vec4(2., 2., 2., 1.); }`,
      fragmentShader: 'uniform float uGan, uOp; varying float vA; void main(){ float r = length(gl_PointCoord - .5) * 2.; float an = smoothstep(1., .86, r) * smoothstep(.56, .70, r), c = smoothstep(.36, .24, r), s = smoothstep(1., .5, r) * .34; float a = max(max(an, c), s) * uOp * vA; gl_FragColor = vec4(vec3(1., .97, .93) * uGan * max(an, c) * uOp * vA, a); }' });
    this.puntos = new THREE.Points(g, m); this.puntos.frustumCulled = false; this.puntos.visible = false; this.motor.encima.add(this.puntos);
  }
  verPuntos(v) { this.puntos.visible = v; this.uP.uOp.value = v ? .92 : 0; this.motor.n = 0; }
}
