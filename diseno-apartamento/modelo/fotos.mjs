// Saca las imágenes fijas de la página (portada, plano, miniaturas y galería) con el mismo visor.
// uso: node modelo/fotos.mjs [parte] [de cuántas]   (necesita Playwright; «parte» permite repartir el trabajo)
import { createRequire } from 'module'; import { spawn } from 'child_process'; import { fileURLToPath } from 'url'; import path from 'path'; import fs from 'fs';
const require = createRequire(import.meta.url), { chromium } = require('playwright');
const web = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'web'), img = path.join(web, 'img'); fs.mkdirSync(img, { recursive: true });
const VISTAS = { sala: 0, comedor: 0, cocina: 0, estudio: 0, entrada: 0, habitacion: 0, bano: 0, ropas: 0, balcon: 0 };
const T = [['portada', 1600, 960, 'sala', 0], ['plano', 632, 704], ...Object.entries(VISTAS).map(([k, v]) => [k, 1200, 750, k, v])], [, , parte = 0, partes = 1] = process.argv;
const puerto = 8100 + Math.floor(Math.random() * 1800), srv = spawn('python3', ['-m', 'http.server', String(puerto), '--bind', '127.0.0.1'], { cwd: web, stdio: 'ignore' }); await new Promise(r => setTimeout(r, 400));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
try {
  const c = await b.newContext({ viewport: { width: 1200, height: 750 }, deviceScaleFactor: 1, reducedMotion: 'reduce' }), p = await c.newPage(); p.on('pageerror', e => console.log('ERROR', e.message)); await p.route(/fonts\.(googleapis|gstatic)/, r => r.abort());
  await p.goto(`http://127.0.0.1:${puerto}/index.html?calidad=alta`); await p.waitForFunction('window.apartamento?.listo', null, { timeout: 90000 }); await p.addStyleTag({ content: '#app>*:not(#lienzo){visibility:hidden!important}' });
  for (const [i, [n, w, h, id, v]] of T.entries()) {
    if (i % partes !== +parte) continue; await p.setViewportSize({ width: w, height: h });
    const datos = await p.evaluate(async ([n, id, v, w, h]) => {
      const A = apartamento, M = A.motor; A.bucle = () => {}; await new Promise(z => setTimeout(z, 250)); M.escala(1); A.ui.panel(false); document.getElementById('abajo').hidden = true; A.ponPuntos(false); M.cal.px = 4e6;
      if (n === 'plano') { A.modo = 'x'; A.ponModo('maqueta', { ya: true }); A.ui.panel(false); A.mq.nombres = false; }
      else { A.modo = 'recorrido'; A.cam.modo = 'pie'; A.aspecto(); A.visita(id, v); A.pz.brusco = true; for (let i = 0; i < 6; i++) A.pz.paso(1); }
      A.mide(); if (n === 'plano') { const o = A.cam.orb; Object.assign(A.cam, { vw: 1, vh: 1 }); M.centro = [0, 0]; o.t.set(1.85, 0, 4.725); o.az = 0; o.el = 90; o.d = 46; o.f = 2 * Math.atan(10.69 / 2 / 46) * 180 / Math.PI; o.r = 0; }
      A.cam.paso(.016); M.desp = A.cam.desp; if (A.aPie) A.actualizaSitio(); A.aplicaLuz(); const ab = !A.aPie, s = { cocina: 'cocina', habitacion: 'hab', bano: 'bano', balcon: 'balcon' }[A.cuarto] || 'sala'; while (M.atiendeSondas(ab ? 0 : A.J.sondas.indexOf(s)));
      A.luz.adapta(1, A.cuarto || 'sala', ab, true); M.dibuja(A.cam.cam, A.cam.lejos, false); if (!ab) { await new Promise(z => M.mide(v => { A.luz.medido = v; z(); })); A.luz.adapta(1, A.cuarto, false, true); }
      if (ab) { const e = 9 / A.luz.expo, q = M.pFin.uniforms.uGan.value; A.ext.uEst.value.set(e / q.x, e / q.y, e / q.z); M.pFin.uniforms.uVin.value = 0; } else M.pFin.uniforms.uVin.value = .22;
      M.n = 0; for (let i = 0; i < 14; i++) M.dibuja(A.cam.cam, A.cam.lejos, true);
      const L = document.getElementById('lienzo'), copia = (de, w, h, cal) => { const c = Object.assign(document.createElement('canvas'), { width: w, height: h }); c.getContext('2d').drawImage(de, 0, 0, w, h); return cal ? c.toDataURL('image/jpeg', cal) : c; }, todo = copia(L, L.width, L.height);
      return [copia(todo, L.width, L.height, .9), id && n === id ? copia(await createImageBitmap(todo, { resizeWidth: 256, resizeHeight: 160, resizeQuality: 'high' }), 256, 160, .86) : null];
    }, [n, id, v, w, h]);
    for (const [i, q] of datos.entries()) if (q) fs.writeFileSync(path.join(img, (i ? 'm-' : '') + n + '.jpg'), Buffer.from(q.split(',')[1], 'base64')); console.log(n);
  }
} finally { await b.close(); srv.kill(); }
