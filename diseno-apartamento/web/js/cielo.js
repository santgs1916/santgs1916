// Sol y cielo: posición del sol según fecha, hora y lugar, y color físico del cielo (Rayleigh + Mie + ozono + dispersión múltiple).
// Unidades: miles de lux (klx) y klx por estereorradián.
import * as THREE from 'three';

const RAD = Math.PI / 180;
export const LUGARES = [
  { id: 'bogota', nombre: 'Bogotá', lat: 4.71, lon: -74.07, tz: -5 },
  { id: 'medellin', nombre: 'Medellín', lat: 6.25, lon: -75.56, tz: -5 },
  { id: 'mexico', nombre: 'Ciudad de México', lat: 19.43, lon: -99.13, tz: -6 },
  { id: 'lima', nombre: 'Lima', lat: -12.05, lon: -77.04, tz: -5 },
  { id: 'santiago', nombre: 'Santiago', lat: -33.45, lon: -70.67, tz: -4 },
  { id: 'buenosaires', nombre: 'Buenos Aires', lat: -34.6, lon: -58.38, tz: -3 },
  { id: 'miami', nombre: 'Miami', lat: 25.76, lon: -80.19, tz: -5 },
  { id: 'madrid', nombre: 'Madrid', lat: 40.42, lon: -3.7, tz: 1 },
];

// Azimut (desde el norte, hacia el este) y altura del sol, en grados. hora = hora de reloj.
export function posicionSol(dia, hora, lugar) {
  const b = 2 * Math.PI * (dia - 81) / 364;
  const eot = 9.87 * Math.sin(2 * b) - 7.53 * Math.cos(b) - 1.5 * Math.sin(b);          // minutos
  const solar = hora + (4 * (lugar.lon - 15 * lugar.tz) + eot) / 60;
  const dec = 23.44 * RAD * Math.sin(2 * Math.PI * (284 + dia) / 365), lat = lugar.lat * RAD, h = (solar - 12) * 15 * RAD;
  const s = Math.sin(lat) * Math.sin(dec) + Math.cos(lat) * Math.cos(dec) * Math.cos(h), el = Math.asin(Math.max(-1, Math.min(1, s)));
  const az = Math.atan2(-Math.cos(dec) * Math.sin(h), Math.sin(dec) * Math.cos(lat) - Math.cos(dec) * Math.sin(lat) * Math.cos(h));
  return { az: (az / RAD + 360) % 360, el: el / RAD };
}
export function amanecer(dia, lugar) {   // horas de reloj de salida y puesta
  let a = null, b = null, ant = posicionSol(dia, 0, lugar).el;
  for (let i = 1; i <= 288; i++) { const h = i / 12, e = posicionSol(dia, h, lugar).el; if (ant < -.8 && e >= -.8) a = h; if (ant >= -.8 && e < -.8) b = h; ant = e; }
  return [a, b];
}

// Mezcla de las cuatro posiciones de sol calculadas más cercanas. az: desde la normal de la fachada.
export function pesosSol(AZ, EL, az, el) {
  let f = 1, a = az; if (Math.abs(az) > 80) { a = 80 * Math.sign(az); const luz = Math.max(0, 1 - 2.6 * Math.max(0, -Math.cos(az * RAD)) / Math.max(.02, Math.tan(Math.max(1, el) * RAD)) / 2.4); f = Math.abs(az) < 95 ? 1 + (luz - 1) * (Math.abs(az) - 80) / 15 : luz; }
  const iv = (L, v) => { v = Math.max(L[0], Math.min(L[L.length - 1], v)); let i = 0; while (i < L.length - 2 && L[i + 1] < v) i++; return [i, (v - L[i]) / (L[i + 1] - L[i])]; };
  const [i, u] = iv(AZ, a), [j, w] = iv(EL, el), n = AZ.length; if (el < -.3) f = 0;
  return { k: [j * n + i, j * n + i + 1, j * n + n + i, j * n + n + i + 1], p: [(1 - u) * (1 - w), u * (1 - w), (1 - u) * w, u * w].map(v => v * f) };
}

// ------------------------------------------------------------------ atmósfera
const RT = 6360, RA = 6460, BR = [5.802e-3, 13.558e-3, 33.1e-3], BM = 3.996e-3, BMA = 4.44e-4, BO = [.65e-3, 1.881e-3, .085e-3];
const E0 = [128, 124, 122];
const NH = 32, NM = 64;
function medio(h, k, o) {   // coeficientes a altura h (km)
  const r = Math.exp(-h / 8), m = Math.exp(-h / 1.2) * k, z = Math.max(0, 1 - Math.abs(h - 25) / 15);
  for (let c = 0; c < 3; c++) { o[c] = BR[c] * r; o[3 + c] = o[c] + (BM + BMA) * m + BO[c] * z; }
  o[6] = BM * m;
}
const salida = (r, mu) => { const d = r * r * (mu * mu - 1) + RA * RA; return -r * mu + Math.sqrt(Math.max(0, d)); };
const piso = (r, mu) => { if (mu >= 0) return -1; const d = r * r * (mu * mu - 1) + RT * RT; return d < 0 ? -1 : -r * mu - Math.sqrt(d); };

export class Atmosfera {
  constructor(turbidez = 1.3) {
    this.k = turbidez; this.T = new Float32Array(NH * NM * 3); this.MS = new Float32Array(NH * NM * 3);
    const o = new Float64Array(7);
    for (let i = 0; i < NH; i++) for (let j = 0; j < NM; j++) {
      const r = RT + this.alt(i), mu = this.cos(j), g = piso(r, mu), t = [0, 0, 0];
      const L = salida(r, mu), N = 40;
      if (g > 0) { this.T.set([0, 0, 0], (i * NM + j) * 3); continue; }
      for (let s = 0; s < N; s++) { const d = (s + .5) / N * L, h = Math.sqrt(r * r + d * d + 2 * r * mu * d) - RT; medio(Math.max(0, h), this.k, o); for (let c = 0; c < 3; c++) t[c] += o[3 + c] * L / N; }
      for (let c = 0; c < 3; c++) this.T[(i * NM + j) * 3 + c] = Math.exp(-t[c]);
    }
    this.multiple();
  }
  alt(i) { return (i / (NH - 1)) ** 2 * 99.9 + .01; }
  cos(j) { const v = j / (NM - 1); return v < .5 ? -.35 * (1 - 2 * v) ** 2 : (2 * v - 1) ** 2; }
  busca(tab, h, mu, o) {
    const u = Math.sqrt(Math.max(0, Math.min(1, (h - .01) / 99.9))) * (NH - 1), v = (mu < 0 ? .5 * (1 - Math.sqrt(Math.min(1, -mu / .35))) : .5 * (1 + Math.sqrt(mu))) * (NM - 1);
    const i = Math.min(NH - 2, u | 0), j = Math.min(NM - 2, v | 0), a = u - i, b = v - j, p = (i * NM + j) * 3, q = p + NM * 3;
    for (let c = 0; c < 3; c++) o[c] = (tab[p + c] * (1 - b) + tab[p + 3 + c] * b) * (1 - a) + (tab[q + c] * (1 - b) + tab[q + 3 + c] * b) * a;
  }
  multiple() {
    const o = new Float64Array(7), Ts = [0, 0, 0], ND = 48, MS = new Float32Array(NH * NM * 3);
    const dirs = []; for (let i = 0; i < ND; i++) { const z = 1 - 2 * (i + .5) / ND, f = i * 2.399963; dirs.push([Math.sqrt(1 - z * z) * Math.cos(f), z, Math.sqrt(1 - z * z) * Math.sin(f)]); }
    for (let i = 0; i < NH; i += 1) for (let j = 0; j < NM; j += 1) {
      const r = RT + this.alt(i), mu = this.cos(j), sx = Math.sqrt(1 - mu * mu), L2 = [0, 0, 0], F = [0, 0, 0];
      for (const d of dirs) {
        const g = piso(r, d[1]), L = g > 0 ? g : salida(r, d[1]), N = 14, tr = [1, 1, 1], ds = L / N;
        for (let s = 0; s < N; s++) {
          const t = (s + .5) * ds, x = d[0] * t, y = r + d[1] * t, z = d[2] * t, rr = Math.sqrt(x * x + y * y + z * z), h = Math.max(0, rr - RT);
          medio(h, this.k, o); this.busca(this.T, h, (x * sx + y * mu) / rr, Ts);
          for (let c = 0; c < 3; c++) { const ex = Math.exp(-o[3 + c] * ds), sc = o[c] + o[6], q = tr[c] * (1 - ex) / Math.max(1e-9, o[3 + c]) * sc; L2[c] += q * Ts[c] / (4 * Math.PI); F[c] += q; tr[c] *= ex; }
        }
        if (g > 0) { const x = d[0] * g, y = r + d[1] * g, z = d[2] * g, m = (x * sx + y * mu) / RT; if (m > 0) { this.busca(this.T, 0, m, Ts); for (let c = 0; c < 3; c++) L2[c] += tr[c] * Ts[c] * m * .25 / Math.PI; } }
      }
      for (let c = 0; c < 3; c++) MS[(i * NM + j) * 3 + c] = L2[c] / ND / (1 - Math.min(.95, F[c] / ND));
    }
    this.MS = MS;
  }
  transmision(el) { const o = [0, 0, 0]; this.busca(this.T, .2, Math.sin(el * RAD), o); return o; }
  // radiancia (klx/sr) hacia una dirección con altura e y separación horizontal a respecto al sol
  radiancia(e, a, elSol, out) {
    const o = Atmosfera.o, Ts = Atmosfera.a, Ms = Atmosfera.b, r = RT + .2, dy = Math.sin(e), dh = Math.cos(e), dx = dh * Math.cos(a), dz = dh * Math.sin(a);
    const sy = Math.sin(elSol * RAD), sx = Math.cos(elSol * RAD), nu = dx * sx + dy * sy, L = salida(r, dy), N = 16;
    const pr = 3 / (16 * Math.PI) * (1 + nu * nu), g = .78, pm = 3 / (8 * Math.PI) * (1 - g * g) * (1 + nu * nu) / ((2 + g * g) * Math.pow(1 + g * g - 2 * g * nu, 1.5));
    let t0 = 0, a0 = 1, a1 = 1, a2 = 1; out[0] = out[1] = out[2] = 0;
    for (let s = 0; s < N; s++) {
      const t1 = L * ((s + 1) / N) ** 2, t = t0 + (t1 - t0) * .5, ds = t1 - t0; t0 = t1;
      const x = dx * t, y = r + dy * t, z = dz * t, rr = Math.sqrt(x * x + y * y + z * z), h = Math.max(0, rr - RT), m = (x * sx + y * sy) / rr;
      medio(h, this.k, o); this.busca(this.T, h, m, Ts); this.busca(this.MS, h, m, Ms);
      const e0 = Math.exp(-o[3] * ds), e1 = Math.exp(-o[4] * ds), e2 = Math.exp(-o[5] * ds);
      out[0] += a0 * (1 - e0) / Math.max(1e-9, o[3]) * (Ts[0] * (o[0] * pr + o[6] * pm) + Ms[0] * (o[0] + o[6]));
      out[1] += a1 * (1 - e1) / Math.max(1e-9, o[4]) * (Ts[1] * (o[1] * pr + o[6] * pm) + Ms[1] * (o[1] + o[6]));
      out[2] += a2 * (1 - e2) / Math.max(1e-9, o[5]) * (Ts[2] * (o[2] * pr + o[6] * pm) + Ms[2] * (o[2] + o[6]));
      a0 *= e0; a1 *= e1; a2 *= e2;
    }
    out[0] *= E0[0]; out[1] *= E0[1]; out[2] *= E0[2];
  }
}
Atmosfera.o = new Float64Array(7); Atmosfera.a = [0, 0, 0]; Atmosfera.b = [0, 0, 0];

// ------------------------------------------------------------------ estado del cielo para una hora
export const TIEMPOS = {
  despejado: { nombre: 'Despejado', nube: .20, sol: 1, gris: 0 },
  parcial: { nombre: 'Con nubes', nube: .48, sol: .82, gris: .3 },
  nublado: { nombre: 'Nublado', nube: 1, sol: 0, gris: 1 },
};
const MA = 48, ME = 32;
export const luma = c => .2126 * c[0] + .7152 * c[1] + .0722 * c[2];

export class Cielo {
  constructor(atm) {
    this.atm = atm || new Atmosfera();
    this.datos = new Uint16Array(MA * ME * 4); this.f = new Float32Array(MA * ME * 3);
    this.tex = new THREE.DataTexture(this.datos, MA, ME, THREE.RGBAFormat, THREE.HalfFloatType);
    this.tex.minFilter = this.tex.magFilter = THREE.LinearFilter; this.tex.generateMipmaps = false;
    this.cache = new Map();
  }
  // az, el: sol en coordenadas del edificio (az desde la normal de la fachada, positivo hacia el norte local)
  calcula(az, el, tiempo, rapido = false, suelo = [.17, .18, .15]) {
    const W = TIEMPOS[tiempo], r = { az, el, tiempo };
    const s = Math.max(0, Math.sin(el * RAD)), tr = el > -1.2 ? this.atm.transmision(Math.max(el, -.6)) : [0, 0, 0], borde = Math.max(0, Math.min(1, (el + .9) / 1.6));
    r.sol = E0.map((e, c) => e * tr[c] * borde * W.sol);
    r.dir = [-Math.cos(az * RAD) * Math.cos(el * RAD), Math.sin(el * RAD), -Math.sin(az * RAD) * Math.cos(el * RAD)];
    // domo
    const o = [0, 0, 0], gris = W.gris, noche = [.00012, .00016, .00028];
    const Eov = el > -6 ? (.3 * Math.max(0, Math.min(1, (el + 6) / 6)) + 21 * s) : 0, Lz = Eov * 9 / (7 * Math.PI);
    let Eh = [0, 0, 0]; const zs = [[0, 0, 0], [0, 0, 0]], ws = [0, 0], f = this.f;
    for (let j = 0; j < ME; j++) {
      const e = (j / (ME - 1)) ** 2 * Math.PI / 2 + .001;
      for (let i = 0; i < MA; i++) {
        const a = i / (MA - 1) * Math.PI; if (rapido && (i & 3 || j & 1)) continue; this.atm.radiancia(e, a, el, o);
        const cie = Lz * (1 + 2 * Math.sin(e)) / 3, k = (j * MA + i) * 3;
        for (let c = 0; c < 3; c++) f[k + c] = o[c] * (1 - gris) + cie * [.965, 1, 1.05][c] * gris + noche[c];
      }
    }
    if (rapido) {   // rellena lo que se saltó
      for (let j = 0; j < ME; j += 2) for (let i = 0; i < MA; i++) if (i & 3) { const a = i & ~3, b = Math.min(MA - 4, a + 4), t = b > a ? (i - a) / 4 : 0; for (let c = 0; c < 3; c++) f[(j * MA + i) * 3 + c] = f[(j * MA + a) * 3 + c] * (1 - t) + f[(j * MA + b) * 3 + c] * t; }
      for (let j = 1; j < ME; j += 2) { const b = j + 1 < ME ? j + 1 : j - 1; for (let k = 0; k < MA * 3; k++) f[j * MA * 3 + k] = (f[(j - 1) * MA * 3 + k] + f[b * MA * 3 + k]) / 2; }
    }
    // promedios: hemisferio completo (horizontal) y las dos franjas que ven las ventanas
    for (let j = 0; j < ME - 1; j++) {
      const e0 = (j / (ME - 1)) ** 2 * Math.PI / 2, e1 = ((j + 1) / (ME - 1)) ** 2 * Math.PI / 2, e = (e0 + e1) / 2, dO = (Math.sin(e1) - Math.sin(e0)) * Math.PI / (MA - 1), z = e > Math.PI / 6 ? 0 : 1;
      for (let i = 0; i < MA - 1; i++) {
        const a = (i + .5) / (MA - 1) * Math.PI, k = (j * MA + i) * 3;
        for (let c = 0; c < 3; c++) o[c] = (f[k + c] + f[k + 3 + c] + f[k + MA * 3 + c] + f[k + MA * 3 + 3 + c]) / 4;
        for (let c = 0; c < 3; c++) Eh[c] += o[c] * Math.sin(e) * dO * 2;
        for (const sg of [-1, 1]) {   // separación al sol -> ángulo con la fachada
          const w = Math.max(0, Math.cos(az * RAD + sg * a)) * Math.cos(e) * dO; ws[z] += w; for (let c = 0; c < 3; c++) zs[z][c] += o[c] * w;
        }
      }
    }
    r.difusa = Eh; r.horizontal = Eh.map((e, c) => e + r.sol[c] * s);
    r.zonas = [zs[0].map(v => v / ws[0]), zs[1].map(v => v / ws[1]), r.horizontal.map((e, c) => e * suelo[c] / Math.PI)];
    r.domo = Eh.map(e => e / Math.PI);
    return r;
  }
  sube() { const h = THREE.DataUtils.toHalfFloat; for (let i = 0; i < MA * ME; i++) { for (let c = 0; c < 3; c++) this.datos[i * 4 + c] = h(Math.min(60000, this.f[i * 3 + c])); this.datos[i * 4 + 3] = 15360; } this.tex.needsUpdate = true; }
}

// GLSL: color del cielo hacia una dirección
export const GLSL_DOMO = `
uniform sampler2D uCieloT; uniform sampler2D uRuido; uniform vec3 uSolDir;
vec3 domo(vec3 d){
  float e = asin(clamp(d.y, 0., 1.)); vec2 h = normalize(d.xz + 1e-5), s = normalize(uSolDir.xz + 1e-5);
  float a = acos(clamp(dot(h, s), -1., 1.));
  vec2 t = vec2(a / 3.14159265 * 47. / 48. + .5 / 48., sqrt(e / 1.5707963) * 31. / 32. + .5 / 32.);
  return texture2D(uCieloT, t).rgb;
}`;
export const GLSL_CIELO = `
${GLSL_DOMO}
uniform vec3 uSolCol; uniform vec4 uNube; uniform float uNoche;
vec3 cielo(vec3 d, float disco){
  vec3 L = domo(d); float nu = dot(d, uSolDir);
  // nubes sobre un plano lejano
  float alto = max(d.y, .012);
  vec2 q = d.xz / (alto + .10) * .16 + uNube.zw;
  float n = texture2D(uRuido, q).r * .56 + texture2D(uRuido, q * 2.7 + .31).r * .27 + texture2D(uRuido, q * 7.9 + .7).g * .17;
  vec2 hs = normalize(uSolDir.xz + 1e-5) * .035;
  float n2 = texture2D(uRuido, q + hs).r * .56 + texture2D(uRuido, (q + hs) * 2.7 + .31).r * .27 + texture2D(uRuido, (q + hs) * 7.9 + .7).g * .17;
  float cub = 1. - uNube.x, den = smoothstep(cub, cub + .30, n), den2 = smoothstep(cub, cub + .34, n2);
  float vis = smoothstep(.0, .10, d.y);
  vec3 amb = (domo(vec3(0., 1., 0.)) * .5 + domo(normalize(vec3(d.x, .25, d.z))) * .5);
  float br = exp(-den2 * 2.6);
  vec3 cn = amb * (1.25 + .3 * br) + uSolCol * (.09 * br + .10 * pow(max(nu, 0.), 10.) * exp(-den * 2.)) ;
  L = mix(L, cn, den * vis * .92 * (1. - uNube.y));
  // disco y halo
  float ang = acos(clamp(nu, -1., 1.));
  L += uSolCol * (disco * smoothstep(.0068, .0044, ang) * 60. + .012 * exp(-ang * 26.)) * (1. - den * .95) * (1. - uNube.y);
  // estrellas
  if (uNoche > .01 && d.y > 0.) {
    vec3 c = floor(d * 180.); float r = fract(sin(dot(c, vec3(12.9898, 78.233, 37.719))) * 43758.5453), f = length(fract(d * 180.) - .5);
    L += step(.9965, r) * smoothstep(.42, .0, f) * uNoche * (1. - den) * (r - .996) * 60. * vec3(.9, .95, 1.) * smoothstep(0., .25, d.y) * .006;
  }
  return L;
}`;

// Ruido repetible para nubes, árboles y agua
export function ruidoTex(n = 256) {
  const rnd = (() => { let s = 1234567; return () => ((s = (s * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff); })();
  const capa = p => { const g = new Float32Array(p * p); for (let i = 0; i < g.length; i++) g[i] = rnd(); return (x, y) => { const X = x * p, Y = y * p, i = Math.floor(X), j = Math.floor(Y); let a = X - i, b = Y - j; a = a * a * a * (a * (a * 6 - 15) + 10); b = b * b * b * (b * (b * 6 - 15) + 10); const v = (u, w) => g[((w % p + p) % p) * p + (u % p + p) % p]; return (v(i, j) * (1 - a) + v(i + 1, j) * a) * (1 - b) + (v(i, j + 1) * (1 - a) + v(i + 1, j + 1) * a) * b; }; };
  const c1 = [4, 8, 16, 32, 64].map(capa), c2 = [16, 32, 64, 128].map(capa), d = new Uint8Array(n * n * 4);
  const A = new Float32Array(n * n), B = new Float32Array(n * n);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let a = 0, w = .5, b = 0; for (const c of c1) { a += c(x / n, y / n) * w; w *= .5; } w = .5; for (const c of c2) { b += c(x / n, y / n) * w; w *= .5; } A[y * n + x] = a; B[y * n + x] = b; }
  const es = V => { let a = 1e9, b = -1e9; for (const v of V) { a = Math.min(a, v); b = Math.max(b, v); } return v => (v - a) / (b - a) * 255; }, ea = es(A), eb = es(B);
  for (let i = 0; i < n * n; i++) { d[i * 4] = ea(A[i]); d[i * 4 + 1] = eb(B[i]); d[i * 4 + 2] = rnd() * 255; d[i * 4 + 3] = 255; }
  const t = new THREE.DataTexture(d, n, n, THREE.RGBAFormat, THREE.UnsignedByteType);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true;
  return t;
}
