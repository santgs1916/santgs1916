from herr import *
import sys
B=Bus();R=Bus();A_=Bus();RA=Bus()      # golpes / ambientes, y sus envíos a reverberación
def put(y,t,g=1,pan=0,s=0):
    B.add(y,t,g,pan)
    if s:R.add(y,t,g*s,pan)
def putA(y,t,g=1,pan=0,s=0):
    A_.add(y,t,g,pan)
    if s:RA.add(y,t,g*s,pan)
IR=ir(1.7,.40,4200);IRL=ir(2.8,.80,3000,seed=15)
def dB(x):return 10**(x/20)
# ---- gancho ----
putA(jet(2.25,[.10,.14,.22,.36,.62,1.0,.85],(1500,2500),9,wh=.13)*dB(-7),0,1,s=.10)
put(whoosh(.75,240,2600,.62,1.1,-.1,.1,21,.5),1.55,dB(-6),s=.3)
putA(jet(1.9,[1.0,.62,.36,.22,.13,.07,.03],(1750,1250),33,wh=.10)*dB(-6),2.05,1,s=.12)
put(boom(1.2,120,44,.34,.15,22),2.06,dB(-9),s=.15)
a,b=w0('h1',5)-.08,w0('h1',6)
for i in range(17):put(click(3100+i*60,.02,.003,40+i,900),a+(b-a)*(i/17)**.75,dB(-19),.25*np.sin(i))
put(boom(.9,170,60,.22,.7,23),b,dB(-9),s=.25);put(metal([1240,1860,2510,3340],.7,.18,24),b,dB(-20),s=.5)
# moneda
hit=w0('h1',12)+.20;coin=[2093,3310,4420,5230,6870,8120]
put(metal(coin,.9,.26,25,br=.25),3.22,dB(-13.5),-.2,s=.5)
put(whoosh(.55,1500,420,.75,.7,.0,.1,26,0),hit-.50,dB(-17))
put(metal(coin,1.3,.36,27),hit,dB(-3.5),.05,s=.4);put(thud(240,.18,.03,28,1.2),hit,dB(-14))
put(metal([x*1.012 for x in coin],1.0,.25,29),hit+.36,dB(-7),.1,s=.4)
tt=hit+.44;g=.09
for i in range(16):
    put(metal([x*(1+.004*i) for x in coin],.30,.06,30+i,br=.4),tt,dB(-11-i*1.0),.1);tt+=g;g*=.84
# ---- tablero de aeropuerto ----
def flaps(t0,d,n,g,seed):
    r=rng(seed)
    for k in range(n):
        q=r.random()**1.35;put(click(1500+r.random()*2600,.028,.0035+.002*r.random(),int(r.integers(1e6)),480+r.random()*420),t0+q*d,dB(g)*(.45+.55*r.random())*(1-.55*q),r.uniform(-.7,.7),s=.12)
flaps(4.76,1.35,170,-11.5,50)
for i in range(5):put(thud(210-12*i,.12,.024,60+i,.9),4.92+i*.235,dB(-15),-.3+.15*i,s=.15)
flaps(7.62,.62,70,-11,51)
def lub(t,g):put(thud(74,.32,.085,70,.12),t,dB(g),s=.05);put(thud(62,.30,.075,71,.10),t+.17,dB(g-2.5),s=.05)
for t in(7.84,8.34,8.84):
    lub(t,-6.5);q=T(.085);put(fade(np.sin(2*np.pi*988*q)+.25*np.sin(2*np.pi*1976*q),.004,.02),t,dB(-23),s=.2)
# ---- tarjetas "SECRETO n" ----
def card(t,n,red=False):
    put(whoosh(.42,380,3000,.86,1.0,-.7,.0,80+n,.3),t-.36,dB(-12.5),s=.15)
    put(boom(1.25,150,44 if red else 50,.36,.6,90+n),t,dB(-6.5),s=.22)
    for k in range(4):put(click(1900+250*k,.03,.005,100+n*10+k,620),t+.02+k*.045,dB(-13-k),.1*k,s=.2)
    base=[659.3,740,784,880,466.2][n-1]
    if red:
        q=T(.9);x=(sg.sawtooth(2*np.pi*233.1*q)+sg.sawtooth(2*np.pi*246.9*q)+sg.sawtooth(2*np.pi*116.5*q));put(fade(norm(lp(x,1300)*np.interp(q,[0,.02,.9],[0,1,0])**1.6,.6),.003,.1),t,dB(-14.5),s=.4)
    else:put(bell(base,1.3,.38),t+.03,dB(-19.5),s=.7);put(bell(base*1.5,1.2,.30),t+.11,dB(-22),.2,s=.7)
card(9.26,1);card(20.64,2);card(33.18,3);card(48.39,4);card(62.74,5,True)
# ---- 1. motores ----
putA(jet(1.75,[.35,.8,1,1,1,.95,.8],(1900,2650),110,wh=.24,buzz=.2)*dB(-12),10.08,1,s=.08)
x0=w0('a1',4)-.04
for k in(0,1):put(whoosh(.16,900,5200,.7,.7,-.4+.8*k,.4-.8*k,120+k,0),x0-.06+k*.09,dB(-11),s=.1);put(thud(150-20*k,.22,.05,122+k,1.0),x0+.03+k*.09,dB(-9),s=.12)
q=T(.30);put(fade(norm(lp(sg.square(2*np.pi*138*q)+sg.square(2*np.pi*146*q),1500),.6),.004,.08),x0+.05,dB(-21))
# cohete imposible
put(boom(1.4,130,48,.42,.3,130),11.76,dB(-9),s=.2)
cut=w0('a2',10)-.02;d=cut-11.74+.10
putA(jet(d,[.5,1,1,.96,.98,1,1,1,.9],(900,1150),131,rough=.6,low=1.5,wh=.03,buzz=.22)*dB(-10.5),11.72,1,s=.06)
q=T(1.0);f=np.linspace(280,760,len(q));put(fade(norm(np.sin(phase(f))+.3*np.sin(2*phase(f)),.5)*np.interp(q,[0,.1,.9,1],[0,.8,1,0]),.02,.05),12.02,dB(-26))
put(pop(520,1050),w0('a2',7)-.04,dB(-14),.2,s=.3)
q=T(.75);f=1150*np.exp(-q*1.5)*(1+.012*np.sin(2*np.pi*7*q));put(fade(np.sin(phase(f))*np.interp(q,[0,.05,.6,.75],[0,1,.8,0]),.02,.06)*.6,cut+.16,dB(-23),s=.3)
q=T(.5);f=1100*np.exp(-q*5);put(fade(np.sin(phase(f))+.4*np.sin(1.5*phase(f)),.004,.1)*np.exp(-q*4),cut-.02,dB(-26))
put(swn(.7,lambda s:700*np.exp(-s*2.4)+120,1.2,lambda s:min(1,s/.05)*np.exp(-s*4.2),140),15.12,dB(-9),s=.2);put(thud(70,.5,.14,141,.3),15.14,dB(-10))
# carrera de despegue
putA(jet(3.45,[.45,.6,.72,.82,.9,.97,1,1],(1300,2900),150,wh=.13)*dB(-13),15.46,1,s=.06)
q=T(2.3);f=np.interp(q,[0,2.3],[150,620]);put(fade(norm(bp(sg.sawtooth(phase(f)),200,2400),.5)*np.interp(q,[0,.3,2.2,2.3],[0,.5,1,0]),.05,.05),15.6,dB(-30))
put(bell(1318.5,.9,.24),17.82,dB(-19),.2,s=.4);put(bell(1760,.9,.24),17.92,dB(-20),.25,s=.4)
put(whoosh(1.7,500,4200,.5,.8,-.9,.9,151,.1),18.92,dB(-13.5),s=.3);put(whoosh(1.1,1400,6800,.45,.5,.8,-.8,152,0),19.30,dB(-20),s=.4)
# ---- 2. alas ----
def wind(d,fc,g,seed,bw=.75,ff=.35):
    r=lambda s:fc*(1+ff*np.sin(s*2.1+seed)*np.sin(s*.9));return swn(d,r,bw,lambda s:min(1,s/.25)*min(1,(d-s)/.2),seed)*dB(g)*3.2
putA(wind(2.3,620,-25,160),21.45,1)
def down(t,g=-11,seed=170):put(whoosh(.42,2600,340,.35,.9,.2,.45,seed,.3),t-.05,dB(g),s=.15);put(thud(92,.35,.09,seed+1,.25),t+.12,dB(g+1.5),.3,s=.1)
def up(t,g=-11,seed=180):put(whoosh(.46,340,3600,.6,.9,-.2,.1,seed,.3),t-.10,dB(g),s=.2);put(bell(784,.9,.22),t+.10,dB(g-9),s=.5);put(bell(1174.7,.9,.22),t+.16,dB(g-11),s=.5)
down(w0('b1',7)-.10)
# carro y mano
n=int(4.75*SR);t=np.arange(n)/SR;eng=sum((1/k)*np.sin(2*np.pi*k*(58*t+.35*np.sin(2*np.pi*.4*t))) for k in range(1,9));road=lp(pink(n,190,.7),700)*3;buf=bp(pink(n,191,.3),350,2600)*(1+.8*lp(rng(192).standard_normal(n),8)*45)
c=fade(lp(eng,420)*.16+road*.55,.25,.15);putA(c*dB(-14),23.64,1);putA(np.stack([fade(buf,.3,.15),fade(np.roll(buf,900),.3,.15)],1)*dB(-13.5),23.64,1)
ti,tr=w0('b2',9)-.05,w0('b2',11)-.12
put(whoosh(.85,420,1900,.55,.7,.3,-.2,193,.1),ti-.08,dB(-12),s=.1);up(tr,-9.5,194)
q=T(.55);f=np.interp(q,[0,.55],[260,620])*(1+.05*np.sin(2*np.pi*11*q)*np.exp(-q*3));put(fade(np.sin(phase(f))+.3*np.sin(2*phase(f)),.01,.12)*np.interp(q,[0,.05,.55],[0,1,0])*.6,tr,dB(-21),s=.25)
putA(wind(4.75,560,-25.5,200),28.36,1)
td,tu=w0('b3',9)-.10,w0('b3',15)-.10
for k in range(3):put(whoosh(.36,2700-k*200,330,.35,.9,.1+.2*k,.3+.2*k,201+k,.2),td-.04+k*.07,dB(-13.5),s=.12)
put(thud(88,.4,.1,205,.25),td+.14,dB(-10),.3,s=.1);up(tu,-8.5,206);put(boom(.8,150,62,.2,.3,208),tu+.05,dB(-12),s=.2)
# ---- 3. presión ----
q=T(2.0);hum=np.sin(2*np.pi*98*q)+.6*np.sin(2*np.pi*147.4*q)+.4*np.sin(2*np.pi*196.9*q);put(fade(hum*np.interp(q,[0,.5,.58,2],[.2,1,.25,.0]),.05,.2)*.3,34.05,dB(-15))
tc=w0('c1',4)-.02;r=rng(210)
put(boom(.7,170,70,.16,.8,211),tc,dB(-8),s=.15)
res=[640,910,1370,1880,2460,3150,4020,5230]
for k in range(46):
    t1=tc+.42*r.random()**1.6;f=r.choice(res)*r.uniform(.92,1.08);put(metal([f,f*1.47,f*2.13,f*2.9],.12,.018+.03*r.random(),int(r.integers(1e6)),br=1.2),t1,dB(-15)*(.35+.65*r.random()),r.uniform(-.5,.5),s=.12)
put(swn(.42,lambda s:3200-3600*s,1.2,lambda s:np.exp(-s*7),212),tc,dB(-14),s=.1)
for k in range(5):put(metal([980*r.uniform(.8,1.3),1530,2490],.15,.03,int(r.integers(1e6)),br=.9),tc+.55+k*.11+r.random()*.05,dB(-24-k),r.uniform(-.4,.4),s=.2)
# elefantes
for h,g,s in((w0('c2',5)+.10,-4.5,220),(w0('c2',6)+.16,-3.8,230)):
    q=T(.36);put(fade(np.sin(phase(np.interp(q,[0,.36],[900,330])))*np.interp(q,[0,.3,.36],[0,1,0])*.6,.02,.03),h-.36,dB(-23),s=.1)
    put(boom(1.1,120,40,.30,.4,s),h,dB(g),s=.2);put(swn(.8,lambda z:420,1.1,lambda z:np.exp(-z*5.5),s+1),h+.01,dB(-14),s=.2)
    for k in range(7):put(click(900+r.random()*1500,.03,.006,s+10+k,300),h+.03+r.random()*.22,dB(-20),r.uniform(-.6,.6))
put(pop(420,900),w0('c2',7)-.03,dB(-15),.2,s=.3);put(pop(520,1100),w0('c2',6)+.46,dB(-15),-.4,s=.3)
# presión arriba/abajo
putA(wind(3.35,700,-25,240),39.58,1)
tf=w0('c3',6)-.10;put(whoosh(1.0,500,5200,.55,.6,-.8,.8,241,0),tf-.35,dB(-12.5),s=.25);put(pop(560,1250),tf+.02,dB(-14.5),.15,s=.3)
tl=w0('c3',9)-.10;q=T(.85);put(fade(sat(np.sin(phase(np.interp(q,[0,.85],[82,128])))+.5*np.sin(phase(np.interp(q,[0,.85],[164,256]))),1.6)*np.interp(q,[0,.15,.7,.85],[0,1,.9,0]),.03,.06)*.5,tl-.05,dB(-12));put(pop(420,860),tl+.03,dB(-15),s=.3)
# 7 %
for k in range(12):put(pop(300+k*40,330+k*46,.05,.014),42.90+k*.038,dB(-22),-.3+.05*k)
t7=w0('c4',3)-.06;put(boom(1.2,170,55,.32,.8,250),t7,dB(-6),s=.25);[put(bell(f,1.5,.42),t7+.02+i*.035,dB(-18-i),(-.3,.3,0,.2)[i],s=.7) for i,f in enumerate((1046.5,1318.5,1568,2093))]
# ---- ¡despegan! ----
to=w0('c4',8)-.02
putA(jet(to-45.27+.55,[.35,.5,.68,.85,1,1],(1500,2700),260,wh=.12)*dB(-10.5),45.24,1,s=.08)
put(riser(1.3,300,6000,261,(98,392)),to-1.3,dB(-13.5),s=.1)
put(boom(1.9,140,38,.55,.6,262),to,dB(-3.5),s=.30);putA(jet(2.35,[1,1,.92,.80,.66,.5,.32,.16,.05],(2700,1750),263,wh=.12,low=1.35)*dB(-4.5),to-.02,1,s=.15)
put(whoosh(1.1,260,2400,.35,1.2,-.7,.9,264,.5),to-.10,dB(-6),s=.3);up(to+.05,-12,265)
put(thud(120,.2,.04,266,.8),to+1.75,dB(-17));q=T(.7);put(fade(bp(sg.sawtooth(phase(np.interp(q,[0,.1,.6,.7],[90,205,205,120]))),240,1500),.03,.08)*.5,to+1.02,dB(-27))
# ---- 4. ala y altura ----
def chime(t,g=-20.5,two=True):
    pr=((1,1,1),(2,.18,.6),(3,.07,.4));put(bell(740,1.6,.55,pr,.004),t,dB(g),s=.45)
    if two:put(bell(587.3,1.8,.6,pr,.004),t+.42,dB(g),s=.45)
n=int(4.3*SR);cab=np.stack([lp(pink(n,270+c,.8),520)*2.4 for c in range(2)],1);putA(fade(cab,.12,.15)*dB(-13.5),49.22,1);chime(49.36)
to4=w0('d2',2)+.05;d=1.5;q=T(d);f=np.interp(q,[0,.12,1.38,1.5],[90,232,238,110])*(1+.006*np.sin(2*np.pi*6*q));m=sg.sawtooth(phase(f))+.6*sg.sawtooth(phase(f*2.01))+.35*np.sin(phase(f*7.02));m=bp(m,260,2600)+.35*bp(rng(280).standard_normal(len(q)),700,2400);put(fade(norm(m,.6)*np.interp(q,[0,.1,1.4,1.5],[0,1,1,0]),.02,.05),to4,dB(-15),.15,s=.15)
put(thud(140,.2,.035,281,1.1),to4+1.48,dB(-12),.2,s=.15)
tk=w0('d2',9)-.06;put(click(3400,.03,.004,282,1200),tk+.02,dB(-14));put(bell(1568,.5,.12),tk+.05,dB(-20),s=.3);put(bell(2093,.5,.12),tk+.13,dB(-20),s=.3)
putA(wind(2.1,640,-25,283),53.44,1);put(whoosh(.75,320,1900,.75,.7,-.6,.6,284,.1),53.55,dB(-13),s=.2);put(pop(440,900),53.86,dB(-15),s=.3)
q=T(1.0);f=np.interp(q,[0,1],[560,250]);put(fade(norm(np.sin(phase(f))+.35*np.sin(2*phase(f)),.5)*np.interp(q,[0,.08,.9,1],[0,1,.8,0]),.02,.08),w0('d2',12),dB(-23),s=.2)
# subida
put(whoosh(1.35,260,4800,.80,.9,-.5,.4,290,.35),55.56,dB(-9.5),s=.25);q=T(1.2);f=np.interp(q,[0,1.2],[196,784]);put(fade(lp(sg.sawtooth(phase(f))+sg.sawtooth(phase(f*1.006)),1800)*np.interp(q,[0,1.05,1.2],[.1,1,0])*.25,.03,.1),55.58,dB(-19),s=.35)
put(bell(1174.7,1.1,.32),56.85,dB(-16),.2,s=.6);put(bell(1568,1.1,.32),56.94,dB(-18),.3,s=.6)
r=rng(300);put(pop(380,820),57.90,dB(-12.5),-.3,s=.3);put(pop(500,1080),58.12,dB(-12.5),.35,s=.3)
for k in range(46):put(pop(900+r.random()*900,1500+r.random()*900,.03,.007,.1,k),57.95+r.random()*1.25,dB(-31),-.55+.35*r.random())
for k in range(12):put(pop(900+r.random()*900,1500+r.random()*900,.03,.007,.1,k),58.15+r.random()*1.05,dB(-31),.25+.4*r.random())
# crucero
putA(jet(3.6,[0,.8,1,1,1,1,.9,.5],(1500,1500),310,rough=.15,low=1.2,mid=.45,wh=.035,buzz=.03)*dB(-16.5),59.25,1,s=.1);put(whoosh(1.4,300,1500,.45,1.0,-.8,.8,311,.1),59.25,dB(-14),s=.3)
put(pop(420,860),w0('d3',16)-.12,dB(-15.5),s=.3);q=T(.95);f=np.interp(q,[0,.95],[880,440]);put(fade(norm(np.sin(phase(f))+.25*np.sin(3*phase(f)),.5)*np.interp(q,[0,.08,.85,.95],[0,1,.7,0]),.02,.08),w0('d3',18)-.18,dB(-23),s=.3)
# ---- 5. motores apagados ----
t0=w0('e1',7);ts=[t0-.02+z*1.15 for z in(0,.17,.34,.52)]
putA(jet(ts[0]-63.6+.06,[.0,.9,1,1],(1700,1700),320,wh=.10)*dB(-12.5),63.56,1,s=.08)
d=2.1;n=int(d*SR);q=np.arange(n)/SR;f=1700*np.exp(-q*1.35)+60;ph=phase(f);w=(np.sin(ph)+.5*np.sin(1.503*ph)+.3*np.sin(2.01*ph))*.10+bp(sg.sawtooth(phase(f/19+22)),90,900)*.10;no=swn(d,lambda s:1100*np.exp(-s*1.7)+90,1.2,lambda s:np.exp(-s*1.7),321)*1.3;y=no+(w*np.exp(-q*1.1))[:,None]*2.2;put(fade(y,.01,.4)*dB(-12.5)*2.2,ts[0]+.03,1,s=.12)
for k,z in enumerate(ts):
    put(thud(120-8*k,.25,.05,330+k,.45),z,dB(-10.5),-.5+.33*k,s=.15);q=T(.13);put(fade(norm(np.sign(np.sin(2*np.pi*(622-40*k)*q))*.4+np.sin(2*np.pi*(622-40*k)*q),.7),.003,.02),z+.01,dB(-26),-.5+.33*k,s=.2)
put(boom(1.6,95,36,.5,.1,335),ts[3]+.02,dB(-10),s=.35)
# viento solo: silencio
def lone(d,g,seed):return swn(d,lambda s:430+170*np.sin(s*1.3+seed)+90*np.sin(s*3.1),.42,lambda s:min(1,s/.7)*min(1,(d-s)/.5)*(.75+.25*np.sin(s*1.9)),seed)*dB(g)*3.2
putA(lone(5.0,-21.5,340),65.5,1,s=.2)
# piedra
tr=w0('e2a',3)-.12;q=T(.70);put(fade(np.sin(phase(np.interp(q,[0,.7],[1250,360])))*np.interp(q,[0,.1,.6,.7],[0,.6,1,0]),.03,.04)*.6,tr,dB(-19),.45,s=.2)
sp=tr+.70;q=T(.35);put(fade(np.sin(phase(160+420*q/.35))*np.exp(-q*9),.002,.05),sp+.03,dB(-14),.45,s=.2);put(boom(.9,130,48,.2,.5,341),sp,dB(-7.5),.4,s=.25);put(swn(1.3,lambda s:2300*np.exp(-s*1.2)+300,1.3,lambda s:min(1,s/.015)*np.exp(-s*3.4),342),sp,dB(-7.5),s=.25)
r=rng(343)
for k in range(30):put(pop(500+r.random()*1500,900+r.random()*1600,.035,.008,.1,k),sp+.15+r.random()*.8,dB(-27),.2+r.random()*.6)
tp=w0('e2b',0)-.02;put(whoosh(1.2,260,1900,.40,.9,-.9,.9,344,.15),tp-.12,dB(-11),s=.45);put(pop(440,900),tp+.26,dB(-15),s=.3)
# mapa, personas, reloj
put(whoosh(.5,500,2400,.7,.8,-.4,.4,350,.1),70.0,dB(-17),s=.2);put(click(2400,.03,.005,351,800),70.24,dB(-17));q=T(1.55);put(fade(np.sin(phase(np.interp(q,[0,1.55],[330,470])))*np.interp(q,[0,.2,1.4,1.55],[0,1,1,0])*(.6+.4*np.sin(2*np.pi*9*q)),.05,.1)*.5,70.28,dB(-28),s=.4)
A=w0('e3',5)-.12;sc=[523.3,587.3,659.3,784,880,1046.5,1174.7,1318.5,1568,1760]
for k in range(30):put(pop(sc[k%10]*.98,sc[k%10],.045,.013,.2,k),A+.50*(k/30)**.85,dB(-20.5),-.7+1.4*((k*7)%30)/30,s=.15)
put(boom(.8,150,58,.2,.5,352),A+.22,dB(-12),s=.2)
Bk=w0('e3',7)-.08;end=w0('e3',9)+.30;putA(lone(2.4,-22,353),Bk-.1,1,s=.2);z=Bk+.10;k=0
while z<end-.02:
    u=(z-Bk)/(end-Bk);put(click(2900 if k%2 else 2300,.028,.0045,360+k,1150 if k%2 else 900),z,dB(-15.5),(.12,-.12)[k%2],s=.12);z+=np.interp(u,[0,.45,1],[.115,.045,.15]);k+=1
put(bell(1318.5,1.4,.5),end,dB(-19.5),s=.5);put(bell(659.3,1.4,.5),end,dB(-19),s=.5);put(thud(150,.3,.06,361,.6),end,dB(-12))
# aterrizaje, sello y aplausos
Z=w0('e3',12)-.10;tt=Z+.38
def screech(t,g,pan,s):
    q=T(.24);f=1500+260*np.sin(2*np.pi*31*q)+500*np.exp(-q*22);x=np.sin(phase(f))*.5+bp(rng(s).standard_normal(len(q)),900,3600)*1.1;put(fade(norm(x*np.interp(q,[0,.02,.24],[0,1,0])**1.2,.7),.003,.03),t,dB(g),pan,s=.35)
screech(tt,-14,-.25,370);screech(tt+.13,-16,.25,371);put(thud(80,.5,.13,372,.4),tt,dB(-7),s=.15);putA(jet(1.5,[1,.7,.42,.22,.08],(700,400),373,low=1.6,mid=.5,wh=0,buzz=.05)*dB(-12),tt,1,s=.1)
tS=w0('e3',14)
for k in range(24):f=sc[min(9,k//2)]*(1 if k<20 else 1.5);put(bell(f,.35,.07),tS-.08+k*.036,dB(-23),-.6+1.2*((k*5)%24)/24,s=.35)
ps=tS+.30;put(whoosh(.2,600,3000,.8,.8,0,0,380,.2),ps-.18,dB(-14));put(boom(1.0,190,60,.25,1.0,381),ps,dB(-5),s=.25);put(thud(260,.16,.03,382,1.4),ps,dB(-10))
r=rng(390)
for k in range(620):
    t1=ps+.12+2.35*r.random()**1.25;e=min(1,(t1-ps)/.45)*np.interp(t1,[ps,ps+1.1,ps+2.5],[1,.8,.12]);f=r.uniform(850,2300);q=T(.03);put(fade(bp(r.standard_normal(len(q)),f*.7,f*1.6,1)*np.exp(-q/r.uniform(.003,.007)),.0005,.004),t1,dB(-19.5)*e*r.uniform(.4,1.2)*2,r.uniform(-.95,.95),s=.30)
# ---- cierre ----
put(whoosh(1.5,200,2600,.45,1.1,-.8,.8,400,.4),77.05,dB(-9.5),s=.4);putA(jet(3.2,[.0,.7,1,1,.9,.7,.4],(1500,1700),401,rough=.15,low=1.2,mid=.5,wh=.04,buzz=.03)*dB(-17),77.36,1,s=.12)
ta=w0('f1',5)-.08;put(boom(1.7,150,42,.5,.5,402),ta,dB(-5.5),s=.35);[put(bell(f,1.9,.6),ta+.02+i*.045,dB(-17.5-i),(-.4,.4,-.2,.2,0)[i],s=.8) for i,f in enumerate((1046.5,1318.5,1568,2093,2637))];put(whoosh(1.2,900,7000,.3,.6,-.8,.8,403,0),ta,dB(-18),s=.4)
# amigo con miedo
r=rng(410);z=80.62
while z<82.75:
    put(click(3600+r.random()*900,.018,.0022,int(r.integers(1e6)),1500),z,dB(-24)*(.6+.4*r.random()),r.uniform(-.1,.1));z+=.052+.012*r.random()
s0=80.54+.12;th=w0('f2',4)-.08;t1=th+1.0;put(pop(500,1250,.12,.04),s0-.05,dB(-12.5),.4,s=.3);put(whoosh(.55,600,3800,.4,.7,.8,.2,411,0),s0,dB(-13.5),s=.25);put(whoosh(1.3,900,1900,.75,.5,.6,.0,412,0),s0+.9,dB(-22),s=.3)
put(bell(1318.5,1.2,.32),t1,dB(-13.5),-.1,s=.5);put(bell(1975.5,1.3,.36),t1+.11,dB(-14),.1,s=.5)
for k in range(8):put(bell(sc[2+k]*2,.6,.14),t1+.16+k*.055,dB(-25),(-1)**k*.6,s=.6)
# ventana o pasillo
c0=83.51;put(whoosh(.38,350,2800,.85,1.0,-.9,0,420,.3),c0-.05,dB(-10.5),s=.12);put(whoosh(.38,350,2800,.85,1.0,.9,0,421,.0),c0-.05,dB(-12),s=.12);put(boom(.8,170,62,.2,.8,422),c0+.31,dB(-8),s=.2);put(thud(210,.18,.035,423,1.1),c0+.52,dB(-12),s=.2)
a,b=w0('f3b',0)-.08,w0('f3b',1)-.05
put(pop(420,900,.13,.045),a+.03,dB(-12.5),-.5,s=.3);put(bell(784,.8,.2),a+.05,dB(-18),-.5,s=.4);put(pop(520,1120,.13,.045),b+.03,dB(-14.5),.5,s=.3);put(bell(1046.5,.8,.2),b+.05,dB(-21),.5,s=.4)
put(pop(600,1300,.10,.03),b+.80,dB(-14),0,s=.3)
# espacio
import soundfile as sf
for nm,b,r in(('sfx_golpes',B,R),('sfx_ambiente',A_,RA)):
    w=rev(r.x,IR,.55);y=b.x.copy();y+=w[:len(y)];y=hp(y,32)[:N];y=fade(y,.002,.25);sf.write(nm+'.wav',y.astype(np.float32),SR,subtype='FLOAT');print(nm,'pico',np.abs(y).max().round(3),'rms',20*np.log10(np.sqrt((y**2).mean())).round(1))
