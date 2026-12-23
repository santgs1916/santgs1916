import sys;from herr import *;from herr import _P
import soundfile as sf
from scipy.ndimage import minimum_filter1d,maximum_filter1d
def dB(x):return 10**(x/20)
v,_=sf.read('../voz/voz.flac');v=np.asarray(v,float);v=v if v.ndim==1 else v.mean(1);v=np.pad(v,(0,max(0,N-len(v))))[:N]
sh,_=sf.read('sfx_golpes.wav');sa,_=sf.read('sfx_ambiente.wav');m,_=sf.read('musica.wav')
# actividad de la voz (0..1) con ataque rápido y salida suave
h=int(.010*SR);e=np.sqrt(np.convolve(v**2,np.ones(int(.03*SR))/int(.03*SR),'same'))[::h];ed=20*np.log10(e+1e-6);a=np.clip((ed+42)/16,0,1);a=maximum_filter1d(a,9);o=np.zeros_like(a);c=0
for i,x in enumerate(a):c+=(x-c)*(.55 if x>c else .045);o[i]=c
act=np.interp(np.arange(N),np.arange(len(o))*h,o)
def TL_w(i,k,o):return _P[i]['w'][k]['a']+o
def split(x,f0,f1):b=sosfiltfilt(butter(2,[f0/(SR/2),f1/(SR/2)],'band',output='sos'),x,axis=0);return b
GS=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
GM,DM=float(sys.argv[2]) if len(sys.argv)>2 else 0.5,6.5
def duck(x,D,f0=900,f1=5200):q=split(x,f0,f1);return (x-q)*(10**(-(D*.6)*act/20))[:,None]+q*(10**(-(D*1.25)*act/20))[:,None]
s2=duck(sh,2.6)+duck(sa,6.0)
# palabras clave que coinciden con un golpe: se abre un hueco extra en los medios (500-4500 Hz) solo durante la palabra
extra=np.zeros(N)
for a,b,g in((TL_w('c4',8,.0),TL_w('c4',8,.55),6.5),(TL_w('e1',7,-.02),TL_w('e1',8,.16),4.0),(TL_w('d1',4,-.03),TL_w('d1',4,.35),3.0),(TL_w('f3b',1,-.02),TL_w('f3b',2,.10),3.0)):
    q=np.arange(N)/SR;extra=np.maximum(extra,g*np.clip((q-a)/.03+1,0,1)*np.clip((b-q)/.12+1,0,1))
mid=split(s2,500,4500);s2=s2-mid+mid*(10**(-extra/20))[:,None]
mp=split(m,700,5000);m2=(m-mp)*(10**(-(DM*.7)*act/20))[:,None]+mp*(10**(-(DM*1.25)*act/20))[:,None]
s2*=dB(GS);m2*=dB(GM)
# picos de efectos: rodilla suave
def soft(x,th=.55):
    k=np.abs(x);y=np.where(k>th,th+(1-th)*np.tanh((k-th)/(1-th)),k);return np.sign(x)*y
s2=soft(s2,.45)
def lim(x,ceil=-1.3,look=.004,rel=.09):
    c=dB(ceil);up=sg.resample_poly(x,4,1,axis=0);pk=np.abs(up).max(1);pk=pk[:len(pk)//4*4].reshape(-1,4).max(1);pk=np.pad(pk,(0,len(x)-len(pk)));g=np.minimum(1,c/np.maximum(pk,1e-9));L=int(look*SR);g=minimum_filter1d(g,2*L+1);q=g.copy()
    a=np.exp(-1/(rel*SR));gd=20*np.log10(g);
    # liberación exponencial por bloques
    B=48;gb=gd[:len(gd)//B*B].reshape(-1,B).min(1);r=np.empty_like(gb);z=0.;ar=a**B
    for i,w in enumerate(gb):z=w if w<z else w+(z-w)*ar;r[i]=z
    gg=np.interp(np.arange(len(x)),np.arange(len(r))*B+B/2,minimum_filter1d(r,3));w=np.hanning(2*L+1);w/=w.sum();gg=np.convolve(np.pad(gg,L,mode='edge'),w,'valid');gg=np.minimum(gg,0);return x*(10**(gg/20))[:,None],gg
def lufs(x):
    import pyloudnorm as p;return p.Meter(SR).integrated_loudness(x)
def master(x,target=-14.0):
    x=hp(x,30);g=dB(target-lufs(x));y,gr=lim(x*g)
    for _ in range(3):
        d=target-lufs(y)
        if abs(d)<.12:break
        g*=dB(d);y,gr=lim(x*g)
    return y,gr
V=np.stack([v,v],1)*dB(1.5)
try:import pyloudnorm
except ImportError:print('sin pyloudnorm');sys.exit()
print('LUFS voz %.1f  sfx %.1f  musica %.1f'%(lufs(V),lufs(s2),lufs(m2)))
for name,x in(('mix',V+s2+m2),('mix_sin_musica',V+s2)):
    y,gr=master(x);sf.write(name+'.wav',y.astype(np.float32),SR,subtype='FLOAT');up=np.abs(sg.resample_poly(y,4,1,axis=0)).max();print(name,'LUFS %.2f'%lufs(y),'pico real %.2f dBTP'%(20*np.log10(up)),'reduc. máx %.1f dB, media %.2f'%(gr.min(),gr.mean()))
np.savez('stems.npz',v=V[:,0].astype('f4'),s=s2.mean(1).astype('f4'),m=m2.mean(1).astype('f4'))
