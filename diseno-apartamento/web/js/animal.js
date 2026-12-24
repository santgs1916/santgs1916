// Un animal de cuatro patas: esqueleto, posturas, marcha con las patas bien puestas en el piso y detalles vivos
// (respira, parpadea, mueve la cola y las orejas, y mira lo que le interesa). No sabe nada del apartamento.
// En reposo mira hacia +x; y es arriba; +z es su lado derecho. Metros y radianes.
import * as THREE from 'three';
import { b64 } from './datos.js';

const V3 = THREE.Vector3, Q4 = THREE.Quaternion, lim = (v, a, b) => Math.max(a, Math.min(b, v)), suave = (a, b, x) => { const t = lim((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, giro = a => ((a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
const EX = new V3(1, 0, 0), EY = new V3(0, 1, 0), EZ = new V3(0, 0, 1);
// Lo que define una postura. y, x: cadera · pit, rol: inclinación · s1..s3: lomo · b: curva hacia un lado · n1, n2, h: cuello y cabeza · nb, ti: giro y ladeo de la cabeza
// f_: manos, h_: patas (respecto a estar de pie; a = ángulo del pie) · codo, rod: hacia dónde abren codos y rodillas · t_: cola · or, oa: orejas · mira: cuánto puede voltear a mirar
export const CL = ['y', 'x', 'pit', 'rol', 's1', 's2', 's3', 'b', 'n1', 'n2', 'h', 'nb', 'ti', 'fx', 'fy', 'fz', 'fa', 'hx', 'hy', 'hz', 'ha', 'codo', 'rod', 't0', 't1', 't2', 'tb', 'or', 'oa', 'lid', 'len', 'mira', 'aire', 'mx', 'my', 'mz', 'ma'], N = CL.length, IX = Object.fromEntries(CL.map((k, i) => [k, i]));

export const PERRO = { y: .225, mira: 1 }, GATO = { y: .227, mira: 1, t0: .35, t1: .10, t2: .22 };
export const POSTURAS = {
  bulldog: {
    parado: {}, olfatea: { y: .205, pit: -.17, s3: -.12, n1: -.53, n2: -.48, h: .40, fx: .02, mira: .1 },
    sentado: { y: .092, x: -.035, pit: .77, s1: -.12, s2: -.16, s3: -.24, n1: -.08, n2: -.10, h: -.07, fx: -.052, fz: -.006, hx: .070, hz: .026, ha: 1.02, rod: .55, t0: -.5, mira: 1 },
    echado: { y: .084, pit: .168, s2: .02, s3: .04, n1: -.02, n2: .02, h: -.12, fx: .085, fz: .004, fa: 1.02, codo: .25, hx: .080, hz: .040, ha: 1.05, rod: .8, mira: .85 },
    dormido: { y: .084, pit: .168, s2: .02, s3: .04, n1: -.70, n2: -.28, h: .42, nb: .20, ti: .08, fx: .030, fz: .010, fa: 1.45, codo: .3, hx: .080, hz: .034, ha: 1.05, rod: .7, or: .25, lid: 1, mira: 0 },
    piso: { y: .093, pit: .10, s3: -.04, n1: -.90, n2: -.46, h: 1.16, nb: .30, ti: .14, fx: .070, fz: .030, fa: 1.15, codo: .5, hx: -.100, hz: .030, ha: -1.75, rod: 1.2, or: .25, lid: 1, mira: 0 },
    comer: { y: .222, pit: -.10, s2: -.04, s3: -.10, n1: .13, n2: -.42, h: -.10, fx: .012, mira: 0 },
    juego: { y: .232, pit: -.36, s1: -.04, s2: -.02, s3: .06, n1: .42, n2: .20, h: .02, fx: .110, fz: .012, fa: .95, codo: .2, hx: -.01, hz: .012, t0: .5, mira: 1 },
    salto: { y: .240, pit: .10, fx: .06, fy: .05, hx: -.06, hy: .03, ha: -.6, mira: 0 },
  },
  bengali: {
    parado: {}, olfatea: { y: .190, pit: -.12, s3: -.14, n1: -.90, n2: -.52, h: .56, fx: .02, t0: .1, mira: .1 },
    sentado: { y: .083, x: -.045, pit: .77, s1: -.10, s2: -.16, s3: -.26, n1: -.02, n2: -.10, h: -.13, fx: -.075, fz: -.022, hx: .074, hz: .010, ha: 1.08, rod: .35, t0: -.70, t1: .30, t2: .03, tb: .55, mira: 1 },
    pan: { y: .075, pit: .094, s1: .06, s2: 0, s3: .02, n1: .05, n2: .02, h: -.11, fx: .010, fy: .025, fz: -.018, fa: 2.4, codo: .3, hx: .078, hz: .012, ha: 1.10, rod: .45, t0: -.40, t1: .16, t2: .03, tb: .56, lid: .42, mira: .55 },
    echado: { y: .074, pit: .132, s3: .04, n1: .04, n2: .06, h: -.11, fx: .098, fz: -.008, fa: 1.10, codo: .15, hx: .078, hz: .018, ha: 1.10, rod: .5, t0: -.45, t1: .15, t2: .05, tb: .24, mira: 1 },
    dormido: { y: .080, rol: .04, pit: .058, s1: .0, s2: -.04, s3: -.10, b: 2.45, n1: -.88, n2: -.38, h: .55, nb: 1.46, ti: -.05, fx: -.010, fy: .010, fz: -.030, fa: 2.0, codo: .2, hx: .100, hy: .006, hz: -.012, ha: 1.2, rod: .3, t0: -.35, t1: .12, t2: 0, tb: -.62, or: .15, lid: 1, mira: 0 },
    comer: { y: .172, pit: -.12, s1: .10, s2: .04, s3: -.10, n1: -.13, n2: -.32, h: -.12, fx: .020, hx: .030, t0: .0, t1: .1, t2: .1, mira: 0 },
    estira: { y: .238, pit: -.46, s1: -.10, s2: -.02, s3: .10, n1: .55, n2: .22, h: -.05, fx: .150, fz: .004, fa: .95, hx: -.040, t0: .85, t1: .12, t2: .1, lid: .5, mira: .2 },
    asea: { y: .083, x: -.045, pit: .77, s1: -.10, s2: -.16, s3: -.26, n1: -.30, n2: -.26, h: -.29, nb: -.16, ti: .12, fx: -.075, fz: -.022, hx: .074, hz: .010, ha: 1.08, rod: .35, t0: -.70, t1: .30, t2: .03, tb: .55, lid: .45, mira: 0, mx: .004, my: -.014, mz: .004, ma: 1.4 },
    agacha: { y: .150, x: -.02, pit: .10, n1: .10, n2: .06, h: .05, t0: .1, mira: 1 },
    salto: { y: .240, pit: .25, s1: -.1, s3: .1, fx: .10, fy: .06, hx: -.12, hy: .02, ha: -.7, t0: .2, t1: 0, mira: 0 },
  } };
for (const k in POSTURAS) for (const p in POSTURAS[k]) { const b = k === 'bulldog' ? PERRO : GATO, q = { ...b, ...POSTURAS[k][p] }; POSTURAS[k][p] = Float32Array.from(CL, c => q[c] || 0); }

const _a = new V3(), _b = new V3(), _c = new V3(), _d = new V3(), _e = new V3(), _f = new V3(), _q = new Q4(), _r = new Q4(), _m = new THREE.Matrix4();
const base = (d, s, q) => { _d.copy(d).normalize(); _e.copy(s).addScaledVector(_d, -s.dot(_d)).normalize(); _f.crossVectors(_e, _d); return q.setFromRotationMatrix(_m.makeBasis(_d, _f, _e)); };

export class Animal {
  constructor(D) {
    this.D = D; this.tipo = D.nombre; this.gato = D.nombre === 'bengali'; const H = D.huesos, n = this.n = H.length; this.i = {}; H.forEach((h, i) => { this.i[h[0]] = i; }); this.pa = H.map(h => h[1] ? this.i[h[1]] : -1); this.o = H.map(h => new V3(...h[2])); this.l = H.map((h, i) => this.pa[i] < 0 ? new V3() : this.o[i].clone().sub(this.o[this.pa[i]]));
    this.p = H.map(() => new V3()); this.q = H.map(() => new Q4()); this.esc = H.map(() => null); this.m = new Float32Array(48 * 12); this.hecho = new Uint8Array(n); const i = this.i;
    const pata = (a, b, c, d, z, del) => { const L = [a, b, c, d].map(k => i[k + (z > 0 ? '_d' : '_i')]), o = L.map(k => this.o[k]), r = { L, z, del, l1: o[0].distanceTo(o[1]), l2: o[1].distanceTo(o[2]), casa: o[3].clone(), pie: o[2].clone().sub(o[3]), q0: [], pt: new V3(), off: new V3(), de: new V3(), a: new V3(), u: 1, alza: 0 }; for (let k = 0; k < 3; k++) r.q0.push(base(_a.copy(o[k + 1]).sub(o[k]), EZ, new Q4()).clone().invert()); return r; };
    this.patas = [pata('muslo', 'pierna', 'pie', 'garra', -1, false), pata('brazo', 'antebrazo', 'mano', 'dedos', -1, true), pata('muslo', 'pierna', 'pie', 'garra', 1, false), pata('brazo', 'antebrazo', 'mano', 'dedos', 1, true)];   // orden en que pisa al caminar
    this.cola = this.gato ? ['cola', 'cola2', 'cola3', 'cola4', 'cola5', 'cola6'].map(k => i[k]) : [i.cola]; this.P = POSTURAS[D.nombre]; this.v = Float32Array.from(this.P.parado); this.vel = new Float32Array(N); this.meta = this.P.parado; this.nombre = 'parado'; this.mezcla = 5;
    this.pos = new V3(); this.yaw = 0; this.rapidez = 0; this.vira = 0; this.fase = 0; this.t = Math.random() * 50; this.mira = null; this.my = this.mp = 0; this.ladeo = 0; this.alegre = 0; this.parp = 2; this.pc = 0; this.sueno = 0; this.jadea = 0; this.cansa = 0; this.tb = new Float32Array(8); this.Qh = new Q4(); this.bajo = 0; this.curva = 0; this.fuera = 0; this.lame = 0; this.planta();
  }
  ponte(k, r = 5) { if (!this.P[k]) k = 'parado'; this.nombre = k; this.meta = this.P[k]; this.mezcla = r; }
  salta(k) { this.ponte(k); this.v.set(this.meta); this.vel.fill(0); this.planta(); for (let i = 0; i < 3; i++) { this.paso(1e-4); this.planta(); } }
  // de un punto del cuerpo al mundo
  aqui(x, y, z, r) { return r.set(x, y, z).applyQuaternion(this.Qh).add(this.pos); }
  planta() { this.Qh.setFromAxisAngle(EY, this.yaw); for (const c of this.patas) { this.casa(c, c.pt); c.off.set(0, 0, 0); c.u = 1; } }
  casa(c, r) {
    const v = this.v, p = c.casa, d = c.del, x = p.x + (d ? v[IX.fx] : v[IX.hx]) , y = p.y + (d ? v[IX.fy] : v[IX.hy]) , z = p.z + c.z * (d ? v[IX.fz] : v[IX.hz]) ; this.aqui(x, y, z, r);
    // enroscado, las patas siguen al pecho y a la cadera, que ya no miran hacia donde mira el cuerpo
    const w = suave(.12, .6, Math.abs(v[IX.b])); if (w > 0 && this.ya) { const k = this.i[d ? 'pecho' : 'pelvis'], o = this.o[k]; _f.set(1, 0, 0).applyQuaternion(this.q[k]); const a = Math.atan2(-_f.z, _f.x), s = Math.sin(a), q = Math.cos(a), dx = x - o.x, dz = z; _f.set(this.p[k].x + q * dx + s * dz, r.y, this.p[k].z - s * dx + q * dz); r.lerp(_f, w); } return r;
  }

  hueso(k, ql) { const a = this.pa[k]; if (a >= 0) { this.p[k].copy(this.l[k]).applyQuaternion(this.q[a]).add(this.p[a]); this.q[k].copy(this.q[a]); if (ql) this.q[k].multiply(ql); } }
  eul(p, y = 0, r = 0) { _q.setFromAxisAngle(EY, y); if (p) _q.multiply(_r.setFromAxisAngle(EZ, p)); if (r) _q.multiply(_r.setFromAxisAngle(EX, r)); return _q; }

  paso(dt) {
    const v = this.v, M = this.meta, i = this.i, G = this.gato, t = this.t += dt, anda = this.rapidez > .02 || Math.abs(this.vira) > .15; dt = Math.min(dt, .05);
    // la postura llega con inercia, sin rebotar
    const w = this.mezcla, e = Math.exp(-w * dt); for (let k = 0; k < N; k++) { const d = v[k] - M[k], c = this.vel[k] + w * d; v[k] = M[k] + (d + c * dt) * e; this.vel[k] = (this.vel[k] - w * c * dt) * e; }
    // marcha: cada pata pisa, se queda quieta en el mundo mientras el cuerpo avanza y vuelve a pisar más adelante
    const ve = Math.max(this.rapidez, Math.abs(this.vira) * .15), zan = G ? .30 + .22 * ve : .20 + .20 * ve, T = lim(zan / Math.max(ve, .05), .30, 1.1), ap = .62; if (anda) this.fase += dt / T; this.andar = (this.andar || 0) + ((anda ? 1 : 0) - (this.andar || 0)) * (1 - Math.exp(-dt * 8)); this.Qh.setFromAxisAngle(EY, this.yaw); const dir = _c.set(1, 0, 0).applyQuaternion(this.Qh);
    this.patas.forEach((c, j) => {
      const h = this.casa(c, c.a); if (anda) { const f = (this.fase + j * .25) % 1; if (f < ap) { if (c.u < 1) c.u = 1; c.alza = 0; } else { if (c.u >= 1) { c.de.copy(c.pt); } const u = c.u = Math.min(.999, (f - ap) / (1 - ap)), s = u * u * (3 - 2 * u), fx = h.x + dir.x * this.rapidez * T * ((1 - u) * (1 - ap) + ap * .5), fz = h.z + dir.z * this.rapidez * T * ((1 - u) * (1 - ap) + ap * .5); c.pt.set(c.de.x + (fx - c.de.x) * s, h.y, c.de.z + (fz - c.de.z) * s); c.alza = Math.sin(Math.PI * u) * (G ? .030 : .024) * (.6 + ve); } c.pt.y = h.y; c.off.copy(c.pt).sub(h); if (c.off.length() > .30) { c.off.set(0, 0, 0); c.pt.copy(h); } }
      else { const l = c.off.length(); c.off.multiplyScalar(Math.exp(-dt * 7)); c.alza = Math.min(.012, l * .30); c.u = 1; c.pt.copy(h).add(c.off); } });
    // cadera y lomo
    const A = this.andar, f2 = this.fase * 2 * Math.PI, sal = Math.sin(f2 * 2 + .6) * .004 * A, sue = this.sueno += ((M[IX.lid] > .9 ? 1 : 0) - this.sueno) * (1 - Math.exp(-dt * 1.5)), rs = this.jadea > .3 ? 11 : 2 + (1 - sue) * 1.2, re = Math.sin(t * rs) * (.6 + .5 * sue); this.menea = (this.menea || 0) + (this.alegre - (this.menea || 0)) * (1 - Math.exp(-dt * 4)); const men = this.menea * Math.sin(t * (G ? 3 : 27)) * (G ? .02 : .085);
    this.curva += (lim(-this.vira * .16, -.45, .45) * A - this.curva) * (1 - Math.exp(-dt * 6)); const b = v[IX.b] - this.curva * -1, k0 = i.pelvis; this.aqui(this.o[k0].x + v[IX.x], v[IX.y] + sal + re * .0008, 0, this.p[k0]); this.q[k0].copy(this.Qh).multiply(this.eul(v[IX.pit] + Math.sin(f2 * 2) * .012 * A, men - b * .30 + Math.sin(f2) * .05 * A, v[IX.rol] + Math.sin(f2 + 1.2) * (G ? .035 : .06) * A));
    this.hueso(i.lomo, this.eul(v[IX.s1], b * .30 - men * .4)); this.hueso(i.espalda, this.eul(v[IX.s2], b * .35 - men * .4 - Math.sin(f2) * .03 * A)); this.hueso(i.pecho, this.eul(v[IX.s3], b * .35 - Math.sin(f2) * .03 * A, -Math.sin(f2 + 1.2) * .05 * A - v[IX.rol] * .6)); const r1 = 1 + re * (G ? .010 : .012); (this.esc[i.pecho] ||= new V3()).set(1, r1, r1 + (r1 - 1) * .6); (this.esc[i.lomo] ||= new V3()).set(1, 1 + re * .008, 1 + re * .012);
    // hacia dónde mira
    let gy = 0, gp = 0; const lm = v[IX.mira] * (this.mira ? 1 : 0); if (lm > .02) { _a.copy(this.mira).sub(this.p[i.pecho]).sub(_b.copy(this.o[i.cabeza]).sub(this.o[i.pecho]).applyQuaternion(this.q[i.pecho])); _q.copy(this.q[i.pecho]).invert(); _a.applyQuaternion(_q); gy = Math.atan2(-_a.z, _a.x); gp = Math.atan2(_a.y, Math.hypot(_a.x, _a.z)); if (Math.abs(gy) > 2.35) { gy = 0; gp = 0; } gy = lim(gy, -1.25, 1.25) * lm; gp = (lim(gp, -.75, .95) - v[IX.n1] - v[IX.n2] - v[IX.h]) * lm; }
    const s = 1 - Math.exp(-dt * (this.mira ? 4.2 : 2.5)); this.my += (gy - this.my) * s; this.mp += (gp - this.mp) * s; this.lad = (this.lad || 0) + (this.ladeo - (this.lad || 0)) * (1 - Math.exp(-dt * 6)); const yo = Math.sin(t * .71) * .05 * (1 - sue) + this.my, po = this.mp + Math.sin(t * .93 + 1) * .02 * (1 - sue) + this.lame * Math.sin(t * 9) * .09, nb = v[IX.nb];
    this.hueso(i.cuello, this.eul(v[IX.n1] + po * .30 + Math.sin(f2 * 2 + 1) * .025 * A, (yo + nb) * .30)); this.hueso(i.nuca, this.eul(v[IX.n2] + po * .30, (yo + nb) * .32, this.lad * .3)); this.hueso(i.cabeza, this.eul(v[IX.h] + po * .40 - Math.sin(f2 * 2 + 1) * .02 * A, (yo + nb) * .38, v[IX.ti] + this.lad)); const pj = this.jadea * (.5 + .5 * Math.sin(t * 11)); this.hueso(i.boca, this.eul(-(.05 * this.jadea + .035 * pj) - this.lame * .06 * (1 + Math.sin(t * 9))));
    // orejas
    const g1 = Math.max(0, Math.sin(t * .37 + 2)) ** 30, g2 = Math.max(0, Math.sin(t * .29 + 5)) ** 30; this.hueso(i.oreja_d, this.eul(v[IX.or] + g1 * .25 + this.fuera * .3, -v[IX.oa] - g1 * .3 * Math.sin(t * 22) - this.fuera * .4)); this.hueso(i.oreja_i, this.eul(v[IX.or] + g2 * .25 + this.fuera * .3, v[IX.oa] + g2 * .3 * Math.sin(t * 22) + this.fuera * .4));
    // ojos y párpados
    this.parp -= dt; if (this.parp < 0) { this.parp = 1.6 + Math.random() * 4.5; this.pc = 1; } this.pc = Math.max(0, this.pc - dt * (this.lento ? 1.3 : 6)); const ci = Math.max(v[IX.lid], this.pc > 0 ? Math.sin(Math.PI * this.pc) ** .7 : 0), ox = lim(gy - this.my, -.35, .35) * .8, oy = lim(gp - this.mp, -.25, .25) * .8;
    for (const s of ['_d', '_i']) { const J = this.D.ojos[s]; this.hueso(i['ojo' + s], this.eul(oy, ox)); const eje = _a.set(...J.u); this.hueso(i['parpado' + s], _q.setFromAxisAngle(eje, (s === '_d' ? 1 : -1) * ci * (G ? 1.12 : 1.18))); this.hueso(i['parbajo' + s], _q.setFromAxisAngle(eje, (s === '_d' ? -1 : 1) * ci * (G ? .62 : .60))); }
    if (i.lengua !== undefined) { this.lg = (this.lg || 0) + (Math.max(this.jadea, this.lame * (.5 + .5 * Math.sin(t * 9))) - (this.lg || 0)) * (1 - Math.exp(-dt * 7)); const l = this.lg; this.hueso(i.lengua, this.eul(-.10 * pj)); (this.esc[i.lengua] ||= new V3()).set(Math.max(.02, l), Math.max(.02, l), Math.max(.02, .4 * l + .6 * l * l)); }
    // cola: cada tramo tiene su propia dirección respecto al rumbo del cuerpo, para que en reposo quede acostada en el piso
    const pi = this.pos.y + .016, cn = this.cola.length; let ca = men - b * .30, ce = 0; this.cola.forEach((k, j) => {
      if (!G) { this.hueso(k, this.eul(v[IX.t0] + .15 * this.menea, men * 6)); return; }
      const ph = t * (1.1 + this.alegre * 2.4) - j * .75, am = (.05 + .035 * j) * (1 - sue) * (.55 + this.alegre); ce += (j === 0 ? v[IX.t0] : j < 3 ? v[IX.t1] : v[IX.t2]) - Math.sin(ph * .8 + 1) * am * .4; ca += v[IX.tb] * (j ? 1 : .5) + Math.sin(ph) * am; this.hueso(k); this.q[k].copy(this.Qh).multiply(this.eul(-ce, ca));
      const h = j < cn - 1 ? this.l[this.cola[j + 1]].length() : .044; _a.set(-1, 0, 0).applyQuaternion(this.q[k]); const y = this.p[k].y + _a.y * h; if (y < pi && !this.cuelga) { _b.copy(_a); _b.y = lim((pi - this.p[k].y) / h, -1, 1); const hz = Math.hypot(_a.x, _a.z) || 1e-4, z = Math.sqrt(Math.max(.0001, 1 - _b.y * _b.y)); _b.x = _a.x / hz * z; _b.z = _a.z / hz * z; this.q[k].premultiply(_q.setFromUnitVectors(_a, _b)); } });
    // patas
    for (const c of this.patas) this.pata(c, A);
    this.ya = true; this.piel();
  }
  pata(c, A) {
    const v = this.v, [h1, h2, h3, h4] = c.L, d = c.del, m = d && c.z > 0; this.hueso(h1); const P = this.p[h1], al = c.alza, F = _a.copy(c.pt); if (m && v[IX.ma] > .05) { const k = this.i.boca, l = suave(0, 1.2, v[IX.ma]), n = Math.sin(this.t * 9) * .010 * this.lame; _b.set(.272 + v[IX.mx] - this.o[k].x, .280 + v[IX.my] + n - this.o[k].y, v[IX.mz]).applyQuaternion(this.q[k]).add(this.p[k]); F.lerp(_b, l); } F.y = Math.max(F.y, this.pos.y + c.casa.y - .002) + al; const fl = c.u < 1 && A > .1 ? Math.sin(Math.PI * c.u) : 0; let an = (d ? v[IX.fa] : v[IX.ha]) + (m ? v[IX.ma] : 0) + fl * (d ? 1.0 : -.55) + (c.u >= 1 && A > .1 && !d ? this.talon(c) : 0);
    // el pie gira sobre los dedos: con el ángulo grande queda acostado en el piso
    const K = _b.copy(c.pie).applyAxisAngle(EZ, an).applyQuaternion(this.Qh).add(F); const D = _c.subVectors(K, P); let l = D.length(); const mx = (c.l1 + c.l2) * .998, mn = Math.abs(c.l1 - c.l2) + .004; if (l > mx) { K.addScaledVector(D, mx / l - 1); F.addScaledVector(D, mx / l - 1); D.multiplyScalar(mx / l); l = mx; } else if (l < mn) { K.copy(P).addScaledVector(D, mn / l); D.multiplyScalar(mn / l); l = mn; } const u = D.clone().divideScalar(l);
    const ab = d ? v[IX.codo] : v[IX.rod], po = new V3(d ? -1 : 1, d ? -.15 : .25, c.z * ab).applyQuaternion(this.Qh); po.addScaledVector(u, -po.dot(u)).normalize(); const co = lim((c.l1 * c.l1 + l * l - c.l2 * c.l2) / (2 * c.l1 * l), -1, 1), R = P.clone().addScaledVector(u, c.l1 * co).addScaledVector(po, c.l1 * Math.sqrt(1 - co * co)), sd = new V3(0, 0, 1).applyQuaternion(this.Qh); if (R.y < this.pos.y + .016) R.y = this.pos.y + .016;
    this.q[h1].copy(base(R.clone().sub(P), sd, new Q4())).multiply(c.q0[0]); this.p[h2].copy(R); this.q[h2].copy(base(K.clone().sub(R), sd, new Q4())).multiply(c.q0[1]); this.p[h3].copy(K); this.q[h3].copy(base(F.clone().sub(K), sd, new Q4())).multiply(c.q0[2]); this.p[h4].copy(F); this.q[h4].copy(this.Qh).multiply(_q.setFromAxisAngle(EZ, an > 1.6 || an < -1 ? an * .8 : fl * (d ? -.9 : -.5) + (m ? v[IX.ma] * .6 : 0)));
  }
  talon(c) { const f = (this.fase + this.patas.indexOf(c) * .25) % 1; return -suave(.34, .62, f) * .42; }
  // matrices para la tarjeta gráfica: tres filas por hueso
  piel() { const m = this.m; for (let k = 0; k < this.n; k++) { const q = this.q[k], p = this.p[k], o = this.o[k], s = this.esc[k]; _m.makeRotationFromQuaternion(q); const e = _m.elements, sx = s ? s.x : 1, sy = s ? s.y : 1, sz = s ? s.z : 1, j = k * 12; for (let r = 0; r < 3; r++) { const a = e[r] * sx, b = e[4 + r] * sy, c = e[8 + r] * sz; m[j + r * 4] = a; m[j + r * 4 + 1] = b; m[j + r * 4 + 2] = c; m[j + r * 4 + 3] = (r === 0 ? p.x : r === 1 ? p.y : p.z) - a * o.x - b * o.y - c * o.z; } } }
}

// ------------------------------------------------------------------ geometría desde el archivo
export function mallas(D) {
  const u16 = s => { const b = b64(s); return new Uint16Array(b.buffer, 0, b.length >> 1); }, i8 = s => new Int8Array(b64(s).buffer), oct = (s, n) => { const q = i8(s), r = new Int8Array(n * 4); for (let i = 0; i < n; i++) { let x = q[i * 2] / 127, y = q[i * 2 + 1] / 127, z = 1 - Math.abs(x) - Math.abs(y); if (z < 0) { const t = x; x = (1 - Math.abs(y)) * (t >= 0 ? 1 : -1); y = (1 - Math.abs(t)) * (y >= 0 ? 1 : -1); } const l = 127 / Math.hypot(x, y, z); r[i * 4] = x * l; r[i * 4 + 1] = y * l; r[i * 4 + 2] = z * l; } return r; };
  const hace = d => { const g = new THREE.BufferGeometry(), q = u16(d.v), v = new Float32Array(q.length); for (let i = 0; i < q.length; i++) v[i] = d.lo[i % 3] + q[i] / 65535 * (d.hi[i % 3] - d.lo[i % 3]); g.setAttribute('position', new THREE.BufferAttribute(v, 3)); g.setAttribute('normal', new THREE.BufferAttribute(oct(d.n, d.nv), 4, true)); g.setAttribute('hueso', new THREE.BufferAttribute(b64(d.h), 4)); g.setAttribute('peso', new THREE.BufferAttribute(b64(d.w), 4, true)); const f = u16(d.f), nn = g.attributes.normal.array; let k = 0; for (let i = 0; i < 900; i += 3) { const [A, B, C] = [f[i] * 3, f[i + 1] * 3, f[i + 2] * 3], n = f[i] * 4; _a.set(v[B] - v[A], v[B + 1] - v[A + 1], v[B + 2] - v[A + 2]).cross(_b.set(v[C] - v[A], v[C + 1] - v[A + 1], v[C + 2] - v[A + 2])); k += Math.sign(_a.x * nn[n] + _a.y * nn[n + 1] + _a.z * nn[n + 2]); } if (k < 0) for (let i = 0; i < f.length; i += 3) { const t = f[i + 1]; f[i + 1] = f[i + 2]; f[i + 2] = t; } g.setIndex(new THREE.BufferAttribute(f, 1)); return g; };
  const c = hace(D), s = hace(D.s), x3 = (b, n) => { const r = new Uint8Array(n * 4); for (let i = 0; i < n; i++) { r[i * 4] = b[i * 3]; r[i * 4 + 1] = b[i * 3 + 1]; r[i * 4 + 2] = b[i * 3 + 2]; } return r; };
  c.setAttribute('uv', new THREE.BufferAttribute(u16(D.uv), 2, true)); c.setAttribute('flujo', new THREE.BufferAttribute(oct(D.g, D.nv), 4, true)); c.setAttribute('ex', new THREE.BufferAttribute(x3(b64(D.ex), D.nv), 4, true));
  const cc = b64(D.s.c), n = D.s.nv, k = new Uint8Array(n * 4), t = new Uint8Array(n * 4), qq = new Uint8Array(b64(D.s.q).buffer); for (let i = 0; i < n; i++) { for (let j = 0; j < 4; j++) k[i * 4 + j] = cc[i * 5 + j]; for (let j = 0; j < 3; j++) t[i * 4 + j] = qq[i * 3 + j]; t[i * 4 + 3] = Math.round(cc[i * 5 + 4] / 50) * 40; } s.setAttribute('col', new THREE.BufferAttribute(k, 4, true)); s.setAttribute('loc', new THREE.BufferAttribute(new Int8Array(t.buffer), 4, true));
  // capas de pelo: la misma malla varias veces, cada una un poco más afuera
  const p = new THREE.InstancedBufferGeometry(); for (const a in c.attributes) p.setAttribute(a, c.attributes[a]); p.setIndex(c.index); p.instanceCount = 0;
  // bigotes: cintas finas que siempre dan la cara
  const B = D.bigotes, S = 8, bw = new THREE.BufferGeometry(), R = [], U = [], C = [], E = [], I = []; B.forEach((w, i) => { for (let k = 0; k <= S; k++) for (const l of [-1, 1]) { R.push(w[0], w[1], w[2]); U.push(w[3], w[4], w[5]); C.push(w[6], w[7], w[8]); E.push(k / S, l); } for (let k = 0; k < S; k++) { const a = (i * (S + 1) + k) * 2; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } }); bw.setAttribute('position', new THREE.Float32BufferAttribute(R, 3)); bw.setAttribute('punta', new THREE.Float32BufferAttribute(U, 3)); bw.setAttribute('curva', new THREE.Float32BufferAttribute(C, 3)); bw.setAttribute('t', new THREE.Float32BufferAttribute(E, 2)); bw.setIndex(I);
  return { cuerpo: c, pelo: p, suelto: s, bigotes: bw };
}
export { giro, lim, suave };
