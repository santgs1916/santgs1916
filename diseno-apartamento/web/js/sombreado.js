// Sombreadores: superficies con luz calculada + sol en vivo + reflejos, vidrio, mezcla de luces y revelado final.
import * as THREE from 'three';

const V2 = THREE.Vector2, V3 = THREE.Vector3, V4 = THREE.Vector4;

// Valores compartidos por todos los materiales
export const U = {
  uLuz: { value: null }, uNodos: { value: null }, uSolDir: { value: new V3(-1, 1, 0) }, uSolE: { value: new V3() },
  uSombra: { value: null }, uSombraM: { value: new THREE.Matrix4() }, uSombraP: { value: new V4(1 / 2048, .008, .0006, 0) }, uRadio: { value: 2.2 },
  uZonas: { value: new V4(1, 1, 1, 1) },          // brillo interior, brillo exterior, sol interior, sol exterior
  uRefE: { value: new V2(.3, 10) }, uCorte: { value: 99 }, uArcilla: { value: 0 }, uLux: { value: 0 }, uMin: { value: new V3() }, uJit: { value: 0 }, uSondaK: { value: 1 }, uTiempo: { value: 0 }, uMaq: { value: 0 }, uAlfaD: { value: 0 }, uBar: { value: 1 },
  // reflejos planos: 0 = piso (fuerza, -, píxeles por radián, grano), 1 y 2 = el ventanal o los espejos que se estén viendo
  uPl0T: { value: null }, uPl0M: { value: new THREE.Matrix4() }, uPl0K: { value: new V4(0, 1, 0, 0) },
  uPl1T: { value: null }, uPl1M: { value: new THREE.Matrix4() }, uPl1V: { value: new V4(0, 1, 0, 1e6) }, uPl2T: { value: null }, uPl2M: { value: new THREE.Matrix4() }, uPl2V: { value: new V4(0, 1, 0, 1e6) },
};
// Reflejo de un plano: «m» lleva puntos del mundo a la imagen reflejada
const GLSL_PLANOS = `
uniform sampler2D uPl0T, uPl1T, uPl2T; uniform mat4 uPl0M, uPl1M, uPl2M; uniform vec4 uPl0K, uPl1V, uPl2V;
bool enPlano(vec4 v, vec3 p, vec3 n){ return abs(dot(v.xyz, p) - v.w) < .09 && abs(dot(v.xyz, n)) > .995; }
bool plano(vec3 p, vec3 n, out vec3 c){
  if (enPlano(uPl1V, p, n)) { vec4 q = uPl1M * vec4(p, 1.); c = texture2D(uPl1T, q.xy / q.w).rgb; return true; }
  if (enPlano(uPl2V, p, n)) { vec4 q = uPl2M * vec4(p, 1.); c = texture2D(uPl2T, q.xy / q.w).rgb; return true; }
  return false;
}`;

export const GLSL_NODO = `
uniform highp sampler2D uNodos;
mat4 nodo(float k){ int i = int(k + .5); if (i == 0) return mat4(1.); return mat4(texelFetch(uNodos, ivec2(0, i), 0), texelFetch(uNodos, ivec2(1, i), 0), texelFetch(uNodos, ivec2(2, i), 0), texelFetch(uNodos, ivec2(3, i), 0)); }`;

const VERT = `
attribute vec4 tinte; attribute vec2 luz; uniform vec2 uEsc;
${GLSL_NODO}
varying vec3 vP, vN, vC; varying vec2 vL, vU;
invariant gl_Position;
void main(){
  mat4 m = nodo(tinte.a); vec4 w = m * vec4(position, 1.);
  vP = w.xyz; vN = mat3(m) * normal; vC = tinte.rgb / 255.; vC *= vC; vL = luz * (65535. / 65536.);
  #ifdef CON_UV
    vU = uv / uEsc;
  #else
    vU = vec2(0.);
  #endif
  gl_Position = projectionMatrix * viewMatrix * w;
}`;

export const COMUN = `
#define ENVMAP_TYPE_CUBE_UV
#define CUBEUV_TEXEL_WIDTH TEXEL_X
#define CUBEUV_TEXEL_HEIGHT TEXEL_Y
#define CUBEUV_MAX_MIP MIP_MAX
#include <common>
#include <cube_uv_reflection_fragment>
uniform sampler2D uSonda; uniform vec3 uCaja0, uCaja1, uCajaP; uniform float uCajaSi, uSondaK, uExt, uRefS; uniform vec4 uZonas;
uniform vec3 uSolDir, uSolE; uniform sampler2DShadow uSombra; uniform mat4 uSombraM; uniform vec4 uSombraP; uniform float uRadio, uJit, uCorte;
float azarPix(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
float sombra(vec3 p, vec3 n){
  if (uSombraP.w < .5) return 0.;
  vec4 s = uSombraM * vec4(p + n * uSombraP.y, 1.); vec3 c = s.xyz * .5 + .5; c.z -= uSombraP.z;
  if (c.x < 0. || c.y < 0. || c.x > 1. || c.y > 1. || c.z > 1.) return 1.;
  float a = 6.2831853 * fract(azarPix(gl_FragCoord.xy) + uJit), r = 0.;
  for (int i = 0; i < TOMAS_SOMBRA; i++) { float f = float(i) + .5, q = sqrt(f / float(TOMAS_SOMBRA)) * uRadio * uSombraP.x, t = f * 2.3999632 + a; r += texture(uSombra, vec3(c.xy + q * vec2(cos(t), sin(t)), c.z)); }
  return r / float(TOMAS_SOMBRA);
}
vec3 reflejo(vec3 R, vec3 p, float rug){
  if (uCajaSi > 1.5) {   // balcón: solo la fachada está cerca; lo demás queda lejos
    if (R.x > .02 && p.x < -.24) { vec3 h = p + R * ((-.20 - p.x) / R.x); if (h.y < 3. && h.y > -.5 && h.z > -.6 && h.z < 9.) R = h - uCajaP; }
  } else if (uCajaSi > .5 && all(greaterThan(p, uCaja0 - .15)) && all(lessThan(p, uCaja1 + .15))) {
    vec3 q = clamp(p, uCaja0 + .01, uCaja1 - .01), i = 1. / (R + vec3(1e-5)), t = max((uCaja1 - q) * i, (uCaja0 - q) * i);
    R = q + R * min(min(t.x, t.y), t.z) - uCajaP;
  }
  return textureCubeUV(uSonda, normalize(R), rug).rgb * uSondaK;
}
vec2 dfg(float r, float nv){ vec4 q = r * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04); float a = min(q.x * q.x, exp2(-9.28 * nv)) * q.x + q.y; return vec2(-1.04, 1.04) * a + q.zw; }
float brilloSol(vec3 n, vec3 v, vec3 l, float r){ vec3 h = normalize(v + l); float a = max(r * r, .0025), nh = max(dot(n, h), 0.), d = nh * nh * (a * a - 1.) + 1., lh = max(dot(l, h), .05); return min(a * a / (PI * d * d) * .25 / (lh * lh * (r + .5)), 60.); }
`;

const frag = () => `
${COMUN}
${GLSL_LUX}
${GLSL_PLANOS}
uniform float uLux, uAlfaD; uniform vec3 uMin;
uniform vec3 uCol, uEmi; uniform float uRug, uMet, uEsp, uVr, uNf, uArcilla, uTipo, uMaq; uniform vec2 uRefE, uNe;
uniform sampler2D uMapa, uNorm, uLuz;
varying vec3 vP, vN, vC; varying vec2 vL, vU;
void main(){
  if (vP.y > uCorte) discard;
  vec3 V = normalize(cameraPosition - vP), g = normalize(vN); float cara = gl_FrontFacing ? 1. : -1., Z = uExt > .5 ? uZonas.y : uZonas.x;
  #ifndef HOJA
    // al cortar los muros se ven macizos, no huecos: su interior y la losa que asoma entre ellos van de un solo color
    if (uMaq > .5 && cara < 0. && uCorte > 90. && vP.y > .1 || uCorte < 90. && (cara < 0. && (uTipo > .5 || vP.y > uCorte - .45) || uTipo > 2.5 && g.y > .5)) { gl_FragColor = vec4(uLux > .5 ? vec3(.93, .92, .90) : uArcilla > .5 ? vec3(.115, .140, .175) * uMin : vec3(.62, .66, .69) * uRefE.x * .45 * uZonas.x, 1.); return; }
  #endif
  #ifdef HOJA
    g *= dot(g, V) < 0. ? -1. : 1.;
  #else
    g *= cara;
  #endif
  vec3 n = g, a = uCol * vC; float rug = uRug;
  #ifdef CON_MAPA
    vec3 tx = texture2D(uMapa, vU).rgb; a *= tx; rug = clamp(uRug * (1. + uVr * (.45 - sqrt(dot(tx, vec3(.33)))) * 1.6), .06, 1.);
  #endif
  #ifdef CON_NORMAL
    vec3 q0 = dFdx(vP), q1 = dFdy(vP); vec2 s0 = dFdx(vU), s1 = dFdy(vU); vec3 q1p = cross(q1, g), q0p = cross(g, q0), T = q1p * s0.x + q0p * s1.x, B = q1p * s0.y + q0p * s1.y; float dt = max(dot(T, T), dot(B, B)), sc = dt == 0. ? 0. : inversesqrt(dt);
    vec3 m = texture2D(uNorm, vU * uNe).xyz * 2. - 1.; m.xy *= uNf; n = normalize(T * (m.x * sc) + B * (m.y * sc) + g * m.z);
  #endif
  float met = uSondaK > 0. ? uMet : 0., nv = clamp(dot(n, V), .02, 1.);
  vec3 E = texture2D(uLuz, vL).rgb, Eb = E;
  float ndl = dot(n, uSolDir), gdl = dot(g, uSolDir), so = 0.;
  #ifdef CON_NORMAL
    // el relieve también se nota con luz difusa: la sonda dice de dónde llega
    vec3 ia = textureCubeUV(uSonda, n, 1.).rgb, ib = textureCubeUV(uSonda, g, 1.).rgb; E *= clamp(dot(ia, vec3(.33)) / max(dot(ib, vec3(.33)), 1e-5), .55, 1.7);
  #endif
  // radiografía: el apartamento queda como una maqueta oscura que solo alumbran sus propias lámparas, y encima se ven las redes
  if (uArcilla > .5) { float t = dot(a, vec3(.33)); vec3 am = vec3(.150, .176, .216) * (.62 + .60 * t) * uMin * (.56 + .32 * n.y + .17 * n.x + .11 * n.z), la = mix(vec3(.17) * (.55 + .8 * t), a, .55) * min(mix(vec3(dot(Eb, vec3(.33))), Eb, .62) * 1.9, vec3(1.5));
    gl_FragColor = vec4((am + la) / PI + uMin * vec3(.030, .040, .054) * pow(1. - nv, 3.) + uEmi, uAlfaD > .5 ? length(cameraPosition - vP) : 1.); return; }
  float zs = uExt > .5 ? uZonas.w : uZonas.z; vec3 sol = uSolE;
  E = max(E, uMin * (.78 + .16 * n.y + .10 * n.x + .06 * n.z));   // caras que dan a los vecinos: solo se ven en la maqueta
  #ifdef HOJA
    if (uSombraP.w > .5) { so = sombra(vP, uSolDir); float f = abs(ndl); E += sol * zs * so * (ndl > 0. ? f : f * .55); }
  #else
    if (gdl > 0. && ndl > 0.) { so = sombra(vP, g); E += sol * zs * so * ndl; }
  #endif
  if (uLux > .5 && uTipo > 1.5) { gl_FragColor = vec4(vec3(.80, .79, .77) * (.86 + .14 * n.y), 1.); return; }   // por fuera, el edificio no entra en el mapa de luz
  if (uLux > .5) { float lx = dot(E, vec3(.2126, .7152, .0722)) * 1000.; gl_FragColor = vec4(colorLux(lx) * (.80 + .20 * nv), 1.); return; }
  vec3 f0 = mix(vec3(.04 * uEsp), a, met); vec2 ab = dfg(rug, nv); vec3 fs = f0 * ab.x + min(uEsp, 1.) * ab.y;
  vec3 L = a * (1. - met) * (1. - fs) * E / PI;
  float oc = clamp(dot(Eb, vec3(.25, .65, .1)) / uRefS * 1.5 + .06, 0., 1.);
  vec3 R = reflect(-V, n); R = normalize(mix(R, n, rug * rug * .6)); if (dot(R, g) < 0.) R -= 1.02 * dot(R, g) * g;
  vec3 Rf = reflejo(R, vP, rug) * oc;
  #ifdef PLANO
    // piso: se refleja lo que de verdad hay encima, nítido donde toca y más borroso mientras más lejos
    if (uPl0K.x > 0. && g.y > .99 && uSondaK > 0.) {
      vec4 q0 = uPl0M * vec4(vP, 1.); vec2 u0 = q0.xy / q0.w; float dv = length(cameraPosition - vP), al = rug * rug, sube = 1.3 / float(textureSize(uPl0T, 0).y); vec3 pa = vP; pa.xz += normalize(cameraPosition.xz - vP.xz) * (.015 + dv * .010); vec4 q1 = uPl0M * vec4(pa, 1.);   // al pie de una pared se mide un poco antes, para no confundirla con lo que queda detrás
      float D = max(min(textureLod(uPl0T, u0, 2.).a - dv, textureLod(uPl0T, q1.xy / q1.w, 0.).a - length(cameraPosition - pa)), .03); vec3 Rp = reflect(-V, n); Rp.y = max(Rp.y, .02); Rp = normalize(Rp);
      vec3 s = vec3(0.); float ph = azarPix(gl_FragCoord.xy) * uPl0K.w + uJit; vec3 t1 = normalize(cross(Rp, vec3(0., 1., 0.))), t2 = cross(t1, Rp); float lod = clamp(log2(D * al * uPl0K.z / (D + dv) + .6) - uPl0K.w * 1.3, 0., 6.);
      for (int i = 0; i < 5; i++) { float f = (float(i) + fract(ph * 1.7 + float(i) * .37)) / 5., r = al * 1.25 * sqrt(f / (1.02 - f)), a = 6.2831853 * fract(ph) + float(i) * 2.3999632; vec3 h = vP + normalize(Rp + (t1 * cos(a) + t2 * sin(a)) * min(r, .8)) * D; vec4 q = uPl0M * vec4(h, 1.); vec2 u = clamp(q.xy / q.w + vec2(0., sube), vec2(.002), vec2(.998)); s += textureLod(uPl0T, u, lod).rgb; }
      Rf = mix(Rf, s / 5., uPl0K.x * smoothstep(0., .05, min(min(u0.x, 1. - u0.x), min(u0.y, 1. - u0.y))));
    }
  #endif
  Rf *= fs;
  #ifndef HOJA
    if (so > 0.) L += uSolE * zs * so * ndl * brilloSol(n, V, uSolDir, rug) * f0;
  #endif
  #ifdef TERCIOPELO
    L += a * E * pow(1. - nv, 3.5) * .16;
  #endif
  L += uEmi;
  gl_FragColor = vec4(min(L * Z + Rf, vec3(400.)), uAlfaD > .5 ? length(cameraPosition - vP) : 1.);
}`;

// Escala de colores para el mapa de lux (10 a 100.000 lux, logarítmica)
export const PALETA = [[.2777273, .0054073, .3340998], [.1050930, 1.4046135, 1.3845902], [-.3308618, .2148476, .0950952], [-4.6342305, -5.7991010, -19.3324410], [6.2282699, 14.1799334, 56.6905526], [4.7763850, -13.7451454, -65.3530326], [-5.4354559, 4.6458526, 26.3124352]];
export const colorLux = lx => { const t = Math.max(0, Math.min(1, Math.log10(Math.max(lx, 1) / 10) / 4)); return [0, 1, 2].map(c => { let v = 0; for (let i = 6; i >= 0; i--) v = v * t + PALETA[i][c]; return Math.max(0, Math.min(1, v)); }); };
const GLSL_LUX = `vec3 colorLux(float lx){ float t = clamp(log2(max(lx, 1.) / 10.) / 13.28771, 0., 1.); return clamp(${PALETA.map((c, i) => `vec3(${c.map(v => v.toFixed(7)).join(', ')})${i < 6 ? ' + t * (' : ''}`).join('')}${')'.repeat(6)}, 0., 1.); }`;

const VIDRIO = `
${COMUN}
${GLSL_PLANOS}
uniform vec3 uTinte; uniform float uDens, uLux, uCanto, uBar; varying vec3 vP, vN, vC; varying vec2 vL, vU;
void main(){
  if (vP.y > uCorte) discard;
  vec3 V = normalize(cameraPosition - vP), n = normalize(vN); n *= dot(n, V) < 0. ? -1. : 1.;
  if (uLux > .5) discard;
  float nv = clamp(dot(n, V), 0., 1.), F = .04 + .96 * pow(1. - nv, 5.); F = 2. * F / (1. + F); if (uCanto > .5) F *= uBar;   // baranda con vidrio antirreflejo
  vec3 L, pl; if (uSondaK > 0. && plano(vP, n, pl)) L = pl * F; else L = reflejo(reflect(-V, n), vP, uCanto > .5 && abs(vN.x) < .5 ? .7 : .03) * F;   // el canto de la baranda es angosto: con reflejo nítido estiraría una sola luz de la calle
  float so = uSombraP.w > .5 ? 1. : 0.; vec3 h = normalize(V + uSolDir);
  L += uSolE * (uExt > .5 ? uZonas.w * uZonas.y : uZonas.z) * so * step(0., dot(n, uSolDir)) * smoothstep(.9996, .99995, dot(n, h)) * F * 12.;
  float a = clamp(uDens / max(nv, .25), 0., .6);
  gl_FragColor = vec4(min(L, vec3(60.)), 1. - (1. - a) * (1. - F));
}`;

// Cortina de velo: deja pasar parte de la luz y se ve más tupida de lado
const VELO = `
${COMUN}
uniform sampler2D uLuz; uniform vec3 uCol, uMin; uniform float uLux, uArcilla; varying vec3 vP, vN, vC; varying vec2 vL, vU;
void main(){
  if (vP.y > uCorte) discard; vec3 V = normalize(cameraPosition - vP), n = normalize(vN); n *= dot(n, V) < 0. ? -1. : 1.;
  if (uLux > .5) { gl_FragColor = vec4(vec3(.6), .5) * vec4(vec3(.5), 1.); return; }
  float nv = clamp(dot(n, V), .05, 1.), hilo = .5 + .5 * sin(vU.x * 1400.) * sin(vU.y * 1400.) * exp(-length(fwidth(vU)) * 900.), a = 1. - pow(.42, 1. / nv) * (.92 + .16 * hilo);
  vec3 E = texture2D(uLuz, vL).rgb; float d = dot(n, uSolDir); if (uSombraP.w > .5) E += uSolE * uZonas.z * sombra(vP, uSolDir) * (d > 0. ? d : -d * .62); if (uArcilla > .5) { a *= .6; E = min(dot(E, vec3(.33)), .5) * vec3(.60, .56, .50) + uMin * .10; }
  gl_FragColor = vec4(uCol * vC * E / PI * uZonas.x * a, a);
}`;

const ESPEJO = `
${COMUN}
${GLSL_PLANOS}
uniform float uLux; varying vec3 vP, vN, vC; varying vec2 vL, vU;
void main(){ if (vP.y > uCorte) discard; if (uLux > .5) { gl_FragColor = vec4(vec3(.5), 1.); return; } vec3 n = normalize(vN), V = normalize(cameraPosition - vP), c; n *= dot(n, V) < 0. ? -1. : 1.; if (uSondaK <= 0. || !plano(vP, n, c)) c = reflejo(reflect(-V, n), vP, .0); gl_FragColor = vec4(c * vec3(.90, .93, .92), 1.); }`;

const VACIO = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); VACIO.needsUpdate = true;

export class Materiales {
  constructor(J, cal) { this.J = J; this.cal = cal; this.lista = []; this.sondas = J.sondas.map(s => ({ uSonda: { value: VACIO }, uCaja0: { value: new V3() }, uCaja1: { value: new V3() }, uCajaP: { value: new V3() }, uCajaSi: { value: 0 }, uRefS: { value: 1 }, uExt: { value: s === 'balcon' ? 1 : 0 } })); this.emision = {}; this.tex = {}; }
  defines(t) { const mip = Math.log2(this.cal.sonda * 4) - 2; return { TEXEL_X: (1 / (3 * Math.max(2 ** mip, 112))).toFixed(9), TEXEL_Y: (1 / (this.cal.sonda * 4)).toFixed(9), MIP_MAX: mip.toFixed(1), TOMAS_SOMBRA: this.cal.tomas, ...t }; }
  crea(g, lin) {
    const m = this.J.materiales[g.m], so = this.sondas[g.s], c = lin(m.col || '#ffffff');
    if (g.m === 'lux') return null; const mezcla = { transparent: true, forceSinglePass: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation }, tuyo = { ...U, ...so, uEsc: { value: new V2(1, 1) } };
    if (g.m.startsWith('vidrio')) return new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: VIDRIO, defines: this.defines({}), uniforms: { ...tuyo, uTinte: { value: new V3(...c) }, uDens: { value: { vidrio: .035, vidrio_baranda: .06, vidrio_mesa: .16, vidrio_ducha: .05, vidrio_obj: .12 }[g.m] }, uCanto: { value: g.m === 'vidrio_baranda' ? 1 : 0 } }, ...mezcla });
    if (g.m === 'velo') return new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: VELO, defines: this.defines({ CON_UV: 1 }), uniforms: { ...tuyo, uCol: { value: new V3(...c) } }, ...mezcla });
    if (g.m.startsWith('espejo')) return new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: ESPEJO, defines: this.defines({}), uniforms: tuyo });
    const d = {}; if (m.tex) d.CON_MAPA = 1; if (m.nor && !this.cal.ligero) d.CON_NORMAL = 1; if (m.tex || m.nor) d.CON_UV = 1; if (m.hoja) d.HOJA = 1; if (g.z === 'piso' && g.m !== 'piedra') d.PLANO = 1;
    if (['tela', 'lino', 'lona', 'alfombra', 'toalla', 'toalla_lisa', 'felino', 'boucle', 'tapete_sala', 'tapete_ent'].includes(g.m)) d.TERCIOPELO = 1;
    const e = this.emision[g.m] ||= { value: new V3() }, ne = m.nesc ? { tapete_sala: [7.2, 5.0], tapete_ent: [1.5, 3.8] }[g.m] || [4, 4] : [1, 1];
    const M = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: frag(), defines: this.defines(d), side: THREE.DoubleSide,
      uniforms: { ...U, ...so, uEsc: { value: new V2(...(m.esc || [1, 1])) }, uNe: { value: new V2(...ne) }, uCol: { value: new V3(...c) }, uEmi: e, uRug: { value: m.rug }, uMet: { value: m.met || 0 }, uEsp: { value: m.esp ?? 1 }, uVr: { value: m.vr || 0 }, uNf: { value: m.nf || 0 }, uTipo: { value: g.z === 'losa' ? 3 : g.z === 'corredor' || g.m === 'fachada' || g.m === 'corte' ? 2 : g.z === 'muros' ? 1 : 0 }, uMapa: this.tex[m.tex] ||= { value: VACIO }, uNorm: this.tex[m.nor] ||= { value: VACIO } } });
    this.lista.push(M); return M;
  }
}

// ------------------------------------------------------------------ profundidad para la sombra del sol
export const matSombra = () => new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uNodos: U.uNodos },
  vertexShader: `attribute vec4 tinte; ${GLSL_NODO} void main(){ gl_Position = projectionMatrix * viewMatrix * nodo(tinte.a) * vec4(position, 1.); }`, fragmentShader: 'void main(){ gl_FragColor = vec4(1.); }' });

// Solo profundidad: se dibuja antes que el color para no calcular la luz de lo que queda tapado
export const matProfundidad = corte => new THREE.ShaderMaterial({ side: THREE.DoubleSide, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 0, polygonOffsetUnits: 4, uniforms: { uNodos: U.uNodos, uCorte: U.uCorte },
  vertexShader: `attribute vec4 tinte; ${GLSL_NODO} varying float vY; invariant gl_Position; void main(){ mat4 m = nodo(tinte.a); vec4 w = m * vec4(position, 1.); vY = w.y; gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: corte ? 'uniform float uCorte; varying float vY; void main(){ if (vY > uCorte) discard; gl_FragColor = vec4(1.); }' : 'void main(){ gl_FragColor = vec4(1.); }' });

// ------------------------------------------------------------------ pases de pantalla completa
export const VPASE = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
export function pase(frag, uniforms, extra = {}) { return new THREE.ShaderMaterial({ vertexShader: VPASE, fragmentShader: frag, uniforms, depthTest: false, depthWrite: false, ...extra }); }

// Cada lámina guarda un cociente contra su referencia (promedio de los canales), en raíz cúbica y con escala por bloques de 4
const DEC = 'float es(float c){ return exp2(floor(c * 255. + .5) / 8. - 20.); } vec3 dec(sampler2D t, sampler2D e, ivec2 p){ vec3 c = texelFetch(t, p, 0).rgb; return c * c * c * es(texelFetch(e, p / 4, 0).r); }';
export const F_LAMPARAS = `uniform sampler2D uT, uE; uniform vec3 uL[3]; ${DEC}
void main(){ ivec2 p = ivec2(gl_FragCoord.xy); vec3 c = texelFetch(uT, p, 0).rgb, k = texelFetch(uE, p / 4, 0).rgb; c *= c * c; vec3 s = c.r * es(k.r) * uL[0] + c.g * es(k.g) * uL[1] + c.b * es(k.b) * uL[2]; gl_FragColor = vec4(s * .001, 1.); }`;
export const F_SOL = `uniform sampler2D uT0, uT1, uT2, uT3, uE, uR, uRE; uniform vec4 uI, uP; uniform vec3 uS; ${DEC}
vec3 una(int i, ivec2 p){ int h = i / 16, t = i % 16; ivec2 q = p + ivec2(t % 4, t / 4) * 512; vec3 c = h == 0 ? texelFetch(uT0, q, 0).rgb : h == 1 ? texelFetch(uT1, q, 0).rgb : h == 2 ? texelFetch(uT2, q, 0).rgb : texelFetch(uT3, q, 0).rgb; return c * c * c * es(texelFetch(uE, q / 4 + ivec2(h % 2, h / 2) * 512, 0).r); }
void main(){ ivec2 p = ivec2(gl_FragCoord.xy); vec3 s = vec3(0.); for (int k = 0; k < 4; k++) if (uP[k] > .001) s += una(int(uI[k] + .5), p) * uP[k]; gl_FragColor = vec4(s * dec(uR, uRE, p) * uS, 1.); }`;
export const F_MEZCLA = `uniform sampler2D uC0, uC1, uC2, uAb, uE, uEA, uR, uRE, uLamp, uLR, uLRE, uSolI; uniform vec3 uZ0, uZ1, uZ2, uZA; uniform float uF; varying vec2 vUv; ${DEC}
vec3 lee(ivec2 p){ vec4 k = texelFetch(uE, p / 4, 0); vec3 s = vec3(0.), c;
  if (uZ0.y + uZ1.y > 0.) { c = texelFetch(uC0, p, 0).rgb; s += c * c * c * es(k.r) * uZ0; c = texelFetch(uC1, p, 0).rgb; s += c * c * c * es(k.g) * uZ1; c = texelFetch(uC2, p, 0).rgb; s += c * c * c * es(k.b) * uZ2; s *= dec(uR, uRE, p); }
  if (uZA.y > 0.) s += dec(uAb, uEA, p / 2) * uZA;
  return s; }
void main(){ ivec2 p = ivec2(gl_FragCoord.xy); vec3 s;
  if (uF > 1.5) { p *= 2; s = (lee(p) + lee(p + ivec2(1, 0)) + lee(p + ivec2(0, 1)) + lee(p + ivec2(1, 1))) * .25; } else if (uF > 1.1) s = lee(p * 2 + ivec2(p.y & 1, p.x & 1)); else s = lee(p);
  // el brillo de las lámparas y el color de sus rebotes van aparte
  vec3 lr = dec(uLR, uLRE, ivec2(vUv * vec2(textureSize(uLR, 0)))); gl_FragColor = vec4(s + texture2D(uLamp, vUv).rgb * lr + texture2D(uSolI, vUv).rgb, 1.); }`;

export const F_BAJA = `uniform sampler2D uT; uniform vec2 uPx; uniform float uPrim; varying vec2 vUv;
vec3 t(vec2 o){ vec3 c = min(texture2D(uT, vUv + o * uPx).rgb, vec3(60.)); return c; } vec3 k(vec3 c){ return uPrim > .5 ? c / (1. + max(c.r, max(c.g, c.b)) * .25) : c; }
void main(){ vec3 a = k(t(vec2(-1., -1.))) + k(t(vec2(1., -1.))) + k(t(vec2(-1., 1.))) + k(t(vec2(1., 1.))), b = k(t(vec2(0., 0.))), c = k(t(vec2(-2., 0.))) + k(t(vec2(2., 0.))) + k(t(vec2(0., -2.))) + k(t(vec2(0., 2.))), d = k(t(vec2(-2., -2.))) + k(t(vec2(2., -2.))) + k(t(vec2(-2., 2.))) + k(t(vec2(2., 2.)));
  gl_FragColor = vec4(a * .125 + b * .125 + c * .0625 + d * .03125, 1.); }`;
export const F_SUBE = `uniform sampler2D uT, uB; uniform vec2 uPx; uniform float uK; varying vec2 vUv;
void main(){ vec3 s = vec3(0.); for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) s += texture2D(uT, vUv + vec2(i, j) * uPx).rgb * float((2 - abs(i)) * (2 - abs(j))); gl_FragColor = vec4(mix(texture2D(uB, vUv).rgb, s / 16., uK), 1.); }`;

// ------------------------------------------------------------------ composición de capas
// El apartamento se guarda en una capa aparte (con su transparencia) y se afina cuando la cámara está quieta;
// la ciudad y lo que se mueve (mascotas, televisores) se dibujan en cada cuadro y aquí se juntan.
export const F_GUARDA = `uniform sampler2D uT; uniform float uK; varying vec2 vUv; void main(){ vec4 c = texture2D(uT, vUv); gl_FragColor = vec4(c.rgb / (1. + uK * max(c.r, max(c.g, c.b))), c.a); }`;
export const F_COPIA = 'uniform sampler2D uT; varying vec2 vUv; void main(){ gl_FragColor = vec4(min(texture2D(uT, vUv).rgb, vec3(4000.)), 1.); }';
export const F_TAPA = 'uniform sampler2D uT; varying vec2 vUv; void main(){ gl_FragDepth = texture2D(uT, vUv).a > .996 ? 0. : 1.; gl_FragColor = vec4(0.); }';
export const F_HONDO = 'uniform highp sampler2D uT; varying vec2 vUv; void main(){ gl_FragDepth = texture2D(uT, vUv).r; gl_FragColor = vec4(0.); }';
export const N_MASC = 24;
export const F_JUNTA = `uniform sampler2D uA, uEx, uL; uniform highp sampler2D uD; uniform highp sampler2DShadow uSombra, uSombraMa; uniform mat4 uInv, uSombraM, uSombraMaM; uniform vec4 uSi, uMasc[${N_MASC}], uSolP; uniform vec3 uSolDir, uAmb; uniform vec2 uPx; varying vec2 vUv;
vec3 abre(vec3 c){ return c / max(1. - uSi.w * max(c.r, max(c.g, c.b)), 1e-3); }
vec3 mundo(vec2 u){ vec4 q = uInv * vec4(vec3(u, texture2D(uD, u).r) * 2. - 1., 1.); return q.xyz / q.w; }
void main(){
  vec4 a = texture2D(uA, vUv); a.rgb = abre(a.rgb); vec3 c = a.rgb;
  if (uSi.z > .5 && a.a > .5) {   // mascotas: tapan la luz de ambiente a su alrededor y dan sombra al sol
    vec3 p = mundo(vUv); float cerca = 1e9; for (int i = 0; i < ${N_MASC}; i++) { if (float(i) >= uSi.z) break; vec3 d = uMasc[i].xyz - p; cerca = min(cerca, dot(d, d)); }
    if (cerca < 9.) {
      vec3 x1 = mundo(vUv + vec2(uPx.x, 0.)) - p, x0 = p - mundo(vUv - vec2(uPx.x, 0.)), y1 = mundo(vUv + vec2(0., uPx.y)) - p, y0 = p - mundo(vUv - vec2(0., uPx.y)), n = normalize(cross(dot(x1, x1) < dot(x0, x0) ? x1 : x0, dot(y1, y1) < dot(y0, y0) ? y1 : y0)); float o = 1.;
      for (int i = 0; i < ${N_MASC}; i++) { if (float(i) >= uSi.z) break; vec4 e = uMasc[i]; vec3 d = e.xyz - p; float l2 = dot(d, d); if (l2 > 2.) continue; float l = sqrt(l2), h = dot(n, d) / max(l, 1e-4), k = e.w * e.w / max(l2, e.w * e.w * .45); o *= 1. - clamp(max(h * .8 + .2, 0.) * k * .92, 0., .80); }
      c *= mix(o, 1., .06);
      if (uSolP.x > 0.) { float nl = max(dot(n, uSolDir), 0.); vec4 s = uSombraMaM * vec4(p + n * .012, 1.); vec3 q = s.xyz * .5 + .5; if (nl > 0. && all(greaterThan(q, vec3(0.))) && all(lessThan(q, vec3(1.)))) { float m = 0.; for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) m += texture(uSombraMa, vec3(q.xy + vec2(i, j) * uSolP.z, q.z - .004)); m = 1. - m / 9.; if (m > 0.) { vec4 t = uSombraM * vec4(p + n * .012, 1.); vec3 u = t.xyz * .5 + .5; float v = texture(uSombra, vec3(u.xy, u.z - .001)) * nl * uSolP.x; c *= 1. - m * v / (v + uSolP.y); } } }
    }
  }
  if (uSi.x > .5) { vec3 e = texture2D(uEx, vUv).rgb; vec3 li = c + (1. - a.a) * e; float w = smoothstep(.22, .4, a.a) * step(a.a, .996);
    if (w > 0.) { float k = uSi.w; vec3 i = c / a.a, m = mix(e / (1. + k * max(e.r, max(e.g, e.b))), i / (1. + k * max(i.r, max(i.g, i.b))), a.a); li = mix(li, abre(m), w); } c = li; }   // en los bordes se promedia lo ya revelado, para que no salgan escalones
  if (uSi.y > .5) { vec4 l = texture2D(uL, vUv); c = c * (1. - l.a) + l.rgb; }
  gl_FragColor = vec4(c, 1.);
}`;

export const F_FINAL = `uniform sampler2D uT, uB; uniform vec3 uGan; uniform float uExpo, uBrillo, uSat, uCon, uVin, uPlano, uGrano; varying vec2 vUv;
vec3 contraste(vec3 x){ vec3 a = x * x, b = a * a; return 15.5 * b * a - 40.14 * b * x + 31.96 * b - 6.868 * a * x + .4298 * a + .1191 * x - .00232; }
vec3 agx(vec3 c){
  c = mat3(.842479062253094, .0423282422610123, .0423756549057051, .0784335999999992, .878468636469772, .0784336, .0792237451477643, .0791661274605434, .879142973793104) * c;
  c = contraste((clamp(log2(max(c, 1e-10)), -12.47393, 4.026069) + 12.47393) / 16.5);
  float l = dot(c, vec3(.2126, .7152, .0722)); c = pow(max(c, 0.), vec3(uCon)); c = l + uSat * (c - l);
  c = mat3(1.19687900512017, -.0528968517574562, -.0529716355144438, -.0980208811401368, 1.15190312990417, -.0980434501171241, -.0990297440797205, -.0989611768448433, 1.15107367264116) * c;
  return clamp(c, 0., 1.);
}
float az(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
void main(){ vec3 c;
  if (uPlano > .5) c = clamp(texture2D(uT, vUv).rgb, 0., 1.);
  else { c = mix(texture2D(uT, vUv).rgb, texture2D(uB, vUv).rgb, uBrillo) * uExpo * uGan; vec2 q = vUv - .5; c = agx(c * (1. - uVin * dot(q, q))); }
  gl_FragColor = vec4(c + (az(gl_FragCoord.xy) - .5) / 255., 1.);
}`;

export { VERT, VACIO };
