import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.io import wavfile
SR=48000; NF=743; D=NF/24; n=int(D*SR); rs=np.random.RandomState(1)
dry=np.zeros((n+SR*6,2)); wet=np.zeros_like(dry)
F=lambda f:f/24
def filt(x,lo=None,hi=None,o=2):
    if lo and hi: s=butter(o,[lo,hi],'bandpass',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'highpass',fs=SR,output='sos')
    else: s=butter(o,hi,'lowpass',fs=SR,output='sos')
    return sosfilt(s,x)
def put(x,t,g=1.,pan=0.,w=.3):
    i=int(t*SR); x=np.asarray(x)
    if x.ndim==1:
        p=np.broadcast_to(np.asarray(pan,float),x.shape); x=np.c_[x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)]*1.2
    if i<0: x=x[-i:]; i=0
    m=min(len(x),len(dry)-i); dry[i:i+m]+=x[:m]*g; wet[i:i+m]+=x[:m]*g*w
T=lambda d:np.arange(int(d*SR))/SR
nz=lambda d:rs.normal(size=int(d*SR))
def env(t,a,r): return np.minimum(t/a,1)*np.exp(-np.maximum(t-a,0)/r)
def boom(d=3.5,f0=95,f1=31,k=1.):
    t=T(d); f=f1+(f0-f1)*np.exp(-t*9); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*1.25); s=np.tanh(s*2.2)*.8
    c=filt(nz(d),60,900)*np.exp(-t*13)*.8; return s+c*k
def key(v=1):
    t=T(.12); a=filt(nz(.12),1800,6500)*np.exp(-t*160)*.5; b=np.sin(2*np.pi*rs.uniform(170,215)*t)*np.exp(-t*60)*.5; c=np.zeros_like(t); q=int(.045*SR); c[q:]=filt(nz(.12),2500,8000)[q:]*np.exp(-t[:len(t)-q]*230)*.22
    return (a+b+c)*v
def whoosh(d,peak=.85,lo=200,hi=5000):
    t=T(d); u=t/d; e=np.where(u<peak,(u/peak)**3,np.exp(-(u-peak)*22)); x=nz(d); out=np.zeros_like(t); 
    for a,b in ((lo,lo*3),(lo*3,hi*.4),(hi*.4,hi)): out+=filt(x,a,b)*e**(1+a/2500)
    return out*.5
def clunk(p=1.):
    t=T(.5); s=sum(np.sin(2*np.pi*f*p*t+rs.rand()*6)*np.exp(-t*q)*g for f,q,g in((82,16,1),(233,28,.5),(611,45,.25),(1430,70,.12))); return s*.6+filt(nz(.5),900,5000)*np.exp(-t*120)*.35
def pad(fr,d,a,r,cut=900,g=1.):
    t=T(d); L=np.zeros_like(t);R=np.zeros_like(t)
    for f in fr:
        for k,det in enumerate((-.06,-.021,.0,.024,.055)):
            ph=2*np.pi*f*2**(det*1.6/12)*t+rs.rand()*6; s=sum(np.sin(ph*h)/h for h in range(1,9)); p=(k-2)/2.6; L+=s*(1-p);R+=s*(1+p)
    e=np.minimum(t/a,1)**1.5*np.minimum((d-t)/r,1).clip(0)**1.5
    return np.c_[filt(L,None,cut),filt(R,None,cut)]*e[:,None]*g/len(fr)*.13
D1,F1,G1,A1,Bb1,C2,D2,F2,G2,A2,Bb2,C3,D3,E3,F3,A3,D4,F4,A4=[440*2**((m-69)/12) for m in(26,29,31,33,34,36,38,41,43,45,46,48,50,52,53,57,62,65,69)]
# 1. ecran
hum=T(4.4); put((np.sin(2*np.pi*50*hum)*.4+np.sin(2*np.pi*100*hum)*.2+np.sin(2*np.pi*7900*hum)*.012)*np.minimum(hum/1.,1)*np.minimum((4.4-hum)/.3,1).clip(0),0,.10)
FULL="C'est gratuit ?"; on=[14+int(round(k*2.7+(3 if k>5 else 0)+(2 if k>13 else 0))) for k in range(len(FULL))]
for k,o in enumerate(on): put(key(1 if FULL[k]!=' ' else 1.2),F(o),.42,rs.uniform(-.25,.25),.22)
put(pad([D1*2,A2],3.4,2.6,.3,380),F(40),1.0,w=.5)
put(whoosh(1.55,.93,150,7000),F(100)-1.55*.93,.62,0,.4)
# 2. serveurs
put(boom(),F(100),.85,w=.45)
door=T(1.8); put(filt(nz(1.8),40,260)*np.minimum(door/.1,1)*np.exp(-door*1.6)*1.6,F(100),.55)
K=162/190; from scipy.interpolate import PchipInterpolator as PC
tl=PC([0,18*K,55*K],[6,9,34]); g=np.linspace(0,55*K,2000); 
for i,y in enumerate(np.arange(1.2,31,1.24)):
    if y>6: ff=g[np.searchsorted(tl(g),y).clip(0,1999)]; put(clunk(1+.004*y),F(100+ff),.36*np.exp(-(i-4)/14),(.35 if i%2 else -.35),.5)
t=T(7.); e=np.minimum(t/.8,1)*np.minimum((6.75-t)/.05,1).clip(0); a=(sum(np.sin(2*np.pi*f*t+rs.rand()*6)*q for f,q in((118,.5),(236,.3),(354,.2),(1180,.04)))+filt(nz(7.),300,1600)*.35)*e; put(a,F(100),.13)
for _ in range(90):
    q=T(rs.uniform(.015,.05)); put(np.sin(2*np.pi*rs.choice([1760,2093,2637,3520,4186])*q)*np.hanning(len(q)),F(rs.uniform(112,235)),.028,rs.uniform(-1,1),.6)
# ventilateur
w=PC(np.array([0,110,165,190])*K,[15,13,4.5,2.4])(np.minimum(t*24,162)); ph=np.cumsum(w)*9/SR; am=(.5+.5*np.sin(ph))**3
put(filt(nz(7.),60,700)*am*(np.clip((t*24-30)/132,0,1)**2.2)*np.minimum((6.75-t)/.04,1).clip(0)*2.2,F(100),.75,w=.25)
for k in range(13): b=T(.5); put(np.sin(2*np.pi*(46+30*np.exp(-b*40))*b)*np.exp(-b*9),F(100+k*12),.42+.012*k,w=.1)
put(pad([D1*2,A2,D3,F3],7.1,1.2,.35,900),F(98),1.15,w=.6)
put(whoosh(2.,.95,120,6000),F(262)-1.9,.55,0,.4)
# 3. mine
put(boom(4,110,27,1.3),F(262),1.,w=.55)
d=123/24; t=T(d+.2); wind=filt(nz(d+.2),180,900)*(.6+.4*np.sin(2*np.pi*.31*t+1))*np.minimum(t/.5,1)*np.minimum((d+.2-t)/.4,1).clip(0); put(wind,F(262),.16,.5*np.sin(t),.5)
up=np.clip(t/d,0,1)**2; lava=filt(nz(d+.2),28,140)*3*up; crk=filt(nz(d+.2)*(rs.rand(len(t))>.9985)*14,700,5000)*up; put(lava*np.minimum((d+.2-t)/.2,1).clip(0),F(262),.62,w=.15); put(crk,F(262),.6,rs.uniform(-.6,.6),.3)
put(pad([Bb1,F2,D3,A3],d+.5,.5,.6,760),F(262),1.25,w=.7); put(pad([G1,Bb2,D3,F3],3.,2.,.5,1400),F(320),1.,w=.7)
for k in range(5): put(boom(1.6,70,30,.3),F(262+k*24+24),.42,w=.4)
put(whoosh(1.7,.95,150,8000),F(385)-1.6,.6,0,.4)
# 4. puce / ville
put(boom(3.5,120,33,1.2),F(385),.95,w=.5)
t=T(5.6); siz=filt(nz(5.6),2500,9000)*(.4+.6*np.abs(filt(nz(5.6),None,9)*18).clip(0,1))*np.exp(-t*.42)*np.minimum((5.6-t)/.6,1).clip(0); put(siz,F(385),.15,.3*np.sin(t*2),.3)
sc=[D3,F3,A3,C3*2,D4,F4,A4,D4*2]
for k in range(38):
    ff=385+8+k*2.9; 
    if ff>505: break
    b=T(.9); f=sc[(k*3)%8]; put((np.sin(2*np.pi*f*b)+.35*np.sin(4*np.pi*f*b)+.12*np.sin(2*np.pi*f*5.02*b))*np.exp(-b*6.5)*np.minimum(b/.003,1),F(ff),.055+.0022*k,.8*np.sin(k*2.1),.8)
for k in range(0,10): b=T(.5); put(np.sin(2*np.pi*(48+40*np.exp(-b*38))*b)*np.exp(-b*8),F(385+k*12),.46+.03*k,w=.12); put(filt(nz(.09),5000,12000)*np.exp(-T(.09)*55),F(391+k*12),.06+.008*k,.3,.3)
put(pad([G1,D2*1.0,Bb2,D3],4.9,.6,.8,900),F(385),1.2,w=.6)
put(whoosh(3.4,.97,180,9000),F(497)-3.3,.55,0,.5)
put(boom(5,130,29,1.4),F(497),1.05,w=.7); sw=np.concatenate([pad([D1*2,A2,D3,F3,A3,E3*2,A4],2.6,.05,1.6,3200)]); put(sw,F(497),2.3,w=.9)
# coupure de courant
t=T(2.3); f=np.exp(np.interp(t,[0,.2,1.9,2.3],np.log([220,200,24,20]))); pd=np.tanh(sum(np.sin(2*np.pi*np.cumsum(f*h)/SR)/h for h in(1,2,3,5))*1.3)*np.interp(t,[0,.1,1.5,2.3],[0,1,.6,0]); put(filt(pd,None,900),F(515),.42,w=.5)
for k in range(15): put(clunk(.75+rs.rand()*.25),F(515+33*(k/15)**1.2),.30*(1-k/20),rs.uniform(-.8,.8),.7)
t=T(2.1); put(np.sin(2*np.pi*A4*2*t)*np.minimum(t/1.2,1)*np.minimum((2.1-t)/.02,1).clip(0)*.5+np.sin(2*np.pi*D1*2*t)*np.minimum(t,1)*np.minimum((2.1-t)/.02,1).clip(0),F(583)-2.1,.07,w=.3)
put(whoosh(1.1,.97,200,5000),F(583)-1.07,.22,0,.2)
# 5. Oui.
put(clunk(1.6),F(583),.16,w=.2)
for o in (24,28,32,40): put(key(1.1),F(583+o),.62 if o==40 else .5,0,.45)
# 6. titre
put(boom(5,120,26,1.5),F(643),1.15,w=.8); put(pad([D1,D2,A2,D3],4.6,.25,1.4,620),F(643),1.9,w=.8)
put(whoosh(1.,.95,300,8000),F(689)-.95,.4,-.8,.3)
t=T(.72); put((filt(nz(.72),1800,11000)*.8+filt(nz(.72),120,600)*1.4)*np.minimum(t/.01,1)*np.exp(-t*1.4),F(689),.5,np.linspace(-.85,.85,len(t)),.4)
put(boom(3,150,36,1.6),F(689),.85,w=.6); put(boom(3.5,90,24,.6),F(703),.7,w=.7)
t=T(2.2); put(filt(nz(2.2)*(rs.rand(len(t))>.997)*8,900,8000)*np.exp(-t*1.5)+filt(nz(2.2),3500,10000)*np.exp(-t*2.2)*.12,F(700),.4,.4,.4)
# reverb
L=int(3.2*SR); ti=np.arange(L)/SR; ir=np.c_[[filt(rs.normal(size=L),120,5200)*np.exp(-ti*1.9)*np.minimum(ti/.012,1) for _ in(0,1)]].T; ir/=np.sqrt((ir**2).sum(0))
rv=np.c_[[fftconvolve(wet[:,i],ir[:,i])[:len(dry)] for i in(0,1)]].T
# silence voulu avant la reponse
m=dry+rv*.75; tt=np.arange(len(m))/SR; gate=np.interp(tt,[0,F(583),F(587),F(606),F(607),F(642.5),F(643),99],[1,1,.12,.05,1,1,1,1]); 
gate2=np.interp(tt,[0,F(98),F(99.7),F(100),99],[1,1,.25,1,1]); m*=(gate*gate2)[:,None]; m=m[:n]
m=np.c_[filt(m[:,0],24),filt(m[:,1],24)]; m*=np.interp(tt[:n],[0,D-.7,D],[1,1,0])[:,None]
m/=np.percentile(np.abs(m),99.7)*1.15; m=np.tanh(m*1.05); m*=.89/np.abs(m).max()
wavfile.write('son.wav',SR,(m*32767).astype(np.int16))
for a,b in((0,100),(100,262),(262,385),(385,497),(497,583),(587,606),(607,643),(643,743)): q=m[int(F(a)*SR):int(F(b)*SR)]; print(a,b,round(20*np.log10(np.sqrt((q**2).mean())+1e-9),1))
