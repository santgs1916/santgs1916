// La luz del día y de las lámparas: qué hora es, dónde está el sol, cuánta luz llega a cada cuarto y cómo se adapta el ojo.
import { Cielo, posicionSol, amanecer, pesosSol, luma, TIEMPOS, MIAMI, miami } from './cielo.js';
import { U } from './sombreado.js';

const PI = Math.PI, RAD = PI / 180, sube = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export const CUARTOS_LUZ = [['sala', 'Sala'], ['comedor', 'Comedor'], ['cocina', 'Cocina'], ['estudio', 'Estudio'], ['entrada', 'Entrada'], ['pasillo', 'Pasillo'], ['habitacion', 'Habitación'], ['bano', 'Baño'], ['social', 'Baño social'], ['ropas', 'Ropas'], ['balcon', 'Terraza']];
// Luces del apartamento. k: brillo con que se ve la lámpara · led: tira de color cambiante
const c2700 = [1, .655, .345], c3000 = [1, .70, .42], c4000 = [1, .82, .64];
export const LUCES = {
  sala: { t: 'Luces de techo', c: c3000, k: 5 }, sala_led: { t: 'Luz indirecta del cielo raso', c: c2700, k: 3 }, tv_sala: { t: 'LED detrás del televisor', c: c2700, k: 4, led: 1 }, cine_sala: { t: 'Televisor', c: [.8, .9, 1], k: 0, tele: 'sala' }, pie: { t: 'Lámpara de arco', c: c2700, k: 5 },
  comedor: { t: 'Lámpara del comedor', c: c2700, k: 4 }, cocina: { t: 'Luces de techo', c: c4000, k: 5 }, cocina_led: { t: 'LED bajo los muebles', c: c3000, k: 4, led: 1 }, isla: { t: 'Lámparas de la isla', c: c2700, k: 5 }, entrada: { t: 'Entrada y pasillo', c: c3000, k: 5 }, estudio: { t: 'Luces del estudio', c: c3000, k: 5 },
  habitacion: { t: 'Luces de techo', c: c3000, k: 5 }, hab_led: { t: 'Luz indirecta del cielo raso', c: c2700, k: 3 }, mesas: { t: 'Lámparas de noche', c: c2700, k: 2.2 }, tv_hab: { t: 'LED detrás del televisor', c: c2700, k: 4, led: 1 }, cine_hab: { t: 'Televisor', c: [.8, .9, 1], k: 0, tele: 'hab' },
  bano: { t: 'Luces de techo', c: c3000, k: 5 }, bano_led: { t: 'Luz de los espejos', c: c4000, k: 4 }, social: { t: 'Baño social', c: c3000, k: 5 }, servicio: { t: 'Luz del cuarto de ropas', c: c4000, k: 5 }, balcon: { t: 'Luces de la terraza', c: c2700, k: 4 }, corredor: { t: 'Corredor del edificio', c: c3000, k: 4 },
};
export const TIRAS = { calido: ['Cálido', [1, .655, .345]], blanco: ['Blanco', [.86, .95, 1]], ambar: ['Ámbar', [1, .42, .06]], coral: ['Coral', [1, .20, .13]], rosa: ['Rosa', [1, .10, .42]], violeta: ['Violeta', [.48, .12, 1]], azul: ['Azul', [.07, .30, 1]], turquesa: ['Turquesa', [.03, .85, .75]] };
// el ojo ve los colores saturados más brillantes de lo que dice su luminancia: el azul no llega a los mismos lux que el blanco
const norma = c => { const l = luma(c), m = Math.max(...c), k = l ** .45 * (m * .72) ** .55; return c.map(v => v / k); };
export const ESCENAS = {
  noche: ['Noche', { sala: .16, sala_led: .85, tv_sala: 1, cine_sala: 1, pie: .9, comedor: .7, cocina: .28, cocina_led: 1, isla: .85, entrada: .45, estudio: .5, habitacion: .06, hab_led: .8, mesas: 1, tv_hab: 1, cine_hab: 1, bano: .5, bano_led: 1, social: .7, servicio: .5, balcon: 1 }],
  todo: ['Todo prendido', Object.fromEntries(Object.keys(LUCES).map(g => [g, 1]))],
  cine: ['Cine', { tv_sala: .8, cine_sala: 1, sala_led: .06, cocina_led: .25, tv_hab: .8, cine_hab: 1, balcon: .3 }],
  cena: ['Cena', { comedor: .8, sala_led: .28, isla: .5, cocina_led: .6, pie: .5, balcon: .8, entrada: .15, mesas: .7, hab_led: .2, bano_led: .5 }],
  relajo: ['Relajado', { sala_led: .38, tv_sala: .7, pie: .7, cocina_led: .4, hab_led: .35, mesas: .7, tv_hab: .6, bano_led: .6, balcon: .6 }],
  apagado: ['Todo apagado', {}],
};

export class LuzDia {
  constructor(J, motor, exterior, cielo) {
    this.J = J; this.motor = motor; this.ext = exterior; this.cielo = cielo; this.cielo2 = new Cielo(cielo.atm); const G = J.grupos_luz;
    // lam: cuánto debe quedar prendida cada luz · ve: cuánto va prendida en este instante (suben y bajan suave)
    this.e = { dia: 80, hora: 18.4, tiempo: 'despejado', lam: Object.fromEntries(G.map(g => [g, g === 'corredor' ? 1 : 0])), color: { tv_sala: 'calido', tv_hab: 'calido', cocina_led: 'calido' } }; this.ve = Object.fromEntries(G.map(g => [g, 0])); this.pantalla = { sala: [.5, .7, 1], hab: [.5, .7, 1] };
    this.expo = 1; this.gan = [1, 1, 1]; this.medido = 0; this.taller = false;   // taller: la maqueta oscura de las instalaciones, siempre de noche y con la misma exposición
  }
  sol(hora = this.e.hora, dia = this.e.dia) { const s = posicionSol(dia, hora, miami(dia)); return { el: s.el, az: s.az, rel: ((s.az - MIAMI.rumbo + 540) % 360) - 180 }; }
  dias(dia = this.e.dia) { return amanecer(dia, miami(dia)); }
  color(g) { const q = LUCES[g], t = this.e.color[g]; if (q.tele) return norma(this.pantalla[q.tele]); return norma(q.led && t ? TIRAS[t][1] : q.c); }

  // Lux (en miles) de un cuarto: natural indirecta, sol directo promedio y lámparas
  cuarto(k, r = this.r, lam = this.ve) {
    const q = this.J.luz[k], w = r.w, n = [0, 0, 0], l = [0, 0, 0]; let d = 0;
    this.J.grupos_luz.forEach((g, i) => { if (!lam[g]) return; const v = this.color(g); for (let c = 0; c < 3; c++) l[c] += lam[g] * v[c] * q.lamparas[i * 3 + c] * .001; });
    for (let c = 0; c < 3; c++) { for (let z = 0; z < 3; z++) n[c] += PI * r.zonas[z][c] * q.cielo[z * 3 + c]; for (let i = 0; i < 4; i++) if (w.p[i]) n[c] += r.sol[c] * w.p[i] * q.sol[w.k[i] * 3 + c]; }
    if (r.sol[0] > .01) for (let i = 0; i < 4; i++) d += w.p[i] * q.directo[w.k[i]]; d *= luma(r.sol) * Math.max(0, Math.sin(r.el * RAD)) * (k === 'balcon' ? 1 : .9);
    return { nat: n, dir: d, lam: l, total: luma(n) + d };
  }
  calcula(hora, dia, rapido) { const s = this.sol(hora, dia), c = rapido ? this.cielo2 : this.cielo, r = c.calcula(s.rel, s.el, this.e.tiempo, rapido); r.w = pesosSol(this.J.AZ, this.J.EL, s.rel, s.el); r.azReal = s.az; return r; }
  // Las luces suben y bajan suave. Devuelve verdadero mientras cambian
  atenua(dt) { let m = false; const V = this.ve, L = this.e.lam; for (const g in V) { const d = L[g] - V[g]; if (Math.abs(d) < .004) { if (V[g] !== L[g]) { V[g] = L[g]; m = true; } continue; } V[g] += d * (1 - Math.exp(-dt / (d > 0 ? .10 : .16))); m = true; } return m; }
  // Recalcula cielo y luces y las manda al motor. rapido = a media resolución, mientras algo cambia
  aplica(rapido = false, soloLuces = false) {
    const e = this.e, W = TIEMPOS[e.tiempo], h = this.taller ? 23 : e.hora, r = this.r = soloLuces && this.r ? this.r : this.calcula(h, e.dia, false); if (!soloLuces) { this.cielo.sube(); this.ext.actualiza(r, W.nube, W.gris, h, e.dia, W.sol); }
    const lam = this.J.grupos_luz.map(g => this.ve[g] ? this.color(g).map(v => v * this.ve[g]) : [0, 0, 0]), em = {}; this.J.grupos_luz.forEach((g, i) => em['led_' + g] = lam[i].map(v => v * LUCES[g].k * (.35 + .65 * Math.min(1, this.ve[g]))));
    this.tabla = Object.fromEntries(CUARTOS_LUZ.map(([k]) => [k, this.cuarto(k)])); const T = this.tabla, t = q => luma(q.nat) + luma(q.lam), a = T.sala, b = T.habitacion, Ein = Math.max(.004, (t(a) + t(b)) / 2), nat = Math.max(1e-5, (luma(a.nat) + luma(b.nat)) / 2), Eex = Math.max(1e-4, luma(r.horizontal));
    // la cámara de los ojos: afuera hay cientos de veces más luz que adentro, y aun así se ven los dos
    const noche = this.noche = sube(-2, -8, r.el), k = Math.min(1, (Math.max(nat, .02) / Math.max(Eex, .02)) ** .72) * (1 + 4 * noche), rs = luma(r.sol) / Ein; this.k = k; this.Ein = Ein; this.Eex = Eex;
    U.uZonas.value.set(1, k, rs > 9 ? (9 / rs) ** .62 : 1, 1); U.uRefE.value.set(Ein, Math.max(Eex * .5, .004)); this.motor.ambiente = t(a);
    const q = { hab: 'habitacion', lav: 'ropas' }; this.J.sondas.forEach((s, i) => { this.motor.mat.sondas[i].uRefS.value = s === 'balcon' ? U.uRefE.value.y : Math.max(.002, t(T[q[s] || s])); });
    const lamp = luma(a.lam) + luma(T.comedor.lam) + luma(b.lam); this.motor.reflejaVentana = lamp > luma(r.zonas[1]) * .4 ? 1 : 0;
    this.motor.ilumina({ zonas: r.zonas, domo: r.domo, sol: r.sol, dir: r.dir, az: r.az, el: r.el, lamparas: lam, emision: em }, rapido); return r;
  }
  // Exposición deseada según el cuarto donde está el observador
  objetivo(cuarto, abierto) {
    if (this.taller) return { x: 9, g: [1, 1, 1] }; let E, c; if (abierto) { c = this.r.difusa.map((v, i) => v * .72 + this.r.sol[i] * U.uZonas.value.z * .40 + this.tabla.sala.lam[i]); E = luma(c); }
    else { const q = this.tabla[cuarto] || this.tabla.sala, af = cuarto === 'balcon', k = af ? this.k : 1; c = q.nat.map((v, i) => (v + (af ? q.dir * this.r.sol[i] / Math.max(1e-4, luma(this.r.sol)) * .6 : 0) + q.lam[i]) * k); E = luma(c) + (cuarto === 'balcon' ? 0 : Math.min(q.dir, luma(q.nat)) * .15); }
    const adap = v => 3.3 / (Math.max(v, .0014) ** .9), base = adap(E); let x = base; if (this.medido > 0) x = Math.max(base / 3.2, Math.min(base * 2.4, base ** .35 * adap(this.medido * 6.0) ** .65));
    // de noche la imagen queda un poco más oscura que de día: así se siente de noche
    x *= 1 - this.noche * (abierto ? -.22 : .26);
    // con el sol en el horizonte se expone para el cielo, no para la sala: por eso los colores salen tan intensos
    const oca = sube(9, 1.5, this.r.el) * sube(-9, -3, this.r.el); this.ocaso = oca; U.uBar.value = .55 * (1 - .9 * Math.max(oca, this.noche)); x *= 1 - (abierto ? 0 : cuarto === 'balcon' ? .55 : .26) * oca;
    const s = luma(c), nat = cuarto === 'balcon' ? 1 : Math.min(1, luma((this.tabla[cuarto] || this.tabla.sala).nat) / Math.max(1e-5, s)), azul = sube(1.02, 1.30, c[2] / Math.max(1e-6, c[0])) * sube(-2, 9, this.r.el), wb = (.50 - .06 * nat + .24 * azul) * (1 - (cuarto === 'balcon' || abierto ? .97 : .24) * sube(14, 3, this.r.el) * sube(-10, -5, this.r.el)); return { x, g: c.map(v => Math.max(.5, Math.min(2.0, (s / Math.max(1e-6, v)) ** wb))) };
  }
  // Acerca la exposición al objetivo; devuelve verdadero mientras cambia
  adapta(dt, cuarto, abierto, ya = false) {
    const o = this.objetivo(cuarto, abierto), f = ya ? 1 : 1 - Math.exp(-dt / .28), a = Math.log(o.x / this.expo); let m = Math.abs(a); this.expo *= Math.exp(a * f); for (let c = 0; c < 3; c++) { const d = o.g[c] - this.gan[c]; m = Math.max(m, Math.abs(d)); this.gan[c] += d * f; }
    const u = this.motor.pFin.uniforms; u.uExpo.value = this.expo; const l = luma(this.gan); u.uGan.value.set(...this.gan.map(v => v / l)); u.uSat.value = 1.18 + .24 * (this.ocaso || 0); u.uCon.value = 1.12 + .07 * (this.ocaso || 0) + .05 * (this.noche || 0); return m > .012;
  }
  // Luz natural de cada cuarto a lo largo del día (de 6 a 21 h, cada 30 min)
  dia24() { const H = []; for (let h = 6; h <= 21; h += .5) { const r = this.calcula(h, this.e.dia, true); H.push({ h, el: r.el, v: Object.fromEntries(CUARTOS_LUZ.map(([k]) => [k, this.cuarto(k, r, {}).total * 1000 || 0])) }); } return H; }
}
export const palabraLux = v => v < 10 ? 'Sin luz natural' : v < 50 ? 'Casi nada' : v < 150 ? 'Poca' : v < 300 ? 'Suave' : v < 1000 ? 'Buena' : v < 5000 ? 'Muy buena' : 'Muchísima';
export const hora12 = h => { h = ((h % 24) + 24) % 24; let m = Math.round(h * 60); if (m >= 1440) m = 0; const H = m / 60 | 0; m %= 60; return `${H % 12 || 12}:${String(m).padStart(2, '0')} ${H < 12 ? 'a. m.' : 'p. m.'}`; };
const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'], ND = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
export const fecha = d => { let m = 0; while (d > ND[m]) d -= ND[m++]; return `${d} de ${MESES[m]}`; };
export { TIEMPOS, posicionSol };
