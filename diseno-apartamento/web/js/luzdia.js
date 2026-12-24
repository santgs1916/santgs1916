// La luz del día: qué hora es, dónde está el sol, cuánta luz llega a cada cuarto y cómo se adapta el ojo.
import { Cielo, posicionSol, amanecer, pesosSol, luma, TIEMPOS, LUGARES } from './cielo.js';
import { U } from './sombreado.js';

const PI = Math.PI, RAD = PI / 180;
const TIBIA = [1, .705, .43], CALIDA = [1, .63, .335], norma = c => c.map(v => v / luma(c));
const COLOR = { sala: norma(TIBIA), mesas: norma(CALIDA), bano: norma([1, .76, .52]), cocina: norma([1, .74, .49]) };
export const CUARTOS_LUZ = [['sala', 'Sala'], ['comedor', 'Comedor'], ['cocina', 'Cocina'], ['estudio', 'Escritorio'], ['entrada', 'Entrada'], ['pasillo', 'Pasillo'], ['habitacion', 'Habitación'], ['bano', 'Baño'], ['ropas', 'Clóset de ropas'], ['balcon', 'Balcón']];
export const RUMBOS = [['N', 0, 'norte'], ['NE', 45, 'nororiente'], ['E', 90, 'oriente'], ['SE', 135, 'suroriente'], ['S', 180, 'sur'], ['SO', 225, 'suroccidente'], ['O', 270, 'occidente'], ['NO', 315, 'noroccidente']];

export class LuzDia {
  constructor(J, motor, exterior, cielo) {
    this.J = J; this.motor = motor; this.ext = exterior; this.cielo = cielo; this.cielo2 = new Cielo(cielo.atm);
    this.e = { dia: 172, hora: 15.5, tiempo: 'despejado', lugar: 0, rumbo: 270, lam: Object.fromEntries(J.grupos_luz.map(g => [g, g === 'mesas' || g === 'bano' || g === 'corredor' ? 1 : 0])), tv: 0 };
    this.expo = 1; this.gan = [1, 1, 1]; this.medido = 0; this.aDonde = null;
  }
  sol(hora = this.e.hora, dia = this.e.dia) { const s = posicionSol(dia, hora, LUGARES[this.e.lugar]); return { el: s.el, az: s.az, rel: ((s.az - this.e.rumbo + 540) % 360) - 180 }; }
  dias() { return amanecer(this.e.dia, LUGARES[this.e.lugar]); }
  color(g) { return COLOR[g] || COLOR.sala; }

  // Lux (en miles) de un cuarto: natural indirecta, sol directo promedio y lámparas
  cuarto(k, r = this.r, lam = this.e.lam) {
    const q = this.J.luz[k], w = r.w, n = [0, 0, 0], l = [0, 0, 0]; let d = 0;
    for (let c = 0; c < 3; c++) { for (let z = 0; z < 3; z++) n[c] += PI * r.zonas[z][c] * q.cielo[z * 3 + c]; for (let i = 0; i < 4; i++) if (w.p[i]) n[c] += r.sol[c] * w.p[i] * q.sol[w.k[i] * 3 + c]; this.J.grupos_luz.forEach((g, i) => { l[c] += lam[g] * this.color(g)[c] * q.lamparas[i * 3 + c] * .001; }); }
    if (r.sol[1] > .01) for (let i = 0; i < 4; i++) d += w.p[i] * q.directo[w.k[i]]; d *= luma(r.sol) * Math.max(0, Math.sin(r.el * RAD)) * (k === 'balcon' ? 1 : .9);
    return { nat: n, dir: d, lam: l, total: luma(n) + d };
  }
  calcula(hora, dia, rapido) {
    const s = this.sol(hora, dia), c = rapido ? this.cielo2 : this.cielo, r = c.calcula(s.rel, s.el, this.e.tiempo, rapido); r.w = pesosSol(this.J.AZ, this.J.EL, s.rel, s.el);
    const h = this.ext.horizonte; if (h) { const f = Math.max(0, Math.min(1, (s.el - h + .5) / .8)); r.sol = r.sol.map(v => v * f); } r.azReal = s.az; return r;
  }
  // Recalcula cielo y luces y las manda al motor
  aplica() {
    const e = this.e, r = this.r = this.calcula(e.hora, e.dia, false), W = TIEMPOS[e.tiempo]; this.cielo.sube(); this.ext.actualiza(r, W.nube, W.gris, e.hora);
    const lam = this.J.grupos_luz.map(g => e.lam[g] ? this.color(g).map(v => v * e.lam[g]) : [0, 0, 0]), em = {}; this.J.grupos_luz.forEach((g, i) => em['led_' + g] = lam[i].map(v => v * (g === 'mesas' ? 1.5 : 5)));
    em.pantalla = e.tv ? [.34, .36, .40] : [0, 0, 0];
    const a = this.cuarto('sala'), b = this.cuarto('habitacion'), t = q => luma(q.nat) + luma(q.lam), Ein = Math.max(.004, (t(a) + t(b)) / 2), nat = Math.max(1e-5, (luma(a.nat) + luma(b.nat)) / 2), Eex = Math.max(1e-4, luma(r.horizontal));
    const k = Math.min(1, (Math.max(nat, .02) / Math.max(Eex, .02)) ** .78), rs = luma(r.sol) / Ein; this.k = k; this.Ein = Ein; this.Eex = Eex;
    U.uZonas.value.set(1, k, rs > 9 ? (9 / rs) ** .68 : 1, 1); U.uRefE.value.set(Ein, Math.max(Eex * .5, .004));
    { const q = { sala: 'sala', cocina: 'cocina', hab: 'habitacion', bano: 'bano' }; this.J.sondas.forEach((s, i) => { this.motor.mat.sondas[i].uRefS.value = q[s] ? Math.max(.002, t(this.cuarto(q[s]))) : U.uRefE.value.y; }); }
    this.motor.ilumina({ zonas: r.zonas, domo: r.domo, sol: r.sol, dir: r.dir, az: r.az, el: r.el, lamparas: lam, emision: em }); this.tabla = Object.fromEntries(CUARTOS_LUZ.map(([k]) => [k, this.cuarto(k)])); this.medido = 0; return r;
  }
  // Exposición deseada según el cuarto donde está el observador
  objetivo(cuarto, abierto) {
    let E, c; if (abierto) { c = this.r.difusa.map((v, i) => v * .72 + this.r.sol[i] * U.uZonas.value.z * .10 + this.tabla.sala.lam[i]); E = luma(c); }
    else { const q = this.tabla[cuarto] || this.tabla.sala, k = cuarto === 'balcon' ? this.k : 1; c = q.nat.map((v, i) => (v + (k < 1 ? q.dir * this.r.sol[i] / Math.max(1e-4, luma(this.r.sol)) * .6 : 0)) * k + q.lam[i]); E = luma(c) + (cuarto === 'balcon' ? 0 : Math.min(q.dir, luma(q.nat)) * .15); }
    const adap = v => 3.3 / (Math.max(v, .0009) ** .9), base = adap(E); let x = base; if (this.medido > 0) x = Math.max(base / 3.2, Math.min(base * 2.4, base ** .35 * adap(this.medido * 6.0) ** .65));
    const s = luma(c), nat = cuarto === 'balcon' ? 1 : Math.min(1, luma((this.tabla[cuarto] || this.tabla.sala).nat) / Math.max(1e-5, s)), wb = .78 - .30 * nat; return { x, g: c.map(v => Math.max(.4, Math.min(2.6, (s / Math.max(1e-6, v)) ** wb))) };
  }
  // Acerca la exposición al objetivo; devuelve verdadero mientras cambia
  adapta(dt, cuarto, abierto, ya = false) {
    const o = this.objetivo(cuarto, abierto), f = ya ? 1 : 1 - Math.exp(-dt / .28), a = Math.log(o.x / this.expo); let m = Math.abs(a); this.expo *= Math.exp(a * f); for (let c = 0; c < 3; c++) { const d = o.g[c] - this.gan[c]; m = Math.max(m, Math.abs(d)); this.gan[c] += d * f; }
    const u = this.motor.pFin.uniforms; u.uExpo.value = this.expo; const l = luma(this.gan); u.uGan.value.set(...this.gan.map(v => v / l)); return m > .012;
  }
  // Luz natural de cada cuarto a lo largo del día (de 5 a 20 h, cada 30 min)
  dia24() { const H = []; for (let h = 5; h <= 20; h += .5) { const r = this.calcula(h, this.e.dia, true); H.push({ h, el: r.el, v: Object.fromEntries(CUARTOS_LUZ.map(([k]) => [k, this.cuarto(k, r, {}).total * 1000 || 0])) }); } return H; }
}
export const palabraLux = v => v < 10 ? 'Sin luz natural' : v < 50 ? 'Casi nada' : v < 150 ? 'Poca' : v < 300 ? 'Suave' : v < 1000 ? 'Buena' : v < 5000 ? 'Muy buena' : 'Muchísima';
export const hora12 = h => { h = ((h % 24) + 24) % 24; let m = Math.round(h * 60); if (m >= 1440) m = 0; const H = m / 60 | 0; m %= 60; return `${H % 12 || 12}:${String(m).padStart(2, '0')} ${H < 12 ? 'a. m.' : 'p. m.'}`; };
const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'], ND = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
export const fecha = d => { let m = 0; while (d > ND[m]) d -= ND[m++]; return `${d} de ${MESES[m]}`; };
export { LUGARES, TIEMPOS, posicionSol };
