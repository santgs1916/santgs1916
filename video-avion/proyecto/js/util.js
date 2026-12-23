export const TAU=Math.PI*2, D2R=Math.PI/180;
export const lerp=(a,b,t)=>a+(b-a)*t, clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const ss=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
export const lin=(a,b,x)=>clamp((x-a)/(b-a));
export const easeOut=(t,p=3)=>1-Math.pow(1-clamp(t),p), easeIn=(t,p=3)=>Math.pow(clamp(t),p);
export const easeIO=t=>{t=clamp(t);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2};
export const back=(t,s=1.70158)=>{t=clamp(t);const c=s+1;return 1+c*Math.pow(t-1,3)+s*Math.pow(t-1,2)};
export const spring=(t,f=3.2,d=6)=>t<=0?0:1-Math.exp(-d*t)*Math.cos(TAU*f*t*.5);
export function rng(seed){let s=seed>>>0||1;return()=>{s=(s+0x6D2B79F5)>>>0;let t=s;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296}}
export function hash(x,y=0,z=0){let h=(x*374761393+y*668265263+z*2147483647)|0;h=Math.imul(h^h>>>13,1274126177);return((h^h>>>16)>>>0)/4294967296}
export function vnoise(x,y,z=0){const xi=Math.floor(x),yi=Math.floor(y),xf=x-xi,yf=y-yi,u=xf*xf*(3-2*xf),v=yf*yf*(3-2*yf);
 return lerp(lerp(hash(xi,yi,z),hash(xi+1,yi,z),u),lerp(hash(xi,yi+1,z),hash(xi+1,yi+1,z),u),v)}
export function fbm(x,y,o=5,z=0){let a=.5,s=0,n=0;for(let i=0;i<o;i++){s+=a*vnoise(x,y,z+i*17);n+=a;a*=.5;x=x*2.03+11.3;y=y*2.03+7.1}return s/n}
// interpolación suave (Catmull-Rom no uniforme, monótona) de tablas [x,v1,v2..]
export function table(rows){rows=rows.slice().sort((a,b)=>a[0]-b[0]);const n=rows.length,m=rows[0].length-1,X=rows.map(r=>r[0]);
 const T=[];for(let k=1;k<=m;k++){const d=[],t=new Array(n);for(let i=0;i<n-1;i++)d.push((rows[i+1][k]-rows[i][k])/(X[i+1]-X[i]));
  t[0]=d[0];t[n-1]=d[n-2];for(let i=1;i<n-1;i++)t[i]=d[i-1]*d[i]<=0?0:3*(X[i+1]-X[i-1])/((2*X[i+1]-X[i]-X[i-1])/d[i-1]+(X[i+1]+X[i]-2*X[i-1])/d[i]);T.push(t)}
 return x=>{x=clamp(x,X[0],X[n-1]);let i=0;while(i<n-2&&x>X[i+1])i++;const h=X[i+1]-X[i],s=(x-X[i])/h,s2=s*s,s3=s2*s;
  return T.map((t,k)=>rows[i][k+1]*(2*s3-3*s2+1)+h*t[i]*(s3-2*s2+s)+rows[i+1][k+1]*(-2*s3+3*s2)+h*t[i+1]*(s3-s2))}}
export function cvs(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d',{willReadFrequently:false})]}
export const rgba=(h,a)=>{const n=parseInt(h.slice(1),16);return`rgba(${n>>16},${n>>8&255},${n&255},${a})`};
export function mix(h1,h2,t){const a=parseInt(h1.slice(1),16),b=parseInt(h2.slice(1),16),f=s=>Math.round(lerp(a>>s&255,b>>s&255,t));return'#'+((1<<24)|(f(16)<<16)|(f(8)<<8)|f(0)).toString(16).slice(1)}
export function rr(c,x,y,w,h,r){c.beginPath();c.roundRect(x,y,w,h,r)}
