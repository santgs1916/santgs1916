// Carga de archivos con avance real y decodificación de la geometría y la luz calculada.
import * as THREE from 'three';

export const BASE = { url: '', dentro: null };   // «dentro» = archivos incrustados (versión de un solo archivo)

export class Cargador {
  constructor(aviso) { this.aviso = aviso; this.total = 0; this.hecho = 0; this.partes = new Map(); this.listas = new Map(); }
  pesos(p) { for (const k in p) { this.partes.set(k, [0, p[k]]); this.total += p[k]; } }
  avance(k, n) { const p = this.partes.get(k); if (!p) return; n = Math.min(n, p[1]); this.hecho += n - p[0]; p[0] = n; this.aviso?.(this.hecho / Math.max(1, this.total)); }
  // empieza a bajar todo a la vez; «trae» entrega lo que ya viene en camino
  pide(rutas) { for (const r of rutas) { const p = this.baja(r); p.catch(() => {}); this.listas.set(r, p); } }
  trae(ruta) { const p = this.listas.get(ruta); if (p) { this.listas.delete(ruta); return p; } return this.baja(ruta); }
  async baja(ruta) {
    if (BASE.dentro) { const b = b64(BASE.dentro[ruta]); this.avance(ruta, 1e12); return b; }
    let r; for (let i = 0; ; i++) { try { r = await fetch(BASE.url + ruta); if (r.ok) break; throw new Error(r.status); } catch (e) { if (i > 2) throw new Error('No se pudo descargar ' + ruta + ' (' + e.message + ')'); await new Promise(z => setTimeout(z, 600 * (i + 1))); } }
    if (!r.body?.getReader) { const b = new Uint8Array(await r.arrayBuffer()); this.avance(ruta, 1e12); return b; }
    const l = r.body.getReader(), ps = []; let n = 0;
    for (;;) { const { done, value } = await l.read(); if (done) break; ps.push(value); n += value.length; this.avance(ruta, n); }
    this.avance(ruta, 1e12);
    const b = new Uint8Array(n); let o = 0; for (const p of ps) { b.set(p, o); o += p.length; } return b;
  }
  async json(ruta) { return JSON.parse(new TextDecoder().decode(await this.trae(ruta))); }
  async imagen(ruta, voltear = false) {
    const b = new Blob([await this.trae(ruta)], { type: 'image/jpeg' });
    return createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none', imageOrientation: voltear ? 'flipY' : 'none' });
  }
}

export function b64(s) { const t = atob(s), n = t.length, a = new Uint8Array(n); for (let i = 0; i < n; i++) a[i] = t.charCodeAt(i); return a; }
export async function infla(b) { return new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer()); }

// Enteros guardados como diferencia + zigzag + bytes separados
export function enteros(b, [o, n, c, k], T) {
  const a = new T(n * c);
  for (let j = 0; j < c; j++) {
    const p = o + j * k * n, q = p + n, r = q + n; let v = 0;
    for (let i = 0; i < n; i++) { let z = b[p + i]; if (k > 1) z |= b[q + i] << 8; if (k > 2) z |= b[r + i] << 16; v += z & 1 ? -((z + 1) >> 1) : z >> 1; a[i * c + j] = v; }
  }
  return a;
}

export const linea = v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
export const hex = h => [1, 3, 5].map(i => linea(parseInt(h.slice(i, i + 2), 16) / 255));

// Devuelve los grupos de geometría listos para three.js
export async function geometrias(J) {
  const b = await infla(b64(J.datos)); J.datos = null;
  { const c = J.celdas; c.I = enteros(b, c.idx, Uint16Array); c.B = b.slice(c.bits[0], c.bits[0] + c.bits[1]); }
  const lo = J.lo, es = J.hi.map((h, i) => (h - lo[i]) / 65535), gam = new Uint8Array(256);
  for (let i = 0; i < 256; i++) gam[i] = Math.round(255 * Math.sqrt(linea(i / 255)));   // se guarda en raíz: el sombreador eleva al cuadrado
  return J.grupos.map((g, gi) => {
    const n = g.nv, q = enteros(b, g.v, Int32Array), v = new Float32Array(n * 3), nm = new Int16Array(n * 4), co = new Uint8Array(n * 4), ge = new THREE.BufferGeometry();
    for (let i = 0; i < n * 3; i++) v[i] = lo[i % 3] + q[i] * es[i % 3];
    const o = enteros(b, g.n, Int32Array);
    for (let i = 0; i < n; i++) {
      let x = o[i * 2] / 1023, y = o[i * 2 + 1] / 1023, z = 1 - Math.abs(x) - Math.abs(y);
      if (z < 0) { const t = x; x = (1 - Math.abs(y)) * (t >= 0 ? 1 : -1); y = (1 - Math.abs(t)) * (y >= 0 ? 1 : -1); }
      const l = 32767 / Math.hypot(x, y, z); nm[i * 4] = x * l; nm[i * 4 + 1] = y * l; nm[i * 4 + 2] = z * l;
    }
    const c = typeof g.c[0] === 'number' && g.c.length === 3 ? null : enteros(b, g.c, Int32Array), k = g.k ? enteros(b, g.k, Uint8Array) : null;
    for (let i = 0; i < n; i++) { for (let j = 0; j < 3; j++) co[i * 4 + j] = gam[c ? c[i * 3 + j] : g.c[j]]; co[i * 4 + 3] = k ? k[i] : 0; }
    const l = enteros(b, g.l, Int32Array), lm = new Uint16Array(n * 2); for (let i = 0; i < n * 2; i++) lm[i] = l[i];
    ge.setAttribute('position', new THREE.BufferAttribute(v, 3)); ge.setAttribute('normal', new THREE.BufferAttribute(nm, 4, true));
    ge.setAttribute('tinte', new THREE.BufferAttribute(co, 4, false)); ge.setAttribute('luz', new THREE.BufferAttribute(lm, 2, true));
    if (g.u) { const w = enteros(b, g.u, Int32Array), uv = new Float32Array(n * 2), r = g.ur[2] / 65535; for (let i = 0; i < n; i++) { uv[i * 2] = g.ur[0] + w[i * 2] * r; uv[i * 2 + 1] = g.ur[1] + w[i * 2 + 1] * r; } ge.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); }
    const ix = enteros(b, g.f, n > 65535 ? Uint32Array : Uint16Array); ge.setIndex(new THREE.BufferAttribute(ix, 1));
    g.geo = ge; g.i = gi; return g;
  });
}

// Sube una imagen sin conversiones de color
export function texLuz(im) {
  const t = new THREE.Texture(im); t.flipY = false; t.generateMipmaps = false; t.minFilter = t.magFilter = THREE.NearestFilter; t.colorSpace = THREE.NoColorSpace; t.premultiplyAlpha = false; t.unpackAlignment = 1; t.needsUpdate = true; return t;
}
export function texColor(im, srgb, aniso, repetir = true) {
  const t = new THREE.Texture(im); t.flipY = false; t.wrapS = t.wrapT = repetir ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = aniso; t.needsUpdate = true; return t;
}
