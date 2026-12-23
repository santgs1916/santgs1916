// Flujo potencial real alrededor de un perfil Joukowski con condición de Kutta: velocidades, presión y partículas.
import {lerp,clamp,ss,hash,TAU} from './util.js';
const mul=(a,b)=>[a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0]],div=(a,b)=>{const d=b[0]*b[0]+b[1]*b[1];return[(a[0]*b[0]+a[1]*b[1])/d,(a[1]*b[0]-a[0]*b[1])/d]},csqrt=z=>{const r=Math.hypot(z[0],z[1]);let a=Math.sqrt((r+z[0])/2),b=Math.sqrt((r-z[0])/2);if(z[1]<0)b=-b;return[a,b]};
export class Foil{constructor({alpha=8,cx=-.165,cy=.115,wash=9}={}){this.al=alpha*Math.PI/180;this.c=[cx,cy];this.R=Math.hypot(1-cx,cy);this.be=Math.asin(cy/this.R);this.G=4*Math.PI*this.R*Math.sin(this.al+this.be);this.e=[Math.cos(this.al),Math.sin(this.al)];this.wash=Math.tan(wash*Math.PI/180);
  this.shape=[];for(let i=0;i<=160;i++){const a=i/160*TAU-this.be;const z=[this.c[0]+this.R*Math.cos(a),this.c[1]+this.R*Math.sin(a)],w=div([1,0],z);this.shape.push(this.toD([z[0]+w[0],z[1]+w[1]]))}}
 toD(z){return[z[0]*this.e[0]+z[1]*this.e[1],-z[0]*this.e[1]+z[1]*this.e[0]]}      // al marco con viento horizontal
 toF(p){return[p[0]*this.e[0]-p[1]*this.e[1],p[0]*this.e[1]+p[1]*this.e[0]]}
 zeta(z){const q=csqrt([z[0]*z[0]-z[1]*z[1]-4,2*z[0]*z[1]]);const a=[(z[0]+q[0])/2,(z[1]+q[1])/2],b=[(z[0]-q[0])/2,(z[1]-q[1])/2];return Math.hypot(a[0]-this.c[0],a[1]-this.c[1])>Math.hypot(b[0]-this.c[0],b[1]-this.c[1])?a:b}
 // velocidad en el marco de pantalla (viento = (1,0))
 vel(x,y,w=true){const z=this.toF([x,y]),q=this.zeta(z),d=[q[0]-this.c[0],q[1]-this.c[1]];const r=Math.hypot(d[0],d[1]);if(r<this.R*.995)return null;const d2=mul(d,d);let a=[this.e[0],-this.e[1]];const b=div([this.R*this.R*this.e[0],this.R*this.R*this.e[1]],d2);a=[a[0]-b[0],a[1]-b[1]];const g=div([0,this.G/TAU],d);a=[a[0]+g[0],a[1]+g[1]];const q2=mul(q,q),j=div([1,0],q2),dz=[1-j[0],-j[1]];const m=dz[0]*dz[0]+dz[1]*dz[1];if(m<1e-5)return null;a=div(a,dz);const u=a[0],v=-a[1];// girar al marco de pantalla
  let X=u*this.e[0]+v*this.e[1],Y=-u*this.e[1]+v*this.e[0];if(w)Y-=this.wash*ss(1.2,3.6,x);return[X,Y]}
 // líneas de corriente integradas en el tiempo
 lines({y0=-5.4,y1=5.4,n=64,x0=-4.6,dt=.02,T=11}={}){const L=[];for(let i=0;i<n;i++){let x=x0,y=lerp(y0,y1,(i+.5)/n);const A=[];let ok=true;for(let k=0;k*dt<T;k++){const v=this.vel(x,y);if(!v){ok=false;break}A.push(x,y,Math.hypot(v[0],v[1]));const h=dt,v2=this.vel(x+v[0]*h/2,y+v[1]*h/2)||v;x+=v2[0]*h;y+=v2[1]*h;if(x>6.2)break}L.push({y0:lerp(y0,y1,(i+.5)/n),a:new Float32Array(A),n:A.length/3,ok})}return{L,dt}}
 // campo de Cp en una rejilla
 cp(nx,ny,X0,X1,Y0,Y1){const o=new Float32Array(nx*ny);for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const v=this.vel(lerp(X0,X1,(i+.5)/nx),lerp(Y1,Y0,(j+.5)/ny),false);o[j*nx+i]=v?1-Math.min(9,v[0]*v[0]+v[1]*v[1]):NaN}return o}}
