import * as THREE from 'three';
import {lerp,clamp,ss,lin,easeOut,easeIn,easeIO,rng,hash,vnoise,fbm,cvs,rgba,TAU,D2R} from './util.js';
import * as E from './env.js';
import {buildPlane,wingFrame} from './plane.js';
export {THREE,E,wingFrame};
export const W=1080,H=1920;
export const gl=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:true});gl.setPixelRatio(1);gl.toneMapping=THREE.NeutralToneMapping;gl.toneMappingExposure=1.06;
let _pl=null;export const plane=()=>_pl||(_pl=buildPlane({}));
export let Q={s:1};                       // escala global de la imagen 3D (pruebas)
const envs={};
export function mk(name,sky,{fog=null,envK=1}={}){const s=new THREE.Scene();s.userData.sky=E.makeSky(sky);s.add(s.userData.sky);const es=new THREE.Scene();es.add(E.makeSky({...sky,stars:0}));const pm=new THREE.PMREMGenerator(gl);s.environment=pm.fromScene(es,0,1,9000).texture;s.environmentIntensity=envK;if(fog)s.fog=new THREE.Fog(...fog);return s}
const lazy={};export const once=(k,f)=>lazy[k]||(lazy[k]=f());
export const cam=(fov=45,near=.4,far=12000)=>new THREE.PerspectiveCamera(fov,W/H,near,far);
export function look(c,p,q,roll=0){c.position.set(...p);c.up.set(0,1,0);c.lookAt(...q);if(roll)c.rotateZ(roll);c.updateMatrixWorld();c.updateProjectionMatrix()}
// temblor de cámara en mano
export const shake=(t,a=.05,f=1.6,s=0)=>[(vnoise(t*f,s)-.5)*2*a,(vnoise(t*f,s+7)-.5)*2*a,(vnoise(t*f,s+13)-.5)*2*a];
export function snap(s,c,{scale=1,clear=false,w=W,h=H}={}){const k=scale*Q.s;gl.setSize(Math.round(w*k),Math.round(h*k),false);c.aspect=w/h;c.updateProjectionMatrix();s.updateMatrixWorld();s.traverse(o=>{if(o.visible&&o.userData&&o.userData.sort)o.userData.sort(c)});const sk=s.userData.sky;if(sk){sk.visible=!clear;sk.position.copy(c.position)}gl.setClearColor(0,0);gl.render(s,c);return gl.domElement}
// proyección 3D -> pantalla
export function toScreen(v,c,w=W,h=H){const p=new THREE.Vector3(...v).project(c);return[(p.x*.5+.5)*w,(.5-p.y*.5)*h,p.z]}
// sombra del avión en el suelo
export function planeShadow(){return once('shadow',()=>{const[c,g]=cvs(512,512);g.fillStyle='rgba(0,0,0,0)';g.fillRect(0,0,512,512);g.filter='blur(9px)';g.fillStyle='rgba(6,4,12,.9)';const X=x=>256+x*6.2,Y=z=>256+z*6.2;g.beginPath();g.ellipse(X(0),Y(0),36*6.2,3.4*6.2,0,0,TAU);g.fill();for(const s of[1,-1]){g.beginPath();g.moveTo(X(10),Y(2*s));g.lineTo(X(-15.6),Y(31*s));g.lineTo(X(-19.7),Y(31*s));g.lineTo(X(-8.6),Y(3*s));g.fill();g.beginPath();g.moveTo(X(-25),Y(1*s));g.lineTo(X(-32),Y(11*s));g.lineTo(X(-34.6),Y(11*s));g.lineTo(X(-32),Y(1*s));g.fill()}const t=new THREE.CanvasTexture(c);const m=new THREE.Mesh(new THREE.PlaneGeometry(512/6.2,512/6.2),new THREE.MeshBasicMaterial({map:t,transparent:true,depthWrite:false,toneMapped:false}));m.rotation.x=-Math.PI/2;m.renderOrder=1;return m})}
// luces de destello en pantalla (lens flare sencillo)
export function flare(c,x,y,s,col='#ffd9a0',a=1){c.save();c.globalCompositeOperation='screen';c.globalAlpha=a;let g=c.createRadialGradient(x,y,0,x,y,s);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.08,rgba('#ffffff',.75));g.addColorStop(.25,rgba(col,.34));g.addColorStop(1,rgba(col,0));c.fillStyle=g;c.fillRect(x-s,y-s,s*2,s*2);g=c.createLinearGradient(x-s*2.6,0,x+s*2.6,0);g.addColorStop(0,rgba(col,0));g.addColorStop(.5,rgba('#ffffff',.55));g.addColorStop(1,rgba(col,0));c.fillStyle=g;c.fillRect(x-s*2.6,y-s*.018,s*5.2,s*.036);const dx=W/2-x,dy=H/2-y;for(const[k,r,q]of[[.5,.13,.18],[1.15,.22,.10],[1.6,.09,.2],[2.0,.32,.07]]){const X=x+dx*k,Y=y+dy*k,R=s*r;g=c.createRadialGradient(X,Y,R*.2,X,Y,R);g.addColorStop(0,rgba(col,q*.7));g.addColorStop(.85,rgba(col,q));g.addColorStop(1,rgba(col,0));c.fillStyle=g;c.fillRect(X-R,Y-R,R*2,R*2)}c.restore()}
// ---------- escenarios ----------
export const DUSK={top:'#17173f',mid:'#6d3f86',hor:'#ffa55c',bot:'#3a2a3c',sun:[1,.055,.10],sunCol:'#ffcf8a',sunSize:900,glow:.72,hMid:.36};
export const dusk=()=>once('dusk',()=>{const s=mk('dusk',DUSK,{fog:['#c97a62',260,2900]});const rw=E.makeRunway({grass:'#2b2a2c'});s.add(rw);s.userData.rw=rw;s.add(E.hills('#4a2f55',2700,150));const d=new THREE.DirectionalLight('#ffb978',3.3);d.position.set(80,20,24);s.add(d);s.userData.key=d;const h=new THREE.HemisphereLight('#9c86cc','#3a2a30',1.0);s.add(h);s.userData.hemi=h;
 const r=rng(12),L=[];for(let i=0;i<30;i++)L.push({x:1500+r()*1100,y:120+r()*520,z:-1700+i*118,s:320+r()*520,h:.42,k:6+(i%2),o:.35+.45*r()});for(let i=0;i<14;i++)L.push({x:-1500-r()*900,y:150+r()*420,z:-1600+i*240,s:400+r()*420,h:.42,k:6+(i%2),o:.4});s.add(E.makeClouds(L,{light:'#ffd2a0',shade:'#a2577f',fog:'#ffb060',fogNear:1500,fogFar:5200}));
 const sh=planeShadow();s.add(sh);s.userData.shadow=sh;return s});
export function setPlane(s,pos,rot,st,shadow=0){const p=plane();if(p.parent!==s)s.add(p);p.visible=true;p.position.set(...pos);p.rotation.order='YZX';p.rotation.set(rot[0]||0,rot[1]||0,rot[2]||0);p.userData.set(st);const sh=s.userData.shadow;if(sh){sh.visible=shadow>0;sh.position.set(pos[0],.03,pos[2]);sh.rotation.z=rot[1]||0;const k=1+Math.max(0,pos[1]-6)*.012;sh.scale.set(k,k,1);sh.material.opacity=shadow*Math.max(0,1-Math.max(0,pos[1]-6)/70)}return p}
