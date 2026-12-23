// Modelado "tipo arcilla": formas implícitas con unión suave convertidas en malla (surface nets)
import * as THREE from 'three';
export const smin=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25};
export const smax=(a,b,k)=>-smin(-a,-b,k);
export const sph=(p,c,r)=>Math.hypot(p[0]-c[0],p[1]-c[1],p[2]-c[2])-r;
export const ell=(p,c,r)=>{const x=(p[0]-c[0]),y=(p[1]-c[1]),z=(p[2]-c[2]);const k0=Math.hypot(x/r[0],y/r[1],z/r[2]),k1=Math.hypot(x/(r[0]*r[0]),y/(r[1]*r[1]),z/(r[2]*r[2]));return k1<1e-9?-Math.min(...r):k0*(k0-1)/k1};
export const cap=(p,a,b,r0,r1=r0)=>{const bx=b[0]-a[0],by=b[1]-a[1],bz=b[2]-a[2],px=p[0]-a[0],py=p[1]-a[1],pz=p[2]-a[2];const h=Math.max(0,Math.min(1,(px*bx+py*by+pz*bz)/(bx*bx+by*by+bz*bz)));return Math.hypot(px-bx*h,py-by*h,pz-bz*h)-(r0+(r1-r0)*h)};
export const box=(p,c,h,r)=>{const x=Math.abs(p[0]-c[0])-h[0]+r,y=Math.abs(p[1]-c[1])-h[1]+r,z=Math.abs(p[2]-c[2])-h[2]+r;return Math.hypot(Math.max(x,0),Math.max(y,0),Math.max(z,0))+Math.min(Math.max(x,y,z),0)-r};
export const chain=(p,pts,rs,k=.02)=>{let d=1e9;for(let i=0;i<pts.length-1;i++)d=smin(d,cap(p,pts[i],pts[i+1],rs[i],rs[i+1]),k);return d};
export function mesh(f,lo,hi,step,colF=null){const n=[0,1,2].map(i=>Math.ceil((hi[i]-lo[i])/step)),sx=n[0]+1,sy=n[1]+1,sz=n[2]+1,V=new Float32Array(sx*sy*sz);const at=(i,j,k)=>i+sx*(j+sy*k);const p=[0,0,0];
 for(let k=0;k<sz;k++)for(let j=0;j<sy;j++){let i=0;while(i<sx){p[0]=lo[0]+i*step;p[1]=lo[1]+j*step;p[2]=lo[2]+k*step;const v=f(p);V[at(i,j,k)]=v;/* salto seguro */let m=Math.floor(Math.abs(v)*.55/step)-1;i++;while(m>0&&i<sx){V[at(i,j,k)]=v;m--;i++}}}
 const id=new Int32Array(sx*sy*sz).fill(-1),P=[],N=[],C=[],I=[];const E=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]];const e=step*.35;
 for(let k=0;k<n[2];k++)for(let j=0;j<n[1];j++)for(let i=0;i<n[0];i++){const v=[];let s=0;for(let q=0;q<8;q++){const x=V[at(i+(q&1),j+(q>>1&1),k+(q>>2&1))];v.push(x);if(x<0)s++}if(s===0||s===8)continue;let X=0,Y=0,Z=0,m=0;for(const[a,b]of E){if((v[a]<0)===(v[b]<0))continue;const t=v[a]/(v[a]-v[b]);X+=(a&1)+((b&1)-(a&1))*t;Y+=(a>>1&1)+((b>>1&1)-(a>>1&1))*t;Z+=(a>>2&1)+((b>>2&1)-(a>>2&1))*t;m++}
  const w=[lo[0]+(i+X/m)*step,lo[1]+(j+Y/m)*step,lo[2]+(k+Z/m)*step];const g=w=>{const a=f([w[0]+e,w[1],w[2]])-f([w[0]-e,w[1],w[2]]),b=f([w[0],w[1]+e,w[2]])-f([w[0],w[1]-e,w[2]]),c=f([w[0],w[1],w[2]+e])-f([w[0],w[1],w[2]-e]),l=Math.hypot(a,b,c)||1;return[a/l,b/l,c/l]};let q=g(w);const d=f(w);w[0]-=q[0]*d;w[1]-=q[1]*d;w[2]-=q[2]*d;q=g(w);id[at(i,j,k)]=P.length/3;P.push(...w);N.push(...q);if(colF)C.push(...colF(w,q))}
 const quad=(a,b,c,d,fl)=>{if(a<0||b<0||c<0||d<0)return;fl?I.push(a,c,b,b,c,d):I.push(a,b,c,b,d,c)};
 for(let k=1;k<n[2];k++)for(let j=1;j<n[1];j++)for(let i=1;i<n[0];i++){const v=V[at(i,j,k)]<0;if(i<n[0]&&v!==(V[at(i+1,j,k)]<0))quad(id[at(i,j-1,k-1)],id[at(i,j,k-1)],id[at(i,j-1,k)],id[at(i,j,k)],!v);if(v!==(V[at(i,j+1,k)]<0))quad(id[at(i-1,j,k-1)],id[at(i,j,k-1)],id[at(i-1,j,k)],id[at(i,j,k)],v);if(v!==(V[at(i,j,k+1)]<0))quad(id[at(i-1,j-1,k)],id[at(i,j-1,k)],id[at(i-1,j,k)],id[at(i,j,k)],!v)}
 const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.Float32BufferAttribute(P,3));G.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));if(colF)G.setAttribute('color',new THREE.Float32BufferAttribute(C,3));G.setIndex(I);return G}
export const rgb=h=>{const c=new THREE.Color(h);return[c.r,c.g,c.b]};
export const mixc=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t];
