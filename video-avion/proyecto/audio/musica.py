from herr import *
import soundfile as sf, functools
M=Bus();S=Bus();PADB=Bus();      # directo, envío a reverb, y capa que respira con el bombo
def dB(x):return 10**(x/20)
def hz(m):return 440*2**((m-69)/12)
def blsaw(f,n,ph0=0.):      # sierra con polyBLEP
    dt=f/SR;p=(np.arange(n)*dt+ph0)%1.0;y=2*p-1;a=p<dt;q=p[a]/dt;y[a]-=q+q-q*q-1;b=p>1-dt;q=(p[b]-1)/dt;y[b]-=q*q+q+q+1;return y
@functools.lru_cache(None)
def pluck(m,d=.9,br=1.0,seed=0):
    f=hz(m);t=T(d);x=sum((1/k**(1.25/br))*np.sin(2*np.pi*f*k*t*(1+.00012*k*k)+k*.7)*np.exp(-t*(3.6+1.9*k*(f/330)**.35)) for k in range(1,13) if f*k<15000);x+=.10*bp(rng(seed+m).standard_normal(len(t)),900,5200)*np.exp(-t/.006);return fade(norm(x,.7),.0015,.05)
@functools.lru_cache(None)
def piano(m,d=3.2):
    f=hz(m);t=T(d);x=0
    for k in range(1,15):
        fk=f*k*np.sqrt(1+.00035*k*k)
        if fk>13000:break
        x=x+(k**-1.45)*(np.sin(2*np.pi*fk*t+k)+.6*np.sin(2*np.pi*fk*1.0011*t+2*k))*(.72*np.exp(-t*(1.2+.55*k)*(f/262)**.4)+.28*np.exp(-t*(.42+.12*k)))
    x+=.05*lp(rng(m).standard_normal(len(t)),1800)*np.exp(-t/.018);return fade(norm(lp(x,5200,1),.7),.003,.25)
@functools.lru_cache(None)
def pad(notes,d,cut0=700,cut1=1500,seed=0,at=.5,rl=.6):
    n=int((d+rl)*SR);r=rng(seed+sum(notes));L=np.zeros(n);R_=np.zeros(n)
    for m in notes:
        for j in range(6):
            det=2**(r.uniform(-9,9)/1200);y=blsaw(hz(m)*det,n,r.random());p=r.uniform(-.9,.9);a=(p+1)*np.pi/4;L+=y*np.cos(a);R_+=y*np.sin(a)
    x=np.stack([L,R_],1)/(len(notes)*3);t=np.arange(n)/SR
    a=lp(x,cut0);b=lp(x,cut1);w=np.interp(t,[0,d*.6,d+rl],[0,1,.6])[:,None];x=a*(1-w)+b*w;return x*np.interp(t,[0,at,d,d+rl],[0,1,1,0])[:,None]
@functools.lru_cache(None)
def bass(m,d):
    n=int(d*SR);t=np.arange(n)/SR;f=hz(m);x=np.sin(2*np.pi*f*t)+.55*np.sin(4*np.pi*f*t+.4)+.35*lp(blsaw(f,n),620)+.22*np.sin(6*np.pi*f*t);return fade(sat(norm(x,.8),1.6)*np.interp(t,[0,.008,d*.75,d],[0,1,.72,0]),.003,.03)
def kick():
    t=T(.36);x=np.sin(phase(48+112*np.exp(-t/.030)))*np.exp(-t/.105)+.35*np.sin(phase(150+240*np.exp(-t/.02)))*np.exp(-t/.035)+.18*bp(rng(1).standard_normal(len(t)),1800,6000)*np.exp(-t/.004);return fade(norm(sat(x,1.7),.9),.001,.04)
def hat(o=False,s=0):
    d=.22 if o else .06;t=T(d);return fade(norm(hp(rng(2+s).standard_normal(len(t)),7200)*np.exp(-t/(.07 if o else .014)),.6),.001,.01)
def clap(s=0):
    t=T(.24);r=rng(3+s);e=sum(np.where(t>=a,np.exp(-(t-a)/.007),0) for a in(0,.011,.021))+.75*np.where(t>=.028,np.exp(-(t-.028)/.055),0);return fade(norm(bp(r.standard_normal(len(t)),950,5200)*e,.7),.001,.02)
def snap(s=0):
    t=T(.12);return fade(norm(bp(rng(4+s).standard_normal(len(t)),1700,4200,1)*np.exp(-t/.018)+.4*np.sin(2*np.pi*1900*t)*np.exp(-t/.010),.6),.0008,.01)
def shak(s):
    t=T(.075);return fade(norm(bp(rng(5+s).standard_normal(len(t)),5200,12000,1)*np.interp(t,[0,.022,.075],[0,1,0]),.5),.002,.01)
K_=kick();kicks=[]
def put(y,t,g,pan=0,s=0,b=None):
    (b or M).add(y,t,dB(g),pan)
    if s:S.add(y,t,dB(g)*s,pan)
def k(t,g=-13):put(K_,t,g);kicks.append(t)
# acordes: (bajo, notas de colchón, notas de arpegio)
C={'Am':(45,(57,60,64,71),(69,72,76,79,83)),'F':(41,(57,60,65,67),(69,72,77,79,84)),'C':(48,(55,60,64,67),(67,72,76,79,84)),'G':(43,(55,59,62,69),(67,71,74,79,81)),'Dm':(50,(57,62,65,69),(69,74,77,81,84)),'E':(40,(56,59,64,71),(68,71,76,80,83)),'Fb':(41,(53,60,64,69,72),(72,76,77,81,84)),'Cb':(36,(55,60,64,71,74),(72,76,79,83,86))}
ARP=[0,2,1,3,2,4,3,1]
def seccion(t0,t1,prog,nivel,semilla,arp='pluck',ga=-21,gb=-17,gp=-27,gk=-13.5,perc=1,pal=0,hatg=-31,oct=0):
    """prog = lista de acordes, cada uno dura medio compás (2 tiempos)"""
    h=(t1-t0)/len(prog);b=h/2;st=h/8;r=rng(semilla)
    for i,ch in enumerate(prog):
        ba,pn,an=C[ch];t=t0+i*h;last=i==len(prog)-1
        if gp is not None:put(pad(pn,round(h,3),600+500*nivel*i/len(prog),1100+900*nivel*i/len(prog),semilla,at=.12 if i else .02,rl=.35),t,gp,0,.30,PADB)
        if gb is not None:
            for j,(o,dd) in enumerate(((0,1.4),(3,.8),(4,1.4),(6,.8)) if perc else ((0,6),)):put(bass(ba+(12 if j==3 else 0),st*dd*.96+.02),t+o*st,gb-(0 if j%2==0 else 2),0,0,PADB)
        if ga is not None:
            for j in range(8):
                m=an[ARP[j]]+oct;v=(0,-5,-2.5,-6,-1,-5,-3,-6)[j]+r.uniform(-.8,.8);fn=pluck(m,.9,1.0+.35*nivel) if arp=='pluck' else bell(hz(m),.9,.25);put(fn,t+j*st+r.uniform(-.003,.003),ga+v,.55*np.sin(j*1.3+i),.35)
        if perc:
            for j in range(2):
                k(t+j*b,gk)
                if pal and j==1:put(clap(i) if pal>1 else snap(i),t+b,-23 if pal>1 else -25,.08,.35)
            for j in range(4):put(hat(j==3 and i%2==1,j),t+(2*j+1)*st,hatg-(2 if j%2 else 0),.25,.08)
            if perc>1:
                for j in range(8):put(shak(j),t+j*st,-35.5-(3 if j%2 else 0),-.35)
        if last and perc:
            for j in range(4):put(snap(20+j),t+h-(4-j)*st*.5,-29+j*1.6,-.2+.13*j,.25)
# ---- gancho: tensión ----
put(pad((33,45,52),2.0,260,900,1,.05,.12),0.0,-21,0,.25);put(pad((45,52,57,60),4.55,300,1500,2,1.2,.10),0.0,-25.5,0,.3)
b=.262
for i in range(8):put(bass(33 if i%4 else 45,.17),i*b,-18.5+i*.5,0,0);
for i in range(8,17):put(bass(33 if i%2 else 45,.15),i*b,-20.5)
for i in range(4):k(i*2*b,-15)
for i,m in enumerate((69,72,76,81)):put(piano(m,2.4),2.08+i*.262,-22,-.3+.2*i,.5)
# ---- tablero: curiosidad ----
h=(9.26-4.79)/8;pr=['Am','Am','F','F','Am','Am','E','E']
for i,ch in enumerate(pr):
    ba,pn,an=C[ch];t=4.79+i*h;st=h/4
    for j in range(4):put(pluck(an[(0,2,1,3)[j]],.5,.8),t+j*st,-22-(3 if j%2 else 0),.5*np.sin(j+i),.4)
    put(bass(ba,h*.55),t,-19.5)
    if i<5:put(snap(i),t+2*st,-28,.2,.3)
put(pad((45,57,64,68),1.9,240,700,3,1.0,.2),7.3,-23,0,.3);put(riser(1.25,300,3800,31,(110,220)),8.0,-24,0,.1)
# ---- 1, 2, 3 ----
seccion(9.26,20.64,['Am','Am','F','F','C','C','G','G','Am','G'],.35,11,ga=-22.5,gb=-17.5,gp=-29,pal=0)
seccion(20.64,33.18,['Am','Am','F','F','C','C','G','G','F','F','G'],.6,12,ga=-22,gb=-17.5,gp=-28,perc=2,pal=1)
to=w0('c4',8)-.02
seccion(33.18,to,['Dm','Dm','Am','Am','F','F','C','C','Dm','Dm','F','G'],.95,13,ga=-21.5,gb=-17,gp=-27,perc=2,pal=2)
put(riser(2.6,260,5200,41,(98,392)),to-2.6,-20,0,.15)
q=np.arange(0,1.05,.0655)
for i,z in enumerate(q):put(clap(40+i),to-1.05+z,-33+i*.75,0,.25)
# ---- ¡despegue! acorde abierto ----
for i,(ch,z) in enumerate((('Fb',to),('Cb',to+.93))):
    ba,pn,an=C[ch];put(pad(pn,.93,1500,3600,50+i,.015,.5),z,-17.5,0,.5,PADB);put(bass(ba,.92),z,-14);put(bass(ba+12,.92),z,-18);k(z,-9);put(clap(60+i),z+.465,-20,0,.4);k(z+.465,-13)
    for j in range(8):put(pluck(an[ARP[j]]+0,1.0,1.7),z+j*.116,-18.5,.6*np.sin(j*1.7),.6)
for j,m in enumerate((84,83,79,76)):put(piano(m,2.6),to+j*.232*2,-17.5,-.2+.15*j,.7)
# ---- 4: soñadora, en las nubes ----
pr=['F','F','C','C','G','G','Am','Am','F','F','C','G','G'];h=(62.74-48.39)/13
for i,ch in enumerate(pr):
    ba,pn,an=C[ch];t=48.39+i*h
    put(pad(pn,round(h,3),700,1500+40*i,70+i,.18 if i else .02,.7),t,-23.5,0,.55,PADB);put(bass(ba,h*.95),t,-18.5,0,0,PADB)
    for j in range(8):
        if j in(0,3,6) or (i%2 and j in(2,5)):put(bell(hz(an[(0,1,2,3,4,2,3,1)[j]]+12),1.4,.40,((1,1,1),(2,.25,.6),(4.1,.10,.3))),t+j*h/8,-28.5-(0 if j==0 else 2),.6*np.sin(j*2+i),.7)
    k(t,-16.5);
    if i%2:put(snap(80+i),t,-27,.1,.5)
    for j in range(4):put(hat(False,j),t+(2*j+1)*h/8,-35,.3,.1)
# ---- 5: alarma y corte ----
t0=w0('e1',7)-.02
put(pad((33,45,51,57),1.45,300,1300,90,.01,.04),62.74,-18.5,0,.25)
for i in range(6):
    if 62.74+i*.2683<t0-.05:put(bass(33 if i%2 else 34,.16),62.74+i*.2683,-15.5);k(62.74+i*.2683,-14)
n=int(1.15*SR);q=np.arange(n)/SR;f=np.exp(-q*2.6);x=lp(sum(sg.sawtooth(phase(hz(m)*f)) for m in(45,51,57)),900)*np.exp(-q*2.2);put(fade(norm(x,.6),.004,.2),t0,-21,0,.6)
# ---- planea: vuelve la esperanza ----
tp=w0('e2b',0)-.02
put(pad((53,60,64,69,72),1.35,500,2200,100,.25,.9),tp,-20.5,0,.7);put(bass(41,1.3),tp,-19)
for i,m in enumerate((72,76,79,84,88)):put(piano(m,2.6),tp+i*.13,-21,-.4+.2*i,.8)
tA=70.10;Z=w0('e3',12)-.10;L=['Am','F','C','G','E'];h=(Z-tA)/5
for i,ch in enumerate(L):
    ba,pn,an=C[ch];t=tA+i*h;put(pad(pn,round(h,3),420,900+160*i,110+i,.25,.7),t,-24.5+i*.5,0,.5);put(bass(ba,h*.9),t,-20.5+i*.4)
    for j,o in enumerate((0,2,1,3)):put(piano(an[o]-(0 if j else 12),2.2),t+j*h/4,-22.5-(2 if j%2 else 0),-.35+.2*j,.6)
    if i>=2:
        for j in range(4):k(t+j*h/4,-20+i*1.0)
# aterrizaje -> todos vivos
ps=w0('e3',14)+.30
put(pad((53,57,60,65,67),ps-Z,700,1900,120,.05,.3),Z,-22,0,.5);put(bass(41,ps-Z),Z,-18)
for j,z in enumerate(np.linspace(Z,ps,7)[:-1]):put(piano((65,69,72,77,79,81)[j],1.8),z,-21+j*.4,-.3+.12*j,.6)
put(pad((48,55,60,64,67,72),77.39-ps,1500,3000,121,.01,.4),ps,-17.5,0,.55,PADB);put(bass(36,.98),ps,-14);k(ps,-10.5)
for j,m in enumerate((84,88,91,96,91,88)):put(piano(m,2.4),ps+j*.155,-18.5,.5*np.sin(j*2),.75)
# ---- cierre luminoso ----
ta=w0('f1',5)-.08
seccion(77.39,ta,['F','G'],1.0,130,ga=-19.5,gb=-16,gp=-22,gk=-14,perc=1,pal=0)
put(riser(1.6,400,6000,131,(130,392)),ta-1.6,-22,0,.2)
seccion(ta,83.51,['C','G','Am','F'],1.35,131,ga=-18.5,gb=-15,gp=-20.5,gk=-11.5,perc=2,pal=2,hatg=-29)
for i,m in enumerate((84,83,79,76,76,79,81,84)):put(piano(m,2.6),ta+i*(83.51-ta)/8,-18.5,.35*np.sin(i*2.1),.6)
b1,b2=w0('f3b',0)-.08,w0('f3b',1)-.05
seccion(83.51,b1,['Am','F'],.8,132,ga=-20.5,gb=-16.5,gp=-25,gk=-13.5,perc=2,pal=1)
for z,ch in((b1,'F'),(b2,'G')):
    ba,pn,an=C[ch];put(pad(pn,.55,900,2200,int(z*10),.01,.25),z,-20,0,.4,PADB);put(bass(ba,.5),z,-15);k(z,-11.5);[put(pluck(m,.9,1.5),z+.012*i,-20,(-.4,.4,0,.2,-.2)[i],.5) for i,m in enumerate(an)]
h=(DUR-b2-.66)/2;seccion(b2+.66,DUR,['Am','E'],.5,133,ga=-23,gb=-17.5,gp=-26,gk=-15,perc=1,pal=0)
# ---- mezcla del bus musical ----
pump=np.ones(len(PADB.x));t=np.arange(int(.30*SR))/SR;sh=1-.55*np.exp(-t/.085)
for z in kicks:
    i=int(z*SR);pump[i:i+len(sh)]=np.minimum(pump[i:i+len(sh)],sh[:len(pump)-i])
w=rev(S.x,ir(2.6,.70,4200,seed=25),.42)[:len(M.x)];y=M.x+PADB.x*pump[:,None];y[:len(w)]+=w
y=hp(y,30);y=sat(y*1.0,1.1)/1.0 if np.abs(y).max()>1 else y;y=y[:N];y=fade(y,.002,.12)
# silencio musical dentro del planeo sin motores: solo la cola del corte
sf.write('musica.wav',y.astype(np.float32),SR,subtype='FLOAT');print('musica pico',np.abs(y).max().round(3),'rms',20*np.log10(np.sqrt((y**2).mean())).round(1))
