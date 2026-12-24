// Motor de imagen. El apartamento, la ciudad y lo que se mueve van en capas separadas que se juntan al final:
// con la cámara quieta, el apartamento se afina durante unos cuadros y se guarda, y solo se siguen dibujando la ciudad y lo vivo.
import * as THREE from 'three';
import { U, Materiales, matSombra, matProfundidad, pase, F_LAMPARAS, F_SOL, F_MEZCLA, F_BAJA, F_SUBE, F_FINAL, F_GUARDA, F_COPIA, F_TAPA, F_HONDO, F_JUNTA, N_MASC, VACIO } from './sombreado.js';
import { pesosSol } from './cielo.js';
import { texLuz, texColor, enteros, b64, infla, hex } from './datos.js';

const V3 = THREE.Vector3, HF = THREE.HalfFloatType, V = (x, y, z) => new V3(x, y, z);
export const CALIDADES = {
  alta: { nombre: 'Alta', dpr: 2, px: 3.2e6, sombra: 4096, sonda: 256, tomas: 9, ms: 4, luz: 3072, bloom: 6, acum: 28, aniso: 8, tex: 1, piso: .5, espejo: .8, ventana: .5 },
  media: { nombre: 'Media', dpr: 1.75, px: 1.7e6, sombra: 2048, sonda: 128, tomas: 6, ms: 4, luz: 3072, bloom: 5, acum: 18, aniso: 4, tex: 1, piso: .42, espejo: .7, ventana: .4 },
  baja: { nombre: 'Ligera', dpr: 1.25, px: .8e6, sombra: 1024, sonda: 64, tomas: 4, ms: 0, luz: 1536, bloom: 4, acum: 10, aniso: 2, tex: 2, ligero: true, piso: 0, espejo: .6, ventana: 0 },
};
const CAJA_LO = [-3.42, -.04, -.26], CAJA_HI = [10.62, 3.22, 15.76];
// matriz de una parte móvil en apertura t (0 cerrada, 1 abierta)
const _p = V(0, 0, 0), _r = V(0, 0, 0);
export function posa(q, t, m) { if (q.tipo === 'desliza') return m.makeTranslation(q.dist[0] * t, q.dist[1] * t, q.dist[2] * t); m.makeRotationAxis(_r.set(...q.eje), q.ang * t * Math.PI / 180); _r.copy(_p.set(...q.piv)).applyMatrix4(m); return m.setPosition(_p.x - _r.x, _p.y - _r.y, _p.z - _r.z); }
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };

export class Motor {
  constructor(lienzo, J, grupos, calidad) {
    this.J = J; this.grupos = grupos; this.cal = CALIDADES[calidad]; this.calidad = calidad; const C = this.cal;
    const R = this.R = new THREE.WebGLRenderer({ canvas: lienzo, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance' });
    R.outputColorSpace = THREE.LinearSRGBColorSpace; R.toneMapping = THREE.NoToneMapping; R.autoClear = false; R.info.autoReset = false; R.setClearColor(0, 0); R.sortObjects = true;
    const gl = this.gl = R.getContext(); this.flotante = !!gl.getExtension('EXT_color_buffer_float'); this.r11 = this.flotante; if (!this.flotante) this.flotante = !!gl.getExtension('EXT_color_buffer_half_float'); gl.getExtension('WEBGL_multi_draw');
    if (!this.flotante) throw new Error('sin-flotante');
    C.sombra = Math.min(C.sombra, R.capabilities.maxTextureSize); if (R.capabilities.maxSamples < C.ms) C.ms = R.capabilities.maxSamples;
    this.escena = new THREE.Scene(); this.vidrios = new THREE.Scene(); this.fondo = new THREE.Scene(); this.encima = new THREE.Scene(); this.sombras = new THREE.Scene(); this.vivo = new THREE.Scene(); this.teles = new THREE.Scene(); this.vivoS = new THREE.Scene();
    for (const s of [this.escena, this.vidrios, this.sombras]) s.matrixWorldAutoUpdate = false;
    this.mat = new Materiales(J, C); this.techos = []; this.techosS = []; this.corredor = []; this.mallas = []; this.pantallas = {};
    const ms = matSombra(); this.matP = matProfundidad(false); this.matPC = matProfundidad(true); this.creaCajas();
    let a = 0; const donde = new Map(); J.piezas.forEach(([g], i) => { const d = donde.get(g); if (d) d[1] = i + 1; else donde.set(g, [i, i + 1]); });
    for (const g of grupos) {
      const m = this.mat.crea(g, hex); if (!m) { g.malla = null; continue; } const [i, f] = donde.get(g.i);
      const o = this.porPiezas(new THREE.Mesh(g.geo, m), i, f); g.malla = o; if (m.transparent) o.renderOrder = g.m === 'velo' ? 4 : 5; o.userData.g = g;
      (m.transparent ? this.vidrios : this.escena).add(o); this.mallas.push(o); if (g.z === 'cielo') this.techos.push(o); if (g.z === 'corredor') this.corredor.push(o);
      if (!g.m.startsWith('vidrio') && g.m !== 'velo' && g.z !== 'losa' && !g.m.startsWith('led_')) { const q = new THREE.Mesh(g.geo, ms); q.matrixAutoUpdate = false; q.frustumCulled = false; this.sombras.add(q); if (g.z === 'cielo') this.techosS.push(q); }
    }
    // losa de cubierta: solo da sombra
    { const f = new THREE.Shape(J.techo.map(p => new THREE.Vector2(p[0], p[1]))), e = new THREE.ExtrudeGeometry(f, { depth: .15, bevelEnabled: false }); e.applyMatrix4(new THREE.Matrix4().set(1, 0, 0, 0, 0, 0, 1, 3.0, 0, 1, 0, 0, 0, 0, 0, 1)); e.setAttribute('tinte', new THREE.Float32BufferAttribute(new Float32Array(e.attributes.position.count * 4), 4)); const q = new THREE.Mesh(e, ms); q.frustumCulled = false; this.sombras.add(q); this.techosS.push(q); }
    // partes móviles: una textura con sus matrices
    const n = J.nodos.length + 1; this.nodoD = new Float32Array(n * 16); this.nodoT = new THREE.DataTexture(this.nodoD, 4, n, THREE.RGBAFormat, THREE.FloatType); U.uNodos.value = this.nodoT;
    for (let i = 0; i < n; i++) new THREE.Matrix4().toArray(this.nodoD, i * 16); this.nodoT.needsUpdate = true;
    // sombra del sol
    const honda = (w, h) => { const d = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); d.minFilter = d.magFilter = THREE.NearestFilter; return d; }, paraSombra = (w) => { const d = honda(w, w); d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter; return new THREE.WebGLRenderTarget(w, w, { format: THREE.RedFormat, type: THREE.UnsignedByteType, depthTexture: d, generateMipmaps: false }); }; this.honda = honda;
    this.rtS = paraSombra(C.sombra); U.uSombra.value = this.rtS.depthTexture; this.camS = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 60); U.uSombraP.value.set(1 / C.sombra, C.sombra > 3000 ? .008 : .014, C.sombra > 3000 ? .0005 : .0009, 0);
    this.rtMa = paraSombra(C.ligero ? 512 : 1024); this.camMa = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 30); R.initRenderTarget(this.rtS); R.initRenderTarget(this.rtMa); this.masc = { n: 0, v: Array.from({ length: N_MASC }, () => new THREE.Vector4(0, -9, 0, 0)), caja: new THREE.Box3() };
    // pases
    this.tri = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), null); this.tri.frustumCulled = false; this.esP = new THREE.Scene(); this.esP.add(this.tri); this.camP = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const f = this.f = (w, h, o = {}) => new THREE.WebGLRenderTarget(w, h, { type: HF, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, ...o });
    this.liviano = this.r11 ? { format: THREE.RGBFormat, type: HF, internalFormat: 'R11F_G11F_B10F' } : {};
    this.rtLamp = f(1536, 1536, this.liviano); this.rtSol = f(512, 512, this.liviano); const mip = { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, ...this.liviano };
    this.rtLuz = f(C.luz, C.luz, mip); this.rtLuz.texture.anisotropy = 2; this.rtLuzR = C.luz > 1536 ? f(1536, 1536, mip) : this.rtLuz; U.uLuz.value = this.rtLuz.texture;
    const nada = { value: VACIO };
    this.pLamp = pase(F_LAMPARAS, { uT: { value: VACIO }, uE: { value: null }, uL: { value: [V(0, 0, 0), V(0, 0, 0), V(0, 0, 0)] } }, { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor });
    this.pSol = pase(F_SOL, { uT0: { value: VACIO }, uT1: { value: VACIO }, uT2: { value: VACIO }, uT3: { value: VACIO }, uE: { value: null }, uR: { value: VACIO }, uRE: { value: null }, uI: { value: new THREE.Vector4() }, uP: { value: new THREE.Vector4() }, uS: { value: V(0, 0, 0) } });
    this.pMez = pase(F_MEZCLA, { uC0: { value: VACIO }, uC1: { value: VACIO }, uC2: { value: VACIO }, uAb: { value: VACIO }, uE: { value: null }, uEA: { value: null }, uR: { value: VACIO }, uRE: { value: null }, uLR: { value: VACIO }, uLRE: { value: null }, uLamp: { value: this.rtLamp.texture }, uSolI: { value: this.rtSol.texture }, uZ0: { value: V(0, 0, 0) }, uZ1: { value: V(0, 0, 0) }, uZ2: { value: V(0, 0, 0) }, uZA: { value: V(0, 0, 0) }, uF: { value: 1 } });
    this.pBaja = pase(F_BAJA, { uT: { value: null }, uPx: { value: new THREE.Vector2() }, uPrim: { value: 0 } }); this.pSube = pase(F_SUBE, { uT: { value: null }, uB: { value: null }, uPx: { value: new THREE.Vector2() }, uK: { value: .5 } });
    this.pFin = pase(F_FINAL, { uT: { value: null }, uB: { value: null }, uGan: { value: V(1, 1, 1) }, uExpo: { value: 1 }, uBrillo: { value: .055 }, uSat: { value: 1.18 }, uCon: { value: 1.12 }, uVin: { value: .22 }, uPlano: { value: 0 } });
    const promedia = { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.ConstantAlphaFactor, blendDst: THREE.OneMinusConstantAlphaFactor }, escribeZ = { depthTest: true, depthWrite: true, depthFunc: THREE.AlwaysDepth };
    this.pGuarda = pase(F_GUARDA, { uT: { value: null }, uK: { value: 1 } }, promedia); this.pCopia = pase(F_COPIA, { uT: { value: null } }, promedia); this.pTapa = pase(F_TAPA, { uT: { value: null } }, escribeZ); this.pHondo = pase(F_HONDO, { uT: { value: null } }, escribeZ);
    this.pJunta = pase(F_JUNTA, { uA: { value: null }, uEx: { value: VACIO }, uL: { value: VACIO }, uD: { value: null }, uSombra: U.uSombra, uSombraM: U.uSombraM, uSombraMa: { value: this.rtMa.depthTexture }, uSombraMaM: { value: new THREE.Matrix4() }, uInv: { value: new THREE.Matrix4() }, uSi: { value: new THREE.Vector4(0, 0, 0, 1) }, uMasc: { value: this.masc.v }, uSolP: { value: new THREE.Vector4() }, uSolDir: U.uSolDir, uAmb: { value: V(1, 1, 1) }, uPx: { value: new THREE.Vector2() } });
    // sondas de reflejo
    this.pmrem = new THREE.PMREMGenerator(R); this.cubo = new THREE.WebGLCubeRenderTarget(C.sonda, { type: HF, generateMipmaps: false }); this.camC = new THREE.CubeCamera(.04, 80, this.cubo); this.camCF = new THREE.CubeCamera(4, 40000, this.cubo);
    for (const c of [this.camC, this.camCF]) { c.coordinateSystem = R.coordinateSystem; c.updateCoordinateSystem(); }
    this.sondaS = J.sondas.map(() => ({ rt: null, sucia: true, t: 0 }));
    J.sondas_geo.forEach(([p, a, b], i) => { const u = this.mat.sondas[i]; u.uCajaP.value.set(...p); if (a) { u.uCaja0.value.set(...a); u.uCaja1.value.set(...b); u.uCajaSi.value = 1; } else u.uCajaSi.value = 2; });
    // planos que reflejan: los espejos y, de noche, los ventanales
    this.planos = []; for (const o of this.mallas) { const g = o.userData.g; if (!g.m.startsWith('espejo')) continue; const N = g.geo.attributes.normal, s = V(0, 0, 0), t = V(0, 0, 0); for (let i = 0; i < N.count; i++) s.add(t.fromBufferAttribute(N, i)); const e = ['x', 'y', 'z'].sort((a, b) => Math.abs(s[b]) - Math.abs(s[a]))[0], no = [0, 0, 0], k = 'xyz'.indexOf(e); no[k] = Math.sign(s[e]); g.geo.computeBoundingBox(); const b = g.geo.boundingBox; this.planos.push({ id: g.m, tipo: 'espejo', n: V(...no), d: no[k] * (no[k] > 0 ? b.max : b.min)[e], lo: b.min.toArray(), hi: b.max.toArray(), malla: o, pieza: o.userData.a }); }
    for (const [x, z0, z1, y0, y1] of J.ventanales || []) this.planos.push({ id: 'ventana' + z0, tipo: 'ventana', n: V(1, 0, 0), d: x, lo: [x - .01, y0, z0], hi: [x + .01, y1, z1] });
    this.ranuras = [1, 2].map(i => ({ i, rt: null, v: new THREE.PerspectiveCamera(), vF: new THREE.PerspectiveCamera(), T: U[`uPl${i}T`], M: U[`uPl${i}M`].value, V: U[`uPl${i}V`].value })); this.suelo = { rt: null, v: new THREE.PerspectiveCamera(), vF: new THREE.PerspectiveCamera(), T: U.uPl0T, M: U.uPl0M.value }; for (const r of [...this.ranuras, this.suelo]) r.T.value = VACIO;
    this.toma = null; this.juegos = new Map(); this.abierto = false; this.sucio = { luz: true, sol: true, lamp: true, sombra: true }; this.n = 0; this.nE = 0; this.esc = 1; this.t = 0; this.centro = [0, 0]; this.desp = 0; this.solDir = V(-1, .5, 0); this.solE = V(0, 0, 0); this.solArriba = false; this.todo = false; this.reflejaVentana = 0; this.verPiso = true; this.PV = new THREE.Matrix4();
    lienzo.addEventListener('webglcontextlost', e => { e.preventDefault(); this.perdido = true; this.alPerder?.(); });
  }

  // --------------------------------------------------------------- qué piezas hay que dibujar
  // Una malla que dibuja solo los tramos elegidos de su geometría, todos en una sola orden
  porPiezas(o, a, b) { const n = Math.max(1, b - a); Object.assign(o, { isBatchedMesh: true, _multiDrawInstances: null, _multiDrawCount: 0, _multiDrawStarts: new Int32Array(n), _multiDrawCounts: new Int32Array(n), _matricesTexture: null, _indirectTexture: null, _colorsTexture: null, colorTexture: null, matrixAutoUpdate: false, frustumCulled: false }); o.userData.a = a; o.userData.b = b; o.userData.si = true; o.userData.by = o.geometry.index.array.BYTES_PER_ELEMENT; return o; }
  creaCajas() {
    const J = this.J, n = J.piezas.length, L = this.lo = new Float32Array(n * 3), H = this.hi = new Float32Array(n * 3), m = new THREE.Matrix4(), v = V(0, 0, 0), T = J.nodos.map(q => [0, .25, .5, .75, 1].map(t => posa(q, t, new THREE.Matrix4()))); this.i0 = new Int32Array(n); this.ni = new Int32Array(n);
    J.piezas.forEach(([, i0, nt, k, , , ...b], i) => { this.i0[i] = i0 * 3; this.ni[i] = nt * 3; if (!k) { for (let c = 0; c < 3; c++) { L[i * 3 + c] = b[c] - .002; H[i * 3 + c] = b[c + 3] + .002; } return; } for (let c = 0; c < 3; c++) { L[i * 3 + c] = 1e9; H[i * 3 + c] = -1e9; } for (const M of T[k - 1]) for (let q = 0; q < 8; q++) { v.set(b[q & 1 ? 3 : 0], b[q & 2 ? 4 : 1], b[q & 4 ? 5 : 2]).applyMatrix4(M); for (let c = 0; c < 3; c++) { const x = v.getComponent(c); L[i * 3 + c] = Math.min(L[i * 3 + c], x - .03); H[i * 3 + c] = Math.max(H[i * 3 + c], x + .03); } } });
    this.guarda = new Array(n).fill(null); for (const k in J.guardadas) this.guarda[+k] = J.guardadas[k]; this.apertura = new Float32Array(J.nodos.length); this.reposo = new Float32Array(J.nodos.length); J.nodos.forEach((q, i) => { this.apertura[i] = this.reposo[i] = q.ini || 0; });
    this.memoria = new Map(); const c = J.celdas; c.rb = c.n + 7 >> 3; const F = new Map(); J.piezas.forEach((p, i) => { if (p[4]) { const q = F.get(p[4]) || F.set(p[4], [[], []]).get(p[4]); q[0].push(i); if (Math.max(p[9] - p[6], p[10] - p[7], p[11] - p[8]) < .12) q[1].push(i); } }); this.chicas = [...F.values()].filter(q => q[1].length && q[0].length > 1); for (const [T, F] of this.chicas) { const u = new Set(); for (const p of T) for (const q of this.guarda[p] || []) u.add(q); for (const p of F) if (this.guarda[p]) this.guarda[p] = [...u]; }
  }
  // Piezas que se alcanzan a ver desde un punto (según la celda de 60 cm donde cae y sus vecinas). null = fuera del apartamento
  // Lo muy pequeño se pierde en ese cálculo: se muestra siempre que se vea algo de su mismo objeto
  desde(x, z) {
    const c = this.J.celdas, i = Math.floor((x - c.x0) / c.lado), j = Math.floor((z - c.z0) / c.lado); if (i < 0 || j < 0 || i >= c.w || j >= c.h) return null; const k = j * c.w + i; let r = this.memoria.get(k); if (r !== undefined) return r;
    const L = []; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const u = i + a, w = j + b; if (u < 0 || w < 0 || u >= c.w || w >= c.h) continue; const q = c.I[w * c.w + u]; if (q) L.push(q - 1); }
    if (!L.length) r = null; else { const n = this.J.piezas.length + 1; r = new Uint8Array(n); for (let p = 0; p < n; p++) for (const q of L) if (c.B[p * c.rb + (q >> 3)] & 128 >> (q & 7)) { r[p] = 1; break; } for (const [T, F] of this.chicas) if (T.some(p => r[p])) for (const p of F) r[p] = 1; } if (this.memoria.size > 120) this.memoria.clear(); this.memoria.set(k, r); return r;
  }
  recorta(PV, ver, x0 = -1, y0 = -1, x1 = 1, y1 = 1) {
    const e = PV.elements, F = this._F ||= new Float64Array(24), L = this.lo, H = this.hi, Y = U.uCorte.value, A = this.apertura, A0 = this.reposo, todo = !ver;
    const pl = (i, a, b, s) => { for (let c = 0; c < 4; c++) F[i * 4 + c] = s * (e[c * 4 + a] - b * e[c * 4 + 3]); }; pl(0, 0, x0, 1); pl(1, 0, x1, -1); pl(2, 1, y0, 1); pl(3, 1, y1, -1); pl(4, 2, -1, 1); pl(5, 2, 1, -1); let tri = 0;
    for (const o of this.mallas) {
      let k = 0; const u = o.userData, S = o._multiDrawStarts, N = o._multiDrawCounts; if (u.si) { let fin = -1; bucle: for (let i = u.a, b = u.b; i < b; i++) {
        if (!todo) { if (!ver[i]) continue; const g = this.guarda[i]; if (g) { let ab = false; for (const q of g) if (q >= 0 && Math.abs(A[q] - A0[q]) > .002) { ab = true; break; } if (!ab) continue; } } const q = i * 3; if (L[q + 1] > Y) continue;
        for (let p = 0; p < 24; p += 4) if (F[p] * (F[p] > 0 ? H[q] : L[q]) + F[p + 1] * (F[p + 1] > 0 ? H[q + 1] : L[q + 1]) + F[p + 2] * (F[p + 2] > 0 ? H[q + 2] : L[q + 2]) + F[p + 3] < 0) continue bucle;
        const a = this.i0[i], n = this.ni[i]; tri += n; if (a === fin) N[k - 1] += n; else { S[k] = a * u.by; N[k++] = n; } fin = a + n; } }
      o._multiDrawCount = k; o.visible = k > 0;
    } this.triangulos = tri / 3; return tri;
  }
  // desde dónde se mira: dentro del apartamento se usa lo que se alcanza a ver; en la maqueta, todo
  vista(p) { return this.todo || p.y > 2.35 || p.y < 0 || U.uCorte.value < 2.5 ? null : this.desde(p.x, p.z); }

  // --------------------------------------------------------------- luz calculada
  async cargaLuz(cg) {
    const T = {}, gl = this.R, nl = Math.ceil(this.J.grupos_luz.length / 3), uno = async (n, r) => { const im = await cg.imagen(r); const t = texLuz(im); gl.initTexture(t); im.close?.(); T[n] = t; }, L = [...Array(nl).keys()].map(i => 'lamparas' + i);
    const E = cg.json('luz/escalas.json').then(async j => { const b = await infla(b64(j.datos)); this.escalas(j.tablas, b, nl); });
    await Promise.all([E, ...['cielo_ref', 'cielo0', 'cielo1', 'cielo2', 'abierto', 'lamparas_ref', ...L, 'sol_ref', 'sol0', 'sol1', 'sol2', 'sol3'].map(n => uno(n, `luz/${n}.jpg`))]);
    const m = this.pMez.uniforms; m.uC0.value = T.cielo0; m.uC1.value = T.cielo1; m.uC2.value = T.cielo2; m.uAb.value = T.abierto; m.uLR.value = T.lamparas_ref; m.uR.value = T.cielo_ref; for (let i = 0; i < 4; i++) this.pSol.uniforms['uT' + i].value = T['sol' + i]; this.pSol.uniforms.uR.value = T.sol_ref; this.lampT = L.map(n => T[n]);
  }
  escalas(t, b, nl) {
    const dt = (d, w, f) => { const x = new THREE.DataTexture(d, w, w, f, THREE.UnsignedByteType); x.unpackAlignment = 1; x.needsUpdate = true; return x; }, l = n => enteros(b, t[n], Uint8Array), junta = (c, n) => { const w = Math.sqrt(c[0].length), a = new Uint8Array(w * w * 4); for (let i = 0; i < w * w; i++) for (let k = 0; k < n; k++) a[i * 4 + k] = c[k][i]; return dt(a, w, THREE.RGBAFormat); };
    const m = this.pMez.uniforms, uno = n => { const q = l(n); return dt(q, Math.sqrt(q.length), THREE.RedFormat); }; m.uE.value = junta([l('cielo0'), l('cielo1'), l('cielo2')], 3); m.uEA.value = uno('abierto'); m.uRE.value = uno('cielo_ref'); m.uLRE.value = uno('lamparas_ref'); this.pSol.uniforms.uRE.value = uno('sol_ref');
    this.lampE = [...Array(nl).keys()].map(h => { const q = l('lamparas' + h), w = Math.sqrt(q.length / 3), a = new Uint8Array(w * w * 4); for (let i = 0; i < w * w; i++) for (let k = 0; k < 3; k++) a[i * 4 + k] = q[i * 3 + k]; return dt(a, w, THREE.RGBAFormat); });
    const s = new Uint8Array(1024 * 1024); for (let h = 0; h < 4; h++) { const q = l('sol' + h); for (let y = 0; y < 512; y++) s.set(q.subarray(y * 512, y * 512 + 512), ((h >> 1) * 512 + y) * 1024 + (h & 1) * 512); } this.pSol.uniforms.uE.value = dt(s, 1024, THREE.RedFormat);
  }
  async cargaTexturas(cg) {
    const Mt = this.J.materiales, col = new Set(), nor = new Set(); for (const k in Mt) { if (Mt[k].tex) col.add(Mt[k].tex); if (Mt[k].nor && !this.cal.ligero) nor.add(Mt[k].nor); } this.nitido = new Set(Object.values(Mt).filter(m => m.unico && m.tex).map(m => m.tex));
    const inv = n => this.nitido.has(n) && n.startsWith('arte'), uno = async (n, c) => { let im = await cg.imagen(`tex/${n}.jpg`, inv(n)); if (this.cal.tex > 1 && im.width > 600) { const z = await createImageBitmap(im, { resizeWidth: im.width / this.cal.tex, resizeHeight: im.height / this.cal.tex, resizeQuality: 'high', colorSpaceConversion: 'none' }); im.close?.(); im = z; } const t = texColor(im, c, Math.min(this.cal.aniso, this.R.capabilities.getMaxAnisotropy()), !this.nitido.has(n)); this.R.initTexture(t); im.close?.(); (this.mat.tex[n] ||= { value: null }).value = t; };
    await Promise.all([...[...col].map(n => uno(n, true)), ...[...nor].map(n => uno(n, false))]);
  }

  // Fija la iluminación. zonas: radiancia de 3 franjas de cielo; domo: radiancia media (vista sin techo)
  ilumina({ zonas, domo, sol, dir, az, el, lamparas, emision }, rapido = false) {
    const m = this.pMez.uniforms, P = Math.PI, ab = this.abierto, S = this.sucio, pon = (u, v) => { if (Math.abs(u.x - v[0]) + Math.abs(u.y - v[1]) + Math.abs(u.z - v[2]) > 1e-6 * (1 + Math.abs(v[1]))) { u.set(...v); return true; } return false; };
    let luz = false; [m.uZ0, m.uZ1, m.uZ2].forEach((u, i) => { luz = pon(u.value, ab ? [0, 0, 0] : zonas[i].map(v => v * P)) || luz; }); luz = pon(m.uZA.value, ab ? domo.map(v => v * P) : [0, 0, 0]) || luz;
    const cambiaSol = pon(this.solE, sol) | pon(this.solDir, dir); this.solDir.normalize(); U.uSolE.value.copy(this.solE); U.uSolDir.value.copy(this.solDir); this.solArriba = el > -.3 && Math.max(...sol) > .004; U.uSombraP.value.w = this.solArriba ? 1 : 0;
    // rebote del sol: mezcla de las cuatro posiciones calculadas más cercanas
    const w = pesosSol(this.J.AZ, this.J.EL, az, el), q = this.pSol.uniforms; q.uI.value.set(...w.k); q.uP.value.set(...w.p).multiplyScalar(this.solArriba ? (ab ? .35 : 1) : 0); q.uS.value.copy(this.solE);
    const L = this.uL ||= lamparas.map(() => V(0, 0, 0)); let cl = false; lamparas.forEach((l, k) => { cl = pon(L[k], l) || cl; }); if (cl) S.lamp = true; if (cambiaSol) S.sol = S.sombra = true; if (luz || cl || cambiaSol) S.luz = true;
    for (const k in emision) if (this.mat.emision[k]) this.mat.emision[k].value.set(...emision[k]); this.rapido = rapido; if (!rapido && this.enRapido) S.luz = true;
    if (S.luz || S.sol) { for (const s of this.sondaS) s.sucia = true; } this.n = 0;
  }
  corre(p, rt, limpia = false) { this.tri.material = p; this.R.setRenderTarget(rt); if (limpia) this.R.clear(); this.R.render(this.esP, this.camP); }
  mezcla() {
    const S = this.sucio;
    if (S.lamp) { const u = this.pLamp.uniforms; this.R.setRenderTarget(this.rtLamp); this.R.clear(); this.lampT.forEach((t, h) => { let si = false; for (let c = 0; c < 3; c++) { const l = this.uL[h * 3 + c]; u.uL.value[c].set(l?.x || 0, l?.y || 0, l?.z || 0); if (l && l.x + l.y + l.z > 1e-6) si = true; } if (!si) return; u.uT.value = t; u.uE.value = this.lampE[h]; this.corre(this.pLamp, this.rtLamp); }); S.lamp = false; S.luz = true; }
    if (S.sol) { this.corre(this.pSol, this.rtSol); S.sol = false; S.luz = true; }
    if (S.luz) { const r = this.rapido ? this.rtLuzR : this.rtLuz; this.pMez.uniforms.uF.value = r.width < 3000 ? this.rapido ? 1.2 : 2 : 1; this.corre(this.pMez, r); U.uLuz.value = r.texture; S.luz = false; this.enRapido = this.rapido && r !== this.rtLuz; }
  }
  // ver: se dibuja el techo. cubierto: el techo tapa la luz (falso = luz de cielo abierto, como en la imagen original)
  techo(ver, cubierto = ver) {
    for (const m of [...this.techos, ...this.corredor]) m.userData.si = ver; U.uMaq.value = ver ? 0 : 1; this.n = 0; if (cubierto === !this.abierto) return;
    this.abierto = !cubierto; for (const m of this.techosS) m.visible = cubierto; this.sucio.sombra = this.sucio.luz = true; for (const s of this.sondaS) s.sucia = true;
  }

  // --------------------------------------------------------------- sombra del sol
  // Ajusta una cámara paralela a la caja lo..hi vista desde el sol
  orto(c, dir, lo, hi, lejos, jx = 0, jy = 0) {
    const d = this._d ||= V(0, 0, 0), u = this._u ||= V(0, 0, 0), v = this._v ||= V(0, 0, 0), q = this._q ||= V(0, 0, 0), m = [0, 1, 2].map(i => (lo[i] + hi[i]) / 2), a = [1e9, 1e9, 1e9], b = [-1e9, -1e9, -1e9];
    d.copy(dir); u.set(d.z, 0, -d.x).normalize(); v.crossVectors(d, u); d.addScaledVector(u, jx).addScaledVector(v, jy).normalize();
    c.position.set(...m).addScaledVector(d, lejos); c.up.set(0, 1, 0); if (Math.abs(d.y) > .995) c.up.set(0, 0, -1); c.lookAt(...m); c.updateMatrixWorld(); const M = c.matrixWorldInverse.copy(c.matrixWorld).invert();
    for (let i = 0; i < 8; i++) { q.set(i & 1 ? hi[0] : lo[0], i & 2 ? hi[1] : lo[1], i & 4 ? hi[2] : lo[2]).applyMatrix4(M); a[0] = Math.min(a[0], q.x); b[0] = Math.max(b[0], q.x); a[1] = Math.min(a[1], q.y); b[1] = Math.max(b[1], q.y); a[2] = Math.min(a[2], q.z); b[2] = Math.max(b[2], q.z); }
    c.left = a[0]; c.right = b[0]; c.bottom = a[1]; c.top = b[1]; c.near = -b[2] - .1; c.far = -a[2] + .1; c.updateProjectionMatrix();
  }
  sombra(jx = 0, jy = 0) {
    if (!this.solArriba) return; const c = this.camS; this.orto(c, this.solDir, CAJA_LO, CAJA_HI, 34, jx, jy);
    U.uSombraM.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); this.R.setRenderTarget(this.rtS); this.R.clear(); this.R.render(this.sombras, c);
  }
  // sombra de las mascotas, aparte: se mueven y no conviene rehacer la de toda la casa
  sombraMascotas() {
    const m = this.masc, s = this.pJunta.uniforms.uSolP.value; if (!m.n || !this.solArriba) { s.x = 0; return; } const c = this.camMa, b = m.caja; this.orto(c, this.solDir, b.min.toArray(), b.max.toArray(), 12); c.near -= 6; c.far += 14; c.updateProjectionMatrix();
    this.pJunta.uniforms.uSombraMaM.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); this.R.setRenderTarget(this.rtMa); this.R.clear(); this.R.render(this.vivoS, c); const e = this.solE; s.set((.2126 * e.x + .7152 * e.y + .0722 * e.z) * U.uZonas.value.z, this.ambiente || .1, 1 / this.rtMa.width, 0);
  }

  // --------------------------------------------------------------- reflejos
  // Una cara del cubo de reflejos de un cuarto
  cara(i, f) {
    const p = this.J.sondas_geo[i][0], k = U.uSondaK.value, Z = U.uZonas.value, zx = Z.x; U.uSondaK.value = 0; if (this.J.sondas[i] === 'balcon') Z.x = Z.y;   // afuera, el interior se ve tan oscuro como es
    for (const c of [this.camC, this.camCF]) { c.position.set(...p); c.updateMatrixWorld(true); } this.sinPlanos();
    this.R.setRenderTarget(this.cubo, f); const c = this.camC.children[f]; this.PV.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); this.recorta(this.PV, this.todo ? null : this.desde(p[0], p[2])); const e = this.exterior && !this.exterior.fuera && U.uArcilla.value < .5 ? this.exterior.uEst.value : null, g = e && [e.x, e.y, e.z]; e?.multiplyScalar(.12);   // en la maqueta el piso no refleja el fondo blanco, sino algo como el cielo
    this.pinta(c, this.camCF.children[f], { previa: false }); if (g) e.set(...g); U.uSondaK.value = k; Z.x = zx;
  }
  filtra(i) { const R = this.R, s = this.sondaS[i], ac = R.autoClear; R.setRenderTarget(null); R.autoClear = true; s.rt = this.pmrem.fromCubemap(this.cubo.texture, s.rt); R.autoClear = ac; this.mat.sondas[i].uSonda.value = s.rt.texture; this.n = 0; }
  sinPlanos() { for (const r of this.ranuras) { r.T.value = VACIO; r.V.w = 1e6; } U.uPl0T.value = VACIO; U.uPl0K.value.x = 0; }
  // Cámara vista en un espejo de normal n (n·p = d); recorta lo que queda detrás del plano
  volteada(cam, n, d, v, oblicuo = true) {
    const p = cam.position, k = 2 * (n.dot(p) - d), dir = this._dd ||= V(0, 0, 0), up = this._uu ||= V(0, 0, 0); cam.getWorldDirection(dir); up.set(0, 1, 0).applyQuaternion(cam.quaternion);
    v.position.copy(p).addScaledVector(n, -k); dir.addScaledVector(n, -2 * n.dot(dir)); up.addScaledVector(n, -2 * n.dot(up)); v.up.copy(up); v.lookAt(v.position.x + dir.x, v.position.y + dir.y, v.position.z + dir.z); v.near = cam.near; v.far = cam.far; v.updateMatrixWorld(); v.projectionMatrix.copy(cam.projectionMatrix); const P = v.projectionMatrix.elements; P[8] *= -1;
    if (oblicuo) { const pl = this._pl ||= new THREE.Plane(); pl.normal.copy(n); pl.constant = -d; pl.applyMatrix4(v.matrixWorldInverse); const c = new THREE.Vector4(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant), t = new THREE.Vector4((Math.sign(c.x) + P[8]) / P[0], (Math.sign(c.y) + P[9]) / P[5], -1, (1 + P[10]) / P[14]); c.multiplyScalar(2 / c.dot(t)); P[2] = c.x; P[6] = c.y; P[10] = c.z + 1; P[14] = c.w; }
    v.projectionMatrixInverse.copy(v.projectionMatrix).invert(); return v;
  }
  aTextura(M, v) { return M.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(v.projectionMatrix).multiply(v.matrixWorldInverse); }
  // Dibuja lo que se ve reflejado en el piso y en hasta dos planos (espejos o ventanal)
  reflejos(cam, camF, n) {
    const C = this.cal, ver = this.vista(cam.position), PV = this._pv ||= new THREE.Matrix4(), p = cam.position, k = U.uPl0K.value; this.sinPlanos(); if (!ver) { this.enUso = []; return; }
    PV.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); const L = [], q = this._q4 ||= new THREE.Vector4();
    for (const pl of this.planos) {
      if (pl.tipo === 'espejo' ? !ver[pl.pieza] : !(this.reflejaVentana > .01) || !C.ventana) continue; const h = pl.n.dot(p) - pl.d; if (h < .03 || h > 11) continue; let x0 = 9, x1 = -9, y0 = 9, y1 = -9, cerca = false;
      for (let i = 0; i < 8; i++) { q.set(i & 1 ? pl.hi[0] : pl.lo[0], i & 2 ? pl.hi[1] : pl.lo[1], i & 4 ? pl.hi[2] : pl.lo[2], 1).applyMatrix4(PV); if (q.w < .05) { cerca = true; continue; } x0 = Math.min(x0, q.x / q.w); x1 = Math.max(x1, q.x / q.w); y0 = Math.min(y0, q.y / q.w); y1 = Math.max(y1, q.y / q.w); }
      if (cerca) { x0 = Math.min(x0, x0 > 0 ? x0 : -1); if (x0 > x1) continue; x0 = -1; x1 = 1; y0 = -1; y1 = 1; } x0 = Math.max(-1, x0); x1 = Math.min(1, x1); y0 = Math.max(-1, y0); y1 = Math.min(1, y1); if (x1 - x0 < .01 || y1 - y0 < .01) continue; L.push({ pl, x0, x1, y0, y1, a: (x1 - x0) * (y1 - y0) * (pl.tipo === 'espejo' ? 4 : 1) });
    }
    L.sort((a, b) => b.a - a.a); this.enUso = L.slice(0, 2);
    U.uAlfaD.value = 1;
    this.enUso.forEach(({ pl, x0, x1, y0, y1 }, i) => {
      const r = this.ranuras[i], es = pl.tipo === 'espejo', s = es ? C.espejo : C.ventana, w = Math.max(2, Math.round(this.w * s)), h = Math.max(2, Math.round(this.h * s)), ms = es && C.ms ? C.ms : 0; if (!r.rt || r.rt.samples !== ms) { r.rt?.dispose(); r.rt = this.f(w, h, { depthBuffer: true, samples: ms, resolveDepthBuffer: false }); } else if (r.rt.width !== w || r.rt.height !== h) r.rt.setSize(w, h);
      this.volteada(cam, pl.n, pl.d, r.v); this.volteada(camF, pl.n, pl.d, r.vF, false); const X = Math.max(0, Math.floor((1 - x1) / 2 * w) - 2), Y = Math.max(0, Math.floor((y0 + 1) / 2 * h) - 2); r.rt.scissor.set(X, Y, Math.min(w, Math.ceil((1 - x0) / 2 * w) + 2) - X, Math.min(h, Math.ceil((y1 + 1) / 2 * h) + 2) - Y); r.rt.scissorTest = true;
      const c = V((pl.lo[0] + pl.hi[0]) / 2, 0, (pl.lo[2] + pl.hi[2]) / 2).addScaledVector(pl.n, .45), a = this.desde(c.x, c.z); let u = ver; if (a && es) { u = this._un ||= new Uint8Array(ver.length); for (let i = 0; i < u.length; i++) u[i] = ver[i] | a[i]; }
      PV.multiplyMatrices(r.v.projectionMatrix, r.v.matrixWorldInverse); this.recorta(PV, u, -x1 - .01, y0 - .01, -x0 + .01, y1 + .01); if (pl.malla) pl.malla.visible = false; this.R.setRenderTarget(r.rt); this.pinta(r.v, es && u[u.length - 1] ? r.vF : null, { rt: r.rt, vidrios: es }); r.listo = true; this.aTextura(r.M, r.v);
    });
    const s = this.suelo; if (C.piso && this.verPiso && p.y > .12) {
      const w = Math.max(2, Math.round(this.w * C.piso)), h = Math.max(2, Math.round(this.h * C.piso)); if (!s.rt) s.rt = this.f(w, h, { depthBuffer: true, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); else if (s.rt.width !== w || s.rt.height !== h) s.rt.setSize(w, h);
      const N = this._N ||= V(0, 1, 0); this.volteada(cam, N, .003, s.v); this.volteada(camF, N, .003, s.vF, false); PV.multiplyMatrices(s.v.projectionMatrix, s.v.matrixWorldInverse); this.recorta(PV, ver); this.R.setRenderTarget(s.rt); this.pinta(s.v, ver[ver.length - 1] ? s.vF : null, { vidrios: false }); this.aTextura(s.M, s.v);
      k.set(1, 0, h / 2 * cam.projectionMatrix.elements[5], n > 0 || this.n > 0 ? 1 : 0); U.uPl0T.value = s.rt.texture;
    }
    U.uAlfaD.value = 0; this.enUso.forEach(({ pl }, i) => { const r = this.ranuras[i]; r.T.value = r.rt.texture; r.V.set(pl.n.x, pl.n.y, pl.n.z, pl.d); });
  }

  // --------------------------------------------------------------- tamaño e imagen final
  medidas(w, h) {
    this.cw = w; this.ch = h; const C = this.cal; let d = Math.min(window.devicePixelRatio || 1, C.dpr); d = Math.min(d, Math.sqrt(C.px / Math.max(1, w * h))); const W = Math.max(2, Math.round(w * d)), H = Math.max(2, Math.round(h * d)); this.dpr = d;
    if (W !== this.W || H !== this.H) { this.W = W; this.H = H; this.R.setPixelRatio(1); this.R.setSize(W, H, false); this.juegos.forEach(j => j.libera()); this.juegos.clear(); this.w = 0; } this.blancos();
  }
  // Guarda dos tamaños de imagen, el de reposo y el de movimiento, para no pedir memoria cada vez que alguien empieza a moverse
  blancos() {
    const w = Math.max(2, Math.round(this.W * this.esc)), h = Math.max(2, Math.round(this.H * this.esc)), C = this.cal, J = this.juegos, k = w + 'x' + h; if (w === this.w && h === this.h) return; this.w = w; this.h = h; let j = J.get(k);
    if (!j) {
      for (const [q, v] of J) if (q !== this.entero) { v.libera(); J.delete(q); }
      // M: todas las capas se dibujan aquí con bordes suaves · A: apartamento · E: ciudad · C: todo junto
      j = { M: this.f(w, h, { depthBuffer: true, samples: C.ms, depthTexture: this.honda(w, h), resolveDepthBuffer: true }), A: this.f(w, h), E: this.f(w, h, this.liviano), C: this.f(w, h, this.liviano), bl: [] }; j.N = C.ms ? j.M : this.f(w, h, { depthBuffer: true }); if (this.esc === 1) this.entero = k;
      for (let i = 0, a = w >> 1, b = h >> 1; i < C.bloom && a > 4 && b > 4; i++, a >>= 1, b >>= 1) j.bl.push([this.f(a, b), this.f(a, b)]); j.libera = () => [j.M, j.N, j.A, j.E, j.C, ...j.bl.flat()].forEach(t => { t?.depthTexture?.dispose(); t?.dispose(); }); J.set(k, j);
    }
    this.j = j; this.bl = j.bl; this.n = this.nE = 0;
  }
  escala(s) { if (Math.abs(s - this.esc) > .01) { this.esc = s; this.blancos(); } }
  // Varias pasadas seguidas sobre un blanco con bordes suaves: solo la última lo resuelve
  pasadas(rt, L) { const R = this.R, ms = rt.samples; R.setRenderTarget(rt); if (ms) rt.samples = 0; L.forEach((f, i) => { if (i === L.length - 1) rt.samples = ms; f(); }); rt.samples = ms; }
  lleno(p) { this.tri.material = p; this.R.render(this.esP, this.camP); }
  // Interior y ciudad en un mismo blanco (reflejos y sondas): usan mitades distintas de la profundidad, así no hay que borrarla en medio
  pinta(cam, camF, { previa = false, rt = null, vidrios = true } = {}) {
    const R = this.R, gl = this.gl, L = [() => { R.clear(); gl.depthRange(0, .5); if (previa) this.previa(cam); else R.render(this.escena, cam); }]; if (previa) L.push(() => R.render(this.escena, cam)); L.push(() => R.render(this.teles, cam));
    if (camF) L.push(() => { gl.depthRange(.5, 1); R.render(this.fondo, camF); gl.depthRange(0, .5); }); if (vidrios) L.push(() => R.render(this.vidrios, cam)); if (rt) this.pasadas(rt, L); else L.forEach(f => f()); gl.depthRange(0, 1);
  }
  previa(cam) { this.escena.overrideMaterial = U.uCorte.value < 90 ? this.matPC : this.matP; this.R.render(this.escena, cam); this.escena.overrideMaterial = null; }
  // El apartamento solo. Primero la profundidad, para colorear cada punto una vez; de último, los vidrios
  interior(cam, n) {
    const R = this.R, M = this.j.M; this.PV.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); const ver = this.vista(cam.position); this.recorta(this.PV, ver); this.afuera = !ver || !!ver[ver.length - 1]; M.resolveDepthBuffer = !n;
    this.pasadas(M, [() => { R.clear(); this.previa(cam); }, () => R.render(this.escena, cam), () => R.render(this.vidrios, cam)]);
    if (!n) { this.kA = .30 * this.pFin.uniforms.uExpo.value; this.pJunta.uniforms.uInv.value.copy(this.PV).invert(); } const u = this.pGuarda; u.uniforms.uT.value = M.texture; u.uniforms.uK.value = this.kA; u.blendAlpha = 1 / (n + 1); this.corre(u, this.j.A);
  }
  // quieto: la cámara y la casa no se mueven. vivo: la ciudad, las mascotas o los televisores sí
  // ciudad: toca volver a dibujar la ciudad (si no, se usa la del cuadro anterior)
  dibuja(cam, camF, quieto, vivo, fuerza, ciudad = true) {
    const R = this.R, C = this.cal, j = this.j; R.info.reset(); this.mezcla(); this.exterior?.sombra?.(); if (!quieto) { this.n = 0; this.nE = 0; } const afina = !quieto || this.n < C.acum; if (!afina && !vivo && !fuerza) return false; const n = this.n;
    const mira = (jx, jy) => { const ox = this.centro[0] * this.w, oy = (this.centro[1] + this.desp) * this.h; for (const c of [cam, camF]) { if (jx || jy || ox || oy) c.setViewOffset(this.w, this.h, jx + ox, jy + oy, this.w, this.h); else if (c.view) c.clearViewOffset(); } };
    if (afina) {
      mira(n ? halton(n, 2) - .5 : 0, n ? halton(n, 3) - .5 : 0); U.uJit.value = n * .618;
      if (quieto ? this.sucio.sombra || (n && this.solArriba) : this.sucio.sombra && (this.tic = !this.tic)) { const r = n && n < C.acum - 1 ? Math.sqrt(halton(n, 5)) * .0052 : 0, a = n * 2.39996; this.sombra(r * Math.cos(a), r * Math.sin(a)); this.sucio.sombra = false; }   // en movimiento, la sombra se rehace un cuadro sí y otro no
      this.reflejos(cam, camF, n); if (n) U.uPl0K.value.w = 1; this.interior(cam, n); this.n = quieto ? n + 1 : 0;
    }
    const s = this.pJunta.uniforms, si = s.uSi.value; si.x = 0;
    if (this.afuera && !this.sinCiudad && !ciudad && !fuerza && quieto && this.nE > 1) { s.uEx.value = j.E.texture; si.x = 1; }
    else if (this.afuera && !this.sinCiudad) {   // la ciudad, solo donde el apartamento no la tapa
      const e = this.nE; mira(0, 0); this.exterior?.antes?.(camF); mira(quieto ? halton(e % 16 + 1, 2) - .5 : 0, quieto ? halton(e % 16 + 1, 3) - .5 : 0); const N = j.N; N.resolveDepthBuffer = false; this.pTapa.uniforms.uT.value = j.A.texture; this.pasadas(N, [() => this.lleno(this.pTapa), () => R.render(this.fondo, camF)]);
      const c = this.pCopia; c.uniforms.uT.value = N.texture; c.blendAlpha = quieto ? Math.max(this.mezclaE || .14, 1 / (e + 1)) : 1; this.corre(c, j.E); this.nE = quieto ? e + 1 : 0; s.uEx.value = j.E.texture; si.x = 1;
    }
    mira(0, 0); const viv = this.vivo.children.some(o => o.visible) || this.teles.children.some(o => o.visible) || this.encima.children.some(o => o.visible && (!o.isGroup || o.children.length)); si.y = viv ? 1 : 0; si.z = this.masc.n; this.sombraMascotas();
    if (viv) { const N = j.N; N.resolveDepthBuffer = false; this.pHondo.uniforms.uT.value = j.M.depthTexture; this.pasadas(N, [() => { this.lleno(this.pHondo); }, () => R.render(this.vivo, cam), () => R.render(this.teles, cam), () => R.render(this.encima, cam)]); s.uL.value = N.texture; }
    s.uA.value = j.A.texture; s.uD.value = j.M.depthTexture; si.w = this.kA; s.uPx.value.set(1 / this.w, 1 / this.h); this.corre(this.pJunta, j.C); this.revela(); for (const c of [cam, camF]) if (c.view) c.clearViewOffset(); return true;
  }
  revela() {
    const B = this.bl, L = B.length; let b = this.j.C.texture;
    for (let i = 0; i < L; i++) { this.pBaja.uniforms.uT.value = b; this.pBaja.uniforms.uPx.value.set(1 / (i ? B[i - 1][0].width : this.w), 1 / (i ? B[i - 1][0].height : this.h)); this.pBaja.uniforms.uPrim.value = i ? 0 : 1; this.corre(this.pBaja, B[i][0]); b = B[i][0].texture; }
    let s = B[L - 1][0].texture; for (let i = L - 2; i >= 0; i--) { const u = this.pSube.uniforms; u.uT.value = s; u.uB.value = B[i][0].texture; u.uPx.value.set(1 / B[i + 1][0].width, 1 / B[i + 1][0].height); u.uK.value = .62; this.corre(this.pSube, B[i][1]); s = B[i][1].texture; }
    this.pFin.uniforms.uT.value = this.j.C.texture; this.pFin.uniforms.uB.value = s; this.corre(this.pFin, null);
  }
  // Brillo medio (logarítmico, más peso al centro) del último nivel de brillo; llega con un cuadro de retraso
  mide(cb) {
    const r = this.bl[this.bl.length - 1]?.[0]; if (!r || this.midiendo) return; const w = r.width, h = r.height, b = new Uint16Array(w * h * 4); this.midiendo = true;
    this.R.readRenderTargetPixelsAsync(r, 0, 0, w, h, b).then(() => {
      let s = 0, t = 0; const f = THREE.DataUtils.fromHalfFloat; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4, l = .2126 * f(b[i]) + .7152 * f(b[i + 1]) + .0722 * f(b[i + 2]), u = (x + .5) / w - .5, v = (y + .5) / h - .5, p = Math.exp(-(u * u * 5 + v * v * 6)); if (!(l >= 0)) continue; s += Math.log(l / Math.max(.2, 1 - l * .25) + 1e-6) * p; t += p; }
      this.midiendo = false; cb(Math.exp(s / t));
    }).catch(() => { this.midiendo = false; });
  }
  // Renueva los reflejos de un cuarto, primero el actual. «caras» reparte el trabajo en varios cuadros para que no se sienta
  atiendeSondas(actual, caras = 6, solo = false) {
    let c = this.toma; const S = this.sondaS; if (c && c.i !== actual && S[actual]?.sucia) { S[c.i].sucia = true; c = null; } if (!c) { const z = S.length - 1, t = S[z].sucia, i = S[actual]?.sucia && !(t && this.ultS === actual) ? actual : solo ? -1 : t ? z : S.findIndex(s => s.sucia); if (i < 0) return false; S[i].sucia = false; this.ultS = i; c = this.toma = { i, f: 0 }; }   // la terraza (la última) se turna con el cuarto actual: se ve desde casi todas partes
    this.exterior?.sombra?.(); this.mezcla(); if (this.sucio.sombra) { this.sombra(); this.sucio.sombra = false; }
    for (let k = 0; k < caras && c.f < 6; k++) this.cara(c.i, c.f++); if (c.f >= 6) { this.filtra(c.i); this.toma = null; } return true;
  }
  // Prepara todos los sombreadores antes de mostrar nada, sin congelar la pestaña
  async prepara(cam, camF) {
    const pases = new THREE.Scene(), previa = new THREE.Scene(), g = this.mallas[0].geometry; for (const p of [this.pLamp, this.pSol, this.pMez, this.pBaja, this.pSube, this.pFin, this.pGuarda, this.pCopia, this.pTapa, this.pHondo, this.pJunta]) pases.add(new THREE.Mesh(this.tri.geometry, p)); for (const p of [this.matP, this.matPC]) previa.add(this.porPiezas(new THREE.Mesh(g, p), 0, 1)); for (const o of this.mallas) o.visible = true;
    await Promise.all([[pases, this.camP], [previa, cam], [this.escena, cam], [this.vidrios, cam], [this.encima, cam], [this.teles, cam], [this.vivo, cam], [this.vivoS, this.camMa], [this.fondo, camF], [this.sombras, this.camS], ...(this.exterior?.sombras ? [[this.exterior.sombras, this.exterior.camS]] : [])].map(([s, c]) => this.R.compileAsync(s, c)));
  }
  // Espera a que la tarjeta gráfica termine lo pendiente
  termina() { const gl = this.gl; this.R.setRenderTarget(null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, this.un ||= new Uint8Array(4)); }
}
