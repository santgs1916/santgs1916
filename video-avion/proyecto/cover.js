// node cover.js SALIDA_DIR v1 v2 ...  -> portada(s) a resolución completa
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const[dir,...vs]=process.argv.slice(2);fs.mkdirSync(dir,{recursive:true});const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('http://127.0.0.1:8123/index.html');await p.waitForFunction('window.ready===true',null,{timeout:60000});
for(const v of vs){const u=await p.evaluate(([v])=>window.cover(v,.96),[+v]);fs.writeFileSync(`${dir}/portada_${v}.jpg`,Buffer.from(u.split(',')[1],'base64'));console.log('portada',v)}await b.close()})();
