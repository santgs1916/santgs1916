// Avión jumbo genérico (diseño propio, sin marca) construido por código. +X nariz, +Y arriba, +Z ala derecha. Unidades: metros
import * as THREE from 'three';
import {table,lerp,clamp,ss,cvs,TAU,D2R,rng} from './util.js';
const FUS=table([ // x, semiancho, alto superior, alto inferior, centro y
[-35.4,.06,.10,.05,1.35],[-34.6,.42,.62,.22,1.25],[-32,1.12,1.42,.62,1.0],[-28,1.95,2.25,1.35,.62],[-23,2.72,2.85,2.35,.25],[-18,3.13,3.16,3.02,.05],[-13,3.25,3.25,3.25,0],
[0,3.25,3.27,3.27,0],[3,3.25,3.42,3.3,0],[6.5,3.25,4.05,3.3,0],[10,3.25,4.72,3.3,0],[14,3.25,4.98,3.28,0],[22,3.22,5.0,3.2,0],[25.5,3.08,4.9,3.02,0],[28,2.82,4.52,2.72,-.04],[30,2.46,3.72,2.32,-.12],
[31.6,2.02,2.75,1.88,-.25],[33,1.48,1.86,1.38,-.42],[34,.95,1.1,.9,-.55],[34.7,.45,.5,.42,-.62],[34.93,.17,.18,.16,-.64],[35,.002,.002,.002,-.64]]);
export function fusPoint(x,th,off=0){const[w,ht,hb,cy]=FUS(x);const s=Math.sin(th),c=Math.cos(th);
 // el lóbulo superior se estrecha donde hay joroba
 const hump=clamp((ht/w-1.05)/.5),k=s>0?1-hump*.30*Math.pow(s,1.5)*(1-Math.pow(s,6)*.2):1;
 return new THREE.Vector3(x,cy+(s>0?ht:hb)*s+off*s,(w*k+off)*c)}
function grid(nu,nv,f,{wrapV=false,uv}={}){const P=[],U=[],I=[],row=wrapV?nv:nv+1;for(let i=0;i<=nu;i++)for(let j=0;j<row;j++){const p=f(i/nu,j/nv);P.push(p.x,p.y,p.z);const q=uv?uv(i/nu,j/nv,p):[i/nu,j/nv];U.push(q[0],q[1])}
 for(let i=0;i<nu;i++)for(let j=0;j<nv;j++){const a=i*row+j,b=i*row+(j+1)%row,c=a+row,d=b+row;I.push(a,c,b,b,c,d)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setIndex(I);g.computeVertexNormals();return g}
const flip=g=>{const i=g.index.array;for(let k=0;k<i.length;k+=3){const t=i[k];i[k]=i[k+1];i[k+1]=t}g.computeVertexNormals();return g};
export const C={white:'#f4f6fa',navy:'#0c2a5e',blue:'#1a66d6',amber:'#ff9a1f',amber2:'#ffc24a',belly:'#aeb8c6'};
function liveryTex(){const W=8192,H=1024,[c,g]=cvs(W,H);const X=x=>(x+36)/72*W,Y=y=>(1-(y+4.2)/10.4)*H,m=W/72,n=H/10.4;
 g.fillStyle=C.white;g.fillRect(0,0,W,H);
 const gr=g.createLinearGradient(0,Y(-.6),0,Y(-3.4));gr.addColorStop(0,'#eef1f6');gr.addColorStop(.35,'#c3ccd8');gr.addColorStop(1,'#8f9bad');g.fillStyle=gr;
 g.beginPath();g.moveTo(X(-36),Y(-1.0));g.lineTo(X(36),Y(-1.55));g.lineTo(X(36),H);g.lineTo(0,H);g.fill();
 // franjas que suben hacia la cola
 const sw=(y0,h,col,x0)=>{g.fillStyle=col;g.beginPath();g.moveTo(X(36),Y(y0+.02));g.bezierCurveTo(X(12),Y(y0),X(-8),Y(y0),X(x0),Y(3.6));g.lineTo(X(x0-9),Y(5.8));g.lineTo(X(-40),Y(5.8));g.lineTo(X(-40),Y(y0-h-1.2));g.bezierCurveTo(X(-10),Y(y0-h),X(12),Y(y0-h),X(36),Y(y0-.02));g.fill()};
 sw(-.95,.62,C.navy,-24);sw(-1.28,.34,C.blue,-28);
 g.strokeStyle=C.amber;g.lineWidth=.16*n;g.lineCap='round';g.beginPath();g.moveTo(X(34.4),Y(-.86));g.bezierCurveTo(X(12),Y(-.86),X(-8),Y(-.84),X(-24.6),Y(3.9));g.stroke();
 // ventanillas
 const win=(x,y,w=.27,h=.40)=>{g.fillStyle='#5b6675';g.beginPath();g.roundRect(X(x)-w*m*.72,Y(y)-h*n*.66,w*m*1.44,h*n*1.32,w*m*.6);g.fill();g.fillStyle='#10192a';g.beginPath();g.roundRect(X(x)-w*m/2,Y(y)-h*n/2,w*m,h*n,w*m*.45);g.fill()};
 const doors=[27.6,18.4,6.2,-6.4,-20.4];
 for(let x=-26.2;x<29.5;x+=.52){if(doors.some(d=>Math.abs(d-x)<.95))continue;win(x,.55)}
 for(let x=8.6;x<26.6;x+=.52){if(Math.abs(x-17.6)<.7)continue;win(x,3.15,.25,.36)}
 g.strokeStyle='rgba(70,84,104,.75)';g.lineWidth=5;for(const d of doors){g.beginPath();g.roundRect(X(d-.55),Y(1.25),1.1*m,2.0*n,16);g.stroke();win(d,.75,.2,.3)}
 g.beginPath();g.roundRect(X(17.1),Y(3.9),1.0*m,1.6*n,14);g.stroke();
 // líneas de panel
 g.strokeStyle='rgba(90,105,125,.20)';g.lineWidth=2.2;for(let x=-33;x<34;x+=3.05){g.beginPath();g.moveTo(X(x),0);g.lineTo(X(x),H);g.stroke()}
 for(const y of[2.0,-2.3,4.2]){g.beginPath();g.moveTo(0,Y(y));g.lineTo(W,Y(y));g.stroke()}
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;t.generateMipmaps=true;t.minFilter=THREE.LinearMipmapLinearFilter;return t}
function wingTex(){const W=2048,H=1024,[c,g]=cvs(W,H);const gr=g.createLinearGradient(0,0,0,H);gr.addColorStop(0,'#dfe5ec');gr.addColorStop(.08,'#c2cad4');gr.addColorStop(.6,'#b4bdc9');gr.addColorStop(1,'#a5afbd');g.fillStyle=gr;g.fillRect(0,0,W,H);
 const r=rng(5);for(let i=0;i<90;i++){g.fillStyle=`rgba(${r()>.5?255:60},${r()>.5?255:70},${r()>.5?255:90},${.02+.03*r()})`;const w=40+200*r(),h=30+130*r();g.fillRect(r()*W,H*.12+r()*H*.65,w,h)}
 g.fillStyle='#e9eef4';g.fillRect(0,0,W,H*.075); // slats
 g.strokeStyle='rgba(50,62,80,.55)';g.lineWidth=3;g.beginPath();g.moveTo(0,H*.10);g.lineTo(W,H*.10);g.stroke();
 g.lineWidth=2;g.strokeStyle='rgba(60,72,92,.30)';for(let i=1;i<26;i++){g.beginPath();g.moveTo(W*i/26,H*.10);g.lineTo(W*i/26,H*.70);g.stroke()}for(const y of[.27,.45,.60]){g.beginPath();g.moveTo(0,H*y);g.lineTo(W,H*y);g.stroke()}
 g.strokeStyle='rgba(35,45,62,.75)';g.lineWidth=4;g.beginPath();g.moveTo(0,H*.72);g.lineTo(W,H*.72);g.stroke();
 for(const[a,b]of[[.05,.30],[.36,.62]]){const n=4;for(let i=0;i<n;i++){g.fillStyle='rgba(120,132,150,.35)';g.fillRect(W*lerp(a,b,i/n)+4,H*.605,W*(b-a)/n-8,H*.11);g.strokeStyle='rgba(35,45,62,.6)';g.strokeRect(W*lerp(a,b,i/n)+4,H*.605,W*(b-a)/n-8,H*.11)}}
 g.strokeStyle='rgba(35,45,62,.7)';g.strokeRect(W*.66,H*.76,W*.24,H*.23);
 g.strokeStyle='rgba(214,60,40,.75)';g.lineWidth=3;g.setLineDash([26,14]);g.beginPath();g.moveTo(W*.02,H*.585);g.lineTo(W*.63,H*.585);g.stroke();g.setLineDash([]);
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;t.flipY=false;return t}
const naca=(c,t)=>5*t*(.2969*Math.sqrt(c)-.126*c-.3516*c*c+.2843*c*c*c-.1036*c*c*c*c);
const camber=(c,m=.018,p=.42)=>c<p?m/(p*p)*(2*p*c-c*c):m/((1-p)*(1-p))*(1-2*p+2*p*c-c*c);
const WS=table([[0,9.8,-7.4,.135,1.8],[.30,1.55,-8.6,.112,1.2],[.65,-7.1,-14.1,.095,0],[1,-15.6,-19.7,.085,-2.4]]); // s: borde ataque, fuga, espesor, torsión
const Z0=2.6,Z1=31.2;
export function wingFrame(s,flex){const[le,te,th,tw]=WS(s),z=lerp(Z0,Z1,s);return{le,te,ch:le-te,th,tw:tw*D2R,z,y:-1.75+(z-Z0)*Math.tan(6.5*D2R)+flex*s*s*3.0}}
function wingPt(s,v,flex){const f=wingFrame(s,flex);const up=v<.5,q=up?1-v*2:(v-.5)*2,c=q*q*(up?1:1)*.0+ (1-Math.cos(q*Math.PI))/2;const y=(up?1:-1)*naca(c,f.th)*f.ch+camber(c)*f.ch;const x=-c*f.ch,ct=Math.cos(f.tw),st=Math.sin(f.tw);
 return new THREE.Vector3(f.le+x*ct+y*st*0,f.y+y*ct+(x+.3*f.ch)*st*1,f.z)}
export function buildPlane({env=null,night=false}={}){
 const G=new THREE.Group(),parts={};
 const paint=new THREE.MeshStandardMaterial({map:liveryTex(),roughness:.34,metalness:.04}),wingM=new THREE.MeshStandardMaterial({map:wingTex(),roughness:.42,metalness:.18}),
 white=new THREE.MeshStandardMaterial({color:C.white,roughness:.34,metalness:.04}),grey=new THREE.MeshStandardMaterial({color:'#8e99a8',roughness:.5,metalness:.35}),lip=new THREE.MeshStandardMaterial({color:'#e8edf3',roughness:.18,metalness:.95}),
 dark=new THREE.MeshStandardMaterial({color:'#12161d',roughness:.7,metalness:.2}),glass=new THREE.MeshStandardMaterial({color:'#0a1420',roughness:.08,metalness:.6}),tire=new THREE.MeshStandardMaterial({color:'#15171b',roughness:.85}),
 navy=new THREE.MeshStandardMaterial({color:C.navy,roughness:.32,metalness:.05}),hot=new THREE.MeshStandardMaterial({color:'#5a5652',roughness:.38,metalness:.85,side:THREE.DoubleSide});
 parts.mats={paint,wingM,white,grey,lip,dark,glass,navy,hot};
 // fuselaje
 const fx=u=>{const a=u*2-1;return -.2+35.2*Math.sign(a)*(1-Math.pow(1-Math.abs(a),1.25))*1};
 const fg=grid(170,64,(u,v)=>fusPoint(clamp(fx(u),-35.4,35),v*TAU-Math.PI/2),{wrapV:true,uv:(u,v,p)=>[(p.x+36)/72,(p.y+4.2)/10.4]});const fus=new THREE.Mesh(fg,paint);G.add(fus);
 // cabina: cristales pegados a la superficie
 const pane=(a,b,c,d,mir)=>{const m=grid(8,6,(u,v)=>{const x=lerp(lerp(a[0],b[0],u),lerp(d[0],c[0],u),v),t=lerp(lerp(a[1],b[1],u),lerp(d[1],c[1],u),v)*D2R;const p=fusPoint(x,mir?Math.PI-t:t,.035);return p});const o=new THREE.Mesh(mir?m:flip(m),glass);G.add(o)};
 for(const mir of[false,true]){pane([30.35,88],[31.85,87.5],[31.75,56],[30.45,60],mir);pane([30.35,57.5],[31.65,53.5],[31.0,36],[30.1,42],mir);const Q=(x,y)=>{const[w,ht,hb,cy]=FUS(x);return[x,Math.asin(clamp((y-cy)/ht,-1,1))/D2R]};pane(Q(29.98,2.44),Q(30.84,1.72),Q(29.62,1.98),Q(29.1,2.62),mir)}
 // carenado ala-fuselaje
 const fair=new THREE.Mesh(new THREE.SphereGeometry(1,40,20),paint.clone());fair.material.map=null;fair.material.color=new THREE.Color('#b4bdca');fair.scale.set(13,1.9,3.75);fair.position.set(-.5,-2.35,0);G.add(fair);
 // alas
 parts.wings=[];const N=46,M=44;for(const side of[1,-1]){const g=grid(N,M,(u,v)=>{const p=wingPt(u,v,0);return new THREE.Vector3(p.x,p.y,p.z*side)},{uv:(u,v)=>{const up=v<.5,q=up?1-v*2:(v-.5)*2;return[u,(1-Math.cos(q*Math.PI))/2]}});if(side<0)flip(g);const m=new THREE.Mesh(g,wingM);G.add(m);
  // winglet
  const wl=grid(10,20,(u,v)=>{const f=wingFrame(1,0),h=u*2.6,ch=lerp(f.ch*.98,1.35,u),le=f.le-u*2.7,up=v<.5,q=up?1-v*2:(v-.5)*2,c=(1-Math.cos(q*Math.PI))/2,t=(up?1:-1)*naca(c,.08)*ch;return new THREE.Vector3(le-c*ch,f.y+h*.92,(f.z+Math.sin(ss(0,.4,u)*.35)*u*2.1+t*-1)*side)});if(side<0)flip(wl);const w2=new THREE.Mesh(wl,navy);G.add(w2);
  parts.wings.push({mesh:m,side,wl:w2,base:g.attributes.position.array.slice(),wlb:wl.attributes.position.array.slice()})}
 // flaps (3 piezas por ala, se extienden atrás y abajo)
 parts.flaps=[];const flapM=new THREE.MeshStandardMaterial({color:'#c4ccd6',roughness:.75,metalness:0}),canoe=new THREE.MeshStandardMaterial({color:'#9aa5b4',roughness:.45,metalness:.2});
 for(const side of[1,-1])for(const[a,b,sc]of[[.035,.295,.20],[.345,.625,.22]])for(const st of[0,1]){const h=new THREE.Group();const g=grid(10,24,(u,v)=>{const s=lerp(a,b,u),f=wingFrame(s,0),ch=f.ch*sc*(st?.55:1),up=v<.5,q=up?1-v*2:(v-.5)*2,c=(1-Math.cos(q*Math.PI))/2,t=(up?1:-1)*naca(c,.13)*ch+camber(c,.03)*ch;return new THREE.Vector3(-c*ch,t,(f.z-wingFrame((a+b)/2,0).z)*side)});if(side<0)flip(g);
  const m=new THREE.Mesh(g,flapM);h.add(m);const f=wingFrame((a+b)/2,0);h.userData={f,side,st,sc,slope:Math.atan2(wingFrame(b,0).te-wingFrame(a,0).te,wingFrame(b,0).z-wingFrame(a,0).z),dih:Math.atan2(wingFrame(b,0).y-wingFrame(a,0).y,wingFrame(b,0).z-wingFrame(a,0).z)};
  // orientar siguiendo el borde de fuga
  const ga=g.attributes.position;for(let i=0;i<ga.count;i++){const z=ga.getZ(i)*side;ga.setX(i,ga.getX(i)+z*Math.tan(h.userData.slope));ga.setY(i,ga.getY(i)+z*Math.tan(h.userData.dih))}g.computeVertexNormals();
  G.add(h);parts.flaps.push(h)}
 for(const side of[1,-1])for(const s of[.09,.22,.40,.55]){const f=wingFrame(s,0),m=new THREE.Mesh(new THREE.SphereGeometry(1,20,12),canoe);m.scale.set(2.5,.34,.26);m.position.set(f.te+1.5,f.y-.55,f.z*side);m.rotation.z=.10;G.add(m);(parts.canoes??=[]).push({m,s,side,y:f.y-.55})}
 // motores
 parts.fans=[];parts.engines=[];const eng=(x,y,z)=>{const e=new THREE.Group();const lathe=(pts,mat,seg=56)=>{const g=new THREE.LatheGeometry(pts.map(p=>new THREE.Vector2(p[1],p[0])),seg);const m=new THREE.Mesh(g,mat);m.rotation.z=-Math.PI/2;return m};
  // perfil: x hacia delante (0 = boca)
  const o=new THREE.Group();const nav=lathe([[-4.9,1.12],[-4.6,1.22],[-3.6,1.46],[-2.4,1.62],[-1.2,1.63],[-.45,1.55],[-.14,1.46]],white);nav.material=new THREE.MeshStandardMaterial({color:C.navy,roughness:.28,metalness:.08,side:THREE.DoubleSide});o.add(nav);
  o.add(lathe([[-.14,1.46],[-.03,1.40],[.02,1.33],[0,1.27],[-.12,1.215],[-.30,1.20]],lip));const duct=lathe([[-.30,1.20],[-.7,1.215],[-1.15,1.24],[-1.5,1.25]],new THREE.MeshStandardMaterial({color:'#2b323d',roughness:.6,metalness:.3,side:THREE.DoubleSide}));o.add(duct);
  const st=lathe([[-2.15,1.628],[-1.95,1.634]],new THREE.MeshStandardMaterial({color:C.amber,roughness:.3,side:THREE.DoubleSide}));st.scale.set(1,1.004,1);st.scale.set(1.004,1,1.004);o.add(st);
  o.add(lathe([[-6.5,.62],[-5.9,.78],[-4.9,.96],[-4.2,1.02]],hot));o.add(lathe([[-7.5,.02],[-7.1,.16],[-6.5,.40],[-6.2,.46]],hot));
  const disc=new THREE.Mesh(new THREE.CircleGeometry(1.24,48),dark);disc.rotation.y=Math.PI/2;disc.position.x=-1.45;o.add(disc);
  const fan=new THREE.Group();const NB=24,bm=new THREE.MeshStandardMaterial({color:'#aab5c4',roughness:.38,metalness:.55,side:THREE.DoubleSide});const bg=grid(7,3,(u,v)=>{const r=lerp(.34,1.21,u),tw=lerp(.35,.95,u),w=lerp(.085,.205,Math.sin(u*1.75)),q=(v-.5)*w*2,sk=u*u*.12;return new THREE.Vector3(-1.18+Math.cos(tw)*q*.9-sk*.4,r,Math.sin(tw)*q+sk)});
  for(let i=0;i<NB;i++){const b=new THREE.Mesh(bg,bm);b.rotation.x=i/NB*TAU;fan.add(b)}
  const [sc,sg]=cvs(256,256);sg.fillStyle='#39424f';sg.fillRect(0,0,256,256);sg.strokeStyle='#f3f6fa';sg.lineWidth=17;sg.beginPath();for(let a=0;a<TAU*1.05;a+=.05){const r=14+a*15.5;sg[a?'lineTo':'moveTo'](128+Math.cos(a)*r,128+Math.sin(a)*r)}sg.stroke();const stx=new THREE.CanvasTexture(sc);stx.colorSpace=THREE.SRGBColorSpace;
  const sp=grid(12,28,(u,v)=>{const a=v*TAU,r=.40*Math.pow(u,.62);return new THREE.Vector3(-.66-u*.52,r*Math.cos(a),r*Math.sin(a))},{uv:(u,v)=>{const a=v*TAU,r=Math.pow(u,.62)*.5;return[.5+r*Math.cos(a),.5+r*Math.sin(a)]}});const sm=new THREE.Mesh(sp,new THREE.MeshStandardMaterial({map:stx,roughness:.35,metalness:.3,side:THREE.DoubleSide}));fan.add(sm);o.add(fan);parts.fans.push(fan);
  if(!parts.blurTex){const[c2,q]=cvs(256,256);q.translate(128,128);const rr=rng(8);const g2=q.createRadialGradient(0,0,36,0,0,126);g2.addColorStop(0,'rgba(150,164,184,.0)');g2.addColorStop(.12,'rgba(150,164,184,.75)');g2.addColorStop(.75,'rgba(176,190,210,.62)');g2.addColorStop(1,'rgba(60,70,86,.72)');q.fillStyle=g2;q.beginPath();q.arc(0,0,126,0,TAU);q.fill();for(let i=0;i<150;i++){const a=rr()*TAU,w=.01+.05*rr();q.fillStyle=`rgba(${rr()>.5?'255,255,255':'20,28,40'},${.05+.10*rr()})`;q.beginPath();q.moveTo(0,0);q.arc(0,0,126,a,a+w);q.fill()}parts.blurTex=new THREE.CanvasTexture(c2);parts.blurTex.colorSpace=THREE.SRGBColorSpace;parts.blurs=[]}
  const bd=new THREE.Mesh(new THREE.CircleGeometry(1.21,48),new THREE.MeshStandardMaterial({map:parts.blurTex,transparent:true,opacity:0,roughness:.5,metalness:.3,depthWrite:false}));bd.rotation.y=Math.PI/2;bd.position.x=-1.0;o.add(bd);parts.blurs.push(bd);
  // pilón
  const py=grid(8,14,(u,v)=>{const a=v*TAU,w=.26*(1-.3*u);const x0=lerp(-1.0,-5.0,Math.pow(u,1.25)),x1=lerp(-6.1,-11.5,u),yy=lerp(1.2,3.05,u);return new THREE.Vector3(lerp(x0,x1,.5-.5*Math.cos(a)),yy,Math.sin(a)*w)},{wrapV:true});const pm=new THREE.Mesh(py,new THREE.MeshStandardMaterial({color:'#c3ccd8',roughness:.4,side:THREE.DoubleSide}));o.add(pm);
  e.add(o);e.position.set(x,y,z);e.rotation.z=.03;G.add(e);parts.engines.push({g:e,y,s:(Math.abs(z)-Z0)/(Z1-Z0),z});return e};
 for(const s of[1,-1]){eng(7.6,-3.72,11.9*s);eng(-.6,-2.72,21.3*s)}
 // cola
 const vt=grid(18,28,(u,v)=>{const h=u*10.6,le=lerp(-20.2,-31.0,u),te=lerp(-32.6,-35.6,u),ch=le-te,up=v<.5,q=up?1-v*2:(v-.5)*2,c=(1-Math.cos(q*Math.PI))/2;return new THREE.Vector3(le-c*ch,2.1+h,(up?1:-1)*naca(c,.10)*ch)},{uv:(u,v)=>{const up=v<.5,q=up?1-v*2:(v-.5)*2;return[(1-Math.cos(q*Math.PI))/2,u]}});
 const [tc,tg]=cvs(1024,1024);{ // el emblema se dibuja en metros reales y se proyecta a la deriva (sin deformarse)
  const K=64,[ec,g]=cvs(17*K,11*K);g.scale(K,-K);g.translate(36.5,-10.8);const l=g.createLinearGradient(-36,0,-22,10);l.addColorStop(0,'#123c86');l.addColorStop(1,C.navy);g.fillStyle=l;g.fillRect(-40,-1,24,14);
  const sg=g.createRadialGradient(-31.6,7.5,.2,-31.6,7.5,1.75);sg.addColorStop(0,'#ffe08a');sg.addColorStop(1,C.amber2);g.fillStyle=sg;g.beginPath();g.arc(-31.7,7.35,1.62,0,TAU);g.fill();
  for(let i=0;i<3;i++){g.fillStyle=i==1?C.amber2:C.amber;const d=i*1.25;g.beginPath();g.moveTo(-20,1.1-d);g.bezierCurveTo(-26,1.7-d,-30.5,3.6-d,-37,8.0-d*1.02);g.lineTo(-37,7.35-d*1.02);g.bezierCurveTo(-30.5,3.0-d,-26,1.2-d,-20,.95-d);g.fill()}
  const E=g.getImageData(0,0,17*K,11*K),O=tg.createImageData(1024,1024);for(let j=0;j<1024;j++){const u=1-j/1024,le=lerp(-20.2,-31.0,u),te=lerp(-32.6,-35.6,u);for(let i=0;i<1024;i++){const c=i/1024,x=le-c*(le-te),y=u*10.6;const ex=clamp(Math.round((x+36.5)*K),0,17*K-1),ey=clamp(Math.round((10.8-y)*K),0,11*K-1),q=(ey*17*K+ex)*4,o=(j*1024+i)*4;const rud=Math.abs(c-.70)<.0035?.55:1;for(let k=0;k<3;k++)O.data[o+k]=E.data[q+k]*rud;O.data[o+3]=255}}tg.putImageData(O,0,0)}
 const vtt=new THREE.CanvasTexture(tc);vtt.colorSpace=THREE.SRGBColorSpace;const vtm=new THREE.Mesh(vt,new THREE.MeshStandardMaterial({map:vtt,roughness:.32,metalness:.05,side:THREE.DoubleSide}));G.add(vtm);
 for(const side of[1,-1]){const g=grid(14,24,(u,v)=>{const z=lerp(.6,11.2,u),le=lerp(-24.6,-32.0,u),te=lerp(-32.4,-34.6,u),ch=le-te,up=v<.5,q=up?1-v*2:(v-.5)*2,c=(1-Math.cos(q*Math.PI))/2;return new THREE.Vector3(le-c*ch,1.35+(z)*.13+(up?1:-1)*naca(c,.095)*ch,z*side)});if(side<0)flip(g);G.add(new THREE.Mesh(g,new THREE.MeshStandardMaterial({color:'#d3dae3',roughness:.4,metalness:.1})))}
 // tren de aterrizaje
 const gear=new THREE.Group();parts.gear=gear;const leg=(x,y0,z,len,bog)=>{const g=new THREE.Group();const c=new THREE.Mesh(new THREE.CylinderGeometry(.16,.13,len,14),grey);c.position.y=-len/2;g.add(c);const d=new THREE.Mesh(new THREE.CylinderGeometry(.08,.08,len*.8,10),lip);d.position.set(-.5,-len*.42,0);d.rotation.z=-.5;g.add(d);
  for(const a of bog?[.78,-.78]:[0])for(const s of[.42,-.42]){const w=new THREE.Mesh(new THREE.CylinderGeometry(bog?.62:.6,bog?.62:.6,.44,28),tire);w.rotation.x=Math.PI/2;w.position.set(a,-len,s);g.add(w);const h=new THREE.Mesh(new THREE.CylinderGeometry(.28,.28,.47,18),lip);h.rotation.x=Math.PI/2;h.position.copy(w.position);g.add(h)}
  if(bog){const b=new THREE.Mesh(new THREE.BoxGeometry(1.8,.2,.2),grey);b.position.y=-len;g.add(b)}g.position.set(x,y0,z);gear.add(g);return g};
 leg(26.2,-2.6,0,2.75,false);leg(-1.4,-2.8,5.4,2.55,true);leg(-1.4,-2.8,-5.4,2.55,true);leg(-4.4,-2.9,1.9,2.45,true);leg(-4.4,-2.9,-1.9,2.45,true);G.add(gear);parts.groundY=-5.98;
 // luces
 const glow=(()=>{const[c,g]=cvs(128,128);const l=g.createRadialGradient(64,64,0,64,64,64);l.addColorStop(0,'rgba(255,255,255,1)');l.addColorStop(.12,'rgba(255,255,255,.75)');l.addColorStop(.35,'rgba(255,255,255,.18)');l.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=l;g.fillRect(0,0,128,128);return new THREE.CanvasTexture(c)})();
 const L=(x,y,z,col,s)=>{const m=new THREE.Sprite(new THREE.SpriteMaterial({map:glow,color:col,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,depthTest:true}));m.position.set(x,y,z);m.scale.setScalar(s);G.add(m);return m};
 const tip=wingFrame(1,0);parts.lights={red:L(tip.le+.2,tip.y+.1,-tip.z-.2,'#ff3a2a',3),green:L(tip.le+.2,tip.y+.1,tip.z+.2,'#39ff7a',3),strobe:[L(tip.te-.3,tip.y,tip.z,'#ffffff',9),L(tip.te-.3,tip.y,-tip.z,'#ffffff',9)],beacon:L(4,-3.6,0,'#ff3020',6),land:[L(9.6,-1.5,3.6,'#fff3d6',9),L(9.6,-1.5,-3.6,'#fff3d6',9),L(26.4,-3.4,0,'#fff3d6',6)],glow};
 G.traverse(o=>{if(o.isMesh&&env){o.material.envMap=env}});
 // estado animable
 const st={flex:0,flap:0,gear:1,fan:0,blur:0,strobe:0,beacon:0,land:0,nav:1};
 G.userData={parts,set(q){Object.assign(st,q);const fl=st.flex;
  for(const w of parts.wings){const a=w.mesh.geometry.attributes.position,b=w.base;for(let i=0;i<a.count;i++){const s=(Math.abs(b[i*3+2])-Z0)/(Z1-Z0);a.array[i*3+1]=b[i*3+1]+fl*s*s*3}a.needsUpdate=true;if(w._f!==fl){w.mesh.geometry.computeVertexNormals();w._f=fl}w.wl.position.y=fl*3;w.wl.rotation.x=0}
  for(const h of parts.flaps){const{f,side,st:k,sc}=h.userData,s=(f.z-Z0)/(Z1-Z0),q=st.flap,ch=f.ch*sc;const a=(k?.95:.62)*q;const x0=f.te+ch*(k?.62:1.02),y0=f.y+fl*s*s*3+(k?.02:.03)*f.ch*0+ch*.10;h.position.set(x0-q*ch*(k?1.36:.78),y0-q*ch*(k?.80:.26)-(1-q)*.02,f.z*side);h.quaternion.setFromAxisAngle(new THREE.Vector3(side*Math.tan(h.userData.slope),side*Math.tan(h.userData.dih),1).normalize(),a)}
  for(const c of parts.canoes){c.m.position.y=c.y+fl*c.s*c.s*3-st.flap*.25;c.m.rotation.z=.10+st.flap*.22}
  for(const e of parts.engines)e.g.position.y=e.y+fl*e.s*e.s*3;
  for(const f of parts.fans)f.rotation.x=st.fan;for(const f of parts.blurs){f.visible=st.blur>.01;f.material.opacity=st.blur;f.rotation.z=st.fan*.13}
  gear.visible=st.gear>.01;gear.position.y=(1-st.gear)*2.6;gear.scale.y=1;
  const l=parts.lights;for(const s of l.strobe){s.material.opacity=st.strobe;s.position.y=tip.y+fl*3}l.red.position.y=l.green.position.y=tip.y+.1+fl*3;l.red.material.opacity=l.green.material.opacity=st.nav;l.beacon.material.opacity=st.beacon;for(const s of l.land)s.material.opacity=st.land}};
 G.userData.set({});return G}
