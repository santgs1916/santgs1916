import * as THREE from 'three';
import {lerp,clamp,ss,lin,cvs} from './util.js';
import * as U from './ui.js';
import * as ST from './stage.js';
import {SHOTS} from './shots.js';
import {cover} from './cover.js';
const W=1080,H=1920;const out=document.createElement('canvas');out.width=W;out.height=H;const c=out.getContext('2d');document.body.appendChild(out);
const tl=await (await fetch('/timeline.json')).json();U.setTL(tl);
await Promise.all(['500 40px Figtree','600 40px Figtree','700 40px Figtree','800 40px Figtree','900 40px Figtree','600 40px "Barlow Condensed"','700 40px "Barlow Condensed"','800 40px "Barlow Condensed"','400 40px "B612 Mono"','700 40px "B612 Mono"','400 40px B612','700 40px B612'].map(f=>document.fonts.load(f,'Añ¿1')));
const L=SHOTS();
export function frame(t){const s=L.find(s=>t>=s.a&&t<s.b)||L[L.length-1];c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.filter='none';c.shadowColor='transparent';c.imageSmoothingQuality='high';c.fillStyle='#05070d';c.fillRect(0,0,W,H);
 c.save();s.draw(c,t,s);c.restore();const o=s.o||{};
 if(o.bloom!==0)U.bloom(c,out,{a:o.bloom??.32});if(o.shade!==0)U.topShade(c,o.shade??.5,o.shadeCol);U.finish(c,t,{vig:o.vig??.6,leak:o.leak,la:o.la??.3,grain:o.grain??.05});
 if(s.over){c.save();s.over(c,t,s);c.restore()}
 if(s.badge){U.badge(c,s.badge[0],lin(s.badge[1],s.badge[1]+.45,t),{red:s.badge[0]===5})}
 if(o.caps!==0)U.captions(c,t,{acc:o.acc||U.K.cyan,y:o.capY??352});
 // destello de corte
 if(s.fl){const p=1-lin(s.a,s.a+(s.fd||.16),t);if(p>0)U.flash(c,p*p,s.fl,s.fa??.8)}
 return s.id}
window.shots=()=>L.map(s=>[s.id,s.a,s.b]);
window.still=(t,w=540,q=.9)=>{ST.Q.s=w/1080<.7?.6:1;const id=frame(t);const[o,g]=cvs(w,Math.round(w*16/9));g.imageSmoothingQuality='high';g.drawImage(out,0,0,o.width,o.height);return[id,o.toDataURL('image/jpeg',q)]};
window.full=(t,q=.95)=>{ST.Q.s=1;frame(t);return out.toDataURL('image/jpeg',q)};
window.cover=(v=0,q=.95)=>{ST.Q.s=1;cover(c,out,v);return out.toDataURL('image/jpeg',q)};
window.ready=true;
