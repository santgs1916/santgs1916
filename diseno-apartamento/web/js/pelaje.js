// Cómo se ven las mascotas: piel con esqueleto, pelo corto en capas, ojos húmedos, collar, bigotes y su luz.
// La luz sale de lo mismo que ilumina la casa: la sonda del cuarto dice de dónde llega y el mapa de luz del piso, cuánta hay.
import * as THREE from 'three';
import { U, COMUN, VACIO } from './sombreado.js';
import { mallas } from './animal.js';
import { texColor } from './datos.js';

const V3 = THREE.Vector3, V4 = THREE.Vector4, CAPAS = { alta: 12, media: 7, baja: 2 };
const HUESO = n => `
attribute vec4 hueso, peso; uniform vec4 uH[${n * 3}];
void arma(out vec4 a, out vec4 b, out vec4 c){ a = vec4(0.); b = a; c = a; for (int i = 0; i < 4; i++) { int k = int(hueso[i] + .5) * 3; float w = peso[i]; if (w > 0.) { a += uH[k] * w; b += uH[k + 1] * w; c += uH[k + 2] * w; } } }
void uno(int h, out vec4 a, out vec4 b, out vec4 c){ a = uH[h * 3]; b = uH[h * 3 + 1]; c = uH[h * 3 + 2]; }`;
// cuánta luz hay donde está parado, comparada con la que ve la sonda del cuarto
const NIVEL = `
uniform sampler2D uLuz, uSonda, uSonda2; uniform float uMz, uPisoT; uniform vec4 uPiso, uZonas; varying float vK;
float nivel(){ vec3 e = mix(texture2D(uLuz, uPiso.xy).rgb, texture2D(uLuz, uPiso.zw).rgb, uPisoT), s = textureCubeUV(uSonda, vec3(0., 1., 0.), 1.).rgb; if (uMz > 0.) s = mix(s, textureCubeUV(uSonda2, vec3(0., 1., 0.), 1.).rgb, uMz); vec3 l = vec3(.25, .65, .1); return clamp(dot(e, l) * uZonas.x / max(dot(s, l) * 3.14159, 1e-6), .12, 6.); }`;
const CUBO = `
#define ENVMAP_TYPE_CUBE_UV
#define CUBEUV_TEXEL_WIDTH TEXEL_X
#define CUBEUV_TEXEL_HEIGHT TEXEL_Y
#define CUBEUV_MAX_MIP MIP_MAX
#include <common>
#include <cube_uv_reflection_fragment>`;
const LUCES = `
uniform sampler2D uSonda2; uniform float uMz; uniform mat4 uSombraMaM; uniform highp sampler2DShadow uSombraMa; uniform vec4 uPropia; varying float vK;
vec3 amb(vec3 n){ vec3 a = textureCubeUV(uSonda, n, 1.).rgb; if (uMz > 0.) a = mix(a, textureCubeUV(uSonda2, n, 1.).rgb, uMz); return a * vK; }
vec3 refl(vec3 R, vec3 p, float r){ vec3 a = reflejo(R, p, r); if (uMz > 0.) a = mix(a, textureCubeUV(uSonda2, R, r).rgb, uMz); return a; }
float propia(vec3 p, vec3 n){ if (uPropia.x < .5) return 1.; vec4 s = uSombraMaM * vec4(p + n * uPropia.z, 1.); vec3 c = s.xyz * .5 + .5; if (any(lessThan(c, vec3(0.))) || any(greaterThan(c, vec3(1.)))) return 1.; float r = 0.; for (int i = 0; i < 5; i++) { float t = float(i) * 2.4 + 6.28 * azarPix(gl_FragCoord.xy), q = sqrt((float(i) + .5) / 5.) * 2.2 * uPropia.y; r += texture(uSombraMa, vec3(c.xy + q * vec2(cos(t), sin(t)), c.z - uPropia.w)); } return r / 5.; }`;

const V_PIEL = n => `
${CUBO}
${HUESO(n)}
attribute vec4 flujo, ex; uniform float uCapas, uLargo; ${NIVEL}
varying vec3 vP, vN, vT, vX, vA, vB, vC; varying vec2 vU; varying float vH;
void main(){
  vec4 a, b, c; arma(a, b, c); vec3 q = position; vH = 0.;
  #ifdef PELO
    vH = (float(gl_InstanceID) + 1.) / uCapas; q += (normal * (1. - .42 * vH) + flujo.xyz * vH * 1.05) * (ex.x * .010 * uLargo * vH); if (ex.x < .02) q -= normal * .003;
  #endif
  vec4 o = vec4(q, 1.); vP = vec3(dot(a, o), dot(b, o), dot(c, o)); vN = vec3(dot(a.xyz, normal), dot(b.xyz, normal), dot(c.xyz, normal)); vT = vec3(dot(a.xyz, flujo.xyz), dot(b.xyz, flujo.xyz), dot(c.xyz, flujo.xyz));
  vA = a.xyz; vB = b.xyz; vC = c.xyz; vU = uv; vX = ex.xyz; vK = nivel(); gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.);
}`;
const F_PIEL = `
${COMUN}
${LUCES}
uniform sampler2D uColor, uNorm; uniform float uHebra, uY0, uLustre; uniform vec3 uAnca;
varying vec3 vP, vN, vT, vX, vA, vB, vC; varying vec2 vU; varying float vH;
vec2 az2(vec2 p){ vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
vec3 suave(vec3 c){ return mix(vec3(dot(c, vec3(.2126, .7152, .0722))), c, .62); }   // la luz que rebota entre los pelos se aclara: al atardecer no quedan naranja fosforescente
void main(){
  vec3 V = normalize(cameraPosition - vP), g = normalize(vN), n = g, T = normalize(vT + g * 1e-3); vec2 h = vU * uHebra; float px = max(length(dFdx(h)), length(dFdy(h))), vello = smoothstep(.03, .16, vX.x) * (1. - vX.y), alfa = 1.;
  #ifdef CON_NORMAL
    vec3 m = texture2D(uNorm, vU).xyz * 2. - 1.; n = normalize(vec3(dot(vA, m), dot(vB, m), dot(vC, m)));
  #endif
  vec2 r = az2(floor(h)), r2 = az2(floor(h * vec2(.37, .41)) + 7.);
  #ifdef PELO
    if (vX.x < .03) discard; float l = .50 + .50 * r.x, w = .54 * (1. - vH * .62), d = length(fract(h) - .5 - (r - .5) * .34), nitido = smoothstep(w, w - max(px, .12), d) * step(vH, l), medio = clamp((1. - vH) * 1.1, 0., 1.) * w * 1.25; alfa = mix(nitido, medio, smoothstep(.55, 1.5, px)) * vello; float nv0 = dot(g, V); alfa *= mix(1., .55, smoothstep(.55, 1., nv0)); if (alfa < .02) discard;
  #endif
  vec3 a = texture2D(uColor, vU).rgb; float hebra = mix(.86 + .28 * r.y, 1., smoothstep(.5, 1.6, px)); a *= mix(1., hebra * (.80 + .34 * vH), vello);
  float nv = clamp(dot(n, V), .03, 1.), abajo = .5 - .5 * n.y, piso = mix(1., .34 + .66 * smoothstep(.0, .17, vP.y - uY0), abajo);
  vec3 E = suave(amb(n)) * piso, L = a * E; L += a * amb(-n) * vX.z * .16 * vec3(1., .58, .48);   // orejas: la luz las atraviesa
  float ndl = dot(n, uSolDir), gdl = dot(g, uSolDir), so = 0.;
  if (uSombraP.w > .5 && gdl > -.12) { so = sombra(vP, g) * propia(vP, g); vec3 S = suave(uSolE) * uZonas.z * uZonas.x * so; L += a / PI * S * clamp((ndl + .16) / 1.16, 0., 1.);
    // brillo del pelo a lo largo de cada hebra
    vec3 H = normalize(V + uSolDir), t1 = normalize(T + g * ((r.x - .5) * .5 + .12)); float s1 = sqrt(max(0., 1. - dot(t1, H) * dot(t1, H))); L += S * vello * clamp(gdl * 3., 0., 1.) * (pow(s1, 90.) * .055 + pow(s1, 22.) * .030 * a * 2.) * uLustre; L += a * vX.z * S * clamp(-ndl, 0., 1.) * .22 * vec3(1., .45, .32); }
  else if (uSombraP.w > .5 && vX.z > .2) { float s2 = sombra(vP, uSolDir); L += a * vX.z * uSolE * uZonas.z * uZonas.x * s2 * clamp(-gdl, 0., 1.) * .20 * vec3(1., .45, .32); }
  float mo = vX.y, rug = mix(.52, .30, mo); vec3 nr = normalize(n + T * (r2.x - .5) * .34 * vello), R = reflect(-V, nr); vec2 ab = dfg(rug, nv); vec3 Rf = refl(R, vP, rug) * piso; Rf = min(Rf, vec3(dot(E, vec3(.33)) * 2.6 + .02)); float oc = clamp(vK * .9, .2, 1.);
  L += Rf * (.04 * ab.x + ab.y * mix(.45, .16, mo)) * oc * mix(.60 * uLustre, 1.3, mo); L += a * amb(normalize(mix(n, V, .4))) * pow(1. - nv, 3.) * .50 * vello;   // borde aterciopelado
  gl_FragColor = vec4(min(L, vec3(60.)) * alfa, alfa);
}`;

const V_SUELTO = n => `
${CUBO}
${HUESO(n)}
attribute vec4 col, loc; uniform vec3 uOj[6]; ${NIVEL}
varying vec3 vP, vN, vQ, vVl; varying vec4 vCo; varying float vTi;
void main(){
  vec4 a, b, c; arma(a, b, c); vec4 o = vec4(position, 1.); vP = vec3(dot(a, o), dot(b, o), dot(c, o)); vN = vec3(dot(a.xyz, normal), dot(b.xyz, normal), dot(c.xyz, normal)); vCo = vec4(col.rgb * col.rgb, col.a); vQ = loc.xyz; vTi = floor(loc.w * 127. / 40. + .5);
  vec3 v = cameraPosition - vP; if (position.z > 0.) vVl = vec3(dot(v, uOj[0]), dot(v, uOj[1]), dot(v, uOj[2])); else vVl = vec3(dot(v, uOj[3]), dot(v, uOj[4]), dot(v, uOj[5])); vK = nivel(); gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.);
}`;
const F_SUELTO = `
${COMUN}
${LUCES}
uniform vec4 uIris; uniform vec3 uIris1, uIris2, uIris3, uEsc; uniform vec2 uPupila; uniform float uFulgor;   // uIris: radio, rendija, -, -
varying vec3 vP, vN, vQ, vVl; varying vec4 vCo; varying float vTi;
float ruido(float x){ float i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(fract(sin(i * 12.9898) * 43758.5453), fract(sin((i + 1.) * 12.9898) * 43758.5453), f); }
void main(){
  vec3 V = normalize(cameraPosition - vP), n = normalize(vN); n *= gl_FrontFacing ? 1. : -1.; float nv = clamp(dot(n, V), .03, 1.), so = 0.; if (uSombraP.w > .5 && dot(n, uSolDir) > 0.) so = sombra(vP, n) * propia(vP, n); vec3 S = uSolE * uZonas.z * uZonas.x * so, L;
  if (vTi > .5 && vTi < 1.5) {   // ojo: córnea transparente sobre un iris un poco más adentro
    vec3 q = normalize(vQ), v = normalize(vVl); vec2 p = q.xy; float R0 = uIris.x, fuera = length(p); p -= v.xy / max(v.z, .35) * .16 * smoothstep(R0 * 1.05, R0 * .55, fuera); float r = length(p) / R0, an = atan(p.y, p.x), pu;
    vec2 e = p / (R0 * uPupila); pu = uIris.y > .5 ? pow(abs(e.x), 1.35) + pow(abs(e.y), 2.1) : dot(e, e); float fib = ruido(an * 13. + 60.) * .5 + ruido(an * 31. + 9.) * .3 + ruido(an * 67. + 3.) * .2;
    vec3 ir = mix(uIris2, uIris1, smoothstep(.30, .92, r + (fib - .5) * .35)); ir *= .62 + .72 * fib; ir = mix(uIris3, ir, smoothstep(.0, .30, r - uPupila.x * .9 + (fib - .5) * .16)); ir *= mix(1., .16, smoothstep(.80, 1., r));   // borde oscuro del iris
    ir *= .72 + .6 * smoothstep(-.8, .8, dot(normalize(vec2(.2, -1.)), p / R0));   // la luz que entra por arriba alumbra la parte de abajo
    float w = fwidth(pu) + .02, neg = 1. - smoothstep(1. - w, 1. + w, pu); vec3 blanco = uEsc * mix(vec3(1.), vec3(.86, .62, .56), smoothstep(R0 * 1.15, 1., fuera) * .6), c = mix(blanco, ir, 1. - smoothstep(.97, 1.05, r)); c = mix(c, vec3(.004), neg * step(r, 1.));
    float ce = mix(.26, 1., smoothstep(.80, .10, q.y)) * mix(.55, 1., smoothstep(-.95, -.35, q.y)); L = c * (amb(normalize(n + vec3(0., .25, 0.))) * ce + S / PI * max(dot(n, uSolDir), 0.)); L += uFulgor * neg * vec3(.32, .85, .40) * pow(max(v.z, 0.), 18.);
    float f = .034 + .22 * pow(1. - nv, 5.); L += refl(reflect(-V, n), vP, .05) * f * 1.35 * mix(.2, 1., smoothstep(.80, .25, abs(q.y))) * smoothstep(.0, .5, q.z) + S * brilloSol(n, V, uSolDir, .06) * .03;
  } else {
    float met = step(1.5, vTi) * step(vTi, 2.5), rug = vCo.a; vec3 a = vCo.rgb, f0 = mix(vec3(.04), a, met); vec2 ab = dfg(rug, nv); vec3 fs = f0 * ab.x + ab.y * mix(.18, 1., met); L = a * (1. - met) * (amb(n) + S / PI * max(dot(n, uSolDir), 0.)) + refl(reflect(-V, n), vP, rug) * fs * clamp(vK, .25, 1.) + S * max(dot(n, uSolDir), 0.) * brilloSol(n, V, uSolDir, rug) * f0;
  }
  gl_FragColor = vec4(min(L, vec3(60.)), 1.);
}`;

const V_BIGOTE = n => `
${CUBO}
attribute vec3 punta, curva; attribute vec2 t; uniform vec4 uH[${n * 3}]; uniform int uCab; uniform vec2 uPant; ${NIVEL}
varying float vF; varying vec3 vP;
vec3 pto(float k){ vec4 o = vec4(position + punta * k + curva * k * k, 1.); return vec3(dot(uH[uCab * 3], o), dot(uH[uCab * 3 + 1], o), dot(uH[uCab * 3 + 2], o)); }
void main(){ vK = nivel(); vP = pto(t.x); vec4 a = projectionMatrix * viewMatrix * vec4(vP, 1.), b = projectionMatrix * viewMatrix * vec4(pto(t.x + .05), 1.); vec2 d = normalize((b.xy / b.w - a.xy / a.w) * uPant + 1e-6), e = vec2(-d.y, d.x); float gr = .00042 * (1.08 - t.x), px = gr * projectionMatrix[1][1] * uPant.y * .5 / a.w, an = max(px, .75); vF = min(1., px / an) * .95; a.xy += e * t.y * an / uPant * 2. * a.w * .5; gl_Position = a; gl_Position.z -= .0002 * a.w; }`;
const F_BIGOTE = `${COMUN}
${LUCES}
varying float vF; varying vec3 vP; uniform vec3 uTono; void main(){ vec3 E = amb(normalize(cameraPosition - vP + vec3(0., .6, 0.))) * uTono + uTono * (uSombraP.w > .5 ? uSolE * uZonas.z * uZonas.x * sombra(vP, uSolDir) * .16 : vec3(0.)); gl_FragColor = vec4(min(E, vec3(40.)) * vF, vF); }`;
const V_SOMBRA = n => `${HUESO(n)} void main(){ vec4 a, b, c; arma(a, b, c); vec4 o = vec4(position, 1.); gl_Position = projectionMatrix * viewMatrix * vec4(dot(a, o), dot(b, o), dot(c, o), 1.); }`;

// reflejo en el piso brillante: el mismo animal al revés, solo donde de verdad hay piso
const F_PISO = `${COMUN}
${LUCES}
uniform sampler2D uColor; uniform highp sampler2D uHondo; uniform mat4 uInv; uniform vec2 uPant; uniform float uY0, uPulido; varying vec3 vP; varying vec2 vU; varying vec3 vN;
void main(){ vec2 u = gl_FragCoord.xy / uPant; vec4 q = uInv * vec4(vec3(u, texture2D(uHondo, u).r) * 2. - 1., 1.); vec3 p = q.xyz / q.w; if (abs(p.y - uY0) > .006) discard; float h = max(0., uY0 * 2. - vP.y - uY0) , k = exp(-abs(vP.y - uY0) * 5.5) * uPulido; vec3 V = normalize(cameraPosition - p); float f = .035 + .965 * pow(1. - clamp(V.y, 0., 1.), 5.); vec3 n = normalize(vN); n.y = -n.y; vec3 c = texture2D(uColor, vU).rgb * amb(n); float a = k * smoothstep(.0, .5, f * 6.) * .55; gl_FragColor = vec4(c * f * k, a * f); }`;

export const OJOS = {
  bulldog: { iris: [.83, 0], c1: [.052, .021, .009], c2: [.105, .046, .019], c3: [.022, .010, .006], esc: [.40, .35, .31] },
  bengali: { iris: [.88, 1], c1: [.115, .215, .030], c2: [.330, .380, .055], c3: [.420, .330, .060], esc: [.16, .13, .10] } };

// Todo lo que se dibuja de un animal
export class Cuerpo {
  constructor(motor, animal, tex, calidad) {
    const D = animal.D, n = D.huesos.length, G = mallas(D), C = motor.cal; this.animal = animal; this.motor = motor; const ho = this.ho = { value: new Float32Array(n * 12) }, def = motor.mat.defines({ TOMAS_SOMBRA: Math.max(4, C.tomas) }), O = OJOS[D.nombre];
    this.so = { uSonda: { value: VACIO }, uCaja0: { value: new V3() }, uCaja1: { value: new V3() }, uCajaP: { value: new V3() }, uCajaSi: { value: 0 }, uRefS: { value: 1 }, uExt: { value: 0 }, uSonda2: { value: VACIO }, uMz: { value: 0 } };
    const j = motor.pJunta.uniforms, u = this.u = { ...U, ...this.so, uH: ho, uPiso: { value: new V4() }, uPisoT: { value: 0 }, uSombraMa: j.uSombraMa, uSombraMaM: j.uSombraMaM, uPropia: { value: new V4(0, 1 / motor.rtMa.width, .006, .004) }, uY0: { value: 0 }, uColor: { value: tex.c }, uNorm: { value: tex.n || VACIO }, uCapas: { value: 1 }, uLargo: { value: D.nombre === 'bulldog' ? .72 : .95 }, uHebra: { value: this.densidad(G.cuerpo) }, uLustre: { value: D.nombre === 'bulldog' ? 1.1 : 1.15 }, uOj: { value: [0, 1, 2, 3, 4, 5].map(() => new V3()) }, uIris: { value: new V4(...O.iris, 0, 0) }, uIris1: { value: new V3(...O.c1) }, uIris2: { value: new V3(...O.c2) }, uIris3: { value: new V3(...O.c3) }, uEsc: { value: new V3(...O.esc) }, uPupila: { value: new THREE.Vector2(.4, .4) }, uFulgor: { value: 0 }, uCab: { value: animal.i.boca }, uPant: { value: new THREE.Vector2(1, 1) }, uTono: { value: D.nombre === 'bulldog' ? new V3(.10, .08, .07) : new V3(.92, .88, .80) }, uInv: j.uInv, uHondo: { value: null }, uPulido: { value: 1 } };
    const mat = (v, f, d, extra) => new THREE.ShaderMaterial({ vertexShader: v, fragmentShader: f, defines: { ...def, ...d }, uniforms: u, ...extra }), mez = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };
    const no = tex.n ? { CON_NORMAL: 1 } : {}, pon = (g, m, o) => { const x = new THREE.Mesh(g, m); x.frustumCulled = false; x.matrixAutoUpdate = false; x.renderOrder = o; return x; };
    this.piel = pon(G.cuerpo, mat(V_PIEL(n), F_PIEL, no), 1); this.suelto = pon(G.suelto, mat(V_SUELTO(n), F_SUELTO, {}, { side: THREE.DoubleSide }), 2); this.pelo = pon(G.pelo, mat(V_PIEL(n), F_PIEL, { ...no, PELO: 1 }, mez), 3); this.bigotes = pon(G.bigotes, mat(V_BIGOTE(n), F_BIGOTE, {}, { ...mez, side: THREE.DoubleSide }), 4);
    this.g = new THREE.Group(); this.g.add(this.piel, this.suelto, this.pelo, this.bigotes); this.capas = CAPAS[calidad] ?? 7;
    if (calidad !== 'baja') { this.espejo = pon(G.cuerpo, mat(V_PIEL(n).replace('vec3 q = position;', 'vec3 q = position;').replace('gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.);', 'vP.y = 2. * uY0 - vP.y; gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.);').replace('uniform float uCapas', 'uniform float uY0, uCapas'), F_PISO, {}, { ...mez, side: THREE.BackSide, depthFunc: THREE.GreaterDepth }), 0); this.g.add(this.espejo); }
    this.sombra = pon(G.cuerpo, new THREE.ShaderMaterial({ vertexShader: V_SOMBRA(n), fragmentShader: 'void main(){ gl_FragColor = vec4(1.); }', uniforms: { uH: ho }, side: THREE.DoubleSide }), 0); motor.vivo.add(this.g); motor.vivoS.add(this.sombra); this.sonda = -1; this.o = D.ojos;
  }
  // hebras por unidad de textura, para que cada una mida cerca de un milímetro
  densidad(g) { const p = g.attributes.position.array, t = g.attributes.uv.array, I = g.index.array; let a = 0, b = 0; for (let i = 0; i < I.length; i += 3) { const [x, y, z] = [I[i] * 3, I[i + 1] * 3, I[i + 2] * 3], u = [p[y] - p[x], p[y + 1] - p[x + 1], p[y + 2] - p[x + 2]], v = [p[z] - p[x], p[z + 1] - p[x + 1], p[z + 2] - p[x + 2]]; a += Math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); const [q, r, s] = [I[i] * 2, I[i + 1] * 2, I[i + 2] * 2]; b += Math.abs((t[r] - t[q]) * (t[s + 1] - t[q + 1]) - (t[r + 1] - t[q + 1]) * (t[s] - t[q])) / 65535 ** 2; } return Math.sqrt(a / b) / .00095; }
  ve(si) { this.g.visible = this.sombra.visible = si; }
  // sonda del cuarto donde está; al cambiar de cuarto se pasa de una a otra poco a poco
  cuarto(i, dt) {
    const S = this.motor.mat.sondas, u = this.so; if (this.sonda < 0) { this.sonda = this.quiere = i; this.copia(S[i]); } if (i !== this.sonda && this.quiere !== i && u.uMz.value < .02) this.quiere = i;
    if (this.quiere !== this.sonda) { u.uSonda2.value = S[this.quiere].uSonda.value; u.uMz.value = Math.min(1, u.uMz.value + dt * 1.6); if (u.uMz.value >= 1) { this.sonda = this.quiere; this.copia(S[this.sonda]); u.uMz.value = 0; } } else { this.copia(S[this.sonda]); }
  }
  copia(s) { const u = this.so; for (const k of ['uSonda', 'uCajaSi', 'uRefS', 'uExt']) u[k].value = s[k].value; for (const k of ['uCaja0', 'uCaja1', 'uCajaP']) u[k].value.copy(s[k].value); }
  // luz del piso (o del mueble) que tiene debajo
  piso(uv, ya) { const p = this.u.uPiso.value, t = this.u.uPisoT; if (ya) { p.set(uv[0], uv[1], uv[0], uv[1]); t.value = 1; this.tp = 1; return; } if (this.tp < 1) return; p.set(p.z, p.w, uv[0], uv[1]); t.value = 0; this.tp = 0; }
  paso(dt, camara, luzOjo) {
    const A = this.animal, u = this.u, m = this.motor; this.ho.value.set(A.m.subarray(0, this.ho.value.length)); this.tp = Math.min(1, (this.tp ?? 1) + dt * 4); u.uPisoT.value = this.tp; u.uY0.value = A.pos.y; u.uPropia.value.x = m.solArriba ? 1 : 0; u.uPant.value.set(m.w, m.h); if (this.espejo) { u.uHondo.value = m.j?.M.depthTexture; this.espejo.visible = A.pos.y < .012 && !A.sinEspejo; }
    const d = camara.position.distanceTo(A.pos); this.dist = d; const c = Math.round(this.capas * Math.max(0, Math.min(1, (6.5 - d) / 4.5))); this.pelo.geometry.instanceCount = c; u.uCapas.value = Math.max(1, c); this.pelo.visible = c > 0; this.bigotes.visible = d < 4.5;
    ['_d', '_i'].forEach((s, i) => { const q = A.q[A.i['ojo' + s]], o = this.o[s]; u.uOj.value[i * 3].set(...o.u).applyQuaternion(q); u.uOj.value[i * 3 + 1].set(...o.v).applyQuaternion(q); u.uOj.value[i * 3 + 2].set(...o.w).applyQuaternion(q); });
    // pupila: se cierra con mucha luz; la del gato es una rendija
    const ab = A.gato ? .16 + .74 * luzOjo : .34 + .26 * luzOjo; this.pu = (this.pu ?? ab) + (ab - (this.pu ?? ab)) * (1 - Math.exp(-dt * 2)); u.uPupila.value.set(this.pu, A.gato ? .80 + .10 * luzOjo : this.pu); u.uFulgor.value = 0;
  }
}
export async function texturas(cg, motor, n, cal) {
  const an = Math.min(8, motor.R.capabilities.getMaxAnisotropy()), uno = async (r, c, k) => { let im = await cg.imagen(r); if (k > 1) { const z = await createImageBitmap(im, { resizeWidth: im.width / k, resizeHeight: im.height / k, resizeQuality: 'high', colorSpaceConversion: 'none' }); im.close?.(); im = z; } const t = texColor(im, c, an, false); motor.R.initTexture(t); im.close?.(); return t; };
  const [c, nn] = await Promise.all([uno(`tex/${n}.jpg`, true, cal === 'baja' ? 2 : 1), cal === 'baja' ? null : uno(`tex/${n}_n.jpg`, false, 1)]); return { c, n: nn };
}
