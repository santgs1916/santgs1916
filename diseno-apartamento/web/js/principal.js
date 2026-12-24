// Une todo: carga, modos, cámara, clics, hora del día y dibujo.
import * as THREE from 'three';
import { Cargador, geometrias, BASE } from './datos.js';
import { Motor, CALIDADES } from './motor.js';
import { U } from './sombreado.js';
import { Cielo, pesosSol, luma } from './cielo.js';
import { Exterior, VISTAS, PISOS } from './exterior.js';
import { LuzDia, CUARTOS_LUZ, LUCES, ESCENAS } from './luzdia.js';
import { Piezas } from './piezas.js';
import { Teles, MEDIA } from './teles.js';
import { Camara, ESPACIOS, cuartoEn } from './andar.js';
import { Instalaciones, PASOS, SISTEMAS, CIRCUITO } from './instal.js';
import { Mascotas, RAZA } from './mascotas.js';
import { Interfaz, MODOS, $ } from './interfaz.js';

const V = THREE.Vector3, entre = (v, a, b) => Math.max(a, Math.min(b, v)), movil = () => matchMedia('(max-width:860px)').matches, tacto = matchMedia('(pointer:coarse)').matches;
const guarda = (k, v) => { try { localStorage.setItem('apto2.' + k, v); } catch { /* sin memoria local */ } }, lee = k => { try { return localStorage.getItem('apto2.' + k); } catch { return null; } };
export const LUZ_DE = { sala: ['sala', 'sala_led', 'pie'], comedor: ['comedor', 'sala_led', 'sala'], cocina: ['cocina', 'cocina_led', 'isla'], estudio: ['estudio'], entrada: ['entrada'], pasillo: ['entrada'], habitacion: ['habitacion', 'hab_led', 'mesas'], bano: ['bano', 'bano_led'], social: ['social'], ropas: ['servicio'], balcon: ['balcon'] };
export const TELE_DE = { sala: 'sala', comedor: 'sala', habitacion: 'hab', estudio: 'estudio' }, CINE = { sala: 'cine_sala', hab: 'cine_hab' }, HALO = { sala: 'tv_sala', hab: 'tv_hab' };
const LAMPARA = { luces_sala: ['sala', 'sala_led'], luces_cocina: ['cocina', 'cocina_led'], luces_entrada: ['entrada'], luces_estudio: ['estudio'], luces_habitacion: ['habitacion', 'hab_led'], luces_bano: ['bano'], luces_social: ['social'], luces_servicio: ['servicio'], luz_balcon: ['balcon'], lampara_arco: ['pie'], lampara_comedor: ['comedor'], lamparas_isla: ['isla'], lampara_estudio: ['estudio'], lampara_1: ['mesas'], lampara_2: ['mesas'], espejo_tocador: ['bano_led'], espejo_social: ['social'] };
const TELE = { tv_sala: 'sala', tv_hab: 'hab', televisor: 'estudio', portatil: 'pc' };
const NIVELES = [1, .86, .74, .63, .54, .46];   // resolución mientras algo se mueve
const DIA = { entrada: .7, social: 1, servicio: .7, tv_sala: 1, tv_hab: 1 };   // de día: solo donde no hay ventana
export const SONDA_DE = { sala: 'sala', comedor: 'sala', cocina: 'cocina', estudio: 'estudio', entrada: 'entrada', pasillo: 'pasillo', habitacion: 'hab', bano: 'bano', social: 'social', ropas: 'lav', balcon: 'balcon' };
const NODOS_DE = { ropas: ['puerta_lav', 'lavadora', 'secadora', 'tablero', 'ropas_p1', 'ropas_p2'], social: ['puerta_social', 'sanitario_social'], pasillo: ['puerta_hab', 'puerta_lav', 'puerta_social'], balcon: ['puerta_balcon', 'vent_com_n', 'vent_com_s'] };
const PARTES = { muebles_bajos: 'coc_', muebles_aereos: 'aer_', columna_cafe: 'cafe_', cava: ['cava'], despensa: 'despensa_', barra: ['barra_caj_1', 'barra_caj_2', 'barra_caj_3', 'barra_p1', 'barra_p2', 'isla_caj_1', 'isla_caj_2'], mueble_tv: 'tv_caj', mueble_hab: 'hab_caj', biblioteca: 'est_p', aparador: 'apar_', closet: 'closet_', closet_abrigos: 'abrigos_', mesa_noche_1: 'noche_1', mesa_noche_2: 'noche_2', lavamanos: 'lavamanos_', tocador: 'tocador_', ventana_comedor: 'vent_com', ventana_hab: 'vent_hab', estufa: ['horno', 'estufa_gaveta'], torre_lavado: ['puerta_lav', 'lavadora', 'secadora'], mueble_ropas: 'ropas_p', lavaplatos: 'coc_lp_', ropa: ['closet_1'], nevera: ['nevera', 'nevera_cong'] };
const LAV = ['puerta_lav'], SOC = ['puerta_social'], ANTES = { ropa: ['closet_1'], tablero: ['puerta_lav', 'tablero'], torre_lavado: LAV, repisa_ropas: LAV, luces_servicio: LAV, calentador: LAV, centro_gas: LAV, agua_calentador: LAV, detector_gas: LAV, mueble_ropas: LAV, arenero: LAV, llave_gas: ['coc_gas'], muro_social: SOC, lavamanos_social: SOC, espejo_social: SOC, sanitario_social: SOC, papel_social: SOC, canasto_social: SOC, luces_social: SOC };
const DESDE = { luces_servicio: { p: [6.0, 1.2, 8.5], m: [6.9, 2.6, 9.4], h: 84 }, llave_gas: { p: [9.0, 1.0, 1.95], m: [10.19, .42, 1.91], h: 54 }, luces_social: { p: [4.85, 1.2, 10.7], m: [5.5, 2.5, 11.7], h: 88 } };   // piezas escondidas: el lugar desde donde sí se ven
export const AREA = { dentro: 172, terraza: 25 }, PLANO = { x: -3.75, z: -.45, w: 14.6, h: 16.4 };   // recuadro del plano pequeño
const CENTROS = [['Comedor', '17,6 m²', 2.7, 1.95], ['Sala', '46 m²', 3.1, 5.4], ['Cocina', '16,5 m²', 8.2, 1.7], ['Estudio', '6,9 m²', 7.45, 6.2], ['Entrada', '6,2 m²', 9.6, 5.4], ['Habitación', '30,8 m²', .9, 10.2], ['Baño', '16,6 m²', .8, 14.1], ['Ropas', '4,3 m²', 6.7, 9.1], ['Pasillo', '3,1 m²', 5.05, 9.0], ['Baño social', '3,6 m²', 5.3, 11.5], ['Terraza', '25 m²', -1.75, 3.9]];
const LUZ_EN = { Comedor: 'comedor', Sala: 'sala', Cocina: 'cocina', Estudio: 'estudio', Entrada: 'entrada', 'Habitación': 'habitacion', 'Baño': 'bano', Ropas: 'ropas', Pasillo: 'pasillo', 'Baño social': 'social', Terraza: 'balcon' };

class App {
  constructor(J, grupos, calidad, lienzo) {
    this.J = J; this.lienzo = lienzo; this.calidad = calidad; Object.assign(this, { AREA, PLANO, TELE_DE }); this.motor = new Motor(lienzo, J, grupos, calidad); this.cielo = new Cielo(); this.ext = new Exterior(this.motor, this.cielo); this.motor.exterior = this.ext; this.teles = new Teles(this.motor, this.ext.u.uRuido.value);
    this.luz = new LuzDia(J, this.motor, this.ext, this.cielo); this.pz = new Piezas(J, this.motor); this.cam = new Camara(J, this.pz); this.verTv = { sala: 1, hab: 1, estudio: 0, pc: 1 }; this.inst = new Instalaciones(this); this.pz.fz.value = 1;
    this.modo = 'recorrido'; this.esp = 0; this.vis = 0; this.fuera = false; this.mq = { v: 'arriba', corte: 2.65, nombres: true, techo: false }; this.lux = { mapa: true, arriba: true, lamp: false }; this.sis = 'electrico'; this.paso = 0; this.solo = null; this.inst.flujo = !this.cam.reducido; this.jugando = false; this.puntos = true; this.manual = {}; this.escena = null; this.abiertosPaso = []; this.cada = 2; this.tomas = Object.fromEntries(J.tomas.map((t, i) => ['interruptor_' + i, t.g || []]));
    this.nivel = 0; this.ritmo = { m: 0, n: 0, bien: 0, base: .0167, tope: -1, hasta: 0, espera: 15 }; this.quietoT = 9; this.cuadro = 0; this.cam.corte = () => this.destello();
    this.pz.alCambiar = (id, v) => { this.ui.nodo(id, v); this.porRefrescar = true; if (id.startsWith('brk_')) this.pideLuz(); };
    this.motor.alPerder = () => this.aviso('La tarjeta gráfica se reinició. Vuelve a cargar la página para seguir.', true);
  }
  imagen(r) { return BASE.dentro ? 'data:image/jpeg;base64,' + BASE.dentro[r] : r; }
  aviso(t, boton) { const c = $('carga'); c.classList.remove('fuera'); c.hidden = false; $('barra').hidden = true; $('aviso').textContent = t; if (boton) $('aviso').after(Object.assign(document.createElement('button'), { className: 'bot fuerte', textContent: 'Volver a cargar', style: 'margin-top:14px', onclick: () => location.reload() })); }

  // ------------------------------------------------------------- pantalla
  mide() {
    const a = $('app'), w = a.clientWidth, h = a.clientHeight, p = $('panel'); if (!w || !h) return; let x1 = w, y0 = 0, y1 = movil() ? h - 58 : h; if (!p.hidden) { const r = p.getBoundingClientRect(); if (movil()) y1 -= r.height; else x1 -= r.width + 12; }
    const b = $('abajo').hidden ? 0 : [...$('abajo').children].filter(e => !e.hidden).reduce((m, e) => Math.max(m, $('abajo').getBoundingClientRect().bottom - e.getBoundingClientRect().top), 0); if (this.aPie) y1 -= b * .5; else { y0 = movil() ? 58 : 74; y1 -= b + 14; }
    const vw = x1 / w, vh = (y1 - y0) / h; this.zona = [0, y0, x1, y1]; a.style.setProperty('--bajo', b + 'px'); this.w = w; this.h = h; this.motor.medidas(w, h); Object.assign(this.cam, { asp: w / h, vw, vh }); this.motor.centro = [(1 - vw) / 2, (h - y0 - y1) / 2 / h]; this.inst.u.uAlto.value = h; this.nitidez(this.motor.esc); this.motor.n = 0; this.quietoT = 0; if (this.ui) this.ui.uRot = '';
  }
  rayoEn(x, y) { const c = this.cam.cam, ox = this.motor.centro[0] * this.w, oy = (this.motor.centro[1] + this.cam.desp) * this.h, d = new V((x + ox) / this.w * 2 - 1, 1 - (y + oy) / this.h * 2, .5).unproject(c).sub(c.position).normalize(), r = this.pz.rayo(c.position, d, { corte: U.uCorte.value, techo: !this.sinTecho }), m = this.aPie ? this.mascotas?.golpe(c.position, d) : null; return m && (!r || m.d < r.d + .03) ? m : r; }
  proyecta(p) { const c = this.cam.cam, v = this._v ||= new V(); v.set(...p).applyMatrix4(c.matrixWorldInverse); if (v.z > -.1) return null; v.applyMatrix4(c.projectionMatrix); const x = (v.x + 1) / 2 * this.w - this.motor.centro[0] * this.w, y = (1 - v.y) / 2 * this.h - (this.motor.centro[1] + this.cam.desp) * this.h; return x < -60 || x > this.w + 60 || y < -20 || y > this.h + 40 ? null : [x, y]; }
  destello(f) { const c = $('corte'); clearTimeout(this.tc); if (this.cam.reducido || !f) { f?.(); return; } c.style.transition = 'opacity .16s'; c.style.opacity = 1; this.tc = setTimeout(() => { f(); this.trasCorte = 2; c.style.transition = 'opacity .32s'; }, 170); }

  // ------------------------------------------------------------- modos
  get aPie() { return this.cam.modo === 'pie'; }
  ponModo(m, ops = {}) {
    if (m === 'instalaciones' && ops.sis) { this.sis = ops.sis; this.paso = 0; } const antes = this.modo; if (m === antes && !ops.ya) return; this.suelta(); this.modo = m; this.ui.extra = null; this.ui.ficha(null); this.ui.pista(null); this.pz.marca(null); this.elegido = null; if (m !== 'luz' && m !== 'recorrido') this.juega(false);
    this.cierraPaso(); const arriba = m === 'maqueta' || m === 'instalaciones' || (m === 'luz' && this.lux.arriba), pose = () => {
      if (m === 'maqueta') this.ponMaqueta(this.mq.v, true); else if (m === 'instalaciones') this.ponPaso(this.paso, false, true); else if (arriba) this.camaraLux(); else { this.cam.modo = 'pie'; const v = ESPACIOS[this.esp].vistas[this.vis] || ESPACIOS[this.esp].vistas[0]; this.cam.pos.set(...v.p); this.cam.mira(...v.m); this.cam.hf = v.h; this.cam.zoom = 1; this.fuera = false; this.cam.viaje = null; this.abreVista(v); }
      this.aspecto(); };
    const abre = m === 'luz' || m === 'instalaciones' || m === 'inventario' || (m === 'maqueta' && !movil()) || (m === 'recorrido' && !movil() && this.w >= 1500); this.ui.panel(abre); this.ui.refresca();
    const mismoSitio = this.aPie && !arriba && this.modoLuz === (m === 'luz'); if (ops.ya) pose(); else if (mismoSitio) { this.aspecto(); } else this.destello(pose); this.ruta();
  }
  // qué se ve y con qué luz, según el modo
  aspecto() {
    const m = this.modo, luz = m === 'luz', ins = m === 'instalaciones', pie = this.aPie, mapa = luz && this.lux.mapa; this.modoLuz = luz;
    this.sinTecho = !pie; const cubierto = pie || luz ? true : m === 'maqueta' ? this.mq.techo : false; this.motor.techo(!this.sinTecho, cubierto); this.ext.ve(pie && !mapa); U.uLux.value = this.motor.pFin.uniforms.uPlano.value = mapa ? 1 : 0; const taller = ins && !pie; U.uArcilla.value = taller ? 1 : 0; if (taller !== this.luz.taller) { this.luz.taller = taller; for (const q of this.motor.sondaS) q.sucia = true; this.quietoT = 0; }
    U.uCorte.value = m === 'maqueta' && this.mq.corte < 2.6 ? this.mq.corte : ins ? (PASOS[this.sis][this.paso].cam.corte ?? 99) : luz && !pie ? 2.3 : 99; this.inst.ve(ins ? this.sis : null, this.vePaso(), ins ? PASOS[this.sis][this.paso] : null); this.verPuntos(); this.pideLuz(); this.cercania = 1; this.ya = true; this.rotula(); this.cam.orb.min = ins ? -35 : 6; this.mide();
  }
  verPuntos() { this.pz.verPuntos(this.puntos && !$('app').classList.contains('limpio') && this.aPie && (this.modo === 'recorrido' || this.modo === 'inventario')); }
  ruta() { const m = this.modo, h = m === 'recorrido' ? ESPACIOS[this.esp].id + (this.vis ? '-' + (this.vis + 1) : '') : m === 'instalaciones' ? this.sis : m; if (location.hash.slice(1) !== h) { this.miRuta = h; try { location.hash = h; } catch { /* sin barra de dirección */ } } }
  vaA(h, ya) {
    h = decodeURIComponent(h || '').replace(/^#/, '').toLowerCase(); if (h === this.miRuta && !ya) { this.miRuta = null; return true; } const [a, n] = h.split('-'), i = ESPACIOS.findIndex(e => e.id === a);
    if (i >= 0) { const v = entre((+n || 1) - 1, 0, ESPACIOS[i].vistas.length - 1); if (this.modo === 'recorrido' && !ya) this.visita(a, v); else { this.esp = i; this.vis = v; this.ponModo('recorrido', { ya }); } return true; }
    if (SISTEMAS[h]) { if (this.modo === 'instalaciones' && !ya) this.ponSistema(h); else this.ponModo('instalaciones', { sis: h, ya }); return true; } if (MODOS.some(m => m[0] === h)) { this.ponModo(h, { ya }); return true; } return false;
  }

  // ------------------------------------------------------------- recorrido
  // Algunas vistas abren una puerta para mostrar lo de adentro; al pasar a otra vista se vuelve a cerrar
  abreVista(q) { const a = this.deVista || [], n = q.abre || []; this.deVista = n.filter(i => a.includes(i) || !this.pz.abierta(i)); for (const i of a) if (!n.includes(i)) this.pz.cierra(i); for (const i of n) this.pz.abre(i); }
  visita(id, v = 0) {
    const i = ESPACIOS.findIndex(e => e.id === id), q = ESPACIOS[i].vistas[v]; this.suelta(); this.esp = i; this.vis = v; this.fuera = false; this.ui.ficha(null); this.pz.marca(null); this.elegido = null; this.abreVista(q);
    if (!this.aPie || (this.modo !== 'recorrido' && this.modo !== 'luz')) { this.modo = 'x'; this.ponModo('recorrido'); return; } this.cam.camina(q.p, q.m, q.h); this.ui.refresca(); this.ui.pinta(); this.ruta(); $('e-' + id).scrollIntoView({ inline: 'center', block: 'nearest', behavior: this.cam.reducido ? 'auto' : 'smooth' });
  }
  suelta() { if (this.mascotas) this.mascotas.sigue = null; }
  ponMascotas(v) { this.mascotas.pon(v); guarda('mascotas', v ? 1 : 0); if (v && this.aPie) this.mascotas.empieza(cuartoEn(this.cam.pos.x, this.cam.pos.z)); this.ui.pinta(); }
  // Hace algo a pie en el recorrido, venga de donde venga, sin cerrar el panel que estaba abierto
  aRecorrer(f) { if (this.aPie && this.modo === 'recorrido') { f(); return; } const x = this.ui.extra; this.modo = 'x'; this.ponModo('recorrido'); if (x) { this.ui.extra = x; this.ui.panel(true); } setTimeout(f, 260); }
  buscaMascota(id) { if (!this.mascotas.muestra) this.ponMascotas(true); this.aRecorrer(() => this.mascotas.ve(id)); }
  ordenaMascota(id, k) { this.aRecorrer(() => this.mascotas.orden(id, k)); }
  otraVista(d) { const n = ESPACIOS[this.esp].vistas.length; if (this.fuera) return this.visita(ESPACIOS[this.esp].id, this.vis); let v = this.vis + d, e = this.esp; if (v >= n) { e = (e + 1) % ESPACIOS.length; v = 0; } else if (v < 0) { e = (e + ESPACIOS.length - 1) % ESPACIOS.length; v = ESPACIOS[e].vistas.length - 1; } this.visita(ESPACIOS[e].id, v); }
  nombreAqui() { return ESPACIOS[this.esp].nombre; }
  nodosAqui() { const id = ESPACIOS[this.esp].id, L = NODOS_DE[id]; return this.J.nodos.filter(n => L ? L.includes(n.id) : n.hab === id); }
  abreAqui() { const L = new Set(this.nodosAqui().map(n => n.id)), ab = this.nodosAqui().some(n => this.pz.abierta(n.id) && !(n.ini > .5)); if (ab) { for (const n of this.nodosAqui()) if (this.pz.abierta(n.id) && !(n.ini > .5)) this.pz.cierra(n.id); } else this.pz.todo(true, n => L.has(n.id)); }
  cambia(id, desdeLista) { const v = this.pz.cambia(id); if (desdeLista && v && this.aPie) { const n = this.J.nodos[this.pz.ix[id]]; if (!this.seVe(n)) this.acercate(n, new Set([id, ...(n.req || [])]), .9); } return v; }
  caminaA(x, z, m = null, h) { const c = this.cam.cerca(x, z); if (!c) return; this.suelta(); this.ui.ficha(null); this.pz.marca(null); this.elegido = null; this.fuera = true; this.cam.camina([c[0], 1.58, c[1]], m, h ?? entre(this.cam.hf, 74, 86)); this.ui.refresca(); }
  tocaPlano(u, v) { if (this.aPie) this.caminaA(u * PLANO.w + PLANO.x, v * PLANO.h + PLANO.z); }
  // ¿el objeto está en pantalla y sin nada delante?
  seVe(q) { const p = q.punto ? new V(...q.punto).applyMatrix4(this.pz.M[this.pz.ix[q.id] + 1]) : this.pz.caja(q).getCenter(new V()), s = this.proyecta(p.toArray()); if (!s || s[0] < 40 || s[1] < 70 || s[0] > this.zona[2] - 40 || s[1] > this.zona[3] - 20) return false; const o = this.cam.cam.position, d = p.clone().sub(o), l = d.length(); if (l > 4.2) return false; const r = this.pz.rayo(o, d.normalize()); return !r || r.d > l - .12; }
  // Busca el mejor lugar para ver algo de frente, sin muebles en medio
  mejorVista(q, pasa) {
    const b = this.pz.caja(q), c = b.getCenter(new V()), s = b.getSize(new V()), ideal = entre(Math.max(s.y * .95, Math.max(s.x, s.z) * 1.02) + .35, 1.05, 2.9), L = []; for (let x = c.x - 3.6; x <= c.x + 3.6; x += .16) for (let z = c.z - 3.6; z <= c.z + 3.6; z += .16) {
      if (!this.cam.libre(x, z)) continue; const dx = c.x - x, dz = c.z - z, d = Math.hypot(dx, dz); if (d < .42 || d > 3.7) continue; const an = (Math.abs(dz) * s.x + Math.abs(dx) * s.z) / d, k = cuartoEn(x, z); L.push([(an / (Math.max(s.x, s.z) + .01)) * 1.3 - Math.abs(d - ideal) * .9 + (k === q.hab ? .7 : 0) + Math.min(5, this.cam.nav.lib[this.cam.celda(x, z)]) * .05, x, z, d, an]); }
    L.sort((a, b) => b[0] - a[0]); const mio = r => !r || r.item === q || r.nodo === q; for (const [, x, z, d, an] of L.slice(0, 420)) { const o = new V(x, 1.55, z); let ok = 0; for (const f of [[0, 0, 0], [.3, .25, .3], [-.3, .25, -.3]]) { const t = new V(c.x + s.x * f[0], c.y + s.y * f[1], c.z + s.z * f[2]), v = t.clone().sub(o), l = v.length(), r = this.pz.rayo(o, v.normalize(), { pasa, techo: true }); if (mio(r) || r.d > l - .06) ok++; } if (ok >= 2) return { p: [x, 1.55, z], m: [c.x, c.y, c.z], h: entre(2 * Math.atan(Math.max(an * .5, s.y * .62, .34) * 1.55 / d) * 180 / Math.PI, 46, 84) }; }
    return null;
  }
  vistaDe(q) { return DESDE[q.id] || this.mejorVista(q, new Set(ANTES[q.id] || [])); }
  acercate(q, pasa) { const v = q.desc === undefined ? this.mejorVista(q, pasa) : this.vistaDe(q); if (!v) return false; this.suelta(); this.fuera = true; this.cam.camina(v.p, v.m, v.h, () => { this.actualizaSitio(true); }); this.ui.refresca(); return true; }
  muestra(id) {
    const q = this.J.items[this.pz.it[id]]; this.ui.ficha(null); const ir = () => { const a = ANTES[id] || []; for (const n of a) this.pz.abre(n); for (const g of LAMPARA[id] || []) this.cambiaLuz(g, 1); if (this.acercate(q)) { this.pz.marca(q); this.elegido = q; clearTimeout(this.tm); this.tm = setTimeout(() => { if (this.elegido === q) { this.pz.marca(null); this.elegido = null; } }, 5200); } }; if (this.aPie) ir(); else this.destello(() => { this.cam.modo = 'pie'; this.aspecto(); ir(); });
  }
  actualizaSitio(ya) { const c = this.cuarto = cuartoEn(this.cam.pos.x, this.cam.pos.z); if (!this.fuera) return; const i = ESPACIOS.findIndex(e => e.id === c); if (i >= 0 && i !== this.esp) { this.esp = i; this.vis = 0; this.ui.refresca(); if (this.modo === 'recorrido') this.ui.pinta(); } else if (ya) this.ui.refresca(); }

  // ------------------------------------------------------------- luces y hora
  // de 0 (día) a 1 (noche): la maqueta pasa de fondo blanco a fondo oscuro
  get anochece() { const t = entre((5 - this.luz.r.el) / 11, 0, 1); return t * t * (3 - 2 * t); }
  get deNoche() { return this.luz.taller || this.luz.sol().el < 1; }
  gruposAqui() { return LUZ_DE[ESPACIOS[this.esp].id]; }
  corte(g) { const b = CIRCUITO[g]; return !!b && (!this.pz.abierta('brk_' + b) || !this.pz.abierta('brk_principal')); }
  nivel_(g) { return this.manual[g] ?? (this.deNoche ? ESCENAS.noche[1] : DIA)[g] ?? 0; }
  prendida(g) { return this.nivel_(g) > .01; }
  hayLuz() { return this.modo === 'luz' ? this.lux.lamp : this.J.grupos_luz.some(g => g !== 'corredor' && !LUCES[g].tele && this.prendida(g) && !(DIA[g] && !this.deNoche)); }
  cambiaLuz(g, v = !this.prendida(g)) { this.manual[g] = v === true ? Math.max(.6, ESCENAS.noche[1][g] || 1) : +v; this.escena = null; this.pideLuz(); this.ui.refresca(); this.ui.pinta(); }
  regula(g, v) { this.manual[g] = v; this.escena = null; this.pideLuz(); }
  // el interruptor general: apaga todo o prende las luces de la noche
  lucesTodas(v = !this.hayLuz()) { if (this.modo === 'luz') { this.lux.lamp = v; this.pideLuz(); this.ui.refresca(); return; } this.ponEscena(v ? (this.deNoche ? 'noche' : 'todo') : 'apagado'); }
  ponEscena(k) { this.escena = k; const E = ESCENAS[k][1]; for (const g of this.J.grupos_luz) if (!LUCES[g].tele) this.manual[g] = E[g] || 0; if (k === 'cine') this.verTv.sala = this.verTv.hab = 1; this.pideLuz(); this.ui.refresca(); this.ui.pinta(); }
  colorTira(k) { for (const g in this.luz.e.color) this.luz.e.color[g] = k; if (!this.prendida('tv_sala') && !this.prendida('tv_hab')) this.manual.tv_sala = this.manual.tv_hab = 1; this.pideLuz(); }
  // televisores
  ponTele(k, v = !this.verTv[k]) { this.verTv[k] = v ? 1 : 0; this.pideLuz(); this.ui.refresca(); this.ui.pinta(); }
  ponCanal(c) { for (const k of ['sala', 'hab', 'estudio']) { this.teles.canal(k, c); if (this.luz.pantalla[k]) this.luz.pantalla[k] = MEDIA[c]; } this.canalTv = c; this.pideLuz(); }
  // sin tocar nada, las luces se prenden solas al anochecer; «Luz natural» las apaga para que se vea solo la del sol
  lamparas() {
    const e = this.luz.e; for (const g of this.J.grupos_luz) { const t = LUCES[g].tele; let v = t ? this.verTv[t] : this.nivel_(g); if (g === 'corredor') v = 1; else if (this.modo === 'luz') v = this.lux.lamp && !t ? 1 : 0; e.lam[g] = this.corte(g) ? 0 : v; }
    for (const k in this.teles.P) this.teles.pon(k, this.verTv[k] && this.modo !== 'luz' && !(CINE[k] ? this.corte(CINE[k]) : !this.pz.abierta('brk_tomas_estudio') || !this.pz.abierta('brk_principal')));
  }
  pideLuz() { this.porLuz = true; }
  ponHora(h) { this.luz.e.hora = entre(h, 5, 24); this.viajeH = null; this.pideLuz(); }
  // Momentos del día, según la fecha
  momento(k) { const [a, b] = this.luz.dias(); return { amanecer: a + .45, dia: (a + b) / 2 + .8, atardecer: b - .42, azul: b + .42, noche: Math.min(23, b + 2.1) }[k]; }
  // Lleva el reloj hasta esa hora a la vista: el sol baja, el cielo cambia y las luces se prenden
  vaHora(h, T) { this.juega(false); const a = this.luz.e.hora, d = Math.abs(h - a); if (this.cam.reducido || d < .05) { this.ponHora(h); return; } this.viajeH = { a, b: h, t: 0, T: T || entre(1.2 + d * .32, 1.6, 4.2) }; }
  verAtardecer() { const b = this.luz.dias()[1]; if (this.esp !== 0 || this.vis !== 1) { if (ESPACIOS[this.esp].id !== 'balcon') this.visita('sala', 1); } this.juega(false); this.luz.e.hora = b - 1.25; this.viajeH = { a: b - 1.25, b: b + .85, t: 0, T: 26, lineal: true }; this.pideLuz(); }
  juega(v) { if (v === this.jugando) return; this.jugando = v; if (v) this.viajeH = null; if (v && this.luz.e.hora > 23.8) this.luz.e.hora = 5; this.ui.jugando(v); }
  cambiaCielo(fin) { this.pideLuz(); this.ui.reloj(); if (fin) this.ui.pinta(); }
  ponPaisaje(k) { if (!VISTAS[k]) return; this.ext.pon(k); this.mide(); guarda('paisaje', k); this.pideLuz(); this.ui.pinta(); }
  ponPiso(p) { this.ext.altura(p); guarda('piso', p); this.pideLuz(); for (const s of this.motor.sondaS) s.sucia = true; this.quietoT = 0; this.ui.pinta(); if (this.modo === 'recorrido' && ESPACIOS[this.esp].id !== 'balcon') this.visita('balcon', 0); }
  dia24() { const e = this.luz.e, k = [e.dia, e.tiempo, this.ext.vista].join(); if (k !== this.k24) { this.k24 = k; this.d24 = this.luz.dia24(); } return this.d24; }
  haciaDonde(az) { return ['norte', 'nororiente', 'oriente', 'suroriente', 'sur', 'suroccidente', 'occidente', 'noroccidente'][Math.round(((az % 360) + 360) % 360 / 45) % 8]; }
  horasDirecto() { const e = this.luz.e, q = [e.dia, e.tiempo, this.ext.vista].join(); if (q !== this.kDir) { this.kDir = q; this.vDir = this.buscaDirecto(); } return this.vDir; }
  buscaDirecto() { if (this.luz.e.tiempo === 'nublado') return null; const h0 = this.ext.horizonte; let a = null, b = null; for (let h = 6; h <= 21; h += .1) { const s = this.luz.sol(h); if (s.el < h0 + .5) continue; const w = pesosSol(this.J.AZ, this.J.EL, s.rel, s.el); let d = 0; for (const k of ['sala', 'comedor', 'habitacion']) for (let i = 0; i < 4; i++) d += w.p[i] * this.J.luz[k].directo[w.k[i]]; if (d > .012) { a ??= h; b = h; } } return a === null ? null : [Math.round(a * 4) / 4, Math.round(b * 4) / 4]; }

  // ------------------------------------------------------------- maqueta y mapa de luz
  ponMaqueta(k, ya) {
    this.mq.v = k; const o = this.cam.orb, V6 = { arriba: [3.55, 0, 7.7, 0, 90, 24, 46], planta: [3.55, 0, 7.75, 0, 90, 74, 14.2], so: [3.5, .3, 7.7, -40, 50, 29, 38], se: [3.5, .3, 7.7, 40, 50, 29, 38], ne: [3.5, .3, 7.7, 140, 50, 29, 38], no: [3.5, .3, 7.7, 220, 50, 29, 38] }[k], f = () => { this.cam.modo = 'orb'; o.t.set(V6[0], V6[1], V6[2]); o.az = V6[3]; o.el = V6[4]; o.d = V6[5]; o.f = V6[6]; o.r = k === 'arriba' || k === 'planta' ? .92 : 1.3; };
    if (ya) { f(); this.cam.viaje = null; } else this.cam.vuela(() => { const az = o.az; f(); o.az = az + ((((o.az - az) % 360) + 540) % 360 - 180); }, null, 1.1); for (const b of document.querySelectorAll('[data-v]')) b.setAttribute('aria-pressed', String(b.dataset.v === k));
  }
  aplicaCorte() { U.uCorte.value = this.mq.corte < 2.6 ? this.mq.corte : 99; this.motor.n = 0; this.quietoT = 0; }
  aplicaTecho() { this.aspecto(); }
  camaraLux() { const o = this.cam.orb; this.cam.modo = 'orb'; o.t.set(3.55, 0, 7.75); o.az = 0; o.el = 90; o.d = 50; o.f = 21; o.r = .92; this.cam.viaje = null; }
  aplicaLux(camara) { if (camara) { if (this.lux.arriba) this.destello(() => { this.camaraLux(); this.aspecto(); }); else this.destello(() => { const v = ESPACIOS[this.esp].vistas[this.vis]; this.cam.modo = 'pie'; this.cam.pos.set(...v.p); this.cam.mira(...v.m); this.cam.hf = v.h; this.cam.zoom = 1; this.aspecto(); }); } else this.aspecto(); }
  rotula() {
    let L = []; if (this.modo === 'maqueta' && this.mq.nombres) L = CENTROS.map(([t, s, x, z]) => ({ t, s, p: [x, .05, z], c: 'c' })); else if (this.modo === 'luz' && !this.aPie) L = CENTROS.map(([t, , x, z]) => { const v = this.luz.tabla ? this.luz.tabla[LUZ_EN[t]].total * 1000 : 0; return { t, s: `${v >= 1000 ? (Math.round(v / 100) * 100).toLocaleString('es-CO') : v >= 100 ? Math.round(v / 10) * 10 : Math.round(v)} lux`, p: [x, .05, z], c: 'c' }; }); else if (this.modo === 'instalaciones') L = (PASOS[this.sis][this.paso].e || []).map(([t, p, d]) => ({ t, p, d }));
    this.ui.rotulos(L);
  }

  // ------------------------------------------------------------- instalaciones
  vePaso() { if (this.modo !== 'instalaciones') return null; if (this.solo) return [this.solo, 'tablero', 'acometida']; return PASOS[this.sis][this.paso].ve || null; }
  ponSistema(s) { this.sis = s; this.paso = 0; this.solo = null; this.ponPaso(0, true); this.ui.refresca(); this.ruta(); }
  cierraPaso() { for (const i of this.abiertosPaso.reverse()) this.pz.cierra(i); this.abiertosPaso = []; }
  ponPaso(i, usuario, ya) {
    this.cierraPaso(); this.paso = i; this.solo = null; const p = PASOS[this.sis][i], c = p.cam, o = this.cam.orb, pon = () => { if (c.modo === 'orb') { const az = o.az; this.cam.modo = 'orb'; o.t.set(...c.t); o.az = az + ((((c.az - az) % 360) + 540) % 360 - 180); o.el = c.el; o.d = c.d; o.f = c.f; o.r = 1.35; } else { this.cam.modo = 'pie'; this.cam.pos.set(...c.p); this.cam.hf = c.h; this.cam.zoom = 1; this.cam.mira(...c.m); } };
    for (const n of p.abre || []) if (!this.pz.abierta(n)) { this.pz.abre(n); this.abiertosPaso.push(n); } if (ya) { pon(); this.cam.viaje = null; } else this.cam.vuela(pon, null, 1.5); this.aspecto(); const m = (p.m || []).map(k => this.J.items[this.pz.it[k]]).filter(Boolean); this.pz.marca(m.length ? { id: 'paso' + this.sis + i, piezas: this.pz.P.filter(q => q.it && m.includes(this.J.items[q.it - 1])) } : null); this.ui.pinta();
  }
  // la fuga se ve mejor junto al detector
  simulaFuga(v) { const i = PASOS.gas.findIndex(p => p.fuga); if (v && this.paso !== i) this.ponPaso(i, true); this.inst.ponGas('fuga', v); if (!v) this.inst.gas.llave = 1; }
  aisla(t) { this.solo = this.solo === t ? null : t; this.inst.ve(this.sis, this.vePaso(), PASOS[this.sis][this.paso]); this.quietoT = 0; this.ui.pinta(); }

  // ------------------------------------------------------------- ajustes
  ponPuntos(v) { this.puntos = v; guarda('puntos', v ? 1 : 0); this.verPuntos(); }
  ponCalidad(k) { guarda('calidad', k); if (k !== this.calidad) location.reload(); }
  reinicia() { this.pz.inicio(); this.manual = {}; this.escena = null; this.verTv = { sala: 1, hab: 1, estudio: 0, pc: 1 }; Object.assign(this.luz.e, { dia: 80, hora: 18.4, tiempo: 'despejado' }); Object.assign(this.inst, { prendido: { aire: 1, nevera: 1 }, aviso: null, abierto: null }); Object.assign(this.inst.gas, { hornilla: 0, agua: 0, llave: 1, fuga: 0, t: 0 }); for (const n of this.J.nodos) if (n.id.startsWith('brk_')) this.pz.mueve(n.id, 1); this.colorTira('calido'); this.manual = {}; this.ponCanal('playa'); this.juega(false); this.mq.corte = 2.65; this.mq.techo = false; this.aspecto(); this.ui.reloj(); this.ui.refresca(); this.ui.pinta(); }

  // ------------------------------------------------------------- puntero y teclado
  // lámparas, interruptores y pantallas: qué prenden y si están prendidos
  luzDe(id) { const k = TELE[id]; if (k) return { on: !!this.verTv[k], k }; const G = LAMPARA[id] || this.tomas[id]; return G?.length ? { on: G.some(g => this.prendida(g)), G } : null; }
  toca(id) { const l = this.luzDe(id); if (l.k) { this.ponTele(l.k, !l.on); return; } for (const g of l.G) this.manual[g] = l.on ? 0 : Math.max(.6, ESCENAS.noche[1][g] || 1); this.escena = null; this.pideLuz(); this.ui.refresca(); this.ui.pinta(); }
  clic(x, y) {
    this.ui.pista(null); const r = this.rayoEn(x, y); if (!r) { this.ui.ficha(null); this.pz.marca(null); return; } if (r.mascota) { this.ui.ficha(null); this.pz.marca(null); this.elegido = null; this.mascotas.toca(r.mascota); return; }
    if (!this.aPie) { if (this.modo === 'instalaciones') return; this.visita(cuartoEn(r.x.x, r.x.z), 0); return; }
    if (r.nodo) { this.ui.ficha(null); this.pz.cambia(r.nodo.id); return; } const it = r.item, l = it && this.luzDe(it.id); if (l) { this.toca(it.id); return; } if (r.x.y < .05 && this.modo !== 'instalaciones') { this.caminaA(r.x.x, r.x.z); return; }
    if (!it) { this.ui.ficha(null); this.pz.marca(null); this.elegido = null; return; } const f = PARTES[it.id], P = f && this.J.nodos.filter(n => Array.isArray(f) ? f.includes(n.id) : n.id.startsWith(f)).map(n => n.id), ab = P?.some(i => this.pz.abierta(i)); const fin = f => () => { f(); this.ui.ficha(null); this.pz.marca(null); this.elegido = null; }, acc = []; if (it.id === 'estufa' && this.inst.hayGas) { const v = !this.inst.gas.hornilla; acc.push([v ? 'Prender una hornilla' : 'Apagar la hornilla', fin(() => this.inst.ponGas('hornilla', v))]); } if (P?.length) acc.push([ab ? 'Cerrar' : 'Abrir', fin(() => { const S = new Set(P); this.pz.todo(!ab, n => S.has(n.id)); })]); this.elegido = it; this.pz.marca(it); this.ui.ficha(it, acc);
  }
  sobre(x, y) {
    const r = this.rayoEn(x, y), n = r?.nodo, it = r?.item, l = it && this.luzDe(it.id); let q = null, t = null; if (r?.mascota) { this.ui.globo([RAZA[r.mascota].n, 'clic para acariciarlo'], x, y); this.lienzo.classList.add('toca'); if (!this.elegido && this.modo !== 'instalaciones') this.pz.marca(null); return; } if (r && !this.aPie) { if (this.modo !== 'instalaciones') { const c = cuartoEn(r.x.x, r.x.z), e = ESPACIOS.find(e => e.id === c); if (e) t = [e.nombre, 'clic para entrar']; } }
    else if (n) { q = n; t = [n.nombre, n.id.startsWith('brk_') ? (this.pz.abierta(n.id) ? 'clic para bajarlo' : 'clic para subirlo') : this.pz.abierta(n.id) ? 'clic para cerrar' : 'clic para abrir']; } else if (l) { q = it; t = [it.nombre, l.on ? 'clic para apagar' : 'clic para prender']; } else if (r && r.x.y < .05 && this.aPie) t = null; else if (it) t = [it.nombre];
    this.ui.globo(t, x, y); this.lienzo.classList.toggle('toca', !!(q || (r && ((r.x.y < .05 && this.aPie) || it || !this.aPie)))); if (!this.elegido && this.modo !== 'instalaciones') this.pz.marca(q);
  }
  oye() {
    const L = this.lienzo, P = new Map(); let mov = 0, t0 = 0, ult = 0, d0 = 0, dos = false, bt = 0, ult2 = null; const xy = e => { const r = L.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
    L.addEventListener('pointerdown', e => { L.setPointerCapture(e.pointerId); P.set(e.pointerId, xy(e)); if (P.size === 1) { mov = 0; t0 = e.timeStamp; ult = e.timeStamp; dos = false; bt = e.button; this.cam.vy = this.cam.vp = this.cam.vaz = this.cam.vel_ = 0; } else { dos = true; const [a, b] = [...P.values()]; d0 = Math.hypot(a[0] - b[0], a[1] - b[1]); ult2 = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; } this.ui.globo(null); L.focus({ preventScroll: true }); });
    L.addEventListener('pointermove', e => {
      const q = xy(e), a = P.get(e.pointerId); if (!a) { if (e.pointerType === 'mouse' && !this.cam.viaje) this.porSobre = q; return; } const dx = q[0] - a[0], dy = q[1] - a[1]; P.set(e.pointerId, q);
      if (P.size === 2) { const [u, v] = [...P.values()], d = Math.hypot(u[0] - v[0], u[1] - v[1]), m = [(u[0] + v[0]) / 2, (u[1] + v[1]) / 2]; if (d0 > 0 && d > 0) this.cam.acerca(d0 / d); if (ult2) this.cam.desplaza(m[0] - ult2[0], m[1] - ult2[1], this.h); d0 = d; ult2 = m; this.quietoT = 0; return; }
      mov += Math.hypot(dx, dy); if (mov < 5 || dos) return; L.classList.add('agarra'); this.suelta(); const dt = Math.max(.004, (e.timeStamp - ult) / 1000); ult = e.timeStamp; if (!this.aPie && (bt === 2 || e.shiftKey)) this.cam.desplaza(dx, dy, this.h); else this.cam.arrastra(dx, dy, this.h, dt); this.ui.pista(null); this.quietoT = 0; });
    const fin = e => { if (!P.has(e.pointerId)) return; const q = xy(e); P.delete(e.pointerId); if (P.size) return; L.classList.remove('agarra'); if (e.type === 'pointerup' && !dos && mov < 6 && e.timeStamp - t0 < 600 && bt === 0) this.clic(...q); if (e.timeStamp - ult > 70) this.cam.vy = this.cam.vp = this.cam.vaz = this.cam.vel_ = 0; };
    L.addEventListener('pointerup', fin); L.addEventListener('pointercancel', fin); L.addEventListener('pointerleave', () => { this.porSobre = null; this.ui.globo(null); if (!this.elegido && this.modo !== 'instalaciones') this.pz.marca(null); }); L.addEventListener('contextmenu', e => e.preventDefault());
    L.addEventListener('wheel', e => { e.preventDefault(); this.cam.acerca(Math.exp(entre(e.deltaY * (e.deltaMode ? 20 : 1), -240, 240) * .0011)); this.quietoT = 0; }, { passive: false });
    const K = { arrowup: 'w', arrowdown: 's', w: 'w', s: 's', a: 'a', d: 'd', q: 'q', e: 'e', arrowleft: 'q', arrowright: 'e', shift: 'shift' };
    L.addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; const t = e.key.toLowerCase(), k = K[t]; if (k) { if (t !== 'shift') { e.preventDefault(); this.suelta(); } if (this.aPie) { if (!this.cam.tecla.has(k) && 'wasd'.includes(k)) { this.cam.viaje = null; this.fuera = true; this.ui.refresca(); } this.cam.tecla.add(k); } else { const o = this.cam.orb; if (t === 'arrowleft' || t === 'a') o.az -= 6; if (t === 'arrowright' || t === 'd') o.az += 6; if (t === 'arrowup' || t === 'w') o.el = entre(o.el + 5, o.min, 90); if (t === 'arrowdown' || t === 's') o.el = entre(o.el - 5, o.min, 90); this.quietoT = 0; } } else if (t === 'enter' || t === ' ') { e.preventDefault(); this.clic(this.zona[2] / 2, (this.zona[1] + this.zona[3]) / 2); } else if (t === '+' || t === '-') { this.cam.acerca(t === '+' ? .88 : 1.14); this.quietoT = 0; } else if (t === 'escape') { this.ui.ficha(null); this.pz.marca(null); this.elegido = null; } else if (t === 'pagedown') this.otraVista(1); else if (t === 'pageup') this.otraVista(-1); });
    addEventListener('keyup', e => { const k = K[e.key.toLowerCase()]; if (k) this.cam.tecla.delete(k); }); L.addEventListener('blur', () => this.cam.tecla.clear());
    new ResizeObserver(() => this.mide()).observe($('app')); addEventListener('hashchange', () => this.vaA(location.hash)); document.addEventListener('visibilitychange', () => { this.t0 = null; });
  }

  // ------------------------------------------------------------- cada cuadro
  aplicaLuz(rapido, soloLuces) { this.porLuz = false; this.lamparas(); this.luz.aplica(rapido, soloLuces); { const r = this.luz.r, m = this.modo === 'maqueta', x = !m ? 0 : this.mq.techo ? this.luz.Ein * .5 : 0, no = m ? .05 * this.anochece / this.luz.objetivo('sala', true).x : 0; U.uMin.value.set(...[0, 1, 2].map(c => this.luz.taller ? .17 : m && !this.mq.techo ? Math.max(r.difusa[c] * .30 + luma(r.sol) * .05, no * [.86, 1, 1.22][c]) : x)); } this.ui.reloj(); if (this.modo === 'luz' && !this.aPie) this.rotula(); const el = this.deNoche; if (el !== this.eraNoche) { this.eraNoche = el; this.ui.refresca(); if (this.modo === 'recorrido') this.ui.pinta(); } }
  // Resolución en movimiento: la más alta que siga el ritmo de la pantalla (60 cuadros por segundo). En reposo siempre vuelve a completa.
  lleva(real) {
    const q = this.ritmo, fin = NIVELES.length - 1; if (real > .4 || ++q.n <= 0) { q.m = 0; return; } q.m = q.m ? q.m * .88 + real * .12 : real; const T = entre(q.base, .0167, .034), lento = q.m > T * 1.17;
    if (lento) q.bien = 0; else if (q.m < T * 1.06) q.bien++;
    if (lento && q.n > 9 && this.nivel < fin) { q.espera = q.tope === this.nivel ? Math.min(240, q.espera * 2) : 15; q.tope = this.nivel; q.hasta = this.t0 + q.espera * 1000; this.nivel = Math.min(fin, this.nivel + (q.m > T * 2 ? 2 : 1)); q.n = -3; }
    else if (q.bien > 90 && this.nivel > 0 && (this.nivel - 1 > q.tope || this.t0 > q.hasta)) { this.nivel--; q.n = -3; q.bien = 0; }
    else if (q.n > 200 && q.m > T * 2.1 && this.nivel === fin && this.calidad !== 'baja' && !this.avisado) { this.avisado = true; this.ui.pista('Si se siente lento, elige «Ligera» en Ajustes.', 9000); }
  }
  // Mide el equipo antes de mostrar la página para empezar ya con la resolución adecuada
  calibra() {
    const M = this.motor, C = this.cam; for (this.nivel = 0; ; this.nivel++) { M.escala(NIVELES[this.nivel]); let m = 1e9; for (let i = 0; i < 3; i++) { M.termina(); const t = performance.now(); M.dibuja(C.cam, C.lejos, false); M.termina(); if (i) m = Math.min(m, performance.now() - t); else if (performance.now() - t > 90) { m = 99; break; } } this.ms = m; if (m < 12.5 || this.nivel === NIVELES.length - 1) break; if (m > 60) this.nivel = NIVELES.length - 2; else if (m > 28) this.nivel = Math.min(NIVELES.length - 2, this.nivel + 1); } M.escala(1);
  }
  // Los puntos y las luces lejanas se miden en píxeles: siguen a la resolución del momento para verse siempre del mismo tamaño
  nitidez(e) { const M = this.motor; M.escala(e); this.pz.uP.uTam.value = 26 * M.dpr * M.esc; if (this.ext.uPx) this.ext.uPx.value = M.h * .9; }
  // Con la cámara quieta solo se mueven los animales y la ciudad: si el equipo va justo, la ciudad se dibuja menos seguido
  descansa(real) { if (real > .4) return; const q = this.reposo_ ||= { m: .016, n: 0 }; q.m += (real - q.m) * .05; if (++q.n > 60) { q.n = 0; if (q.m > this.ritmo.base * 1.45 && this.cada < 12) this.cada *= 2; else if (q.m < this.ritmo.base * 1.08 && this.cada > 2) this.cada /= 2; } }
  bucle = t => {
    requestAnimationFrame(this.bucle); if (document.hidden || this.motor.perdido) return; const real = this.t0 ? (t - this.t0) / 1000 : .016, dt = entre(real, .001, .1); this.t0 = t; this.cuadro++; let mov = false;
    if (this.jugando) { const e = this.luz.e; e.hora += dt * .55; if (e.hora >= 24) { e.hora = 24; this.juega(false); } this.porLuz = true; }
    if (this.viajeH) { const q = this.viajeH; q.t += dt; const t = Math.min(1, q.t / q.T), s = q.lineal ? t : t * t * (3 - 2 * t); this.luz.e.hora = q.a + (q.b - q.a) * s; if (t >= 1) this.viajeH = null; this.porLuz = true; }
    if (this.cam.paso(dt)) mov = true; if (this.mascotas) { try { this.mascotas.paso(dt); } catch (e) { console.error(e); this.mascotas.pon(false); this.mascotas = null; } } this.motor.desp = this.cam.desp; if (this.pz.paso(dt)) mov = true; if (this.quietoT === 0) mov = true; const luzYa = this.porLuz && this.cuadro - (this.cuadroLuz || 0) > 1; const corre = this.jugando || !!this.viajeH; if (luzYa) { this.cuadroLuz = this.cuadro; this.aplicaLuz(corre); this.finLuz = corre; } else if (this.finLuz && !corre) { this.finLuz = false; this.porLuz = true; } if (this.luz.atenua(dt)) { this.aplicaLuz(true, true); this.finAt = true; mov = true; } else if (this.finAt) { this.finAt = false; this.aplicaLuz(false, true); mov = true; } if (this.porLuz || luzYa) mov = true;   // el cielo y la luz se recalculan a lo sumo en uno de cada dos cuadros
    if (this.aPie && (mov || !this.cuarto)) this.actualizaSitio(); const pl = this.motor.pFin.uniforms.uPlano.value > .5, ab = !this.aPie, u = this.motor.pFin.uniforms;
    if (!pl && this.luz.adapta(dt, this.cuarto || 'sala', ab, this.ya)) this.motor.n = 0; this.ya = false;   // el ojo que se acostumbra a la luz no cuenta como movimiento
    const g = pl ? 1 : 1.9 / this.luz.expo; if (Math.abs(this.pz.gan.value / g - 1) > .02) this.pz.gan.value = g; u.uVin.value = ab ? 0 : .22; u.uBrillo.value = this.ext.fuera || this.luz.taller ? .055 : .005;   // con fondo blanco, el resplandor velaría la maqueta
    if (!this.ext.fuera) { const e = pl ? .96 : 9 / this.luz.expo, q = u.uGan.value; if (this.luz.taller) this.ext.uEst.value.set(.0029, .0036, .0047); else { const n = pl ? 0 : this.anochece; this.ext.uEst.value.set(...[q.x, q.y, q.z].map((v, i) => pl ? e : e / v * [.0032, .0040, .0052][i] ** n)); } }
    const redes = this.inst.paso(dt);
    this.ext.paso(dt); if (this.ext.pintaCielo()) this.cieloNuevo = true; const tele = this.teles.paso(dt, this.motor.ambiente || .1);
    this.quietoT += dt; if (mov) this.quietoT = Math.min(this.quietoT, .001);
    const quieto = !mov && this.quietoT > .18; if (!quieto && !mov) mov = true; if (mov) this.lleva(real); else this.ritmo.n = -2; this.nitidez(quieto ? 1 : NIVELES[this.nivel]);
    const act = this.act = !this.aPie ? 0 : Math.max(0, this.J.sondas.indexOf(SONDA_DE[this.cuarto] || 'sala')); if (this.trasCorte) while (this.motor.atiendeSondas(act)); else if (!luzYa) this.motor.atiendeSondas(act, quieto ? 2 : 1);
    const turno = this.cuadro % this.cada === 0, animales = this.mascotas?.vivo || redes, vivo = !pl && (animales || ((this.ext.vivo && this.motor.afuera !== false) || tele) && turno), nuevo = this.motor.dibuja(this.cam.cam, this.cam.lejos, quieto, vivo, this.cieloNuevo, !animales || turno); if (quieto && animales) this.descansa(real); this.cieloNuevo = false; if (nuevo && !ab && !pl && (this.cuadro % 8 === 0 || this.motor.n === 2)) this.motor.mide(v => { this.luz.medido = v; });
    if (!nuevo && this.sinDibujar && real < .06) this.ritmo.base += (real - this.ritmo.base) * .1; this.sinDibujar = !nuevo;   // sin nada que dibujar, el intervalo es el de la pantalla
    if (this.trasCorte && !--this.trasCorte) $('corte').style.opacity = 0; if (this.ui.rot.length) this.ui.ubica(p => this.proyecta(p)); if (this.aPie) this.ui.miniatura(this.cam.pos.x, this.cam.pos.z, this.cam.yaw, Math.min(100, this.cam.hf * this.cam.zoom));
    if (this.porSobre) { const q = this.porSobre; this.porSobre = null; this.sobre(...q); } if (this.porRefrescar) { this.porRefrescar = false; this.ui.refresca(); } if (this.cuadro % 12 === 0) this.ui.late();
  };
  estado() { const e = this.luz.e; return { modo: this.modo, esp: this.esp, vis: this.vis, sis: this.sis, paso: this.paso, e: { dia: e.dia, hora: e.hora, tiempo: e.tiempo }, paisaje: this.ext.vista, piso: this.ext.piso, manual: this.manual, tv: this.verTv, color: this.luz.e.color, canal: this.canalTv }; }
}

// ------------------------------------------------------------- arranque
function eligeCalidad() { const g = lee('calidad'), q = new URLSearchParams(location.search).get('calidad'); if (CALIDADES[q]) return q; if (CALIDADES[g]) return g; let r = ''; try { const gl = document.createElement('canvas').getContext('webgl2'), x = gl.getExtension('WEBGL_debug_renderer_info'); r = String(gl.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : gl.RENDERER)); gl.getExtension('WEBGL_lose_context')?.loseContext(); } catch { /* sin dato */ } if (/swiftshader|llvmpipe|software|basic render/i.test(r)) return 'baja'; if (tacto) return (navigator.deviceMemory || 4) < 4 ? 'baja' : 'media'; return /RTX|GTX|Radeon (RX|Pro)|Apple M|Arc/i.test(r) ? 'alta' : 'media'; }
async function arranca(previo = {}) {
  const avisa = $('aviso'), barra = $('barra'), relleno = barra.firstElementChild; $('carga').style.backgroundImage = `url(${BASE.dentro ? 'data:image/jpeg;base64,' + BASE.dentro['img/portada.jpg'] : 'img/portada.jpg'})`;
  try {
    if (!document.createElement('canvas').getContext('webgl2') || typeof DecompressionStream === 'undefined') throw new Error('sin-webgl');
    const cal = eligeCalidad(), cg = new Cargador(f => { const p = Math.round(f * 100); relleno.style.width = Math.max(3, p) + '%'; barra.setAttribute('aria-valuenow', p); avisa.textContent = p < 100 ? `Cargando el apartamento… ${p} %` : 'Calculando la luz…'; }), pesos = await cg.json('datos/pesos.json'); if (CALIDADES[cal].ligero) for (const k in pesos) if (/_n\.jpg$/.test(k)) delete pesos[k]; cg.pesos(pesos); cg.pide(Object.keys(pesos));
    const J = await cg.json('datos/apartamento.json'), G = await geometrias(J), app = window.apartamento = new App(J, G, cal, $('lienzo')); const mascotas = new Mascotas(app, SONDA_DE); await Promise.all([app.motor.cargaLuz(cg), app.motor.cargaTexturas(cg), mascotas.carga(cg).then(() => { app.mascotas = mascotas; mascotas.muestra = lee('mascotas') !== '0'; }).catch(e => console.warn('Sin mascotas:', e.message))]); avisa.textContent = 'Calculando la luz…'; await new Promise(r => setTimeout(r, 30));
    if (previo.e) Object.assign(app.luz.e, previo.e); if (previo.manual) app.manual = previo.manual; if (previo.tv) app.verTv = previo.tv; if (previo.color) app.luz.e.color = previo.color; app.canalTv = 'playa'; if (previo.canal) app.ponCanal2 = previo.canal; app.puntos = lee('puntos') !== '0'; app.ui = new Interfaz(app); const pv = previo.paisaje || lee('paisaje'); { const p = +(previo.piso || lee('piso')); if (PISOS.includes(p)) app.ext.piso = p; } app.ext.pon(VISTAS[pv] ? pv : 'miami'); app.ponCanal(app.ponCanal2 || 'playa'); $('abajo').hidden = false; app.modo = 'x'; app.mide(); app.luz.aplica();
    if (previo.modo && !location.hash) { app.esp = previo.esp | 0; app.vis = previo.vis | 0; app.sis = previo.sis || 'electrico'; app.paso = previo.paso | 0; app.ponModo(previo.modo, { ya: true }); } else if (!app.vaA(location.hash, true)) { app.modo = 'x'; app.ponModo('recorrido', { ya: true }); }
    { const act = Math.max(0, J.sondas.indexOf(SONDA_DE[ESPACIOS[app.esp].id] || 'sala')); app.lamparas(); Object.assign(app.luz.ve, app.luz.e.lam); app.cam.paso(.016); if (app.mascotas?.muestra && app.aPie) app.mascotas.empieza(cuartoEn(app.cam.pos.x, app.cam.pos.z)); app.aplicaLuz(); app.ext.pintaCielo(true); await app.motor.prepara(app.cam.cam, app.cam.lejos); while (app.motor.atiendeSondas(act)) await new Promise(r => setTimeout(r)); app.calibra(); }
    app.trasCorte = 2; app.oye(); app.ui.reloj(); app.bucle(performance.now()); app.listo = true; setTimeout(() => { $('carga').classList.add('fuera'); setTimeout(() => $('carga').hidden = true, 800); if (app.modo === 'recorrido') app.ui.pista(tacto ? 'Arrastra para mirar. Toca puertas y cajones para abrirlos, y el piso para caminar.' : 'Arrastra para mirar. Haz clic en puertas y cajones para abrirlos, y en el piso para caminar.', 9000); }, 60);
    window.claude?.hot?.snapshot?.(() => app.estado());
  } catch (e) {
    console.error(e); const c = $('carga').firstElementChild; barra.hidden = true; if (/sin-webgl|sin-flotante|WebGL/i.test(e.message)) { avisa.textContent = 'Este navegador no puede mostrar la vista 3D. Aquí tienes cómo se ve cada espacio.'; $('carga').style.overflow = 'auto'; c.style.width = 'min(1100px, calc(100% - 32px))'; const g = document.createElement('div'); g.id = 'galeria'; for (const q of ESPACIOS) { const f = document.createElement('figure'), i = new Image(); f.style.margin = 0; i.src = BASE.dentro ? 'data:image/jpeg;base64,' + BASE.dentro[`img/${q.id}.jpg`] : `img/${q.id}.jpg`; i.alt = q.nombre; f.append(i, Object.assign(document.createElement('figcaption'), { textContent: q.nombre })); g.append(f); } c.append(g); }
    else { avisa.textContent = navigator.onLine === false ? 'No hay conexión. Conéctate y vuelve a cargar.' : 'No se pudo cargar el apartamento.'; c.append(Object.assign(document.createElement('button'), { className: 'bot fuerte', textContent: 'Intentar de nuevo', style: 'margin-top:14px', onclick: () => location.reload() })); }
  }
}
window.claude?.hot?.ready ? window.claude.hot.ready(arranca) : arranca(window.claude?.hot?.data ?? {});
