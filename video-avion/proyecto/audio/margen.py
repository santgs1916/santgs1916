from herr import *;from herr import _P
import soundfile as sf
z=np.load('stems.npz');v,s,m=(z[k].astype(float) for k in 'vsm');b=lambda x:bp(x,500,4000);V,Bd,S_,M_=b(v),b(s+m),b(s),b(m);out=[]
for i,p in _P.items():
    for w in p['w']:
        a,e=int(w['a']*SR),int(max(w['b'],w['a']+.06)*SR);r=lambda x:10*np.log10((x[a:e]**2).mean()+1e-12);out.append((r(V)-r(Bd),i,w.get('t') or w.get('w') or w.get('s'),round(w['a'],2),round(r(S_)-r(M_),1)))
out.sort(key=lambda q:q[0]);[print('  %.1f dB  %s "%s" t=%.2f  (efectos-música %.1f)'%q) for q in out[:9]];print('mediana %.1f dB'%np.median([q[0] for q in out]))
for n in('sfx_golpes','sfx_ambiente','musica','mix'):
    x,_=sf.read(f'{n}.wav');d=np.abs(np.diff(x,2,axis=0)).max(1);k=np.convolve(d,np.ones(960)/960,'same')+1e-4;r=d/k;i=np.argsort(-r)[:2];print(n,'mayor salto relativo',[(round(j/SR,3),round(float(r[j]),1),round(float(d[j]),3)) for j in i])
