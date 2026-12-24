// Lo que se ve desde la terraza: el cielo, el agua y la ciudad. La geometría de Miami se arma en miami.js; aquí están
// los materiales, la luz y todo lo que se mueve. Metros; la terraza mira hacia -x (occidente) y el suelo queda «piso» × 3,35 m abajo.
import * as THREE from 'three';
import { GLSL_DOMO, GLSL_PANO, F_PANO, F_TELON, azarTex, ruidoTex, posicionSol, miami, MIAMI } from './cielo.js';
import { U, VPASE } from './sombreado.js';
import { construye, VIAS, BARCOS } from './miami.js';

const V3 = THREE.Vector3, RAD = Math.PI / 180, lim = (v, a, b) => Math.max(a, Math.min(b, v)), sube = (a, b, x) => { const t = lim((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const VISTAS = { miami: 'Miami', blanco: 'En blanco' }, PISOS = [20, 45, 60], altoDe = p => p * 3.35;
const suerte = s => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

const COMUN = `
${GLSL_DOMO}
${GLSL_PANO}
uniform vec3 uSolE, uPiso; uniform float uNoche, uVelo, uBruma, uSolSi, uPrende, uAlfaD, uT, uMipI; uniform vec4 uZonas; uniform highp sampler2DShadow uSombraE, uSombraL; uniform mat4 uSombraEM, uSombraLM; uniform sampler2D uRuido;
float azar(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float azP(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
float sombraE(vec3 p, vec3 n){
  if (uSolSi < .5) return 0.; vec3 c = (uSombraEM * vec4(p + n * .35, 1.)).xyz * .5 + .5; vec2 b = abs(c.xy - .5); float m = max(b.x, b.y), r = 0., l = 1.;
  if (m > .46) { vec3 e = (uSombraLM * vec4(p + n * 1.2, 1.)).xyz * .5 + .5; vec2 f = abs(e.xy - .5); float k = max(f.x, f.y); if (k < .5 && e.z < 1.) { l = 0.; for (int i = 0; i < 4; i++) l += texture(uSombraL, vec3(e.xy + (vec2(i & 1, i >> 1) - .5) * 1.2 * PX_S, e.z - .0009)) * .25; l = mix(l, 1., smoothstep(.45, .5, k)); } if (m > .5 || c.z > 1.) return l; }
  for (int i = 0; i < 4; i++) r += texture(uSombraE, vec3(c.xy + (vec2(i & 1, i >> 1) - .5) * 1.3 * PX_S, c.z - .0010)) * .25; return mix(r, l, smoothstep(.46, .5, m)); }
// luz del cielo que recibe una cara: el pedazo de panorámica hacia donde mira, muy borroso
vec3 cieloE(vec3 n){ return textureLod(uPano, aPano(normalize(n + vec3(0., .5, 0.))), uMipI).rgb * 3.1416; }
vec3 luzE(vec3 n, float so){ return mix(uPiso, cieloE(n), .5 + .5 * n.y) + uSolE * max(dot(n, uSolDir), 0.) * so; }
vec3 brumaE(vec3 L, vec3 p){ vec3 d = p - cameraPosition; float t = length(d); d /= t; float f = 1. - exp(-t * uBruma); vec3 h = textureLod(uPano, aPano(vec3(d.x, max(d.y, .02), d.z)), 5.).rgb * uVelo; return mix(L, h, f); }
void fin(vec3 L, vec3 p){ gl_FragColor = vec4(min(brumaE(L, p) * uZonas.y, vec3(300.)), uAlfaD > .5 ? 60. : 1.); }
`;

// ------------------------------------------------------------------ fachadas
// vF: metros a lo largo, altura, ancho del costado, tipo · vE: semilla, altura total, luz de corona, cuántas ventanas prende
const VS_CASA = 'attribute vec4 aF, aE; attribute vec3 aC; varying vec3 vW, vN, vC; varying vec4 vF, vE; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vN = normal; vC = aC; vC *= vC; vF = aF; vE = aE; gl_Position = projectionMatrix * viewMatrix * w; }';
const F_CASA = `varying vec3 vW, vN, vC; varying vec4 vF, vE;
float ic(float v, float a, float b){ return floor(v) * (b - a) + clamp(fract(v), a, b) - a; }
float banda(float x, float a, float b, float w){ return clamp((ic(x + w * .5, a, b) - ic(x - w * .5, a, b)) / w, 0., 1.); }
vec3 neon(float k, float t){ return k < 1.5 ? vec3(1., .82, .60) : k < 2.5 ? vec3(1., .10, .55) : k < 3.5 ? vec3(.10, .45, 1.) : k < 4.5 ? vec3(1., .42, .08) : k < 5.5 ? vec3(.12, 1., .75) : .5 + .5 * cos(6.2832 * (t + vec3(0., .33, .67))); }
void main(){
  vec3 V = cameraPosition - vW; float dist = length(V); V /= dist; vec3 n = normalize(vN); float tp = vF.w, se = vE.x, nl = dot(n, uSolDir), so = nl > 0. ? sombraE(vW, n) : 0.; vec3 a = vC, L, E = luzE(n, so); E *= mix(.62, 1., smoothstep(0., 26., vF.y)); float mancha = texture2D(uRuido, vF.xy * .013 + se).r;
  float cor = vE.z > .5 ? smoothstep(vE.y - 13., vE.y - 9., vF.y) : 0.;
  if (tp > 5.5 && tp < 6.5) { fin(a * E / 3.1416 * .5 + neon(vE.z, vF.x * .004 + uT * .05) * .013 * uNoche, vW); return; }   // letreros y coronas de luz
  if (tp > 9.5) {   // baranda de vidrio: refleja y deja ver el balcón oscuro de atrás
    vec3 R = reflect(-V, n); float F = .05 + .95 * pow(1. - max(dot(n, V), 0.), 5.); vec3 re = R.y > 0. ? textureLod(uPano, aPano(R), 2.).rgb : uPiso / 3.1416 * .8; float bo = smoothstep(.90, .97, fract(vF.y / 1.0601)) ; fin(mix(E * vec3(.16, .20, .21) / 3.1416 + re * (F + .08), E * .10 / 3.1416, bo) + uNoche * vec3(1., .68, .36) * .0022 * step(azar(floor(vW.yz / vec2(3.3, 7.)) + se), uPrende * .7), vW); return; }
  if (tp > 8.5) { vec3 R = reflect(-V, n); float F = .03 + .97 * pow(1. - max(dot(n, V), 0.), 5.), c = texture2D(uRuido, vW.xz * .16 + uT * .02).g; vec3 p = a * (.75 + .5 * smoothstep(.4, .7, c)); fin(p * E / 3.1416 * 1.15 + textureLod(uPano, aPano(vec3(R.x, abs(R.y) + .02, R.z)), 2.).rgb * F + uNoche * vec3(.015, .30, .34) * (.014 + .016 * c), vW); return; }
  if (tp > 3.5) {   // losas, techos, piezas lisas
    if (tp > 4.5 && n.y > .5) { a *= .72 + .5 * texture2D(uRuido, vW.xz * .045).g; a *= .85 + .3 * texture2D(uRuido, vW.xz * .011 + se).r; }
    fin(a * E / 3.1416 + uNoche * a * vec3(1., .78, .54) * (.0020 * smoothstep(40., 4., vF.y) * (n.y > .5 ? .22 : 1.) + .005 * cor), vW); return; }
  float ph = tp > 2.5 ? 3. : 3.25, mo = tp < .5 ? 7.6 : tp < 1.5 ? 3.1 : tp < 2.5 ? 3.4 : 4.2; mo = vF.z / max(1., floor(vF.z / mo + .5));
  vec2 q = vec2(vF.x / mo, vF.y / ph), w = max(fwidth(q), vec2(.002)); vec2 ce = floor(q); float lej = smoothstep(.45, 1.3, max(w.x, w.y));
  float h1 = azar(ce + floor(se * 977.)), h2 = azar(ce * 1.7 + 31. + floor(se * 577.)), h3 = azar(floor(q / vec2(3., 2.)) + floor(se * 331.));
  vec3 R = reflect(-V, n); float nv = max(dot(n, V), 0.), F = .05 + .95 * pow(1. - nv, 5.); R = normalize(R + (vec3(h1, h2, h3) - .5) * .035 * (1. - lej)); vec3 re = mix(uPiso / 3.1416 * .8, textureLod(uPano, aPano(vec3(R.x, max(R.y, .01), R.z)), 2.).rgb, smoothstep(-.10, .06, R.y));
  float vid, claro, prob = vE.w; vec3 muro = a * (.90 + .2 * mancha), vt; float vs = 1., sub = 1.;
  if (tp < .5) {   // apartamentos con balcón corrido: canto de losa, baranda de vidrio y fondo en sombra
    float losa = banda(q.y, .0, .13, w.y), bar = banda(q.y, .13, .44, w.y), div = banda(q.x, .0, .055, w.x) * (1. - losa); vid = 1. - losa; claro = max(losa, div); vec3 fondo = E * mix(.05, .16, h3) / 3.1416 * vec3(.9, .95, 1.) + re * .10;
    vec3 ba = re * (F * 1.3 + .10) + E * vec3(.10, .15, .16) / 3.1416; vt = mix(fondo, ba, bar * .82); muro *= mix(1., .86, div); vs = 1. - .55 * bar; sub = 3.; }
  else if (tp < 1.5) {   // vidrio de piso a techo
    float mon = banda(q.x, .0, .05, w.x), losa = banda(q.y, .0, .16, w.y); vid = 1. - max(mon * .6, losa * .7); claro = 1. - vid; vt = re * (F + .24) * mix(vec3(1.), a * 3.4, .55) + a * E * .16 * (.7 + .6 * h1) / 3.1416; muro = a * 1.3 + .02; sub = 2.; }
  else if (tp < 2.5) {   // muro con ventanas
    float win = banda(q.x, .16, .84, w.x) * banda(q.y, .30, .80, w.y); vid = win; claro = 1. - win; vt = re * (F + .12) + (.02 + .07 * h1) * E / 3.1416; }
  else { float ab = banda(q.y, .34, .86, w.y); vid = ab; claro = 1. - ab; vt = E * .05 / 3.1416; }
  if (tp > 2.5 && tp < 3.5 && vF.y > vE.y - 1.) vid = 0.;
  vt += uSolE * so * F * (smoothstep(.9990, .99985, dot(R, uSolDir)) * 60. + smoothstep(.985, 1., dot(R, uSolDir)) * 1.2);
  // de noche: cada cuarto prende por su lado y con su propio tono; las oficinas prenden pisos enteros. De lejos se juntan para que no titilen
  if (uNoche > .001) {
    vec2 qs = vec2(q.x * sub, q.y), cs = floor(qs); float lj = smoothstep(.55, 1.5, max(fwidth(qs.x), w.y)), k1 = floor(se * 977.), r1 = azar(cs + k1), r2 = azar(cs * 1.37 + 31. + k1 * .37), r3 = azar(cs * .73 + 7.7 + k1 * .61), ofi = step(.5, tp) * step(tp, 1.5) * step(.5, fract(se * 3.71)), p = clamp(uPrende * prob, 0., 1.), pis = azar(vec2(ce.y, k1));
    p = tp > 2.5 ? .8 : mix(p * .74, pis < uPrende * .62 ? .9 : .07, ofi); vec3 tono = mix(mix(vec3(1., .50, .19), vec3(1., .74, .45), r3), vec3(1., .88, .68), ofi); if (r3 > .94) tono = vec3(.50, .70, 1.); float br = .22 + 1.7 * r2 * r2 * r2;
    vec3 lw = mix(tono * br * step(r1, p), mix(vec3(1., .63, .33), vec3(1., .88, .68), ofi) * .64 * p, lj) * .0205 * uNoche; vt += lw * vs; if (tp < .5) L = claro * lw * .16; else L = vec3(0.); } else L = vec3(0.);
  L += mix(muro * E / 3.1416, vt, vid);
  if (cor > 0.) L += cor * neon(vE.z, vF.x * .004 + uT * .02) * uNoche * (.0016 + .019 * claro);
  if (vE.z > 5.5) L += claro * neon(vE.z, vF.y * .006 - uT * .03) * uNoche * .012;
  L += uNoche * a * vec3(1., .72, .44) * .0042 * smoothstep(26., 0., vF.y); fin(L, vW);
}`;

// ------------------------------------------------------------------ agua de la bahía
const F_AGUA = `varying vec3 vW; uniform highp sampler2D uOlas; uniform sampler2D uFondoT, uEspejoA; uniform mat4 uEspejoM; uniform float uEspejoSi, uY0; uniform vec4 uMapaA, uLunaL; uniform vec3 uLunaDir;
void main(){
  vec3 V = cameraPosition - vW; float d = length(V); V /= d; vec2 p = vW.xz; float t = uT;
  vec4 a = texture2D(uOlas, (p + vec2(-.9, -.5) * t) / 23.), b = texture2D(uOlas, (p.yx * vec2(1., -1.) + vec2(.4, -1.7) * t) / 61. + .37), c = texture2D(uOlas, (p + vec2(-3.2, -2.1) * t) / 233. + .71);
  float viento = .55 + .9 * smoothstep(.30, .70, texture2D(uRuido, p * .00052 + vec2(t * .0006, 0.)).r); vec2 s = (a.xy * .055 + vec2(b.y, -b.x) * .050 + c.xy * .040) * viento;
  float va = max(a.z - dot(a.xy, a.xy), 0.) * .0030 + max(b.z - dot(b.xy, b.xy), 0.) * .0025 + max(c.z - dot(c.xy, c.xy), 0.) * .0016; va = va * viento * viento + .00012; float si = sqrt(va);
  vec3 n = normalize(vec3(-s.x, 1., -s.y)); float nv = max(dot(n, V), .012), F = .02 + .98 * pow(1. - nv, 5.) / (1. + 9. * si);
  vec2 m = (p - uMapaA.xy) * uMapaA.zw; vec4 z = texture2D(uFondoT, clamp(m, .001, .999)); float en = step(max(abs(m.x - .5), abs(m.y - .5)), .5), so = sombraE(vW, vec3(0., 1., 0.)), bajo = z.r * en;
  // color propio del agua: turquesa donde es bajo, azul verdoso en los canales
  float ma = texture2D(uRuido, p * .0011).r, mb = texture2D(uRuido, p * .0067 + 3.).g; vec3 agua = mix(vec3(.010, .052, .072), vec3(.030, .190, .190), clamp(bajo * 1.15 + (ma - .5) * .42, 0., 1.)); agua *= .85 + .35 * mb; agua = mix(agua, vec3(.016, .060, .050), z.b * en * .7 * smoothstep(.35, .7, mb));
  vec3 Ec = cieloE(vec3(0., 1., 0.)), L = agua * (Ec + uSolE * so * max(uSolDir.y, 0.) * .9 + uNoche * vec3(.0012, .0014, .0019)) / 3.1416 * (1. - F);
  // reflejo del cielo y de la ciudad: muchas olas pequeñas lo estiran hacia quien mira
  vec3 al = normalize(vec3(V.x, 0., V.z)), la = vec3(-al.z, 0., al.x), S = vec3(0.); float sA = dot(s, al.xz), sL = dot(s, la.xz), j = azP(gl_FragCoord.xy) + fract(t * 7.13), gz = clamp(V.y, .02, 1.);
  for (int i = 0; i < 6; i++) { float g = (float(i) + fract(j + float(i) * .618)) / 6., k = (g - .5) * 2.; k = sign(k) * pow(abs(k), 1.35) * 2.1; float ka = sA + (k + .35) * si * 1.25, kl = sL + (fract(j * 3.7 + float(i) * .37) - .5) * si * 2.; vec3 ni = normalize(vec3(0., 1., 0.) + al * ka + la * kl), R = reflect(-V, ni); R.y = abs(R.y) + .004; R = normalize(R);
    vec3 cs = textureLod(uPano, aPano(R), 1.5).rgb; if (uEspejoSi > .5) { vec4 q = uEspejoM * vec4(vW + R * vec3(1., 1., 1.) * 900., 1.); vec2 u = q.xy / q.w; if (q.w > 0. && u.x > 0. && u.x < 1. && u.y > 0. && u.y < 1.) { vec4 e = textureLod(uEspejoA, u, 0.); cs = mix(cs, e.rgb * (1. + 1.6 * uNoche), clamp(e.a, 0., 1.)); } } S += cs; }
  L += S / 6. * F;
  // brillo del sol y de la luna sobre las olas (Cox y Munk)
  vec3 h = normalize(V + uSolDir); vec2 zp = -h.xz / max(h.y, .02) + s; float P = exp(-dot(zp, zp) / (2. * va)) / (6.2832 * va), Fh = .02 + .98 * pow(1. - max(dot(h, V), 0.), 5.); if (uSolDir.y > -.01) L += uSolE * so * min(Fh * P / (4. * max(nv, .06) * pow(h.y, 4.)), 260.) * .8;
  h = normalize(V + uLunaDir); zp = -h.xz / max(h.y, .02) + s; P = exp(-dot(zp, zp) / (2. * va)) / (6.2832 * va); L += uLunaL.rgb * uLunaL.a * min(P / (4. * max(nv, .06) * pow(h.y, 4.)), 200.) * (.02 + .98 * pow(1. - max(dot(h, V), 0.), 5.));
  // espuma contra los muros
  L += Ec / 3.1416 * .30 * smoothstep(.80, .98, z.g * en) * smoothstep(.45, .75, texture2D(uRuido, p * .05 + t * .02).g); fin(L, vW);
}`;

export class Exterior {
  constructor(motor, cielo) {
    this.motor = motor; this.escena = motor.fondo; this.cielo = cielo; const C = motor.cal; this.ligero = !!C.ligero; const alta = C.sonda > 200, N = this.ligero ? 1024 : 2048;
    const honda = () => { const d = new THREE.DepthTexture(N, N, THREE.UnsignedIntType); d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter; return new THREE.WebGLRenderTarget(N, N, { format: THREE.RedFormat, type: THREE.UnsignedByteType, depthTexture: d, generateMipmaps: false }); };
    this.rtE = honda(); this.rtL = honda(); motor.R.initRenderTarget(this.rtE); motor.R.initRenderTarget(this.rtL); this.camS = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 100); this.sombras = new THREE.Scene(); this.defs = { PX_S: (1 / N).toFixed(8) };
    // panorámica del cielo: una rápida para cuando la hora corre, una fina que se pinta por pedazos, y la mezcla que leen todos
    const [pw, ph] = alta ? [1536, 512] : this.ligero ? [768, 256] : [1280, 448], f = (w, h, o) => motor.f(w, h, o); this.pw = pw; this.ph = ph; this.rtB = f(320, 112); this.rtF = f(pw, ph); this.rtP = f(pw, ph, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    for (const r of [this.rtB, this.rtF, this.rtP]) r.texture.wrapS = THREE.ClampToEdgeWrapping;
    const az = azarTex(), v = (x = 0, y = 0, z = 0) => ({ value: new V3(x, y, z) }), n = (x = 0) => ({ value: x });
    this.u = { uCieloT: { value: cielo.tex }, uPano: { value: this.rtP.texture }, uAzar: { value: az }, uRuido: { value: ruidoTex() }, uSolDir: U.uSolDir, uSolE: v(), uSolCol: v(), uSolN: v(), uSolC: v(), uNube: { value: new THREE.Vector4(.2, 0, .3, 0) }, uTn: n(), uPasos: { value: new THREE.Vector2(44, 5) }, uNoche: n(), uVelo: n(.85), uPrende: n(.4), uZonas: U.uZonas, uAlfaD: U.uAlfaD, uT: n(), uMipI: n(Math.log2(ph) - 3.2), uPiso: v(), uBruma: n(1 / 12000), uSolSi: n(), uSombraE: { value: this.rtE.depthTexture }, uSombraL: { value: this.rtL.depthTexture }, uSombraEM: { value: new THREE.Matrix4() }, uSombraLM: { value: new THREE.Matrix4() }, uResp: v(.00060, .00042, .00034), uLunaDir: v(-1, .5, 0), uLuna: n(1), uLunaL: { value: new THREE.Vector4() } };
    this.pPano = new THREE.ShaderMaterial({ vertexShader: VPASE, fragmentShader: F_PANO, uniforms: this.u, depthTest: false, depthWrite: false });
    this.pUne = new THREE.ShaderMaterial({ vertexShader: VPASE, uniforms: { uA: { value: this.rtB.texture }, uB: { value: this.rtF.texture }, uK: n() }, depthTest: false, depthWrite: false, fragmentShader: `uniform sampler2D uA, uB; uniform float uK; varying vec2 vUv;
vec4 cub(sampler2D t, vec2 u){ vec2 z = vec2(textureSize(t, 0)), p = u * z - .5, i = floor(p), f = p - i, w0 = f * (-.5 + f * (1. - .5 * f)), w1 = 1. + f * f * (1.5 * f - 2.5), w2 = f * (.5 + f * (2. - 1.5 * f)), w3 = f * f * (-.5 + .5 * f), w = w1 + w2, o = w2 / w; vec2 a = (i - .5) / z, b = (i + .5 + o) / z, c = (i + 2.5) / z;
  return max((texture2D(t, vec2(b.x, a.y)) * w0.y + texture2D(t, vec2(b.x, c.y)) * w3.y) * w.x + (texture2D(t, vec2(a.x, b.y)) * w0.x + texture2D(t, vec2(b.x, b.y)) * w.x + texture2D(t, vec2(c.x, b.y)) * w3.x) * w.y, vec4(0.)); }
void main(){ vec4 c = uK < .999 ? cub(uA, vUv) : vec4(0.); if (uK > .001) { vec2 z = 1. / vec2(textureSize(uB, 0)); vec4 b = texture2D(uB, vUv) * .28 + (texture2D(uB, vUv + z * vec2(.5, 1.5)) + texture2D(uB, vUv + z * vec2(-1.5, .5)) + texture2D(uB, vUv + z * vec2(-.5, -1.5)) + texture2D(uB, vUv + z * vec2(1.5, -.5))) * .18; c = mix(c, b, uK); } gl_FragColor = c; }` });
    this.telon = this.fondo(F_TELON);
    this.blanco = this.fondo('varying vec3 vD; uniform vec3 uSolE; uniform vec4 uZonas; uniform float uMipI, uAlfaD; ' + GLSL_PANO + ' void main(){ float y = normalize(vD).y; vec3 a = textureLod(uPano, vec2(.5, .9), uMipI).rgb * 3.1416; gl_FragColor = vec4(vec3(dot(a + uSolE * .35, vec3(.33))) * uZonas.y * mix(.34, .46, smoothstep(-.6, .5, y)), uAlfaD > .5 ? 60. : 1.); }');
    this.estudio = this.fondo('varying vec3 vD; varying vec2 vQ; uniform vec3 uEst; void main(){ gl_FragColor = vec4(uEst * mix(1., .80, smoothstep(.1, 1.3, length(vQ * vec2(.85, 1.)))), 1.); }', { uEst: this.uEst = { value: new V3(1, 1, 1) } });
    this.vista = null; this.fuera = true; this.piso = 45; this.estado = { listo: -1, k: 0, t: 0 }; this.reloj = 0; this.mov = { t: 0 };
  }
  fondo(f, mas = {}) {
    const m = new THREE.ShaderMaterial({ depthWrite: false, uniforms: { ...this.u, ...mas }, vertexShader: 'varying vec3 vD; varying vec2 vQ; void main(){ gl_Position = vec4(position.xy, 1., 1.); vQ = position.xy; vec4 p = inverse(projectionMatrix) * vec4(position.xy, 1., 1.); vD = inverse(mat3(viewMatrix)) * (p.xyz / p.w); }', fragmentShader: f });
    const o = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); o.frustumCulled = false; o.renderOrder = 3; o.visible = false; this.escena.add(o); return o;
  }
  mat(vertexShader, frag, mas = {}, ops = {}) { return new THREE.ShaderMaterial({ vertexShader, fragmentShader: COMUN + frag, uniforms: { ...this.u, ...mas }, defines: { ...this.defs }, ...ops }); }

  // «vista»: miami o blanco. «estudio» = fondo liso para la maqueta.
  pon(vista) { if (vista === 'miami' && !this.miami) { this.miami = construye(this); this.escena.add(this.miami.g); this.sombras.add(this.miami.s); this.altura(this.piso); } this.vista = vista; this.ve(this.fuera); this.sucia = true; }
  ve(fuera) { this.fuera = fuera; const m = fuera && this.vista === 'miami'; if (this.miami) this.miami.g.visible = m; this.telon.visible = m; this.blanco.visible = fuera && this.vista === 'blanco'; this.estudio.visible = !fuera; }
  altura(p) { this.piso = p; const y = -altoDe(p); this.y0 = y; if (this.miami) { this.miami.g.position.y = this.miami.s.position.y = y; this.miami.g.updateMatrixWorld(true); this.miami.s.updateMatrixWorld(true); this.miami.altura?.(p, y); } this.sucia = this.espejoSucio = true; }
  get horizonte() { return this.vista === 'miami' ? .4 : 0; }
  get vivo() { return this.fuera && this.vista === 'miami'; }

  actualiza(r, nube, gris, hora, dia, solK = 1) {
    const u = this.u, el = r.el; u.uSolCol.value.set(...r.sol); u.uSolE.value.set(...r.sol); u.uSolN.value.set(...this.cielo.solEn(el, 2.1).map(v => v * solK)); u.uSolC.value.set(...this.cielo.solEn(el, 9).map(v => v * solK)); u.uNube.value.set(nube, gris, .25 + .5 * nube, 0); u.uTn.value = hora * 1.35 + dia * 2.7;
    const nc = u.uNoche.value = sube(1.5, -6.5, el); u.uSolSi.value = r.sol[0] > .05 && el > .2 ? 1 : 0; u.uPiso.value.set(...r.horizontal.map((v, i) => v * [.13, .15, .15][i] + nc * [.0006, .00045, .00032][i])); u.uBruma.value = (1 + gris * 1.6) / 14500; u.uVelo.value = .85 - .33 * sube(10, 1, el) * sube(-9, -4, el);   // a contraluz el velo de la bruma se comería las torres
    const h = (hora + 24) % 24, P = [[0, .20], [1, .13], [3, .06], [5, .08], [6.2, .22], [8, .14], [17, .22], [19, .42], [21, .50], [22.5, .38], [24, .20]]; let i = 0; while (P[i + 1][0] < h) i++; u.uPrende.value = P[i][1] + (P[i + 1][1] - P[i][1]) * (h - P[i][0]) / (P[i + 1][0] - P[i][0]);
    // la luna sigue al sol con unas horas de retraso: al anochecer queda creciente sobre el occidente
    const m = posicionSol(dia, hora - 4.2, miami(dia)), az = (m.az - MIAMI.rumbo) * RAD, e = m.el * RAD; u.uLunaDir.value.set(-Math.cos(az) * Math.cos(e), Math.sin(e), -Math.sin(az) * Math.cos(e)); u.uLuna.value = sube(-1, 4, m.el) * (1 - gris); u.uLunaL.value.set(.00008, .000076, .000068, nc * u.uLuna.value);
    this.sucia = this.espejoSucio = true; this.cieloCambio = true;
  }
  corre(p, rt) { this.motor.corre(p, rt); }
  // Pinta el cielo. Devuelve verdadero si cambió la panorámica
  pintaCielo(todo = false) {
    const e = this.estado, u = this.u, A = this.pUne.uniforms, une = k => { A.uK.value = k; this.corre(this.pUne, this.rtP); };
    if (this.vista === 'blanco' && !todo && !this.cieloCambio) return false;
    if (this.cieloCambio) { this.cieloCambio = false; u.uPasos.value.set(20, 3); this.corre(this.pPano, this.rtB); une(0); e.listo = 0; e.k = 0; e.espera = todo ? 0 : 5; if (!todo) return true; }
    if (e.listo < 0) return false; if (e.espera > 0) { e.espera--; return false; }
    const T = this.ligero ? [4, 2] : [8, 4], n = T[0] * T[1], w = this.pw / T[0], h = this.ph / T[1]; u.uPasos.value.set(this.ligero ? 40 : 52, this.ligero ? 5 : 6);
    do { if (e.listo < n) { const i = e.listo++, x = i % T[0], y = i / T[0] | 0; this.rtF.scissorTest = true; this.rtF.scissor.set(x * w, y * h, w, h); this.corre(this.pPano, this.rtF); this.rtF.scissorTest = false; if (e.listo === n) e.k = 0; } else { e.k = todo ? 1 : Math.min(1, e.k + .08); une(e.k); this.espejoSucio = true; if (e.k >= 1) { e.listo = -1; } if (!todo) return true; } } while (todo && e.listo >= 0); return todo;
  }
  sombra() {
    if (!this.sucia) return; this.sucia = false; if (!this.u.uSolSi.value || this.vista !== 'miami') return; const R = this.motor.R, y = this.y0, d = U.uSolDir.value;
    for (const [rt, m, lo, hi, l] of [[this.rtE, this.u.uSombraEM, [-330, y - 1, -210], [22, 6, 250], 900], [this.rtL, this.u.uSombraLM, [-1230, y - 1, -760], [20, y + 45, 760], 2600]]) { this.motor.orto(this.camS, d, lo, hi, l); this.camS.near = 1; this.camS.far = l * 2; this.camS.updateProjectionMatrix(); m.value.multiplyMatrices(this.camS.projectionMatrix, this.camS.matrixWorldInverse); R.setRenderTarget(rt); R.clear(); R.render(this.sombras, this.camS); }
  }
  // La ciudad patas arriba, como se ve en el agua. Solo se rehace si cambia la cámara o la luz
  antes(cam) {
    if (!this.vivo || !this.miami) return; const M = this.motor, u = this.miami.uAgua, w = Math.max(2, Math.round(M.w * (this.ligero ? .3 : .45))), h = Math.max(2, Math.round(M.h * (this.ligero ? .3 : .45))), r = this.rtR ||= M.f(w, h, { depthBuffer: true }), k = this._k ||= new THREE.Matrix4(); if (r.width !== w || r.height !== h) { r.setSize(w, h); this.espejoSucio = true; }
    const kp = this._kp ||= new THREE.Matrix4(), casi = (a, b) => a.elements.every((v, i) => Math.abs(v - b.elements[i]) < 1e-5); if (casi(k, cam.matrixWorld) && casi(kp, cam.projectionMatrix) && !this.espejoSucio) return; k.copy(cam.matrixWorld); kp.copy(cam.projectionMatrix); this.espejoSucio = false; this.sombra();
    const v = this.camR ||= new THREE.PerspectiveCamera(), n = this._n ||= new V3(0, 1, 0), g = this.miami.g, q = this.miami.fuera; M.volteada(cam, n, this.y0, v, false); const vis = g.children.map(o => o.visible); g.children.forEach(o => { if (!o.userData.alto) o.visible = false; }); const T = this.telon.visible, Z = U.uZonas.value, zy = Z.y; Z.y = 1; this.telon.visible = false;
    M.R.setRenderTarget(r); M.R.clear(); M.R.render(this.escena, v); g.children.forEach((o, i) => { o.visible = vis[i]; }); this.telon.visible = T; Z.y = zy; u.uEspejoA.value = r.texture; u.uEspejoSi.value = 1; M.aTextura(u.uEspejoM.value, v);
  }
  paso(dt) { this.u.uT.value = (this.u.uT.value + dt) % 7200; this.miami?.paso?.(this.u.uT.value, dt); }
}
export { COMUN, VS_CASA, F_CASA, F_AGUA, suerte, lim, sube };
