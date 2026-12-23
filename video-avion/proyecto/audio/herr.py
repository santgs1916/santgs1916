# Herramientas de síntesis: todo el audio (menos la voz) se genera aquí, sin muestras ajenas.
import numpy as np, json, os, scipy.signal as sg
AQUI=os.path.dirname(os.path.abspath(__file__));os.chdir(AQUI)
from scipy.signal import fftconvolve, sosfilt, sosfiltfilt, butter
SR=48000
TL=json.load(open(os.path.join(AQUI,'..','timeline.json')));DUR=TL['dur'];N=int(round(DUR*SR))
_P={p['id']:p for p in TL['ph']}
def P(i):return _P[i]
def w0(i,k):return _P[i]['w'][k]['a']
def T(d):return np.arange(int(d*SR))/SR
def rng(s):return np.random.default_rng(s)
class Bus:
    def __init__(s,tail=3.0):s.x=np.zeros((N+int(tail*SR),2))
    def add(s,y,t,g=1.0,pan=0.0):
        if y is None or len(y)==0:return
        if y.ndim==1:
            a=(pan+1)*np.pi/4;y=np.stack([y*np.cos(a)*1.414,y*np.sin(a)*1.414],1)
        i=int(round(t*SR));j=0
        if i<0:j=-i;i=0
        n=min(len(y)-j,len(s.x)-i)
        if n>0:s.x[i:i+n]+=g*y[j:j+n]
def bp(x,a,b,o=2):return sosfilt(butter(o,[a/(SR/2),min(b,SR*.49)/(SR/2)],'band',output='sos'),x,axis=0)
def lp(x,f,o=2):return sosfilt(butter(o,f/(SR/2),'low',output='sos'),x,axis=0)
def hp(x,f,o=2):return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x,axis=0)
def norm(x,p=1.0):m=np.max(np.abs(x))+1e-9;return x*p/m
def env(t,pts):a,b=zip(*pts);return np.interp(t,a,b)
def expd(t,tau):return np.exp(-t/tau)
def fade(x,a=.004,b=.01):
    n=len(x);w=np.ones(n);i=max(1,int(a*SR));j=max(1,int(b*SR));w[:i]*=np.linspace(0,1,i)[:len(w[:i])];w[-j:]*=np.linspace(1,0,j)[-len(w[-j:]):]
    return x*(w if x.ndim==1 else w[:,None])
def pink(n,seed=0,alpha=.5):
    r=rng(seed);X=np.fft.rfft(r.standard_normal(n));f=np.fft.rfftfreq(n,1/SR);f[0]=f[1] if n>1 else 1;X*=(np.maximum(f,20)/1000)**(-alpha);y=np.fft.irfft(X,n);return y/np.std(y)*.2
def swn(d,fc,bw,amp,seed=0,ch=2,win=1024):
    """ruido con banda móvil: fc(t) en Hz, bw en octavas, amp(t) lineal"""
    n=int(d*SR);out=[]
    for c in range(ch):
        x=rng(seed*7+c).standard_normal(n+win);f,tt,Z=sg.stft(x,SR,nperseg=win,noverlap=win*3//4);F=np.maximum(f,30)[:,None];c0=np.array([fc(q) for q in tt])[None,:];b=np.array([bw(q) if callable(bw) else bw for q in tt])[None,:]
        Z*=np.exp(-.5*(np.log2(F/c0)/b)**2)*np.sqrt(1000/np.maximum(c0,60));_,y=sg.istft(Z,SR,nperseg=win,noverlap=win*3//4);out.append(y[:n])
    t=np.arange(n)/SR;a=np.array([amp(q) for q in np.linspace(0,d,400)]);a=np.interp(t,np.linspace(0,d,400),a);y=np.stack(out,1)*a[:,None]
    return y if ch==2 else y[:,0]
def phase(f):return 2*np.pi*np.cumsum(f)/SR
def panmove(y,p0,p1):
    if y.ndim==2:y=y.copy()
    else:y=np.stack([y,y],1)
    a=(np.linspace(p0,p1,len(y))+1)*np.pi/4;y[:,0]*=np.cos(a)*1.414;y[:,1]*=np.sin(a)*1.414;return y
def ir(d=1.6,tau=.42,damp=3800,seed=5,pre=.012):
    n=int(d*SR);t=np.arange(n)/SR;y=[]
    for c in range(2):
        x=rng(seed+c).standard_normal(n);hi=lp(x,damp);lo=x*.35;q=hi*np.exp(-t/tau)+lo*np.exp(-t/(tau*.35));q=hp(q,180);y.append(np.concatenate([np.zeros(int(pre*SR)),q]))
    y=np.stack(y,1);return y/np.sqrt((y**2).sum(0).mean())
def rev(x,I,wet=1.0):
    if x.ndim==1:x=np.stack([x,x],1)
    return wet*np.stack([fftconvolve(x[:,0],I[:,0]),fftconvolve(x[:,1],I[:,1])],1)
def sat(x,k=1.5):return np.tanh(x*k)/np.tanh(k)
# ---------- piezas ----------
def whoosh(d=.6,f0=300,f1=3200,pk=.6,bw=.9,p0=-.6,p1=.6,seed=1,body=.25):
    y=swn(d,lambda q:f0*(f1/f0)**min(1,q/d),bw,lambda q:(min(1,q/(d*pk))**2.4)*(max(0,1-max(0,q-d*pk)/(d*(1-pk)))**1.7),seed)
    if body:
        t=T(d);y[:len(t)]+=(body*np.sin(phase(np.linspace(70,120,len(t))))*np.interp(t,[0,d*pk,d],[0,1,0])**2)[:,None]*.5
    return panmove(norm(y,.8),p0,p1)
def boom(d=1.3,f0=150,f1=46,tau=.38,click=.5,seed=2,k=2.2):
    t=T(d);f=f1+(f0-f1)*np.exp(-t/.055);x=np.sin(phase(f))*expd(t,tau);x+=.5*np.sin(2*phase(f))*expd(t,tau*.6);x=sat(x,k);n=lp(rng(seed).standard_normal(len(t)),900)*expd(t,.07)*1.3;c=bp(rng(seed+1).standard_normal(len(t)),1500,6000)*expd(t,.008)*click;return fade(norm(x*.9+n*.5+c*.5,.95),.001,.08)
def thud(f=95,d=.45,tau=.11,seed=3,bright=.4):
    t=T(d);x=np.sin(phase(f*.55+f*.75*np.exp(-t/.03)))*expd(t,tau);x+=.45*np.sin(phase(f*1.9+f*np.exp(-t/.03)))*expd(t,tau*.6);n=bp(rng(seed).standard_normal(len(t)),180,1800)*expd(t,.028);return fade(norm(sat(x,1.8)+bright*n,.9),.001,.05)
def pop(f0=420,f1=980,d=.10,tau=.032,br=.25,seed=4):
    t=T(d);f=f0+(f1-f0)*(1-np.exp(-t/.018));x=np.sin(phase(f))*expd(t,tau)+br*np.sin(2*phase(f))*expd(t,tau*.6);return fade(norm(x,.8),.0015,.02)
def bell(f,d=1.4,tau=.45,parts=((1,1,1),(2.0,.45,.7),(3.01,.26,.45),(4.17,.14,.3),(5.43,.09,.2)),at=.002):
    t=T(d);x=sum(a*np.sin(2*np.pi*f*r*t+r)*expd(t,tau*k) for r,a,k in parts);return fade(norm(x,.7),at,.05)
def click(f=2600,d=.03,tau=.004,seed=6,body=700):
    t=T(d);return fade(norm(bp(rng(seed).standard_normal(len(t)),f*.6,f*1.7)*expd(t,tau)*2+.5*np.sin(2*np.pi*body*t)*expd(t,tau*1.6),.8),.0004,.004)
def metal(freqs,d=1.0,tau=.3,seed=7,at=.0006,br=.6):
    t=T(d);r=rng(seed);x=sum((1/(1+i*.35))*np.sin(2*np.pi*f*t+r.uniform(0,6))*expd(t,tau*r.uniform(.5,1.2)/(1+i*.12)) for i,f in enumerate(freqs));x+=br*hp(rng(seed+1).standard_normal(len(t)),3500)*expd(t,.004)*2;return fade(norm(x,.8),at,.04)
def riser(d=2.0,f0=250,f1=5200,seed=8,tone=(110,440),k=2.2):
    y=swn(d,lambda q:f0*(f1/f0)**(q/d),.8,lambda q:(q/d)**k,seed);t=T(d);f=tone[0]*(tone[1]/tone[0])**(t/d);s=sg.sawtooth(phase(f))+sg.sawtooth(phase(f*1.007));s=lp(s,2400)*(t/d)**k*.16;y[:len(t)]+=s[:,None];y*=(1-.35*(.5+.5*np.sin(phase(np.linspace(4,16,len(y)))))[:,None]);return fade(norm(y,.8),.01,.012)
def jet(d,amp,whine=(2300,2300),seed=9,rough=.35,low=1.0,mid=1.0,wh=.10,buzz=.12):
    """reactor: retumbo + rugido + silbido de turbina"""
    n=int(d*SR);t=np.arange(n)/SR;out=[]
    for c in range(2):
        a=lp(pink(n,seed+c,.9),260)*2.6*low;b=bp(pink(n,seed+10+c,.35),320,3600)*1.0*mid;e=1+rough*lp(rng(seed+20).standard_normal(n),14)*38;out.append((a+b)*np.clip(e,.3,2))
    y=np.stack(out,1);f=np.linspace(whine[0],whine[1],n)*(1+.002*np.sin(2*np.pi*5.3*t));ph=phase(f);w=np.sin(ph)+.5*np.sin(1.503*ph)+.3*np.sin(2.01*ph);bz=sg.sawtooth(phase(np.linspace(whine[0],whine[1],n)/19));y+=(wh*w*.5+buzz*bp(bz,250,1800)*.5)[:,None];a=np.interp(t,np.linspace(0,d,len(amp)),amp);return fade(y*a[:,None],.006,.07)
def level(y,db):
    """lleva la potencia del tramo activo a db (dBFS RMS)"""
    e=np.sqrt(np.mean(y**2,axis=1) if y.ndim==2 else y**2);m=e>np.max(e)*.05;r=np.sqrt(np.mean((y[m])**2))+1e-9;return y*10**(db/20)/r
