// Instalaciones: dibuja las redes de redes.js, mueve lo que pasa por dentro y simula el consumo, el gas, una fuga y el agua que baja.
import * as THREE from 'three';
import { COLOR, IDS, SISTEMAS, PASOS, DES, DES_S, GAS, GAS_S, ELE, ELE_S, LLAVES, APARATOS, DE_TOMA, CIRCUITO, FUEGO, FUGA } from './redes.js';
export { SISTEMAS, PASOS, LLAVES, APARATOS, COLOR, IDS, CIRCUITO };

const V3 = THREE.Vector3, NT = 44, lim = (v, a, b) => Math.max(a, Math.min(b, v));
const LARGO = { desague: .72, gas: .95, electrico: .42 }, TIPO = { desague: 0, gas: 1, electrico: 2 };
const TELE_W = { sala: ['tiras', 260], hab: ['tiras', 200], estudio: ['tomas_estudio', 55], pc: ['tomas_estudio', 45] };
const PREMULT = { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };
const rgb = h => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; };

// Eje de un tubo con codos redondos. col: largo de las uniones, un poco más gruesas, como en un tubo de verdad
function eje(p, rc, col) {
  const V = p.map(q => new V3(...q)), n = V.length, o = [], pon = (v, k) => { const u = o[o.length - 1]; if (!u || u[0].distanceTo(v) > 1e-4) o.push([v.clone(), k]); }, hacia = (a, b, d) => a.clone().add(b.clone().sub(a).setLength(d)), G = 1.2, e = .0007;
  const L = V.slice(1).map((v, i) => v.distanceTo(V[i])); if (col && L[0] > col * 3) { pon(V[0], G); pon(hacia(V[0], V[1], col), G); pon(hacia(V[0], V[1], col + e), 1); } else pon(V[0], 1);
  for (let i = 1; i < n - 1; i++) {
    const a = V[i - 1].clone().sub(V[i]).normalize(), b = V[i + 1].clone().sub(V[i]).normalize(), la = L[i - 1], lb = L[i], k = Math.min(rc, la * .48, lb * .48); if (a.dot(b) < -.999) { pon(V[i], 1); continue; } const A = V[i].clone().addScaledVector(a, k), B = V[i].clone().addScaledVector(b, k), u = col && la > k + col * 1.6, w = col && lb > k + col * 1.6;
    if (u) { pon(A.clone().addScaledVector(a, col), 1); pon(A.clone().addScaledVector(a, col - e), G); pon(A.clone().addScaledVector(a, e), G); } for (let t = 0; t <= 6; t++) { const s = t / 6; pon(A.clone().multiplyScalar((1 - s) ** 2).addScaledVector(V[i], 2 * s * (1 - s)).addScaledVector(B, s * s), col ? 1.1 : 1); } if (w) { pon(B.clone().addScaledVector(b, e), G); pon(B.clone().addScaledVector(b, col - e), G); pon(B.clone().addScaledVector(b, col), 1); }
  }
  if (col && L[n - 2] > col * 3) { pon(hacia(V[n - 1], V[n - 2], col + e), 1); pon(hacia(V[n - 1], V[n - 2], col), G); pon(V[n - 1], G); } else pon(V[n - 1], 1); return o;
}

const VERT = `attribute vec3 c, e; attribute float gr; uniform vec4 uG[${NT}]; uniform float uAlto; varying vec3 vN, vP, vC, vE; varying vec4 vG;
void main(){ vG = uG[int(e.z + .5)]; vC = c; vE = e; vN = normal; vec3 p = position; if (gr > 0.) p += normal * max(0., 1.7 * -(viewMatrix * vec4(p, 1.)).z / (projectionMatrix[1][1] * uAlto * .5) - gr); vP = p; gl_Position = vG.x < -.5 ? vec4(2., 2., 2., 1.) : projectionMatrix * viewMatrix * vec4(p, 1.); }`;
// color de cada red con brillos de estudio; por dentro pasan pulsos: agua (0), gas (1) o corriente (2)
const FRAG = `uniform float uGan, uLargo, uTipo, uAlfa; uniform vec3 uBal; uniform vec4 uCerca; varying vec3 vN, vP, vC, vE; varying vec4 vG;
void main(){ if (vG.x < -.5) discard; vec3 n = normalize(vN), V = normalize(cameraPosition - vP); n *= dot(n, V) < 0. ? -1. : 1.; float s = max(dot(n, V), 0.); vec3 r = reflect(-V, n);
  float d = .5 + .5 * dot(n, vec3(.302, .855, .422)), b1 = smoothstep(.74, .97, dot(r, vec3(.351, .863, .361))), b2 = smoothstep(.80, .98, dot(r, vec3(-.754, .422, -.503))) * .5, F = .03 + .5 * pow(1. - s, 4.);
  vec3 c = mix(vec3(dot(vC, vec3(.33)) * .5 + .10), vC, vG.w), q = c * (.30 + .74 * d) + (b1 + b2) * .30 + F * (.6 + .4 * r.y) * .5;
  if (abs(vE.y) > .001 && vG.z > .003) { float x = fract((vG.y - vE.x * sign(vE.y)) / uLargo), f = uTipo < .5 ? smoothstep(0., .05, x) * (1. - smoothstep(.05, .72, x)) : uTipo < 1.5 ? pow(.5 + .5 * cos(6.28318 * (x - .5)), 1.6) : smoothstep(0., .02, x) * (1. - smoothstep(.02, .30, x)); q = mix(q, mix(vC, vec3(1.), .80) * 1.28, f * vG.z * .82); }
  float m = clamp(vG.x, 0., 1.), v = mix(.07, 1., m); q = mix(vec3(dot(q, vec3(.33))) * .9, q, m); if (uCerca.w > 0.) { v *= smoothstep(uCerca.w, uCerca.w * .62, length(vP - uCerca.xyz)); if (v < .02) discard; } gl_FragColor = vec4(q * uBal * uGan * uAlfa * v, uAlfa * v); }`;
// llamas: cintas que miran a la cámara, azules y parejas, con el cono claro adentro
const VLLAMA = `attribute vec3 aB; attribute vec4 aD; attribute vec2 aT; uniform float uT, uOn; varying vec2 vT; varying float vF;
void main(){ float t = aT.x, s = aD.w, f = .86 + .10 * sin(uT * (9. + s * 5.) + s * 40.) + .06 * sin(uT * 23. + s * 91.); vF = f; vT = aT; vec3 d = vec3(aD.x, 0., aD.y); float h = aD.z * f * uOn; vec3 p = aB + d * (h * .72 * sin(t * 1.5)) + vec3(0., h * (.10 + .90 * pow(t, 1.25)), 0.), g = normalize(d * .72 * 1.5 * cos(t * 1.5) + vec3(0., 1.1 * pow(t + .02, .25), 0.)); vec3 l = normalize(cross(g, cameraPosition - p)); p += l * aT.y * aD.z * .20 * pow(1. - t, .62) * (.75 + .5 * t) * uOn; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`;
const FLLAMA = `uniform float uGan, uOn; varying vec2 vT; varying float vF; void main(){ float t = vT.x, u = abs(vT.y), o = 1. - smoothstep(.35, 1., u), a = smoothstep(0., .06, t) * (1. - smoothstep(.45, 1., t)) * o; vec3 c = mix(vec3(.03, .14, 1.), vec3(.10, .40, 1.), t) * a * 1.15; float k = (1. - smoothstep(.16, .55, u + t * .55)) * smoothstep(0., .05, t); c += vec3(.34, .78, 1.) * k * .75; gl_FragColor = vec4(c * uGan * uOn * vF, a * .42 * uOn); }`;
// gas que se escapa: sube, llega al cielo raso y se riega por el cuarto
const VGAS = `attribute vec4 position4; uniform float uT, uFin, uAlto; uniform vec3 uO; uniform vec4 uCaja; uniform float uTecho; varying float vA;
void main(){ vec4 s = position4; float T = 7.5, b = floor(uT / T - s.x) * T + s.x * T, e = uT - b, sub = .52 + .16 * s.y, alto = uTecho - uO.y - .03 - .10 * s.w * s.w, h = min(e * sub, alto), g = max(0., e - alto / sub); vA = b < 0. || b > uFin ? 0. : smoothstep(0., .35, e) * (1. - smoothstep(T * .62, T, e));
  float a = s.z * 6.28318, r = .015 + .085 * h * (.3 + s.y) + g * (.30 + .30 * s.y); vec3 p = uO + vec3(cos(a) * r + .035 * sin(e * 2.3 + s.w * 9.) * h, h, sin(a) * r + .035 * cos(e * 2.7 + s.y * 9.) * h - .05 * h); p.x = clamp(p.x, uCaja.x, uCaja.y); p.z = clamp(p.z, uCaja.z, uCaja.w); vec4 v = viewMatrix * vec4(p, 1.); gl_Position = vA > 0. ? projectionMatrix * v : vec4(2., 2., 2., 1.); gl_PointSize = clamp((.055 + .075 * min(1., e * .25)) * projectionMatrix[1][1] * uAlto * .5 / -v.z, 2., 180.); }`;
const FGAS = `uniform float uGan; varying float vA; void main(){ float d = length(gl_PointCoord - .5) * 2.; float a = exp(-d * d * 3.2) * smoothstep(1., .7, d) * vA * .115; gl_FragColor = vec4(vec3(1., .74, .16) * uGan * a, a); }`;

export class Instalaciones {
  constructor(app) {
    this.a = app; const m = app.motor, J = app.J; this.motor = m; this.grupo = new THREE.Group(); this.grupo.visible = false; m.encima.add(this.grupo); this.sis = null; this.S = {}; this.flujo = true; this.abierto = null; this.aviso = null;
    this.u = { uGan: app.pz.gan, uAlto: { value: 720 }, uCerca: { value: new THREE.Vector4() }, uBal: { value: new V3(1, 1, 1) } }; this.prendido = { aire: 1, nevera: 1 }; this.gas = { hornilla: 0, agua: 0, llave: 1, fuga: 0, t: 0 }; this.sobre = {};
    this.nom = {}; for (const id of IDS) { const n = J.nodos.find(n => n.id === 'brk_' + id), [t, a] = n.nombre.split(' · '); this.nom[id] = { t, amp: parseInt(a), v: /240/.test(t) ? 240 : 120 }; } this.lm = {}; for (const l of J.luces) this.lm[l.grupo] = (this.lm[l.grupo] || 0) + l.lm; this.W = Object.fromEntries(IDS.map(i => [i, 0])); this.total = 0;
    const tomas = J.tomas.map((t, i) => { const x = 'EO'.includes(t.mira), p = [...t.p], s = { N: [2, -1], S: [2, 1], E: [0, 1], O: [0, -1] }[t.mira]; p[s[0]] += s[1] * .006; return { f: 'caja', c: COLOR[DE_TOMA[i]] || '#00a59a', p, d: x ? [.018, .122, .080] : [.080, .122, .018], t: DE_TOMA[i] }; });
    this.arma('desague', DES, DES_S); this.arma('gas', GAS, GAS_S); this.arma('electrico', ELE, [...ELE_S, ...tomas]); this.creaFuego(); this.creaFuga();
  }
  arma(s, L, B) {
    const P = [], N = [], K = [], E = [], R0 = [], I = [], tag = {}, id = t => tag[t] ??= Object.keys(tag).length, pone = (p, n, c, e, g = 0) => { P.push(...p); N.push(...n); K.push(...c); E.push(...e); R0.push(g); return P.length / 3 - 1; };
    for (const q of L) {
      const c = rgb(q.c), fino = q.r < .012, X = eje(q.p, Math.max(.05, q.r * (q.f ? 4 : 2.2)), fino || q.f || q.liso ? 0 : Math.max(.022, q.r * 1.1)), n = X.length, R = fino ? 8 : 14, t = id(q.t), v = q.v ?? 1, pts = X.map(x => x[0]); let d = 0, u = new V3(), T0 = null; const w = new V3(), b0 = P.length / 3;
      const F = q.f ? pts.flatMap((p, i) => i ? Array.from({ length: Math.max(1, Math.round(p.distanceTo(pts[i - 1]) / .006)) }, (_, k, m = Math.max(1, Math.round(p.distanceTo(pts[i - 1]) / .006))) => pts[i - 1].clone().lerp(p, (k + 1) / m)) : [p]) : pts, m = F.length;
      for (let i = 0; i < m; i++) { const T = (i < m - 1 ? F[i + 1].clone().sub(F[i]) : F[i].clone().sub(F[i - 1])).normalize(); if (i && i < m - 1) T.add(F[i].clone().sub(F[i - 1]).normalize()).normalize(); if (!T0) u.set(Math.abs(T.y) > .9 ? 1 : 0, Math.abs(T.y) > .9 ? 0 : 1, 0); else u.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(T0, T)); u.addScaledVector(T, -u.dot(T)).normalize(); T0 = T; w.crossVectors(T, u); if (i) d += F[i].distanceTo(F[i - 1]); const r = q.r * (q.f ? 1 + .13 * (i % 2 ? 1 : -1) : X[i][1]);
        for (let j = 0; j < R; j++) { const a = j / R * Math.PI * 2, x = u.x * Math.cos(a) + w.x * Math.sin(a), y = u.y * Math.cos(a) + w.y * Math.sin(a), z = u.z * Math.cos(a) + w.z * Math.sin(a); pone([F[i].x + x * r, F[i].y + y * r, F[i].z + z * r], [x, y, z], c, [d, v, t], r); if (i) { const j1 = (j + 1) % R, k = b0 + (i - 1) * R, o = k + R; I.push(k + j, k + j1, o + j, k + j1, o + j1, o + j); } } }
      for (const [i, sg] of [[0, -1], [m - 1, 1]]) { const T = (i ? F[i].clone().sub(F[i - 1]) : F[1].clone().sub(F[0])).normalize().multiplyScalar(sg), k = pone(F[i].toArray(), T.toArray(), c, [i ? d : 0, v, t]), b = b0 + i * R; for (let j = 0; j < R; j++) I.push(k, b + j, b + (j + 1) % R); }
    }
    const mete = (g, c, t) => { g = g.index ? g.toNonIndexed() : g; const p = g.attributes.position, n = g.attributes.normal; for (let i = 0; i < p.count; i++) I.push(pone([p.getX(i), p.getY(i), p.getZ(i)], [n.getX(i), n.getY(i), n.getZ(i)], c, [0, 0, t])); };
    for (const b of B) { const c = rgb(b.c), t = id(b.t), [x, y, z] = b.p; if (b.f === 'caja') mete(new THREE.BoxGeometry(...b.d).translate(x, y, z), c, t); else if (b.f === 'cil') { const g = new THREE.CylinderGeometry(b.r, b.r, b.l, 20); if (b.e === 0) g.rotateZ(Math.PI / 2); if (b.e === 2) g.rotateX(Math.PI / 2); mete(g.translate(x, y, z), c, t); } else if (b.f === 'disco') { mete(new THREE.CylinderGeometry(b.r, b.r, .006, 24).translate(x, y, z), c, t); mete(new THREE.TorusGeometry(b.r * .62, .004, 6, 20).rotateX(Math.PI / 2).translate(x, y + .004, z), rgb('#5b6468'), t); } else if (b.f === 'flecha') mete(new THREE.ConeGeometry(b.r, b.r * 2, 20).rotateX(b.a > 0 ? 0 : Math.PI).translate(x, y + b.a * b.r, z), c, t); }
    const G = new THREE.BufferGeometry(); for (const [k, a, n] of [['position', P, 3], ['normal', N, 3], ['c', K, 3], ['e', E, 3], ['gr', R0, 1]]) G.setAttribute(k, new THREE.Float32BufferAttribute(a, n)); G.setIndex(I);
    // de lejos los cables y tubos se engruesan lo justo para que se sigan viendo; detrás de un muro se ven un poco más claros
    const nt = Object.keys(tag).length, q = this.S[s] = { tag, n: nt, G: new Float32Array(NT * 4), ver: new Float32Array(nt).fill(1), vel: new Float32Array(nt), g: new THREE.Group() }; if (nt > NT) throw new Error('muchos tramos: ' + s);
    const mat = (alfa, mas) => new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, uniforms: { ...this.u, uG: { value: q.G }, uLargo: { value: LARGO[s] }, uTipo: { value: TIPO[s] }, uAlfa: { value: alfa } }, ...PREMULT, forceSinglePass: true, side: THREE.DoubleSide, ...mas });
    [mat(.76, { depthWrite: false, depthFunc: THREE.GreaterDepth }), mat(1, { depthWrite: true })].forEach((M, i) => { const o = new THREE.Mesh(G, M); o.frustumCulled = false; o.renderOrder = 1 + i; q.g.add(o); }); q.g.visible = false; this.grupo.add(q.g);
  }
  creaFuego() {
    this.fuego = {}; for (const k in FUEGO) {
      const f = FUEGO[k], B = [], D = [], T = [], I = [], S = 7; for (let i = 0; i < f.n; i++) { const a = i / f.n * Math.PI * 2, x = f.ancho ? f.p[0] + (i / (f.n - 1) - .5) * f.ancho : f.p[0] + Math.cos(a) * f.r, z = f.ancho ? f.p[2] : f.p[2] + Math.sin(a) * f.r, h = f.ancho ? .075 : .032, b = B.length / 3; for (let j = 0; j <= S; j++) for (const u of [-1, 1]) { B.push(x, f.p[1], z); D.push(f.ancho ? 0 : Math.cos(a), f.ancho ? -.12 : Math.sin(a), h, (i * .618) % 1); T.push(j / S, u); if (j && u > 0) { const q = b + j * 2; I.push(q - 2, q - 1, q, q - 1, q + 1, q); } } }
      const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(B, 3)); G.setAttribute('aB', new THREE.Float32BufferAttribute(B, 3)); G.setAttribute('aD', new THREE.Float32BufferAttribute(D, 4)); G.setAttribute('aT', new THREE.Float32BufferAttribute(T, 2)); G.setIndex(I);
      const u = { uGan: this.u.uGan, uT: { value: 0 }, uOn: { value: 0 } }, o = new THREE.Mesh(G, new THREE.ShaderMaterial({ vertexShader: VLLAMA, fragmentShader: FLLAMA, uniforms: u, ...PREMULT, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true })); o.frustumCulled = false; o.renderOrder = 5; o.visible = false; this.motor.encima.add(o); this.fuego[k] = { o, u, v: 0 };
    }
  }
  creaFuga() {
    const n = 900, A = new Float32Array(n * 4); let s = 7; const az = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < n; i++) A.set([i / n, az(), az(), az()], i * 4); const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); G.setAttribute('position4', new THREE.BufferAttribute(A, 4));
    const u = { uGan: this.u.uGan, uAlto: this.u.uAlto, uT: { value: 0 }, uFin: { value: 1e9 }, uO: { value: new V3(...FUGA.p) }, uCaja: { value: new THREE.Vector4(...FUGA.cuarto) }, uTecho: { value: FUGA.techo } }, o = new THREE.Points(G, new THREE.ShaderMaterial({ vertexShader: VGAS, fragmentShader: FGAS, uniforms: u, ...PREMULT, depthWrite: false })); o.frustumCulled = false; o.renderOrder = 6; o.visible = false; this.grupo.add(o); this.nube = { o, u };
  }

  // ------------------------------------------------------------- qué se ve
  // sistema: desague | electrico | gas | null; solo: tramos que se resaltan; paso: lo que se explica ahora
  ve(sis, solo, paso) {
    this.sis = sis; this.grupo.visible = !!sis; this.u.uCerca.value.set(...(paso?.cerca || [0, 0, 0, 0])); for (const k in this.S) this.S[k].g.visible = k === sis; if (sis) { const q = this.S[sis], no = paso?.no || []; for (const t in q.tag) q.ver[q.tag[t]] = no.includes(t) && !solo?.includes(t) ? -1 : !solo || solo.includes(t) ? 1 : 0; this.reparte(1e3); }
  }
  cortado(id) { const P = this.a.pz; return !P.abierta('brk_' + id) || !P.abierta('brk_principal'); }
  baja(id) { const P = this.a.pz; P.mueve('brk_' + id, P.abierta('brk_' + id) ? 0 : 1); this.aviso = null; this.sobre[id] = 0; }

  // ------------------------------------------------------------- consumo eléctrico
  mide() {
    const A = this.a, W = this.W; for (const i of IDS) W[i] = 0; for (const g in this.lm) { const b = CIRCUITO[g]; if (b && !/^cine/.test(g)) W[b] += this.lm[g] / 90 * (A.luz.ve[g] || 0); } for (const k in TELE_W) W[TELE_W[k][0]] += A.verTv[k] ? TELE_W[k][1] : .5; for (const k in this.prendido) if (this.prendido[k]) W[APARATOS[k][1]] += APARATOS[k][2];
    W.tomas_sala += 14; W.calentador += 5 + (this.gas.agua ? 45 : 0); let t = 0; for (const i of IDS) { if (this.cortado(i)) W[i] = 0; t += W[i]; } this.total = t; return W;
  }
  amperios(id) { return this.W[id] / this.nom[id].v; }
  ponAparato(k, v) { this.prendido[k] = v ? 1 : 0; this.aviso = null; }
  // El botón de prueba de un GFCI hace lo mismo que una fuga: corta de una vez
  prueba() { this.a.pz.mueve('brk_banos', 0); this.aviso = 'El GFCI de los baños cortó en unas 25 milésimas de segundo, antes de que la corriente alcance a hacer daño. Súbelo otra vez para restablecerlo.'; this.a.ui.pinta(); }

  // ------------------------------------------------------------- gas y agua
  get hayGas() { return this.gas.llave && this.gas.fuga < 3; }
  ponGas(k, v) { const g = this.gas; g[k] = v ? 1 : 0; if (k === 'fuga') { g.t = 0; this.nube.u.uFin.value = 1e9; } if (!this.hayGas) g.hornilla = g.agua = 0; this.a.ui.pinta(); this.a.ui.refresca(); }
  get gastoGas() { const g = this.gas; return this.hayGas ? (g.hornilla ? .26 : 0) + (g.agua ? 1.1 : 0) + (g.fuga && g.fuga < 3 ? .4 : 0) : 0; }   // metros cúbicos por hora
  ponAgua(k) { this.abierto = this.abierto === k ? null : k; this.a.ui.pinta(); }

  // Cuánto se ve, qué tan rápido y con cuánta fuerza pasa algo por cada tramo
  reparte(dt) {
    const s = this.sis, q = this.S[s], F = this.flujo ? 1 : 0, k = Math.min(1, dt * 7); if (!q) return; const g = this.gas, uso = g.hornilla || g.agua || g.fuga, camino = s === 'desague' && this.abierto ? LLAVES[this.abierto][1] : null, al = g.fuga === 2 || g.fuga === 3;
    for (const t in q.tag) {
      const i = q.tag[t], o = i * 4, G = q.G; let ver = q.ver[i], fu = .55, ve = .26, vive = 1;
      if (s === 'electrico') { if (COLOR[t]) { const c = this.cortado(t), x = lim(this.amperios(t) / this.nom[t].amp, 0, 1.2); vive = c ? 0 : 1; fu = c ? 0 : this.W[t] < 1 ? .12 : .30 + .70 * Math.sqrt(Math.min(1, x)); ve = .30 + 1.5 * x; } else if (t === 'acometida') { fu = this.total ? .9 : 0; ve = .35 + Math.min(1.2, this.total / 9000); } else if (t === 'ducto') { fu = this.prendido.aire && !this.cortado('aire') ? .7 : 0; ve = .7; } else if (t === 'tierra') fu = 0; else ve = .8; }
      else if (s === 'gas') {
        const usa = { torre: 1, entra: uso, medida: uso, medidor: uso, estufa: g.hornilla, calentador: g.agua || (g.fuga === 1 || g.fuga === 2), fria: g.agua, c_ducha: g.agua, humos: g.agua, campana: g.hornilla }[t]; if (uso) { fu = usa ? 1 : .0; ve = usa ? .62 : .2; } if (t === 'caliente' && uso) fu = 0; if (t === 'senal') { fu = al ? 1 : 0; ve = 1.6; } if (t === 'reserva') fu = 0;
        if (!this.hayGas && ['estufa', 'calentador', 'reserva', 'medida', 'medidor'].includes(t)) { fu = 0; vive = t === 'medidor' ? 1 : .0; } if (!g.llave && t === 'entra') fu = 0; if (t === 'led_bien') ver = al ? -1 : ver; if (t === 'led_alerta') ver = al && ver >= 0 && (g.t * 3.2) % 1 < .55 ? 1 : -1;
      } else if (camino) { const si = camino.includes(t); fu = si ? 1 : 0; ve = si ? .95 : .2; if (!si && ver > .5) ver = .22; } else if (t === 'aire') ve = .10;
      G[o] = ver < 0 || G[o] < 0 ? ver : G[o] + (ver - G[o]) * k; q.vel[i] += (ve - q.vel[i]) * k; G[o + 2] += (fu * F - G[o + 2]) * k; G[o + 3] += (vive - G[o + 3]) * k; G[o + 1] = (G[o + 1] + Math.min(dt, .1) * q.vel[i]) % LARGO[s];
    }
  }
  // Devuelve verdadero si hay algo que volver a dibujar
  paso(dt) {
    const g = this.gas, ins = !!this.sis, w = this.motor.pFin.uniforms.uGan.value; this.u.uBal.value.set(1 / w.x, 1 / w.y, 1 / w.z);   // el color de cada red no cambia con la luz del cuarto
    if (ins || g.hornilla) this.mide(); let v = ins;
    // un circuito pasado de amperios se dispara (en la vida real, a los pocos minutos)
    if (ins && this.sis === 'electrico') for (const id of IDS) { const n = this.nom[id]; if (this.amperios(id) > n.amp) { this.sobre[id] = (this.sobre[id] || 0) + dt; if (this.sobre[id] > 2.6) { this.aviso = `Se disparó «${n.t}»: iban ${this.amperios(id).toLocaleString('es-CO', { maximumFractionDigits: 1 })} amperios en un circuito de ${n.amp}. En la vida real tarda unos minutos. Apaga uno de los dos aparatos y vuelve a subir el breaker.`; this.sobre[id] = 0; this.a.pz.mueve('brk_' + id, 0); this.a.ui.pinta(); } } else this.sobre[id] = 0; }
    if (g.fuga) { const a = g.fuga; g.t += dt; if (a === 1 && g.t > 4.4) g.fuga = 2; if (a === 2 && g.t > 6.6) { g.fuga = 3; g.hornilla = g.agua = 0; this.nube.u.uFin.value = g.t; } if (a !== g.fuga) { this.a.ui.pinta(); this.a.ui.refresca(); } } this.nube.u.uT.value = g.t; this.nube.o.visible = this.sis === 'gas' && !!g.fuga && g.t < this.nube.u.uFin.value + 8;
    if (ins) this.reparte(dt); for (const k in this.fuego) { const f = this.fuego[k], on = this.hayGas && (k === 'hornilla' ? g.hornilla : g.agua && this.sis === 'gas') && (!ins || this.sis === 'gas') ? 1 : 0; f.v += lim(on - f.v, -dt * 6, dt * 3.5); f.o.visible = f.v > .01; f.u.uOn.value = f.v; f.u.uT.value = (f.u.uT.value + dt) % 600; if (f.o.visible) v = true; } return v;
  }
}
