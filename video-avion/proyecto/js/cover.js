// Portada del video (imagen fija): se dibuja con el mismo avión y la misma pista del inicio.
import {lerp,clamp,ss,rr,D2R} from './util.js';
import {W,H,K,F,gold,glowText,bloom,topShade,finish,speedLines,dust} from './ui.js';
import {THREE,plane,cam,look,snap,toScreen,flare,dusk,setPlane} from './stage.js';
const VAR=[{p:[-112,10,2],yaw:-.34,pit:9,cam:[0,1.6,-9],at:[-112,36.4,1],fov:44,roll:.02},{p:[-98,8,0],yaw:-.55,pit:10,cam:[0,1.8,-12],at:[-98,32,6],fov:44,roll:.03},{p:[-104,9,0],yaw:0,pit:8,cam:[0,1.5,-5],at:[-100,34,-1],fov:46,roll:-.03}];
export function cover(c,out,v=0){const s=dusk(),C=cam(VAR[v].fov),q=VAR[v];setPlane(s,[q.p[0],5.98+q.p[1],q.p[2]],[0,q.yaw,q.pit*D2R],{gear:1,flap:.55,land:1,fan:0,blur:.85,flex:.8,strobe:0,beacon:1},.7);look(C,q.cam,q.at,q.roll);
 c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.filter='none';c.drawImage(snap(s,C),0,0,W,H);
 for(const z of[3.6,-3.6]){const w=new THREE.Vector3(9.8,-1.5,z).applyMatrix4(plane().matrixWorld);const[a,b,k]=toScreen(w.toArray(),C);if(k<1)flare(c,a,b,250,'#ffe2b0',.8)}
 speedLines(c,1.3,{x:W/2,y:H*.62,n:46,a:.34,r0:560,col:'#ffe6c4'});bloom(c,out,{a:.34});topShade(c,.62);
 const g=c.createLinearGradient(0,1500,0,H);g.addColorStop(0,'rgba(8,6,20,0)');g.addColorStop(1,'rgba(8,6,20,.6)');c.fillStyle=g;c.fillRect(0,1500,W,H-1500);finish(c,1.3,{vig:.45,la:.25,grain:.04});
 // título (dentro del recorte 3:4 de la cuadrícula del perfil: y 240–1680)
 gold(c,'400',W/2,585,340,{});gold(c,'TONELADAS',W/2,735,152,{hue:'white'});
 c.save();c.translate(W/2,925);c.rotate(-.035);c.font=F.cap(900,168);const tw=c.measureText('¿Y VUELA?').width;c.shadowColor='rgba(0,0,0,.6)';c.shadowBlur=40;c.shadowOffsetY=10;rr(c,-tw/2-44,-146,tw+88,214,30);const r=c.createLinearGradient(0,-146,0,68);r.addColorStop(0,'#ff5a4a');r.addColorStop(1,'#d81e1e');c.fillStyle=r;c.fill();c.shadowColor='transparent';c.shadowOffsetY=0;c.fillStyle='#fff';c.textAlign='center';c.textBaseline='alphabetic';c.fillText('¿Y VUELA?',0,14);c.restore();
 c.save();c.translate(742,1046);c.rotate(.04);c.font=F.cap(900,76);const t2=c.measureText('5 SECRETOS').width;c.shadowColor='rgba(0,0,0,.6)';c.shadowBlur=30;c.shadowOffsetY=8;rr(c,-t2/2-34,-72,t2+68,108,22);c.fillStyle='#ffc22e';c.fill();c.shadowColor='transparent';c.shadowOffsetY=0;c.fillStyle='#14100a';c.textAlign='center';c.fillText('5 SECRETOS',0,10);c.restore()}
