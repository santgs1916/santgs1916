// El bulldog francés y el gato bengalí viven en el apartamento: acompañan a la visita, comen, juegan, trepan y duermen.
// Cada uno sigue un «guion» (una función que va entregando esperas); el movimiento fino está en animal.js y el dibujo en pelaje.js.
import * as THREE from 'three';
import { Animal, giro, lim } from './animal.js';
import { Cuerpo, texturas } from './pelaje.js';
import { Camara, cuartoEn, despeja } from './andar.js';

const V3 = THREE.Vector3, azar = (a = 1, b = 0) => b + Math.random() * (a - b), entre = (a, b) => a + Math.random() * (b - a), rumbo = (dx, dz) => Math.atan2(-dz, dx), elige = L => L[Math.floor(Math.random() * L.length)], ABAJO = new V3(0, -1, 0);
export const RAZA = { bulldog: { n: 'Bulldog francés', el: 'el bulldog', que: 'el perro' }, bengali: { n: 'Gato bengalí', el: 'el gato', que: 'el gato' } };
const LUGAR = { sala: 'la sala', comedor: 'el comedor', cocina: 'la cocina', estudio: 'el estudio', entrada: 'la entrada', pasillo: 'el pasillo', habitacion: 'la habitación', bano: 'el baño', social: 'el baño social', ropas: 'la zona de ropas', balcon: 'la terraza' };
const ABIERTO = new Set(['sala', 'comedor', 'cocina', 'entrada', 'balcon']);   // espacios que se ven entre sí
// Donde al gato le gusta subirse. piso: desde dónde salta · r: hacia dónde queda mirando
const ALTOS = {
  chaise: { q: 'sala', p: [1.30, 5.28], piso: [1.30, 6.18], r: -1.15, t: 'en el sofá', en: ['dormido', 'pan', 'echado'] },
  sofa: { q: 'sala', p: [2.95, 4.74], piso: [2.95, 5.40], r: -1.9, t: 'en el sofá', en: ['pan', 'echado', 'dormido'] },
  sillon: { q: 'sala', p: [4.50, 5.88], piso: [3.86, 5.88], r: 2.6, t: 'en el sillón', en: ['dormido', 'pan'] },
  torre: { q: 'comedor', y: .63, p: [.52, 2.79], piso: [1.12, 2.86], r: 1.35, t: 'en su rascador', en: ['pan', 'echado'] },
  mirador: { q: 'comedor', y: 1.24, p: [.34, 2.72], piso: [1.12, 2.86], por: [.52, 2.80], r: .5, t: 'en el mirador de su rascador', en: ['dormido', 'sentado', 'dormido'] },
  cama: { q: 'habitacion', y: .62, p: [.62, 10.92], piso: [1.48, 10.92], r: 1.9, t: 'en la cama', en: ['dormido', 'pan', 'echado'] },
  banca: { q: 'habitacion', p: [-.10, 9.97], piso: [-.10, 9.42], r: .15, t: 'en la banca de la cama', en: ['pan', 'echado'] },
  poltrona: { q: 'habitacion', p: [-1.24, 9.30], piso: [-.55, 9.36], r: -.6, t: 'en la poltrona', en: ['dormido', 'pan'] },
  zapatero: { q: 'entrada', p: [10.17, 5.72], piso: [9.62, 5.72], r: 1.75, t: 'en la banca de la entrada', en: ['pan', 'echado'] },
};
const CAMA_PERRO = { p: [.47, 6.64], entra: [1.14, 6.66], r: .42 }, TAPA = [[4.70, 5.66, 0, .40], [1.33, 1.43, 6.75, 6.85], [1.0, 1.26, 6.38, 6.62], [.92, 1.04, 2.48, 2.70]];
const VENTANA = { sala: [[.42, 5.55], [.42, 3.95], [.42, 1.45]], comedor: [[.42, 1.45], [.42, 3.95]], habitacion: [[-1.62, 10.9]] };
// bolas para tapar la luz a su alrededor y para saber si se hizo clic encima: [hueso, punto en reposo, radio]
const BOLAS = {
  bulldog: [['pelvis', [-.165, .165, 0], .085], ['lomo', [-.075, .165, 0], .082], ['espalda', [.01, .165, 0], .086], ['pecho', [.09, .175, 0], .092], ['nuca', [.165, .285, 0], .070], ['cabeza', [.245, .335, 0], .072], ['dedos_d', [.125, .022, .104], .026], ['dedos_i', [.125, .022, -.104], .026], ['garra_d', [-.18, .022, .078], .026], ['garra_i', [-.18, .022, -.078], .026], ['antebrazo_d', [.10, .09, .104], .030], ['antebrazo_i', [.10, .09, -.104], .030]],
  bengali: [['pelvis', [-.165, .185, 0], .056], ['lomo', [-.08, .185, 0], .055], ['espalda', [0, .185, 0], .056], ['pecho', [.085, .185, 0], .058], ['nuca', [.158, .262, 0], .040], ['cabeza', [.212, .312, 0], .046], ['dedos_d', [.125, .018, .053], .018], ['dedos_i', [.125, .018, -.053], .018], ['garra_d', [-.185, .018, .052], .018], ['garra_i', [-.185, .018, -.052], .018], ['cola3', [-.33, .218, 0], .016], ['cola6', [-.47, .206, 0], .014]] };

class Bicho {
  constructor(M, D, tex) {
    this.M = M; this.id = D.nombre; this.perro = D.nombre === 'bulldog'; this.A = new Animal(D); this.C = new Cuerpo(M.motor, this.A, tex, M.app.calidad); this.B = BOLAS[D.nombre].map(([h, p, r]) => ({ k: this.A.i[h], p: new V3(...p), r, w: new V3() })); this.alto = null; this.ruta = null; this.meta = null; this.vuelo = null; this.guion = null; this.hasta = null; this.t = 0; this.piso = 0; this.tp = 9; this.visto = 0; this.veYa = false; this.dice = ''; this.atento = 1; this.quiere = null;
    // hasta dónde llega el hocico cuando come
    this.A.salta('comer'); this.A.paso(.016); const b = this.A.i.boca, q = new V3(this.perro ? .300 : .262, this.perro ? .292 : .282, 0).sub(this.A.o[b]).applyQuaternion(this.A.q[b]).add(this.A.p[b]).sub(this.A.pos); this.hocico = [q.x, q.y]; this.A.salta('parado');
  }
  get cuarto() { return cuartoEn(this.A.pos.x, this.A.pos.z); }
  // ------------------------------------------------------------- guiones
  pon(g, dice) { this.guion = g; this.hasta = null; this.ruta = this.meta = null; this.A.jadea = 0; this.A.lame = 0; this.A.ladeo = 0; this.A.alegre = 0; this.A.lento = false; this.atento = 1; if (dice !== undefined) this.dice = dice; }
  tic(dt) { this.t += dt; if (this.vuelo) return; for (let i = 0; i < 4; i++) { if (this.hasta) { if (!this.hasta(dt)) return; this.hasta = null; } if (!this.guion) { this.M.decide(this); return; } const r = this.guion.next(); if (r.done) { this.guion = null; continue; } const v = r.value; if (typeof v === 'number') { let s = v; this.hasta = d => (s -= d) <= 0; } else this.hasta = v; } }
  postura(k, r) { this.A.ponte(k, r); }
  // se para; si estaba en un mueble, primero baja
  *levanta() { const n = this.A.nombre, d = n === 'dormido' || n === 'piso'; if (n !== 'parado') { this.postura('parado', d ? 3.2 : 5); yield d ? .8 : .42; } if (this.alto) { const s = ALTOS[this.alto]; if (s.por) yield* this.brinca(...s.por, 'torre'); yield* this.brinca(...s.piso, null); } }
  *gira(y) { this.meta = y; yield () => this.meta === null; }
  *va(x, z, o = {}) {
    yield* this.levanta(); let C = this.M.camino(this, [x, z]); if (!C) return false; if (o.luego) C = C.concat(o.luego); const S = [0]; for (let i = 1; i < C.length; i++) S.push(S[i - 1] + Math.hypot(C[i][0] - C[i - 1][0], C[i][1] - C[i - 1][1]));
    if (o.antes && S[S.length - 1] > o.antes) this.M.adelanta(this, C, S, o.antes); if (S[S.length - 1] > .05) { this.ruta = { C, S, L: S[S.length - 1], s: this.s0 || 0, v: o.v || 1, t: 0 }; this.s0 = 0; yield () => !this.ruta; } if (o.r !== undefined && o.r !== null) yield* this.gira(o.r); return true;
  }
  *brinca(x, z, k) {
    const p = this.A.pos, y = this.M.altura(x, z, this.A.pos.y + .75), dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz), dy = y - p.y; if (d > .12) yield* this.gira(rumbo(dx, dz)); this.A.mira = new V3(x, y + .1, z); this.postura('agacha', 9); yield .34; this.postura('salto', 13); this.alto = k;
    this.vuelo = { a: p.clone(), b: new V3(x, y, z), t: 0, T: .30 + .16 * d + .14 * Math.abs(dy), h: dy > 0 ? dy * .32 + .07 : .07 }; yield .01; this.postura('agacha', 13); yield .15; this.postura('parado', 6); yield .22;
  }
  *sube(k) { if (this.alto === k) { yield* this.quieto(); return true; } const s = ALTOS[k]; if (!(yield* this.va(...s.piso))) return false; if (s.por) yield* this.brinca(...s.por, 'torre'); yield* this.brinca(...s.p, k); yield* this.gira(s.r); return true; }
  *quieto() { if (this.A.nombre !== 'parado') { this.postura('parado', 4); yield .5; } }

  // ------------------------------------------------------------- cuerpo
  mueve(dt) {
    const A = this.A, p = A.pos; let v = 0, w = 0;
    if (this.vuelo) { const q = this.vuelo; q.t = Math.min(1, q.t + dt / q.T); const s = q.t; p.set(q.a.x + (q.b.x - q.a.x) * s, q.a.y + (q.b.y - q.a.y) * s + 4 * q.h * s * (1 - s), q.a.z + (q.b.z - q.a.z) * s); A.inclina = lim(((q.b.y - q.a.y) + 4 * q.h * (1 - 2 * s)) * .9, -.7, .8); this.piso = q.b.y; this.tp = 9; if (s >= 1) { this.vuelo = null; A.planta(); } A.rapidez = A.vira = 0; return; }
    A.inclina = (A.inclina || 0) * Math.exp(-dt * 9);
    if (this.ruta) {
      const R = this.ruta, en = s => { let i = 1; while (i < R.S.length - 1 && R.S[i] < s) i++; const u = lim((s - R.S[i - 1]) / Math.max(1e-6, R.S[i] - R.S[i - 1]), 0, 1); return [R.C[i - 1][0] + (R.C[i][0] - R.C[i - 1][0]) * u, R.C[i - 1][1] + (R.C[i][1] - R.C[i - 1][1]) * u]; }; R.t += dt; let q = en(R.s); while (R.s < R.L && Math.hypot(q[0] - p.x, q[1] - p.z) < .24) { R.s = Math.min(R.L, R.s + .02); q = en(R.s); }
      const dx = q[0] - p.x, dz = q[1] - p.z, d = Math.hypot(dx, dz), falta = R.L - R.s + d, dif = giro(rumbo(dx, dz) - A.yaw), base = (this.perro ? [.56, .92] : [.60, 1.05])[R.v > 1.2 ? 1 : 0] * (R.v > 1.2 ? 1 : R.v), a = Math.abs(dif);
      v = Math.min(base, Math.sqrt(2 * .9 * falta) + .05) * (a > 1.1 ? .10 : 1 - .55 * lim(a / 1.1, 0, 1)); w = lim(dif * 4.6, -2.6, 2.6); const otro = this.M.estorba(this); if (otro) { v *= .05; w *= .3; R.espera = (R.espera || 0) + dt; }
      if ((R.s >= R.L && d < .05) || (R.s >= R.L && d < .14 && a > 1.3) || R.t > R.L / .3 + 8 || R.espera > 2.4) { this.ruta = null; v = 0; }
    } else if (this.meta !== null) { const dif = giro(this.meta - A.yaw); w = lim(dif * 4.5, -2.5, 2.5); if (Math.abs(dif) < .05) { this.meta = null; w = 0; } }
    A.rapidez += (v - A.rapidez) * (1 - Math.exp(-dt * (v > A.rapidez ? 3.4 : 7))); if (A.rapidez < .012) A.rapidez = 0; A.vira += (w - A.vira) * (1 - Math.exp(-dt * 9)); if (Math.abs(A.vira) < .01) A.vira = 0; A.yaw = giro(A.yaw + A.vira * dt); p.x += Math.cos(A.yaw) * A.rapidez * dt; p.z -= Math.sin(A.yaw) * A.rapidez * dt;
    // sobre qué está parado: tapete, cama o piso; de ahí sale también cuánta luz recibe
    this.tp += dt; if (this.tp > (A.rapidez ? .09 : .9)) { this.tp = 0; const r = this.M.baja(p.x, p.y + (this.alto ? .20 : .24), p.z); if (r) { this.piso = this.alto || r.x.y < .19 ? r.x.y : 0; this.C.piso(this.M.pz.luzEn(r), this.nuevo); this.nuevo = false; } } p.y += (this.piso - p.y) * (1 - Math.exp(-dt * 9));
  }
  // hacia dónde mira: a la visita, al otro animal o por ahí
  atiende(dt) {
    const A = this.A; if (this.fijo) { A.mira = this.fijo; return; } if (this.ruta || this.vuelo) { A.mira = null; return; } this.ta = (this.ta || 0) - dt; const c = this.M.cam.cam.position, d = c.distanceTo(A.pos), cerca = d < 6 && this.veYa;
    if (this.ta <= 0) { const r = Math.random(), k = this.perro ? .74 : .5; this.ta = entre(2.2, 5.5); this.que = cerca && r < k * this.atento ? 'visita' : r < .86 ? 'lejos' : 'otro'; if (this.perro && this.que === 'visita' && Math.random() < .34 && !A.ladeo && A.v[29] < .5) { A.ladeo = elige([-1, 1]) * entre(.22, .34); this.tl = entre(1.1, 2.2); } this.al = new V3(A.pos.x + Math.cos(A.yaw + entre(-.9, .9)) * 2.5, entre(.05, .9), A.pos.z - Math.sin(A.yaw + entre(-.9, .9)) * 2.5); }
    if (this.tl > 0 && (this.tl -= dt) <= 0) A.ladeo = 0; A.mira = this.que === 'visita' && cerca ? c : this.que === 'otro' ? this.M.otro(this).B[5].w : this.al;
  }
  bolas() { const A = this.A; for (const b of this.B) { const j = b.k * 12, m = A.m, { x, y, z } = b.p; b.w.set(m[j] * x + m[j + 1] * y + m[j + 2] * z + m[j + 3], m[j + 4] * x + m[j + 5] * y + m[j + 6] * z + m[j + 7], m[j + 8] * x + m[j + 9] * y + m[j + 10] * z + m[j + 11]); } }
}

export class Mascotas {
  constructor(app, sondaDe) { this.app = app; this.motor = app.motor; this.pz = app.pz; this.cam = app.cam; this.J = app.J; this.sondaDe = sondaDe; this.L = []; this.muestra = true; this.vivo = false; this.n = despeja({ ...app.J.navm }, TAPA); this.nav = Object.create(Camara.prototype); this.nav.nav = { ...this.n }; this.f = new THREE.Frustum(); this.t = 0; this.tv = 0; this.sigue = null; }
  async carga(cg) {
    const uno = async n => { const [D, t] = await Promise.all([cg.json(`datos/mascota_${n}.json`), texturas(cg, this.motor, n, this.app.calidad)]); return new Bicho(this, D, t); };
    this.L = await Promise.all(['bulldog', 'bengali'].map(uno)); [this.perro, this.gato] = this.L; for (const b of this.L) b.C.ve(false);
  }
  otro(b) { return b === this.perro ? this.gato : this.perro; }
  de(id) { return this.L.find(b => b.id === id); }

  // ------------------------------------------------------------- el espacio
  baja(x, y, z, lejos = 1.4) { return this.pz.rayo(new V3(x, y, z), ABAJO, { lejos }); }
  altura(x, z, y) { const r = this.baja(x, y, z, y + .1); return r ? r.x.y : 0; }
  // celdas libres ahora: descuenta puertas cerradas, al otro animal y a la persona
  libres(b) {
    const n = this.nav.nav, ok = n.ok = this.n.ok.slice(), tapa = (x0, x1, z0, z1, r) => { for (let j = Math.max(0, Math.floor((z0 - n.z0) / n.paso)); j <= Math.min(n.h - 1, Math.floor((z1 - n.z0) / n.paso)); j++) for (let i = Math.max(0, Math.floor((x0 - n.x0) / n.paso)); i <= Math.min(n.w - 1, Math.floor((x1 - n.x0) / n.paso)); i++) if (!r || Math.hypot(n.x0 + (i + .5) * n.paso - r[0], n.z0 + (j + .5) * n.paso - r[1]) < r[2]) ok[j * n.w + i] = 0; };
    for (const [id, x0, x1, z0, z1] of this.J.pasos) if (!this.pz.abierta(id)) tapa(x0 - .04, x1 + .04, z0 - .04, z1 + .04); const o = this.otro(b); if (o && !o.alto && !o.ruta) tapa(o.A.pos.x - .3, o.A.pos.x + .3, o.A.pos.z - .3, o.A.pos.z + .3, [o.A.pos.x, o.A.pos.z, .27]);
    if (this.app.aPie) { const c = this.cam.pos; tapa(c.x - .4, c.x + .4, c.z - .4, c.z + .4, [c.x, c.z, .38]); } return n;
  }
  camino(b, a) { this.libres(b); const p = b.A.pos; if (Math.hypot(a[0] - p.x, a[1] - p.z) < .06) return [[p.x, p.z], a]; try { return this.nav.camino([p.x, p.z], a); } catch { return null; } }
  // si viene de lejos y no se ve, aparece más cerca, en un punto del camino que tampoco se ve
  adelanta(b, C, S, d) { if (b.veYa || this.seVe(b.A.pos, .25)) return; const L = S[S.length - 1], q = new V3(); for (let s = L - d; s > 0; s -= .5) { let i = 1; while (i < S.length - 1 && S[i] < s) i++; const u = lim((s - S[i - 1]) / Math.max(1e-6, S[i] - S[i - 1]), 0, 1); q.set(C[i - 1][0] + (C[i][0] - C[i - 1][0]) * u, 0, C[i - 1][1] + (C[i][1] - C[i - 1][1]) * u); if (this.seVe(q, .25)) continue; b.A.pos.copy(q); b.piso = 0; b.A.yaw = rumbo(C[i][0] - q.x, C[i][1] - q.z); b.A.salta('parado'); b.nuevo = true; b.tp = 9; b.C.sonda = -1; b.s0 = s; return; } }
  estorba(b) { const o = this.otro(b); if (!o || o.alto || b.alto) return false; const dx = o.A.pos.x - b.A.pos.x, dz = o.A.pos.z - b.A.pos.z, d = Math.hypot(dx, dz); return d < .42 && Math.cos(b.A.yaw) * dx - Math.sin(b.A.yaw) * dz > .5 * d; }
  // ¿se ve desde la cámara?
  seVe(p, y = .2) { const o = this.cam.cam.position, t = this._t ||= new V3(); t.set(p.x, p.y + y, p.z); if (!this.f.intersectsSphere(this._s ||= new THREE.Sphere(new V3(), .35)) && !(this._s.center.copy(t), this.f.intersectsSphere(this._s))) return false; this._s.center.copy(t); if (!this.f.intersectsSphere(this._s)) return false; const d = t.clone().sub(o), l = d.length(); const r = this.pz.rayo(o, d.normalize(), { lejos: l }); return !r || r.d > l - .16; }
  // un lugar del piso que quede dentro del encuadre, a buena distancia y sin tapar el paso
  puesto(b, { cerca = 1.5, ideal = 2.5, lejos = 5.2 } = {}) {
    const n = this.libres(b), c = this.cam.pos, z = this.app.zona, an = z[2] - z[0], al = z[3] - z[1], q = cuartoEn(c.x, c.z), L = []; if (!this.app.aPie) return null;
    for (let i = 0; i < 420; i++) { const a = this.cam.yaw + Math.PI / 2 + entre(-.75, .75), d = entre(cerca, lejos), x = c.x + Math.cos(a) * d, w = c.z - Math.sin(a) * d, k = this.nav.celda(x, w); if (k < 0 || !n.ok[k] || n.lib[k] < 5) continue; const e = cuartoEn(x, w); if (e !== q && !(ABIERTO.has(e) && ABIERTO.has(q)) || e === 'balcon') continue; const s = this.app.proyecta([x, .16, w]); if (!s) continue; const u = (s[0] - z[0]) / an, v = (s[1] - z[1]) / al; if (u < .10 || u > .90 || v < .3 || v > .87) continue; L.push([Math.abs(d - ideal) * .5 + Math.abs(Math.abs(u - .5) - .22) * 1.2 + (e === q ? 0 : .5) + Math.max(0, v - .78) * 4 + azar(.35), x, w]); }
    L.sort((a, b) => a[0] - b[0]); for (const [, x, w] of L.slice(0, 14)) if (this.seVe({ x, y: 0, z: w }, .22)) return [x, w]; return null;
  }

  // ------------------------------------------------------------- qué hacen
  *acompana(b, rapido) {
    const A = b.A, c = this.cam.pos; let p = this.puesto(b) || (yield .8, this.puesto(b)); if (!p) { yield* this.descansa(b); return; } const q = cuartoEn(p[0], p[1]); b.dice = `Va contigo hacia ${LUGAR[q]}`; if (!(yield* b.va(p[0], p[1], { v: rapido ? 1.5 : 1, antes: 3.6 }))) { yield* this.descansa(b); return; }
    yield* b.gira(rumbo(c.x - A.pos.x, c.z - A.pos.z) + entre(-.35, .35)); b.dice = `Te acompaña en ${LUGAR[b.cuarto]}`; b.atento = 1.25; b.postura('sentado', 4.2); if (b.perro) { A.alegre = .9; A.jadea = .85; yield entre(4, 7); A.alegre = .25; yield entre(3, 6); A.jadea = 0; A.alegre = 0; yield entre(3, 8); b.postura('echado', 2.6); yield entre(12, 26); if (Math.random() < .5 || this.noche) { b.postura('piso', 1.6); b.dice = `Duerme en ${LUGAR[b.cuarto]}`; yield entre(18, 40); } }
    else { A.alegre = .25; yield entre(5, 9); if (Math.random() < .55) yield* this.asea(b); b.postura(elige(['pan', 'echado']), 2.4); yield entre(14, 28); }
  }
  *asea(b) { b.fijo = null; b.atento = 0; b.dice = 'Se está bañando'; b.postura('asea', 3.6); yield .9; b.A.lame = 1; yield entre(5, 9); b.A.lame = 0; yield .3; b.postura('sentado', 3.6); b.atento = 1; yield entre(1.5, 3); }
  *descansa(b) { if (b.perro) yield* this.aSuCama(b); else yield* this.alto(b); }
  *aSuCama(b) {
    const { p, entra, r } = CAMA_PERRO, en = Math.hypot(b.A.pos.x - p[0], b.A.pos.z - p[1]) < .12; b.dice = 'Va para su cama'; if (!en) { if (!(yield* b.va(...entra, { luego: [[.80, 6.64], p], antes: 5 }))) { b.postura('echado', 2.6); yield 12; return; } yield* b.gira(b.A.yaw + 2.6); yield* b.gira(r); }
    b.postura('echado', 2.6); b.dice = 'Descansa en su cama'; yield entre(5, 10); b.postura('dormido', 1.5); b.dice = 'Duerme en su cama'; yield entre(35, 80); b.postura('echado', 1.8); yield entre(3, 6);
  }
  *come(b, agua = Math.random() < .35) {
    const x = agua ? (b.perro ? 5.125 : 5.45) : 4.895, z = .247 + b.hocico[0]; b.dice = agua ? 'Va a tomar agua' : 'Va a comer'; if (!(yield* b.va(x, z + .16, { luego: [[x, z]], antes: 5 }))) return; yield* b.gira(Math.PI / 2); b.A.pos.x += (x - b.A.pos.x) * .8; b.dice = agua ? 'Toma agua en la cocina' : 'Come en la cocina'; b.atento = 0; b.postura('comer', 4); yield .8; b.A.lame = b.perro ? .7 : .5; yield entre(8, 14); b.A.lame = 0; b.postura('parado', 4); yield .6; b.A.lame = .8; yield 1.6; b.A.lame = 0; yield* b.va(x + entre(-.5, .5), 1.25);
  }
  *ventana(b) {
    const L = VENTANA[b.cuarto] || VENTANA[this.cuarto] || VENTANA.sala, [x, z] = elige(L), hab = x < 0; b.dice = 'Va a mirar por el ventanal'; if (!(yield* b.va(x, z, { antes: 4.5 }))) { yield 1; return; } yield* b.gira(Math.PI + entre(-.25, .25)); b.dice = `Mira ${this.noche ? 'las luces de la ciudad' : 'la bahía'} por el ventanal`; b.fijo = new V3(x - 30, hab ? -3 : -5, z + entre(-14, 14)); b.postura('sentado', 4); if (!b.perro) b.A.alegre = .35; yield entre(9, 16); b.fijo = null; b.atento = .6; yield entre(4, 9);
  }
  *juega(b) {
    const x = 1.38, z = 6.80; b.dice = 'Va por su pelota'; if (!(yield* b.va(x + .36, z - .10, { v: 1.5, antes: 5 }))) return; yield* b.gira(rumbo(-.36, .10)); b.dice = 'Juega con su pelota'; b.fijo = new V3(x, .04, z); b.A.alegre = 1.3; b.postura('juego', 6); yield 2.6; b.postura('parado', 7); yield .5; yield* b.gira(b.A.yaw + .5); yield* b.gira(b.A.yaw - 1); b.postura('juego', 6); yield 2.4; b.fijo = null; b.A.jadea = 1; b.postura('sentado', 4); yield entre(4, 7); b.A.jadea = 0; b.A.alegre = .2;
  }
  *olfatea(b) { const p = this.puesto(b, { ideal: 3, lejos: 4.5 }); if (!p) { yield 1; return; } b.dice = `Explora ${LUGAR[cuartoEn(...p)]}`; if (!(yield* b.va(...p, { v: .85, antes: 4 }))) return; b.atento = 0; b.postura('olfatea', 4); yield entre(2, 3.4); yield* b.gira(b.A.yaw + entre(-.8, .8)); yield 1.4; b.postura('parado', 4); b.atento = 1; yield entre(1, 2.5); }
  *alto(b, k) {
    const q = this.cuarto, L = Object.keys(ALTOS).filter(a => a !== b.ultimo && (ALTOS[a].q === q || (ABIERTO.has(q) && ABIERTO.has(ALTOS[a].q)))); k ||= L.length ? elige(L.filter(a => ALTOS[a].q === q).length && Math.random() < .75 ? L.filter(a => ALTOS[a].q === q) : L) : elige(Object.keys(ALTOS)); const s = ALTOS[k]; b.ultimo = k; b.dice = `Va a subirse ${s.t.replace('en su', 'a su').replace('en el', 'al').replace('en la', 'a la')}`;
    if (!(yield* b.sube(k))) { b.postura('sentado', 4); yield 6; return; } b.dice = `Está ${s.t}`; const e = b.forzada || elige(s.en); b.forzada = null; if (Math.random() < .4 && k !== 'mirador') { b.postura('sentado', 4); yield entre(3, 6); yield* this.asea(b); } if (e === 'dormido' || this.noche && Math.random() < .5 && s.en.includes('dormido')) { b.postura('pan', 2.4); yield entre(3, 7); b.dice = `Duerme ${s.t}`; b.postura('dormido', 1.6); yield entre(40, 90); b.postura('pan', 1.6); yield 2.5; b.postura('parado', 3); yield .8; b.postura('estira', 2.6); yield 2.4; b.postura('parado', 3); yield .6; } else { b.postura(e, 2.4); if (e === 'pan') b.A.lento = true; yield entre(20, 45); }
  }
  // cuando nadie le ha pedido nada
  decide(b) {
    const r = Math.random(), h = this.app.luz.e.hora; b.fijo = null; this.noche = this.app.deNoche; if (this.cam.reducido) { b.pon((function* () { b.postura(b.alto || !b.perro ? elige(['pan', 'echado']) : 'sentado', 3); yield 25; })(), b.alto ? `Está ${ALTOS[b.alto].t}` : `Está en ${LUGAR[b.cuarto]}`); return; }
    const sueno = h > 22.5 || h < 6.5; if (b.perro) b.pon(sueno && r < .45 ? this.aSuCama(b) : r < .5 ? this.acompana(b) : r < .60 ? this.juega(b) : r < .68 ? this.come(b) : r < .80 ? this.ventana(b) : r < .90 ? this.olfatea(b) : this.aSuCama(b)); else b.pon(r < .56 ? this.alto(b) : r < .74 ? this.ventana(b) : r < .84 ? this.acompana(b) : r < .92 ? this.come(b) : this.olfatea(b));
  }
  // la visita llegó a otro espacio
  llega(q) {
    this.cuarto = q; const [p, g] = this.L; if (!p || !this.muestra) return; if (p.quiere !== 'aqui') { p.pon(this.acompana(p, true)); } const k = Object.keys(ALTOS).filter(a => ALTOS[a].q === q);
    if (g.quiere !== 'aqui' && !(ABIERTO.has(q) && ABIERTO.has(g.cuarto)) && g.cuarto !== q && Math.random() < .8) g.pon(k.length ? this.alto(g, elige(k)) : this.acompana(g));
  }
  // antes de que la visita llegue: el gato ya puede estar dormido donde va a entrar
  alista(q) { const g = this.gato; if (!g || !this.muestra || g.quiere === 'aqui' || g.cuarto === q || g.veYa || Math.random() > .72) return; const k = Object.keys(ALTOS).filter(a => ALTOS[a].q === q && a !== g.ultimo); if (!k.length) return; const a = elige(k); if (this.seVe({ x: ALTOS[a].p[0], y: .4, z: ALTOS[a].p[1] })) return; this.ubica(g, a); }
  // lo pone de una vez en un lugar, sin caminata
  ubica(b, k, pose) {
    const s = ALTOS[k], A = b.A; b.pon(null); b.vuelo = null; b.guion = null; if (s) { b.alto = k; A.pos.set(s.p[0], this.altura(...s.p, (s.y || .5) + .3), s.p[1]); A.yaw = s.r; pose ||= elige(s.en); b.dice = `${pose === 'dormido' ? 'Duerme' : 'Está'} ${s.t}`; b.ultimo = k; } else { b.alto = null; A.pos.set(k[0], this.altura(k[0], k[1], .24), k[1]); A.yaw = k[2] ?? 0; pose ||= 'sentado'; b.dice = `Está en ${LUGAR[b.cuarto]}`; } b.piso = A.pos.y; A.rapidez = A.vira = 0; A.salta(pose); b.nuevo = true; b.tp = 9; b.C.sonda = -1; const me = this; b.guion = (function* () { yield entre(14, 30); if (pose === 'dormido') { yield entre(10, 30); b.postura('pan', 1.6); yield 5; } })();
  }

  // ------------------------------------------------------------- lo que pide la persona
  orden(id, que) {
    const b = this.de(id); if (!b) return; const A = b.A, me = this, c = this.cam.pos; b.quiere = 'aqui'; clearTimeout(b.tq); b.tq = setTimeout(() => { b.quiere = null; }, 45000); const cara = function* () { yield* b.gira(rumbo(c.x - A.pos.x, c.z - A.pos.z)); };
    const G = {
      *llama() { b.dice = 'Viene hacia ti'; const p = me.puesto(b, { cerca: 1.1, ideal: 1.6, lejos: 4.6 }) || (() => { const a = me.cam.yaw + Math.PI / 2; return [c.x + Math.cos(a) * 1.3, c.z - Math.sin(a) * 1.3]; })(); yield* b.va(...p, { v: 1.5, antes: 4 }); yield* cara(); b.dice = 'Está contigo'; b.atento = 2; if (b.perro) { A.alegre = 1.5; A.jadea = 1; b.postura('sentado', 4.5); yield 9; A.alegre = .4; yield 8; A.jadea = 0; yield 8; } else { A.alegre = .5; b.postura('sentado', 4); yield 6; yield* me.asea(b); yield 8; } },
      *sienta() { yield* b.quieto(); if (!b.alto) yield* cara(); b.dice = 'Está sentado'; b.atento = 2; b.postura('sentado', 4.5); if (b.perro) A.alegre = .7; yield 24; },
      *echa() { yield* b.quieto(); if (!b.alto) yield* cara(); b.dice = 'Está echado'; b.atento = 1.4; b.postura('echado', 3); yield 30; },
      *duerme() { if (b.perro) { yield* me.aSuCama(b); return; } b.forzada = 'dormido'; yield* me.alto(b, b.alto && ALTOS[b.alto].en.includes('dormido') ? b.alto : me.cuarto === 'habitacion' ? 'cama' : elige(['mirador', 'chaise'])); },
      *come() { yield* me.come(b, false); }, *juega() { yield* me.juega(b); }, *ventana() { yield* me.ventana(b); }, *camina() { for (let i = 0; i < 3; i++) yield* me.olfatea(b); },
      *trepa() { yield* me.alto(b, b.alto === 'mirador' ? 'sofa' : 'mirador'); }, *asea() { yield* b.quieto(); yield* me.asea(b); yield* me.asea(b); },
      *caricia() { const dormia = ['dormido', 'piso'].includes(A.nombre), echado = ['echado', 'pan'].includes(A.nombre); b.atento = 3; b.ta = 0; if (b.perro) { b.dice = 'Está feliz de verte'; if (dormia) { b.postura('echado', 3); yield 1; } A.alegre = 1.6; A.jadea = 1; if (!echado && !dormia) { yield* b.quieto(); yield* cara(); b.postura('juego', 6.5); yield 1.7; b.postura('parado', 7); yield .5; b.postura('sentado', 5); } A.ladeo = .30; yield 1.6; A.ladeo = -.26; yield 1.6; A.ladeo = 0; yield 5; A.alegre = .4; A.jadea = 0; yield 9; }
        else { b.dice = 'Ronronea'; A.lento = true; A.alegre = .7; if (dormia) { b.postura('pan', 2.4); yield 1.2; } A.ladeo = .34; yield 1.5; A.ladeo = -.30; yield 1.5; A.ladeo = 0; if (!dormia && !echado) { yield* b.quieto(); b.postura('estira', 3); yield 2.3; b.postura('sentado', 4); } yield 8; A.lento = false; A.alegre = .15; yield 6; } } };
    b.pon(G[que]()); b.fijo = null;
  }
  acciones(id) { return id === 'bulldog' ? [['llama', 'Llamarlo'], ['sienta', 'Sentarse'], ['echa', 'Echarse'], ['juega', 'Jugar'], ['come', 'Comer'], ['camina', 'Pasear'], ['duerme', 'A dormir']] : [['llama', 'Llamarlo'], ['trepa', 'Trepar'], ['asea', 'Bañarse'], ['ventana', 'Mirar la ciudad'], ['come', 'Comer'], ['camina', 'Pasear'], ['duerme', 'A dormir']]; }
  // lleva la cámara a verlo de cerca, a su altura
  mirador(b) {
    const A = b.A, p = b.B[3].w, cara = A.yaw, L = [], y0 = A.pos.y; for (const d of [1.45, 1.25, 1.7, 2.0, 2.4, 1.05]) for (const a of [.55, -.55, .25, -.25, .9, -.9, 1.35, -1.35, 0, 1.9, -1.9, 2.6, -2.6, 3.1]) { const x = A.pos.x + Math.cos(cara + a) * d, z = A.pos.z - Math.sin(cara + a) * d; if (!this.cam.libre(x, z) || this.cam.nav.lib[this.cam.celda(x, z)] < 2) continue; const o = new V3(x, y0 + (y0 > .3 ? .42 : .60), z), m = p.clone().sub(o), l = m.length(), r = this.pz.rayo(o, m.normalize(), { lejos: l }); if (r && r.d < l - .22) continue; L.push([Math.abs(d - 1.45) * 1.2 + Math.abs(a) * .5, o]); }
    L.sort((a, b) => a[0] - b[0]); return L[0]?.[1];
  }
  ve(id) {
    const b = this.de(id); if (!b) return false; if (b.ruta || b.vuelo) { b.pon((function* () { yield* b.gira(b.A.yaw); b.postura('sentado', 4.5); b.dice = 'Te mira'; b.atento = 3; yield 20; })()); } b.quiere = 'aqui'; clearTimeout(b.tq); b.tq = setTimeout(() => { b.quiere = null; }, 60000); b.atento = 3; b.ta = 0; if (this.cam.modo !== 'pie') return true;
    const o = this.mirador(b); this.sigue = b; if (!o) return false; const m = b.B[5].w; this.app.fuera = true; this.cam.camina([o.x, o.y, o.z], [m.x, m.y - .05, m.z], 58, () => this.app.actualizaSitio(true)); return true;
  }
  toca(id) { this.orden(id, 'caricia'); }
  // un rayo contra los dos animales
  golpe(o, d) { let m = null; if (!this.vivo) return m; const q = this._q ||= new V3(); for (const b of this.L) if (b.veYa) for (const s of b.B) { q.copy(s.w).sub(o); const t = q.dot(d), h = q.lengthSq() - t * t, r = s.r * 1.12; if (t > .05 && h < r * r) { const e = t - Math.sqrt(r * r - h); if (!m || e < m.d) m = { mascota: b.id, d: e, b }; } } return m; }

  // ------------------------------------------------------------- cada cuadro
  pon(v) { this.muestra = v; this.motor.quieto = false; if (!v) { for (const b of this.L) { b.C.ve(false); b.veYa = false; } this.vivo = false; this.motor.masc.n = 0; } }
  empieza(q) { this.cuarto = q; const [p, g] = this.L; if (!p) return; this.mira(); const s = this.puesto(p, { ideal: 2.7, lejos: 4.6 }); if (q === 'sala' || !ALTOS[q]) { const c = this.cam.pos; this.ubica(p, s ? [...s, rumbo(c.x - s[0], c.z - s[1])] : [CAMA_PERRO.p[0], CAMA_PERRO.p[1], CAMA_PERRO.r], s ? 'sentado' : 'dormido'); } const k = Object.keys(ALTOS).filter(a => ALTOS[a].q === q); this.ubica(g, k.length ? k[0] : 'chaise', q === 'sala' ? 'echado' : undefined); p.A.alegre = .8; p.A.jadea = .8; p.atento = g.atento = 1.5; this.paso(.016); }
  mira() { const c = this.cam.cam, m = this._m ||= new THREE.Matrix4(); this.f.setFromProjectionMatrix(m.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)); }
  paso(dt) {
    const L = this.L, M = this.motor, ap = this.app; if (!L.length) return; if (!this.muestra || ap.modo === 'instalaciones' || M.pFin.uniforms.uPlano.value > .5) { if (this.vivo) { for (const b of L) { b.C.ve(false); b.veYa = false; } this.vivo = false; M.masc.n = 0; } return; }
    this.t += dt; this.mira(); const c = this.cam, pie = ap.aPie, aqui = pie ? cuartoEn(c.pos.x, c.pos.z) : null, V = c.viaje; this.noche = ap.deNoche;
    // la visita va para otro espacio o ya llegó
    if (V && V !== this.viaje) { this.viaje = V; const f = V.tipo === 'pie' ? V.C[V.C.length - 1] : V.b && [V.b.p.x, V.b.p.z]; if (f && pie) { const q = cuartoEn(...f); if (q !== this.cuarto) this.alista(q); } } if (!V) this.viaje = null; if (pie && !V && aqui !== this.cuarto) { this.tq = (this.tq || 0) + dt; if (this.tq > .5) { this.tq = 0; this.llega(aqui); } } else this.tq = 0;
    this.tv -= dt; const revisa = this.tv <= 0; if (revisa) this.tv = .16; let ve = false; const lu = Math.max(0, Math.min(1, 1 - Math.log10(Math.max(1e-3, M.ambiente || .1) * 1000 / 12) / 2.1));
    for (const b of L) {
      b.tic(dt); b.mueve(dt); b.atiende(dt); b.A.sinEspejo = !!b.alto; b.A.cuelga = b.alto === 'mirador' || b.alto === 'torre'; b.A.paso(dt); b.bolas();
      if (revisa) { const q = b.cuarto; let si; if (!pie) si = true; else { const s = this._s ||= new THREE.Sphere(new V3(), .35); s.center.copy(b.B[2].w); s.radius = .55; si = this.f.intersectsSphere(s); if (si && !(q === aqui || (ABIERTO.has(q) && ABIERTO.has(aqui)))) { const o = c.cam.position; si = [0, 3, 5, 8, 11].some(i => { const d = b.B[i].w.clone().sub(o), l = d.length(), r = this.pz.rayo(o, d.normalize(), { lejos: l }); return !r || r.d > l - .1; }); } } if (si) b.visto = this.t; b.veYa = this.t - b.visto < (pie ? .9 : .3); }
      const d = c.cam.position.distanceTo(b.B[3].w), si = b.veYa && (!pie || d > .32); b.C.ve(si); if (si) { ve = true; b.C.cuarto(Math.max(0, this.J.sondas.indexOf(this.sondaDe[b.cuarto] || 'sala')), dt); b.C.paso(dt, c.cam, lu); }
    }
    this.vivo = ve; const m = M.masc; m.n = 0; if (ve) { m.caja.makeEmpty(); for (const b of L) if (b.C.g.visible) for (const s of b.B) { m.v[m.n++].set(s.w.x, s.w.y, s.w.z, s.r); m.caja.expandByPoint(this._a ||= new V3()).expandByPoint(s.w); } const x = m.caja; x.makeEmpty(); for (let i = 0; i < m.n; i++) x.expandByPoint(this._a.set(m.v[i].x, m.v[i].y, m.v[i].z)); x.min.addScalar(-.16); x.max.addScalar(.16); }
    // la cámara lo sigue con la mirada mientras no la muevan
    if (this.sigue && pie && !V) { const q = this.sigue.B[5].w, dx = q.x - c.pos.x, dy = q.y - .06 - c.pos.y, dz = q.z - c.pos.z, h = Math.hypot(dx, dz); if (h > 3.4 || h < .5) this.sigue = h > 3.4 && !this.sigue.ruta ? (this.ve(this.sigue.id), this.sigue) : this.sigue; const y = giro(Math.atan2(-dx, -dz) - c.yaw), pt = Math.atan2(dy, h) - c.pit; if (Math.abs(y) > .10 || this.gira) { this.gira = Math.abs(y) > .02; c.yaw += y * (1 - Math.exp(-dt * 2.2)); } if (Math.abs(pt) > .06) c.pit += pt * (1 - Math.exp(-dt * 2)); }
  }
}
