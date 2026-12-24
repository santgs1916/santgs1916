// Motor de imagen: luz calculada, sombra del sol, sondas de reflejo, espejo, brillo y acumulación en reposo.
import * as THREE from 'three';
import { U, Materiales, matSombra, matProfundidad, pase, F_LAMPARAS, F_SOL, F_MEZCLA, F_BAJA, F_SUBE, F_FINAL, F_PONE, F_SUMA, VACIO } from './sombreado.js';
import { pesosSol } from './cielo.js';
import { texLuz, texColor, enteros, b64, infla, hex } from './datos.js';

const V3 = THREE.Vector3, HF = THREE.HalfFloatType, V = (x, y, z) => new V3(x, y, z);
export const CALIDADES = {
  alta: { nombre: 'Alta', dpr: 2, px: 3.2e6, sombra: 4096, sonda: 256, tomas: 9, ms: 4, luz: 2048, bloom: 5, acum: 24, aniso: 8, tex: 1 },
  media: { nombre: 'Media', dpr: 1.75, px: 1.7e6, sombra: 2048, sonda: 128, tomas: 6, ms: 4, luz: 2048, bloom: 4, acum: 14, aniso: 4, tex: 1 },
  baja: { nombre: 'Ligera', dpr: 1.25, px: .75e6, sombra: 1024, sonda: 64, tomas: 4, ms: 0, luz: 1024, bloom: 3, acum: 8, aniso: 2, tex: 2, ligero: true },
};
const SONDAS = {   // punto de captura y caja del cuarto
  sala: { p: [1.95, 1.35, 2.95], a: [0, 0, 0], b: [6.22, 2.6, 5.36] }, cocina: { p: [4.95, 1.40, 1.95], a: [0, 0, 0], b: [6.22, 2.6, 4.24] },
  hab: { p: [.35, 1.40, 6.75], a: [-1.94, 0, 5.90], b: [1.84, 2.6, 9.10] }, bano: { p: [3.05, 1.40, 7.55], a: [2.64, 0, 6.58], b: [4.135, 2.6, 9.10] }, balcon: { p: [-1.6, 1.5, 2.85] },
};

export class Motor {
  constructor(lienzo, J, grupos, calidad) {
    this.J = J; this.grupos = grupos; this.cal = CALIDADES[calidad]; this.calidad = calidad; const C = this.cal;
    const R = this.R = new THREE.WebGLRenderer({ canvas: lienzo, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance' });
    R.outputColorSpace = THREE.LinearSRGBColorSpace; R.toneMapping = THREE.NoToneMapping; R.autoClear = false; R.info.autoReset = false; R.setClearColor(0, 1); R.sortObjects = true;
    const gl = this.gl = R.getContext(); this.flotante = !!gl.getExtension('EXT_color_buffer_float') || !!gl.getExtension('EXT_color_buffer_half_float');
    if (!this.flotante) throw new Error('sin-flotante');
    C.sombra = Math.min(C.sombra, R.capabilities.maxTextureSize); if (R.capabilities.maxSamples < C.ms) C.ms = R.capabilities.maxSamples;
    this.escena = new THREE.Scene(); this.vidrios = new THREE.Scene(); this.fondo = new THREE.Scene(); this.encima = new THREE.Scene(); this.sombras = new THREE.Scene();
        this.mat = new Materiales(J, C); this.techos = []; this.techosS = []; this.corredor = []; this.mallas = [];
    const ms = matSombra(); this.matP = matProfundidad(false); this.matPC = matProfundidad(true);
    // los muros suben 4 mm por detrás del techo: así no quedan rendijas de un píxel donde se juntan
    for (const g of grupos) if (g.z !== 'cielo' && g.z !== 'corredor') { const p = g.geo.attributes.position.array; for (let i = 1; i < p.length; i += 3) if (p[i] > 2.598 && p[i] < 2.602) p[i] += .004; }
    for (const g of grupos) {
      const m = this.mat.crea(g, hex); if (!m) { g.malla = null; continue; }
      const o = new THREE.Mesh(g.geo, m); g.malla = o; o.matrixAutoUpdate = false; o.userData.g = g; if (g.k) o.frustumCulled = false; if (m.transparent) o.renderOrder = 5;
      (m.transparent ? this.vidrios : this.escena).add(o); this.mallas.push(o); if (g.z === 'cielo') this.techos.push(o); if (g.z === 'corredor') this.corredor.push(o);
      if (!g.m.startsWith('vidrio') && g.z !== 'losa' && !g.m.startsWith('led_')) { const q = new THREE.Mesh(g.geo, ms); q.matrixAutoUpdate = false; q.frustumCulled = false; this.sombras.add(q); if (g.z === 'cielo') this.techosS.push(q); }
    }
    // losa de cubierta: solo da sombra
    { const f = new THREE.Shape(J.techo.map(p => new THREE.Vector2(p[0], p[1]))), e = new THREE.ExtrudeGeometry(f, { depth: .2, bevelEnabled: false }); e.applyMatrix4(new THREE.Matrix4().set(1, 0, 0, 0, 0, 0, 1, 2.605, 0, 1, 0, 0, 0, 0, 0, 1)); e.setAttribute('tinte', new THREE.Float32BufferAttribute(new Float32Array(e.attributes.position.count * 4), 4)); const q = new THREE.Mesh(e, ms); q.frustumCulled = false; this.sombras.add(q); this.techosS.push(q); }
    // partes móviles: una textura con sus matrices
    const n = J.nodos.length + 1; this.nodoD = new Float32Array(n * 16); this.nodoT = new THREE.DataTexture(this.nodoD, 4, n, THREE.RGBAFormat, THREE.FloatType); U.uNodos.value = this.nodoT;
    for (let i = 0; i < n; i++) new THREE.Matrix4().toArray(this.nodoD, i * 16); this.nodoT.needsUpdate = true;
    // sombra
    const d = new THREE.DepthTexture(C.sombra, C.sombra, THREE.UnsignedIntType); d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter;
    this.rtS = new THREE.WebGLRenderTarget(C.sombra, C.sombra, { format: THREE.RedFormat, type: THREE.UnsignedByteType, depthTexture: d, generateMipmaps: false }); U.uSombra.value = d;
    this.camS = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 60); U.uSombraP.value.set(1 / C.sombra, C.sombra > 3000 ? .007 : .012, C.sombra > 3000 ? .0005 : .0009, 0);
    // pases
    this.tri = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), null); this.tri.frustumCulled = false; this.esP = new THREE.Scene(); this.esP.add(this.tri); this.camP = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const f = (w, h, o = {}) => new THREE.WebGLRenderTarget(w, h, { type: HF, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, ...o }); this.f = f;
    this.rtLamp = f(1024, 1024); this.rtSol = f(512, 512); this.rtLuz = f(C.luz, C.luz, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.rtLuz.texture.anisotropy = 2; U.uLuz.value = this.rtLuz.texture;
    this.pLamp = pase(F_LAMPARAS, { uT: { value: VACIO }, uE: { value: null }, uR: { value: VACIO }, uRE: { value: null }, uL: { value: Array.from({ length: 9 }, () => V(0, 0, 0)) } });
    this.pSol = pase(F_SOL, { uT0: { value: VACIO }, uT1: { value: VACIO }, uT2: { value: VACIO }, uT3: { value: VACIO }, uE: { value: null }, uR: { value: VACIO }, uRE: { value: null }, uI: { value: new THREE.Vector4() }, uP: { value: new THREE.Vector4() }, uS: { value: V(0, 0, 0) } });
    this.pMez = pase(F_MEZCLA, { uC0: { value: VACIO }, uC1: { value: VACIO }, uC2: { value: VACIO }, uAb: { value: VACIO }, uE: { value: null }, uR: { value: VACIO }, uRE: { value: null }, uLamp: { value: this.rtLamp.texture }, uSolI: { value: this.rtSol.texture }, uZ0: { value: V(0, 0, 0) }, uZ1: { value: V(0, 0, 0) }, uZ2: { value: V(0, 0, 0) }, uZA: { value: V(0, 0, 0) }, uF: { value: 2048 / C.luz } });
    this.pBaja = pase(F_BAJA, { uT: { value: null }, uPx: { value: new THREE.Vector2() }, uPrim: { value: 0 } }); this.pSube = pase(F_SUBE, { uT: { value: null }, uB: { value: null }, uPx: { value: new THREE.Vector2() }, uK: { value: .5 } });
    this.pFin = pase(F_FINAL, { uT: { value: null }, uB: { value: null }, uGan: { value: V(1, 1, 1) }, uExpo: { value: 1 }, uBrillo: { value: .055 }, uSat: { value: 1.18 }, uCon: { value: 1.12 }, uVin: { value: .22 }, uPlano: { value: 0 } });
    this.pPone = pase(F_PONE, { uT: { value: null } }); this.pSuma = pase(F_SUMA, { uT: { value: null }, uA: { value: 1 } }, { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
    // sondas
    this.pmrem = new THREE.PMREMGenerator(R); this.cubo = new THREE.WebGLCubeRenderTarget(C.sonda, { type: HF, generateMipmaps: false }); this.camC = new THREE.CubeCamera(.04, 80, this.cubo); this.camCF = new THREE.CubeCamera(2, 30000, this.cubo);
    for (const c of [this.camC, this.camCF]) { c.coordinateSystem = R.coordinateSystem; c.updateCoordinateSystem(); }
    this.sondaS = J.sondas.map(() => ({ rt: null, sucia: true, t: 0 }));
    J.sondas.forEach((s, i) => { const q = SONDAS[s], u = this.mat.sondas[i]; if (q.a) { u.uCaja0.value.set(...q.a); u.uCaja1.value.set(...q.b); u.uCajaP.value.set(...q.p); u.uCajaSi.value = 1; } else { u.uCajaP.value.set(...q.p); u.uCajaSi.value = 2; } });
    this.toma = null; this.juegos = new Map(); this.abierto = false; this.sucio = { luz: true, sol: true, lamp: true, sombra: true }; this.n = 0; this.esc = 1; this.t = 0; this.centro = [0, 0]; this.desp = 0; this.jit = new THREE.Vector2(); this.solDir = V(-1, .5, 0); this.solE = V(0, 0, 0); this.solArriba = false;
    this.espejoM = this.mallas.find(m => m.userData.g.m === 'espejo');
    lienzo.addEventListener('webglcontextlost', e => { e.preventDefault(); this.perdido = true; this.alPerder?.(); });
  }

  // --------------------------------------------------------------- luz calculada
  async cargaLuz(cg) {
    const T = {}, gl = this.R, uno = async (n, r) => { const im = await cg.imagen(r); const t = texLuz(im); gl.initTexture(t); im.close?.(); T[n] = t; };
    const E = cg.json('luz/escalas.json').then(async j => { const b = await infla(b64(j.datos)); this.escalas(j.tablas, b); });
    await Promise.all([E, ...['cielo_ref', 'cielo0', 'cielo1', 'cielo2', 'abierto', 'lamparas_ref', 'lamparas', 'sol_ref', 'sol0', 'sol1', 'sol2', 'sol3'].map(n => uno(n, `luz/${n}.jpg`))]);
    const m = this.pMez.uniforms; m.uC0.value = T.cielo0; m.uC1.value = T.cielo1; m.uC2.value = T.cielo2; m.uAb.value = T.abierto; this.pLamp.uniforms.uT.value = T.lamparas; for (let i = 0; i < 4; i++) this.pSol.uniforms['uT' + i].value = T['sol' + i]; m.uR.value = T.cielo_ref; this.pLamp.uniforms.uR.value = T.lamparas_ref; this.pSol.uniforms.uR.value = T.sol_ref;
  }
  escalas(t, b) {
    const dt = (d, w, h, f) => { const x = new THREE.DataTexture(d, w, h, f, THREE.UnsignedByteType); x.unpackAlignment = 1; x.needsUpdate = true; return x; }, l = n => enteros(b, t[n], Uint8Array);
    const c = [l('cielo0'), l('cielo1'), l('cielo2'), l('abierto')], a = new Uint8Array(512 * 512 * 4); for (let i = 0; i < 262144; i++) for (let k = 0; k < 4; k++) a[i * 4 + k] = c[k][i];
    this.pMez.uniforms.uE.value = dt(a, 512, 512, THREE.RGBAFormat); this.pLamp.uniforms.uE.value = dt(l('lamparas'), 768, 768, THREE.RedFormat); this.pMez.uniforms.uRE.value = dt(l('cielo_ref'), 512, 512, THREE.RedFormat); this.pLamp.uniforms.uRE.value = dt(l('lamparas_ref'), 256, 256, THREE.RedFormat); this.pSol.uniforms.uRE.value = dt(l('sol_ref'), 128, 128, THREE.RedFormat);
    const s = new Uint8Array(1024 * 1024); for (let h = 0; h < 4; h++) { const q = l('sol' + h); for (let y = 0; y < 512; y++) s.set(q.subarray(y * 512, y * 512 + 512), ((h >> 1) * 512 + y) * 1024 + (h & 1) * 512); }
    this.pSol.uniforms.uE.value = dt(s, 1024, 1024, THREE.RedFormat);
  }
  async cargaTexturas(cg) {
    const Mt = this.J.materiales, col = new Set(), nor = new Set(); for (const k in Mt) { if (Mt[k].tex) col.add(Mt[k].tex); if (Mt[k].nor && !this.cal.ligero) nor.add(Mt[k].nor); }
    const inv = { arte1: 1, arte2: 1, arte3: 1, pantalla: 1 }, uno = async (n, c) => { let im = await cg.imagen(`tex/${n}.jpg`, !!inv[n]); if (this.cal.tex > 1 && im.width > 600) { const z = await createImageBitmap(im, { resizeWidth: im.width / this.cal.tex, resizeHeight: im.height / this.cal.tex, resizeQuality: 'high', colorSpaceConversion: 'none' }); im.close?.(); im = z; } const t = texColor(im, c, Math.min(this.cal.aniso, this.R.capabilities.getMaxAnisotropy()), !inv[n] && n !== 'revista'); this.R.initTexture(t); im.close?.(); (this.mat.tex[n] ||= { value: null }).value = t; };
    await Promise.all([...[...col].map(n => uno(n, true)), ...[...nor].map(n => uno(n, false))]);
  }

  // Fija la iluminación. z: radiancia de 3 franjas de cielo; domo: radiancia media (vista sin techo)
  ilumina({ zonas, domo, sol, dir, az, el, lamparas, emision }) {
    const m = this.pMez.uniforms, P = Math.PI, ab = this.abierto;
    [m.uZ0, m.uZ1, m.uZ2].forEach((u, i) => ab ? u.value.set(0, 0, 0) : u.value.set(...zonas[i].map(v => v * P))); ab ? m.uZA.value.set(...domo.map(v => v * P)) : m.uZA.value.set(0, 0, 0);
    this.solE.set(...sol); this.solDir.set(...dir).normalize(); U.uSolE.value.copy(this.solE); U.uSolDir.value.copy(this.solDir); this.solArriba = el > -.3 && sol[0] > .02; U.uSombraP.value.w = this.solArriba ? 1 : 0;
    // rebote del sol: mezcla de las cuatro posiciones calculadas más cercanas
    const w = pesosSol(this.J.AZ, this.J.EL, az, el), q = this.pSol.uniforms; q.uI.value.set(...w.k); q.uP.value.set(...w.p).multiplyScalar(this.solArriba ? (ab ? .35 : 1) : 0); q.uS.value.copy(this.solE);
    let cl = false; lamparas.forEach((l, k) => { const v = this.pLamp.uniforms.uL.value[k]; if (Math.abs(v.x - l[0]) + Math.abs(v.y - l[1]) > 1e-4) { v.set(...l); cl = true; } }); if (cl) this.sucio.lamp = true;
    for (const k in emision) if (this.mat.emision[k]) this.mat.emision[k].value.set(...emision[k]);
    this.sucio.sol = this.sucio.luz = this.sucio.sombra = true; for (const s of this.sondaS) s.sucia = true; this.n = 0;
  }
  corre(p, rt, limpia = false) { this.tri.material = p; this.R.setRenderTarget(rt); if (limpia) this.R.clear(); this.R.render(this.esP, this.camP); }
  mezcla() {
    if (this.sucio.lamp) { this.corre(this.pLamp, this.rtLamp); this.sucio.lamp = false; this.sucio.luz = true; }
    if (this.sucio.sol) { this.corre(this.pSol, this.rtSol); this.sucio.sol = false; this.sucio.luz = true; }
    if (this.sucio.luz) { this.corre(this.pMez, this.rtLuz); this.sucio.luz = false; }
  }
  // ver: se dibuja el techo. cubierto: el techo tapa la luz (falso = luz de cielo abierto, como en la imagen original)
  techo(ver, cubierto = ver) {
    for (const m of [...this.techos, ...this.corredor]) m.visible = ver; this.n = 0; if (cubierto === !this.abierto) return;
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
    if (!this.solArriba) return; const c = this.camS; this.orto(c, this.solDir, [-2.76, -.02, -.56], [6.42, 2.84, 9.52], 26, jx, jy);
    U.uSombraM.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); this.R.setRenderTarget(this.rtS); this.R.clear(); this.R.render(this.sombras, c);
  }

  // --------------------------------------------------------------- reflejos
  // Una cara del cubo de reflejos de un cuarto
  cara(i, f) {
    const p = SONDAS[this.J.sondas[i]].p, k = U.uSondaK.value, Z = U.uZonas.value, zx = Z.x, cm = this.espejoM?.visible; U.uSondaK.value = 0; if (this.espejoM) this.espejoM.visible = false; if (this.J.sondas[i] === 'balcon') Z.x = Z.y;   // afuera, el interior se ve tan oscuro como es
    for (const c of [this.camC, this.camCF]) { c.position.set(...p); c.updateMatrixWorld(true); }
    this.R.setRenderTarget(this.cubo, f); this.pinta(this.camC.children[f], this.camCF.children[f], { previa: false }); U.uSondaK.value = k; Z.x = zx; if (this.espejoM) this.espejoM.visible = cm;
  }
  filtra(i) { const R = this.R, s = this.sondaS[i], ac = R.autoClear; R.setRenderTarget(null); R.autoClear = true; s.rt = this.pmrem.fromCubemap(this.cubo.texture, s.rt); R.autoClear = ac; this.mat.sondas[i].uSonda.value = s.rt.texture; this.n = 0; }
  espejo(cam) {
    const m = this.espejoM; if (!m || !m.visible) return; const p = cam.position; if (p.x > 4.1 || p.x < 2.3 || p.z < 4.6) return;   // desde los demás espacios no se alcanza a ver
    const q = this._e ||= { c: V(4.115, 1.505, 7.01), v: new THREE.PerspectiveCamera(), rt: this.f(2, 2, { depthBuffer: true, samples: this.cal.ms, resolveDepthBuffer: false }), f: new THREE.Frustum(), m: new THREE.Matrix4(), pl: new THREE.Plane(), b: new THREE.Box3(V(4.1, 1.03, 6.6), V(4.12, 1.98, 7.42)) };
    q.m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); q.f.setFromProjectionMatrix(q.m); if (!q.f.intersectsBox(q.b) || p.distanceTo(q.c) > 6) return;
    const w = Math.max(2, Math.round(this.w * .6)), h = Math.max(2, Math.round(this.h * .6)); if (q.rt.width !== w || q.rt.height !== h) q.rt.setSize(w, h);
    const X = 4.115, v = q.v, d = this._dd ||= V(0, 0, 0); cam.getWorldDirection(d); v.position.set(2 * X - p.x, p.y, p.z); v.up.set(0, 1, 0).applyQuaternion(cam.quaternion); v.up.x *= -1; v.lookAt(v.position.x - d.x, v.position.y + d.y, v.position.z + d.z); v.near = cam.near; v.far = cam.far; v.updateMatrixWorld(); v.projectionMatrix.copy(cam.projectionMatrix); v.projectionMatrix.elements[8] *= -1;
    const T = m.material.uniforms.uTexM.value; T.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(v.projectionMatrix).multiply(v.matrixWorldInverse);
    // plano de corte oblicuo en el espejo
    q.pl.setFromNormalAndCoplanarPoint(V(-1, 0, 0), q.c); q.pl.applyMatrix4(v.matrixWorldInverse); const c = new THREE.Vector4(q.pl.normal.x, q.pl.normal.y, q.pl.normal.z, q.pl.constant), P = v.projectionMatrix.elements, t = new THREE.Vector4((Math.sign(c.x) + P[8]) / P[0], (Math.sign(c.y) + P[9]) / P[5], -1, (1 + P[10]) / P[14]); c.multiplyScalar(2 / c.dot(t)); P[2] = c.x; P[6] = c.y; P[10] = c.z + 1; P[14] = c.w; v.projectionMatrixInverse.copy(v.projectionMatrix).invert();
    m.visible = false; this.R.setRenderTarget(q.rt); this.pinta(v, null, { rt: q.rt }); m.visible = true; m.material.uniforms.uImagen.value = q.rt.texture;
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
      for (const [q, v] of J) if (q !== this.entero) { v.libera(); J.delete(q); } j = { hdr: this.f(w, h, { depthBuffer: true, samples: C.ms, resolveDepthBuffer: false }), ldr: this.f(w, h), bl: [] }; if (this.esc === 1) { this.entero = k; j.acu = this.f(w, h); }
      for (let i = 0, a = w >> 1, b = h >> 1; i < C.bloom && a > 4 && b > 4; i++, a >>= 1, b >>= 1) j.bl.push([this.f(a, b), this.f(a, b)]); j.libera = () => [j.hdr, j.ldr, j.acu, ...j.bl.flat()].forEach(t => t?.dispose()); J.set(k, j);
    }
    this.hdr = j.hdr; this.ldr = j.ldr; this.acu = j.acu; this.bl = j.bl; this.n = 0;
  }
  escala(s) { if (Math.abs(s - this.esc) > .01) { this.esc = s; this.blancos(); } }
  // Un cuadro: primero solo la profundidad, para colorear cada punto una vez; luego el apartamento, el paisaje donde nada lo tapa
  // y al final los vidrios. Apartamento y paisaje usan mitades distintas de la profundidad, así no hay que borrarla en medio.
  pinta(cam, camF, { previa = true, encima = false, rt = null } = {}) {
    const R = this.R, gl = this.gl, ms = rt?.samples; if (ms) rt.samples = 0; R.clear(); gl.depthRange(0, .5);   // el suavizado de bordes se resuelve una sola vez, en el último paso
    if (previa) { this.escena.overrideMaterial = U.uCorte.value < 90 ? this.matPC : this.matP; R.render(this.escena, cam); this.escena.overrideMaterial = null; } R.render(this.escena, cam);
    if (camF) { gl.depthRange(.5, 1); R.render(this.fondo, camF); gl.depthRange(0, .5); }
    if (!encima && ms) rt.samples = ms; R.render(this.vidrios, cam); if (encima) { if (ms) rt.samples = ms; R.render(this.encima, cam); } gl.depthRange(0, 1);
  }
  dibuja(cam, camF, quieto) {
    const R = this.R, C = this.cal; R.info.reset(); this.mezcla(); this.exterior?.sombra();
    if (quieto && this.n >= C.acum) return false;
    if (!quieto) this.n = 0;
    const n = this.n, H = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; }, jx = n ? H(n, 2) - .5 : 0, jy = n ? H(n, 3) - .5 : 0;
    U.uJit.value = n * .618;
    if (quieto ? this.sucio.sombra || (n && this.solArriba) : this.sucio.sombra && (this.tic = !this.tic)) {   // en movimiento, la sombra se rehace un cuadro sí y otro no
      const r = n ? Math.sqrt(H(n, 5)) * .0052 : 0, a = n * 2.39996; this.sombra(r * Math.cos(a), r * Math.sin(a)); this.sucio.sombra = false; }
    const ox = this.centro[0] * this.w, oy = (this.centro[1] + this.desp) * this.h; for (const c of [cam, camF]) { if (n || ox || oy) c.setViewOffset(this.w, this.h, jx + ox, jy + oy, this.w, this.h); else if (c.view) c.clearViewOffset(); }
    this.espejo(cam);
    R.setRenderTarget(this.hdr); this.pinta(cam, camF, { encima: true, rt: this.hdr });
    let b = this.hdr.texture; const B = this.bl, L = B.length;
    for (let i = 0; i < L; i++) { this.pBaja.uniforms.uT.value = b; this.pBaja.uniforms.uPx.value.set(1 / (i ? B[i - 1][0].width : this.w), 1 / (i ? B[i - 1][0].height : this.h)); this.pBaja.uniforms.uPrim.value = i ? 0 : 1; this.corre(this.pBaja, B[i][0]); b = B[i][0].texture; }
    let s = B[L - 1][0].texture; for (let i = L - 2; i >= 0; i--) { const u = this.pSube.uniforms; u.uT.value = s; u.uB.value = B[i][0].texture; u.uPx.value.set(1 / B[i + 1][0].width, 1 / B[i + 1][0].height); u.uK.value = .62; this.corre(this.pSube, B[i][1]); s = B[i][1].texture; }
    this.pFin.uniforms.uT.value = this.hdr.texture; this.pFin.uniforms.uB.value = s; this.corre(this.pFin, this.ldr);
    if (quieto && this.acu) { this.pSuma.uniforms.uT.value = this.ldr.texture; this.pSuma.uniforms.uA.value = 1 / (n + 1); this.corre(this.pSuma, this.acu); } this.pPone.uniforms.uT.value = (quieto && this.acu ? this.acu : this.ldr).texture; this.corre(this.pPone, null);
    for (const c of [cam, camF]) if (c.view) c.clearViewOffset();
    this.n = quieto ? n + 1 : 0; return true;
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
  atiendeSondas(actual, caras = 6) {
    let c = this.toma; const S = this.sondaS; if (c && c.i !== actual && S[actual]?.sucia) { S[c.i].sucia = true; c = null; } if (!c) { const i = S[actual]?.sucia ? actual : S.findIndex(s => s.sucia); if (i < 0) return false; S[i].sucia = false; c = this.toma = { i, f: 0 }; }
    this.exterior?.sombra(); this.mezcla(); if (this.sucio.sombra) { this.sombra(); this.sucio.sombra = false; }
    for (let k = 0; k < caras && c.f < 6; k++) this.cara(c.i, c.f++); if (c.f >= 6) { this.filtra(c.i); this.toma = null; } return true;
  }
  // Prepara todos los sombreadores antes de mostrar nada, sin congelar la pestaña
  async prepara(cam, camF) {
    const pases = new THREE.Scene(), previa = new THREE.Scene(), g = this.mallas[0].geometry; for (const p of [this.pLamp, this.pSol, this.pMez, this.pBaja, this.pSube, this.pFin, this.pPone, this.pSuma]) pases.add(new THREE.Mesh(this.tri.geometry, p)); for (const p of [this.matP, this.matPC]) previa.add(new THREE.Mesh(g, p));
    await Promise.all([[pases, this.camP], [previa, cam], [this.escena, cam], [this.vidrios, cam], [this.encima, cam], [this.fondo, camF], [this.sombras, this.camS], [this.exterior.sombras, this.exterior.camS]].map(([s, c]) => this.R.compileAsync(s, c)));
  }
  // Espera a que la tarjeta gráfica termine lo pendiente
  termina() { const gl = this.gl; this.R.setRenderTarget(null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, this.un ||= new Uint8Array(4)); }
}
