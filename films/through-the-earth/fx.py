"""Sound effects. The tunnel has no air, so while you fall there is no wind: breath, heart, glass. Everything on the model table is wood, paper, metal, sand."""
import sys,os,json,time,functools,numpy as np
from sound import *
from score import chapters,S_
C_=functools.lru_cache(600)
def nz(d,*seed): return rng('nz',*seed).normal(size=(int(d*SR),2)).astype('f4')
def ex(d,tau,at=.002): t=tt(d); return (np.minimum(1,t/at)*np.exp(-np.maximum(0,t-at)/tau)).astype('f4')[:,None]
def nrm(x,p): return x*np.float32(p/(np.abs(x).max()+1e-9))
def pan_(x,a,b): p=(np.linspace(a,b,len(x))+1)*np.pi/4; return x*np.stack([np.cos(p),np.sin(p)],1).astype('f4')*1.414
def pad0(*xs): n=max(len(x) for x in xs); o=np.zeros((n,2),'f4'); [o.__iadd__(np.pad(x,((0,n-len(x)),(0,0)))) for x in xs]; return o
def glide(f0,f1,d,h=(1,),tau=None,k=1.):
    """a tone sliding from f0 to f1"""
    t=tt(d); f=f0*(f1/f0)**((t/d)**k); ph=np.cumsum(f)/SR; x=sum(a*np.sin((TAU*((ph*(i+1))%1)).astype('f4')) for i,a in enumerate(h)); e=np.minimum(1,t/.006)*(np.exp(-t/tau) if tau else np.minimum(1,(d-t)/.02)); return st(x*e.astype('f4')*.3)
@C_
def dig(k=0,v=.8):
    """a spade into sand, and what falls off it"""
    a=bp(nz(.42,'dig',k),500,5200)*ex(.42,.055,.012); b=lp(nz(.3,'dgb',k),240)*ex(.3,.05)*3.2; c=np.zeros((int(1.1*SR),2),'f4'); g=paint(.95,lambda t,f:np.exp(-t/.28)*hump(f,5200,.9)*(t>.05),('sf',k),.8); c[int(.12*SR):int(.12*SR)+len(g)]=nrm(g,.10); return nrm(pad0(a,b),.62*v)[:len(c)] if 0 else pad0(nrm(pad0(a,b),.62*v),c*v)
@C_
def thud(v=.7,f=85.,L=.35,k=0,soft=.5):
    t=tt(L); x=np.sin((TAU*(np.cumsum(f*(1+.9*np.exp(-t/.018)))/SR%1)).astype('f4'))*np.exp(-t/(L*.22)).astype('f4'); n=lp(nz(L,'th',k),900-600*soft)*ex(L,.022)*1.6; return nrm(st(x)+n,.6*v)
@C_
def wood(f=520.,v=.6,k=0,L=.22): return nrm(modal(f*np.array([1,2.57,4.6,6.9]),[1,.45,.22,.12],[L,L*.6,L*.4,L*.25],L,0.,k,.25)+lp(nz(L,'wd',k),2600)[:int(L*SR)]*ex(L,.006)*.5,.45*v)
@C_
def tink(f=2600.,v=.5,L=.5,k=0): return nrm(modal(f*np.array([1,2.32,3.9,5.7]),[1,.5,.25,.12],[L,L*.6,L*.35,L*.2],L,2.,k,.4),.32*v)
@C_
def coin(k=0,v=.6): r=rng('cn',k); f=r.uniform(3100,4300); return pad0(tink(f,v,.55,k),np.r_[np.zeros((int(r.uniform(.03,.07)*SR),2),'f4'),tink(f*1.34,v*.8,.7,k+50)])
@C_
def paper(d=.3,v=.5,k=0):
    r=rng('pp',k); q=r.uniform(.2,1,12); return nrm(paint(d,lambda t,f:np.interp(t,np.linspace(0,d,12),q)*np.sin(np.pi*np.clip(t/d,0,1))**.6*hump(f,3300,1.1),('pp',k),.7),.20*v)
@C_
def card(k=0,v=.6): return pad0(paper(.13,v*1.1,k),np.r_[np.zeros((int(.07*SR),2),'f4'),wood(720+60*(k%5),v*.55,k,.09)])
@C_
def pop(f=520.,v=.6,up=1.9,L=.10): x=bubble(f,L,up); return nrm(x,.38*v)
def swish(d=.35,v=.5,seed=0,f0=500.,f1=3200.,pan=(-.4,.4),peak=.5): return whoosh(d,f0,f1,peak,.9,seed,pan)*np.float32(v)
@C_
def crack(v=.7,k=0,f=(300,3500),L=.7):
    """stone or ice giving way"""
    r=rng('ck',k); o=np.zeros((int((L+.2)*SR),2),'f4')
    for i in range(int(r.integers(5,9))): t0=r.exponential(.055)*(i>0); x=bp(nz(.16,'ck',k,i),f[0]*r.uniform(.7,1.4),f[1]*r.uniform(.6,1.2))*ex(.16,r.uniform(.008,.03),.0006)*r.uniform(.3,1); j=int(min(t0,L-.2)*SR); o[j:j+len(x)]+=x
    return nrm(o+np.pad(lp(nz(.4,'cl',k),160)*ex(.4,.07)*2.,((0,len(o)-int(.4*SR)),(0,0))),.6*v)
@C_
def debris(d=1.2,v=.5,k=0,f=(900,5000),n=26):
    """bits falling back"""
    r=rng('db',k); o=np.zeros((int((d+.2)*SR),2),'f4')
    for i in range(n): u=min(.98,r.beta(1.6,2.6)); x=wood(float(round(np.exp(r.uniform(np.log(f[0]),np.log(f[1])))/50)*50),.5,i%6,.07); p=(r.uniform(-.9,.9)+1)*np.pi/4; j=int(u*d*SR); o[j:j+len(x)]+=x*np.array([np.cos(p),np.sin(p)],'f4')*r.uniform(.2,1)*np.float32(1-.6*u)
    return nrm(o,.30*v)
@C_
def creak(d=.5,v=.5,f=310.,k=0,up=1.25):
    """rope on wood: a stick-slip train of little clicks through a wooden body"""
    t=tt(d); r=rng('cr',k); rate=f*.32*(1+(up-1)*np.sin(np.pi*t/d))*(1+.03*np.convolve(r.normal(size=len(t)//480+30),np.ones(8)/8,'same')[(t*100).astype(int)]); ph=np.cumsum(rate)/SR; im=np.r_[0,np.diff(np.floor(ph))].astype('f4')*r.uniform(.5,1,len(t)).astype('f4'); x=bp(im,f*1.6,f*6,1)*3+bp(im,f*5,f*14,1)*2; return nrm(st(x*np.sin(np.pi*np.clip(t/d,0,1)).astype('f4')**.7),.26*v)
@C_
def crunch(k=0,v=.5):
    """a boot on dry snow"""
    r=rng('sn',k); d=.30; q=np.concatenate([[0],r.uniform(.3,1,14),[0]]); return nrm(paint(d,lambda t,f:np.interp(t,np.linspace(0,d,16),q)*(hump(f,1500,.8)+.6*hump(f,3800,.7)),('sn',k),.3),.26*v)
def splash(v=.6,k=0,d=1.0):
    a=paint(d,lambda t,f:np.exp(-t/.16)*hump(f,1700*(1+.8*t),1.2)+.35*np.exp(-t/.4)*hump(f,4200,.8),('sp',k),.8); r=rng('sp',k); o=nrm(a,.4)
    for i in range(9): x=bubble(float(r.uniform(500,1500)),.07,1.8); j=int(r.uniform(.08,d-.12)*SR); o[j:j+len(x)]+=x*np.float32(r.uniform(.1,.35))
    return o*np.float32(v)
def pour(d,heavy=False,k=0,v=.5):
    """water, or iron that runs like water"""
    c=420. if heavy else 1500.; r=rng('po',k,heavy); x=nrm(paint(d,lambda t,f:np.minimum(1,t/.15)*np.minimum(1,(d-t).clip(0)/.2)*(hump(f,c,.9)+.35*hump(f,c*3,.8)),('po',k,heavy),.6),.16)
    for i in range(int(d*(16 if heavy else 26))): b=bubble(float(np.exp(r.uniform(np.log(150 if heavy else 420),np.log(420 if heavy else 1500)))),float(round(r.uniform(.05,.12),2)),1.6); j=int(r.uniform(0,max(.01,d-.15))*SR); p=(r.uniform(-.5,.5)+1)*np.pi/4; m=min(len(b),len(x)-j); x[j:j+m]+=b[:m]*np.array([np.cos(p),np.sin(p)],'f4')*np.float32(r.uniform(.15,.5))
    return x*np.float32(v*2)
def sea(d,seed=0,v=1.):
    r=rng('sea',seed); T=[0.]; 
    while T[-1]<d+8: T.append(T[-1]+r.uniform(4.6,6.8))
    T=np.array(T)-3.2; A=r.uniform(.65,1.,len(T))
    def fn(t,f):
        o=.16*hump(f,500,1.5)*np.ones_like(t)
        for a,q in zip(T,A): u=t-a; o=o+q*(np.where(u<0,0,np.minimum(1,(u/2.2).clip(0)**2)*np.exp(-(u-2.2).clip(0)/1.3)))*(hump(f,620,1.2)+.55*np.where(u>1.7,1,.15)*hump(f,2900,1.1))
        return o
    x=paint(d,fn,('sea',seed),.9); return fade(x/(np.sqrt((x**2).mean())+1e-9)*np.float32(.09*v),min(.8,d/4),min(1.,d/4))
@C_
def gull(k=0,v=.5):
    r=rng('gu',k); o=np.zeros((int(1.9*SR),2),'f4'); t0=0.
    for i in range(int(r.integers(2,5))):
        d=r.uniform(.22,.40); t=tt(d); u=t/d; f=(1350+250*r.random())*(1+.42*np.sin(np.pi*u**.6)-.28*u); ph=np.cumsum(f)/SR; x=sum(a*np.sin((TAU*((ph*(q+1))%1)).astype('f4')) for q,a in enumerate((1,.6,.42,.22,.1)))*np.sin(np.pi*u**.5).astype('f4'); j=int(t0*SR); m=min(len(x),len(o)-j); o[j:j+m]+=st(x[:m]*r.uniform(.6,1)); t0+=d+r.uniform(.04,.16)
        if t0>1.5: break
    return nrm(lp(o,4200),.16*v)
@C_
def bird(k=0,v=.5):
    r=rng('bi',k); o=np.zeros((int(1.0*SR),2),'f4'); t0=0.; b=r.uniform(2700,4300)
    for i in range(int(r.integers(3,7))): d=r.uniform(.05,.12); t=tt(d); f=b*2**(r.uniform(-.25,.25)+r.uniform(-.3,.3)*np.sin(np.pi*t/d)); x=np.sin((TAU*(np.cumsum(f)/SR%1)).astype('f4'))*np.sin(np.pi*t/d).astype('f4'); j=int(t0*SR); m=min(len(x),len(o)-j); o[j:j+m]+=st(x[:m]*r.uniform(.5,1)); t0+=d+r.uniform(.02,.09)
    return nrm(o,.13*v)
def crickets(d,seed=0,v=.5): t=tt(d); g=(np.sin(TAU*22*t)>0)*(np.sin(TAU*2.3*t+seed)>-.2); x=np.sin((TAU*((4350*t)%1)).astype('f4'))*lp(g.astype('f4'),90); return fade(st(x)*np.float32(.03*v),.15,.15)
def breath(t_in=1.1,t_out=1.5,gap=.35,seed=0,v=.5):
    """inside the helmet"""
    d=t_in+gap+t_out+.1; r=rng('br',seed); a=r.uniform(.9,1.1)
    def fn(t,f): i=np.where((t>0)&(t<t_in),np.sin(np.pi*np.clip(t/t_in,0,1))**.8,0); u=(t-t_in-gap)/t_out; o=np.where((u>0)&(u<1),np.clip(u/.18,0,1)*np.clip(1-u,0,1)**1.1,0); return i*(.55*hump(f,1500*a,.8)+.5*hump(f,3100*a,.6))+o*(1.*hump(f,780*a,.8)+.35*hump(f,1900*a,.7))
    return nrm(paint(d,fn,('br',seed),.25),.13*v)
@C_
def heart(v=.6): a=thud(.8,52.,.30,1,1.); b=thud(.6,60.,.26,2,1.); o=np.zeros((int(.62*SR),2),'f4'); o[:len(a)]+=a; j=int(.27*SR); o[j:j+len(b)]+=b*.7; return lp(o,190)*np.float32(1.5*v)
def ticking(t0,t1,r0,r1,f=2100.,v=.5,k=0):
    """ticks at a rate moving from r0 to r1 per second: [(time, sound)]"""
    o=[]; t=t0; i=0
    while t<t1: o.append((t,tick(f*(1 if i%2 else .84),v,.03,(i+k)%4,.35))); u=(t-t0)/(t1-t0); t+=1/(r0*(r1/r0)**u); i+=1
    return o
def motor(d,f=55.,v=.5,a=.15,b=.2,wob=.02,bright=700.,k=0): t=tt(d); q=1+wob*np.sin(TAU*3.1*t+k); ph=np.cumsum(f*q)/SR; x=sum(np.sin((TAU*((ph*h)%1)).astype('f4'))/h**.8 for h in range(1,14)); x=lp(x.astype('f4'),bright)+lp(nz(d,'mo',k)[:,0],bright*2)*.25; return fade(nrm(st(x),.22*v),a,b)
def drill(d,f=120.,v=.5,k=0): t=tt(d); ph=np.cumsum(f*(1+.03*np.sin(TAU*7*t)))/SR; x=((ph%1)*2-1).astype('f4')*(.6+.4*np.sin(TAU*31*t)).astype('f4'); return fade(nrm(bp(st(x)+nz(d,'dr',k)*.7,250,3800,1),.20*v),.05,.08)
def train(d,v=.5,k=0,n=9):
    """a toy train in a tube: rolls down, coasts up. speed is a half sine, as it should be"""
    sp=lambda t:np.sin(np.pi*np.clip(t/d,0,1)); x=nrm(paint(d,lambda t,f:sp(t)**1.2*(hump(f,240*(1+.8*sp(t)),.9)+.3*hump(f,1700*(.6+.7*sp(t)),.8)),('tr',k),.6),.22); r=(1-np.cos(np.pi*np.linspace(0,1,400)))/2
    for i in range(1,n*2): u=np.interp(i/(n*2),r,np.linspace(0,1,400)); c=wood(430,.6,i%3,.10)*np.float32(.35*sp(u*d)+.1); j=int(u*d*SR); m=min(len(c),len(x)-j); x[j:j+m]+=c[:m]
    return pan_(x,-.7,.7)*np.float32(v*1.6)
@C_
def whistle(v=.5): t=tt(.42); e=np.minimum(1,t/.03)*np.minimum(1,(.42-t)/.08); x=sum(np.sin((TAU*((f*(1+.012*np.minimum(1,t/.08))*t)%1)).astype('f4')) for f in (740.,932.,1109.))*e.astype('f4'); return nrm(st(x)+bp(nz(.42,'wh'),900,3000)*e.astype('f4')[:,None]*.5,.17*v)
@C_
def sonar(v=.5,f=1180.): t=tt(3.2); return nrm(st(np.sin((TAU*((f*t)%1)).astype('f4'))*(np.minimum(1,t/.004)*(np.exp(-t/.12)+.22*np.exp(-t/.8))).astype('f4')),.22*v)
def zap(v=.5,k=0,d=.35): t=tt(d); a=glide(5200,900,d,(1,.4),.07); return nrm(a+hp(nz(d,'zp',k),3000)*ex(d,.03)*.35,.28*v)
def electric(d,v=.5,k=0): t=tt(d); r=rng('el',k); a=np.interp(t,np.linspace(0,d,int(d*30)+2),r.uniform(.2,1,int(d*30)+2)); x=np.sign(np.sin(TAU*100*t))*a; return fade(nrm(bp(st(x.astype('f4'))+nz(d,'el',k)*.4*a[:,None].astype('f4'),700,6500,1),.13*v),.05,.1)
def ice_bed(d,v=.5,k=0): return crackle(d,2.2,(900,5200),(.01,.04),('ice',k),.35*v)
def lava(d,v=.6,k=0):
    r=rng('lv',k); x=nrm(paint(d,lambda t,f:(.6+.4*np.sin(TAU*.45*t+1))*(hump(f,95,.9)+.22*hump(f,900,1.2)),('lv',k),.8),.24)
    for i in range(int(d*5)): b=bubble(float(np.exp(r.uniform(np.log(70),np.log(260)))),float(round(r.uniform(.12,.28),2)),2.2); j=int(r.uniform(0,d-.3)*SR); p=(r.uniform(-.8,.8)+1)*np.pi/4; x[j:j+len(b)]+=b*np.array([np.cos(p),np.sin(p)],'f4')*np.float32(r.uniform(.3,.9))
    return fade(x*np.float32(v*1.5),.1,.05)
def iron(d,v=.5,k=0):
    """a sea of liquid metal: slow, heavy, close"""
    q=rng('ir',k).uniform(.45,1,int(d/1.4)+4); x=paint(d,lambda t,f:np.interp(t,np.linspace(0,d,len(q)),q)*(hump(f,70,.9)+.30*hump(f,310,.8)+.05*hump(f,2200,1.)),('ir',k),.95); return fade(x/(np.sqrt((x**2).mean())+1e-9)*np.float32(.10*v),min(.7,d/4),min(.8,d/4))
def shimmer(d,v=.5,k=0,f=(3200,9000),rate=22,fn=None):
    """tiny glass"""
    r=rng('shm',k); o=np.zeros((int((d+.6)*SR),2),'f4')
    for i in range(int(d*rate)):
        u=r.random(); 
        if fn is not None and r.random()>fn(u): continue
        x=tink(float(round(np.exp(r.uniform(np.log(f[0]),np.log(f[1])))/200)*200),.5,.4,i%5); p=(r.uniform(-.95,.95)+1)*np.pi/4; j=int(u*d*SR); o[j:j+len(x)]+=x*np.array([np.cos(p),np.sin(p)],'f4')*np.float32(r.uniform(.15,.7))
    return o*np.float32(v)
@C_
def ringpass(v=.5,f=880.,k=0):
    """a ring of letters going by: not a real sound, a marker"""
    a=modal(np.array([f,f*1.5,f*2.01]),[1,.5,.25],[1.1,.8,.5],1.2,3.,k,.5); w=whoosh(.7,900,4200,.42,.6,('rp',k),(0,0)); return pad0(nrm(a,.17*v)*1.,np.asarray(w)*np.float32(.22*v))
def rise(d,v=.5,f0=180.,f1=3800.,k=0): return fade(nrm(paint(d,lambda t,f:np.clip(t/d,0,1)**2.2*hump(f,f0*(f1/f0)**np.clip(t/d,0,1),.8),('ri',k),.8),.42*v),.02,.02)
def quake(d,v=.6,k=0): x=rumble(d,44.,('q',k)); r=np.abs(lp(nz(d,'qk',k)[:,0],7))[:,None]; return nrm(x*(.4+r/r.max()),.55*v)
def pencil(d,v=.5,k=0,rate=5.): 
    q=rng('pc',k).uniform(.25,1,int(d*rate*2)+4); return fade(nrm(paint(d,lambda t,f:np.interp(t,np.linspace(0,d,len(q)),q)**1.5*(hump(f,3600,.8)+.5*hump(f,900,.6)),('pc',k),.2),.14*v),.01,.03)
def cloth(d,v=.5,k=0,rate=7.,c=700.): q=rng('cl',k).uniform(0,1,int(d*rate)+4)**2.2; return fade(nrm(paint(d,lambda t,f:np.interp(t,np.linspace(0,d,len(q)),q)*hump(f,c,1.1),('cl',k),.6),.20*v),.05,.08)
@C_
def clunk(v=.7,k=0,f=190.): return pad0(thud(v,f*.5,.3,k,.2),clang(f,.35*v,.5,k)*np.float32(.8),tick(1300.,.6*v,.06,k%4,.6))
@C_
def lampon(v=.6): return pad0(tick(900.,.9*v,.08,1,.8),np.r_[np.zeros((int(.03*SR),2),'f4'),fade(st(np.sin(TAU*120*tt(.9)).astype('f4')*np.exp(-tt(.9)/.25).astype('f4'))*np.float32(.05*v),.01,.1)])
@C_
def cash(v=.6): return pad0(tink(2093.,v,1.1,1),np.r_[np.zeros((int(.09*SR),2),'f4'),tink(2637.,v,1.4,2)],tick(1100.,.5*v,.05,1,.6))
@C_
def bonk(k=0,v=.7): return pad0(thud(v,120-8*k,.32,k,.4),wood(300+35*k,v*.9,k,.18),np.r_[np.zeros((int(.05*SR),2),'f4'),debris(.6,.5*v,k,(500,2600),9)])
_w=None
def walla(d,k=0,v=.5):
    """a crowd: the narrator many times over, shifted and blurred until no word is left"""
    import soundfile as sf,glob
    r=rng('wl',k); F=sorted(glob.glob(S_+'/vo/*.wav')); o=np.zeros((int(d*SR),2),'f4')
    for i in range(26):
        y,sr=sf.read(F[r.integers(0,len(F))]); y=y if y.ndim==1 else y.mean(1); f=2**r.uniform(-.55,.45); m=int((d+.2)*sr*f); a=r.integers(0,max(1,len(y)-m-1)); y=y[a:a+m][::int(r.choice([1,-1]))]; x=np.interp(np.arange(int(d*SR))/SR*sr*f,np.arange(len(y)),y,right=0.).astype('f4'); p=(r.uniform(-.9,.9)+1)*np.pi/4; o+=x[:,None]*np.array([np.cos(p),np.sin(p)],'f4')
    return fade(nrm(bp(o,220,2300,1),.16*v),d*.35,d*.3)
class Fx:
    def __init__(s,a,b,name): s.a,s.b,s.name=a,b,name; e=b+8; s.dry=Bus(a-1,e); s.snd={k:Bus(a-1,e) for k in ('room','hall','space','cave','shaft')}; s.auto=[]
    def p(s,t,x,g=1.,pan=0.,**w):
        if isinstance(x,list): [s.p(a,b,g,pan,**w) for a,b in x]; return
        s.dry.add(x,t,g*w.get('dry',1.),pan); [s.snd[k].add(x,t,g*v,pan) for k,v in w.items() if k in s.snd and v]
    def out(s):
        x=s.dry.x.copy()
        for k,b in s.snd.items():
            if np.abs(b.x).max()>1e-5: x+=verb(b.x,k,.62,0.)
        if s.auto: q=sorted(s.auto); x*=np.interp(np.arange(len(x))/SR+s.a-1,[p[0] for p in q],[p[1] for p in q]).astype('f4')[:,None]
        return hp(x,30)
    # ---- things that keep coming back
    def suit(s,t0,t1,period=4.2,v=.5,hr=None,hv=.5,seed=0):
        """breathing, and a heart if hr (beats a minute) is given"""
        t=t0; i=0; r=rng('suit',seed)
        while t<t1-1.5: q=period*r.uniform(.92,1.08); s.p(t,breath(q*.27,q*.36,q*.08,(seed,i),v),room=.10); t+=q; i+=1
        if hr: t=t0+.3; 
        while hr and t<t1-.3: h=hr if np.isscalar(hr) else np.interp((t-t0)/(t1-t0),[0,1],hr); s.p(t,heart(hv)); t+=60/h*r.uniform(.985,1.015)
    def birds(s,t0,t1,v=.5,seed=0,rate=.9):
        r=rng('bs',seed); t=t0+r.uniform(0,.5)
        while t<t1-.6: s.p(t,bird(int(r.integers(0,12)),v*r.uniform(.4,1.)),1.,r.uniform(-.9,.9),hall=.25); t+=r.exponential(1/rate)+.15
def spin_down(s,t0,t1,v=.6,n0=26.,n1=5.,k=0):
    for t,x in ticking(t0,t1,n0,n1,1900.,.5*v,k): s.p(t,x,1.,0,room=.25)
    s.p(t1,clunk(v,k),1.,0,room=.3)
def fx_a(s):
    s.p(-.4,sea(20.6,1,.9)); s.p(0,wind(20,700,1,.6),.10)
    for t,k,g,p in ((3.6,1,.5,-.6),(6.0,4,.35,.5),(10.6,2,.4,.7),(14.9,5,.32,-.4)): s.p(t,gull(k,g),1.,p,hall=.5)
    s.p(1.15,dig(1,.95),1.15,room=.2); s.p(1.16,thud(.7,70.,.4),.8)
    for i,h in enumerate((.55,1.35,2.15,2.95,3.6,4.2)): s.p(7.12+h,dig(2+i,.75+.05*(i%2)),.85,(-1)**i*.15,room=.15); s.p(7.12+h+.38,dig(12+i,.35),.5,.4,room=.1)
    s.auto+=[(20.2,1.),(23.4,1.)]; s.p(12.2,wood(600,.5,1),.6,room=.2); s.p(12.9,debris(1.8,.35,3,(2500,7000),18),.7); s.p(15.7,dig(9,.3),.4,.5)
    r=rng('seep'); [s.p(17.2+3.*u,bubble(float(r.uniform(260,620)),.11,1.5),.28*r.uniform(.4,1),r.uniform(-.3,.3),room=.2) for u in np.sort(r.random(20))]; [s.p(t,tink(1180.,.5,1.2,3),.55,.75,hall=.8,dry=.5) for t in (18.85,19.05,19.25,19.45)]; [s.p(19.55+i*.19,dig(20+i,.35),.28*(1-.13*i),.5+.08*i) for i in range(5)]
    s.p(20.1,sea(3.2,2,.55)); s.p(20.7,rumble(3.1,42.,1),.9); s.p(20.9,pour(1.5,True,3,.35),.7,room=.2); s.p(22.0,rise(1.75,.35,90,700,2),.9)
    s.p(23.86,whoosh(3.9,120,2600,.94,1.1,3,(-.2,.2)),1.05); [s.p(23.79+x*3.8,whoosh(.55,220,1900+300*i,.45,.8,20+i,((-1)**i*.7,(-1)**i*-.7)),.55,shaft=.35) for i,x in enumerate((.20,.44,.52,.66,.79))]; s.p(27.60,boom(38.,3.,.6,2),.6,space=.4)
    s.p(32.5,sea(3.4,3,.8)); s.p(33.8,gull(3,.35),1.,-.6,hall=.5); [s.p(t,dig(30+i,.25),.4) for i,t in enumerate((33.3,33.9))]; s.p(34.95,dig(33,.4),.5); s.p(35.05,cloth(.7,.6,1),.8); s.p(35.1,glide(620,210,.62,(1,.3,.1)),.30,hall=.4)
    s.p(37.0,whoosh(10.4,130,900,.5,.9,31,(-.3,.3)),.55,hall=.3); s.p(47.36,tink(1500,.5,1.2,1),.7,space=.4); s.p(37.03,pop(420,.5),.8,room=.3)
    spin_down(s,49.20,51.86,.75,34,6.5)
    s.p(52.8,wind(2.9,520,2,.6),.75); [s.p(t,crunch(i,.7),.9,.1) for i,t in enumerate((53.15,53.55))]; s.p(53.95,cloth(.6,.6,2),.7)
    for i,(t,f0,f1) in enumerate(((55.42,300,3000),(56.04,400,4200),(56.62,300,3400),(57.25,150,1500),(57.88,500,5200),(58.50,250,2200))): s.p(t-.16,whoosh(.42,f0,f1,.42,.9,40+i,((-1)**i*.8,(-1)**i*-.8)),.8,hall=.25)
    s.p(56.1,shimmer(.4,.5,1),.5); s.p(57.9,shimmer(.5,.6,2),.6); s.p(57.25,iron(.7,.9,1),.8); s.p(58.5,wind(.7,800,3,.3),.5)
    s.p(60.9,whoosh(5.6,70,320,.75,1.2,50,(0,0)),.9); s.p(65.0,whoosh(1.75,260,4200,.80,1.0,51,(-.1,.1)),1.05,shaft=.3); [s.p(65.95+i*.08,whoosh(.34,900,5200,.5,.7,52+i,(p,-p)),.45) for i,p in enumerate((.9,-.9,.7,-.8))]
def fx_b(s):
    s.p(67.3,creak(.55,.5,260,1,1.1),.6,room=.3); s.p(67.7,whoosh(2.8,180,700,.35,.9,1,(-.5,.5)),.4); s.p(69.6,creak(.5,.35,300,2,1.1),.5,room=.3)
    s.p(71.45,swish(.3,.5,2),.6); s.p(71.72,pop(300,.8,.6,.12),1.,-.2,room=.3); s.p(71.74,wood(420,.7,1),.8,room=.3); s.p(72.6,creak(.6,.4,240,3,1.15),.5,room=.3); s.p(72.5,whoosh(2.4,160,650,.5,.9,3,(.5,-.5)),.40); s.p(75.0,splash(.55,1,.9),.75,.2,room=.25); s.p(75.0,pop(420,.6),.8,.2)
    s.p(79.0,swish(.28,.5,4),.55); s.p(79.22,pop(310,.8,.6,.12),1.,-.2,room=.3); s.p(79.24,wood(440,.7,2),.75,room=.3); s.p(79.9,whoosh(2.3,160,700,.5,.9,5,(.5,-.5)),.40); s.p(82.45,splash(.6,2,.9),.8,.1,room=.25); s.p(82.80,splash(.8,3,1.1),1.,-.1,room=.25); s.p(82.82,paper(.25,.7,1),.8,-.1); s.p(83.6,creak(.5,.35,520,4,1.1),.4,-.1)
    r=rng('flip'); [s.p(87.1+2.4*u**.8,wood(float(600+100*r.integers(0,8)),.4,i%6,.08),.38*r.uniform(.4,1),r.uniform(-.7,.7),room=.25) for i,u in enumerate(np.sort(r.random(34)))]; s.p(84.6,whoosh(6.6,150,420,.5,.9,6,(-.5,.5)),.28)
    s.p(91.75,pop(380,.7),.9,.2,room=.3); s.p(91.8,cloth(.9,.5,3,11.),.6,.2); s.p(92.85,whoosh(1.25,240,2600,.48,1.,7,(-.8,.8)),.95); s.p(94.05,pop(450,.7),.9,.2,room=.3); s.p(94.1,cloth(.7,.5,4,11.),.6,.2)
    s.p(95.0,sea(6.2,5,.30)); s.p(97.0,whoosh(3.4,150,520,.5,.9,8,(-.4,.4)),.35); s.p(99.72,thud(.45,130,.2,5,.9),.9,-.55,room=.3); s.p(99.72,thud(.45,118,.2,6,.9),.9,.55,room=.3); s.p(99.74,paper(.18,.4,3),.6)
    s.p(102.58,swish(.24,.8,9,700,3800,(0,0),.8),.8); s.p(102.77,thud(1.,75,.45,7,.8),1.25,room=.35); s.p(102.77,nrm(bp(nz(.2,'slap'),500,3600)*ex(.2,.018),.5),.8,room=.35); s.p(102.9,glide(170,120,.55,(1,.3),.16),.5)
    s.p(105.6,motor(6.3,34,.5,.6,.3,.03,220,1),.9); s.p(105.6,rumble(6.4,46.,2),.55); [s.p(t,whoosh(.5,300,1500,.5,.8,60+i,(.9,-.9)),.35) for i,t in enumerate((107.6,108.7,109.5,110.0,110.5,110.95,111.4))]
    s.p(111.9,wind(8.8,480,5,.5),.42); s.p(111.9,rumble(8.7,44.,3),.40); s.birds(112.0,114.4,.5,1); s.p(114.7,crickets(3.0,1,.9),.9); s.birds(118.2,120.4,.6,2)
    s.p(120.62,motor(6.15,48,.5,.3,.08,.02,320,2),.7,room=.2); [s.p(t,x,.35,.2,room=.2) for t,x in ticking(120.9,125.5,3.,3.,1500.,.4)]; s.p(125.60,bonk(0,.8),.9,.25,room=.3)
    for i,h in enumerate((.35,1.05,1.7,2.4,3.05,3.7)): s.p(126.75+h,bonk(i,.95),1.15,(-.35,.35)[i%2],cave=.22); s.p(126.75+h+.02,tink(1250+90*i,.5,.35,i),.5,(-.35,.35)[i%2]); s.p(126.75+h+.12,cloth(.4,.5,20+i),.5)
    s.p(130.8,wind(6.6,380,7,.5),.35); s.p(137.75,nrm(modal(np.array([110.,220,331,442,663]),[1,.7,.5,.3,.2],[2.2,1.8,1.2,.8,.5],2.3,4.,9,.5),.4),.55,hall=.4); s.p(137.70,swish(.4,.7,12,800,5200,(0,0),.5),.7)
    s.p(139.6,wind(7.7,600,8,.6),.25); s.birds(139.7,147.0,.55,3,.8)
    for i in range(5): t=139.62+1.875*i; s.p(t-.28,creak(.62,.75,300 if i%2 else 270,30+i,1.3),.85,(-.45,.45)[i%2],hall=.12); s.p(t+.55,whoosh(.8,200,900,.5,.9,70+i,((-.6,.6) if i%2==0 else (.6,-.6))),.45)
    s.p(147.35,thud(.6,90,.35,8,.7),.8,-.2,room=.3); s.p(147.9,tink(1900,.4,.7,4),.6,-.3,room=.3); [s.p(150.0+i*.30,thud(.6,95-7*i,.35,10+i,.8),.85,.35,room=.3) for i in range(4)]; [s.p(150.02+i*.30,crunch(5+i,.6),.6,.35,room=.2) for i in range(4)]; s.p(151.5,tink(2300,.4,.7,5),.6,.35,room=.3); s.p(151.7,creak(1.0,.25,210,9,1.1),.4,.2)
    s.suit(154.0,162.4,3.3,.55,(92,70),.55,1); s.p(160.4,glide(420,300,1.5,(1,.25)),.10,shaft=.4); s.p(162.75,whoosh(2.5,120,600,.8,1.,80,(0,0)),.35,shaft=.3)
    s.p(166.48,rise(.10,.3),.4); s.p(166.57,thud(.8,85,.4,11,.8),1.,room=.3); s.p(166.57,paint(1.3,lambda t,f:np.exp(-t/.25)*hump(f,2600,1.1),'puff',.9),.9,hall=.2); s.p(166.6,debris(1.6,.45,12,(1800,6000),30),.8); s.p(168.4,ringpass(.9,1175.,1),.9,hall=.3); s.p(170.6,shimmer(.9,.5,5,fn=lambda u:u),.5)
def fx_c(s):
    s.p(171.35,wind(24.22,560,10,.7),.95); s.p(171.35,wind(24.22,1500,11,.8,.5),.30); s.p(176.3,cloth(3.95,.9,31,12.,520.),.85,.3,room=.1); s.p(180.2,cloth(3.2,.4,32,9.,480.),.4,.5); s.p(180.45,glide(900,520,1.6,(1,.2)),.07); [s.p(180.5+i*.17,tink(2400-60*i,.3,.12,i),.25,-.1) for i in range(10)]
    [s.p(t,crunch(10+i,.8),.95,.1) for i,t in enumerate((174.4,174.95,175.5,183.75,184.3))]; s.p(184.8,rumble(2.2,40.,5),.6,shaft=.3)
    s.p(187.0,motor(1.5,95,.45,.15,.4,.01,900,5),.55,room=.1); s.p(187.1,paint(1.6,lambda t,f:np.exp(-t/.7)*hump(f,2200*np.exp(-t*.9),.9),'air',.8),.7); s.p(187.42,swish(.25,.4,13),.4); s.auto+=[(187.3,1.),(188.4,.10),(190.25,.10),(190.36,1.)]
    s.p(190.65,tick(2600.,.6,.05,1),.6,room=.1); s.p(190.95,cloth(1.9,1.,33,8.,600.),.85); s.p(192.2,tink(2700,.4,.5,7),.5)
    [s.p(t,crunch(20+i,.95),1.1,(-.15,.1)[i%2]) for i,t in enumerate((193.35,193.95,194.65))]; s.p(195.28,crunch(25,1.),1.1); s.p(195.36,cloth(.22,.8,34),.8); s.auto+=[(195.56,1.),(195.62,0.),(196.2,0.),(196.4,1.)]
    # and then there is no air
    s.suit(197.0,211.6,4.3,.72,(86,66),.80,2); s.suit(212.4,217.5,4.0,.55,66,.6,3)
    s.p(213.95,ringpass(.9,784.,2),1.); s.p(215.62,ringpass(.9,988.,3),1.)
    for i,h in enumerate((.54,1.08,1.58,2.12,2.62,3.67,4.71,7.29,7.83,8.33,8.88)): s.p(217.71+h,thud(.45,150,.16,20+i,.9),.75,(-1)**i*.15,room=.3); s.p(217.71+h-.05,paper(.16,.6,40+i),.7,(-1)**i*.15,room=.2)
    s.p(217.8,wind(8.9,900,12,.4),.12); s.p(223.6,swish(1.3,.5,14,250,1400,(0,0),.5),.5)
    s.suit(227.2,234.8,4.4,.6,62,.6,4); [s.p(227.12+h,ringpass(.6,f,5+i),.75) for i,(h,f) in enumerate(((.45,659.),(.95,784.),(2.1,988.)))]
    r=rng('lights'); [s.p(232.6+2.3*u,tink(float(2200+200*r.integers(0,12)),.4,1.2,i%5),.35*u,r.uniform(-.7,.7),space=.4) for i,u in enumerate(np.sort(r.random(16)))]
    s.p(235.0,shimmer(12.,.40,7,(2600,7600),7),.7,space=.35); s.p(235.0,rumble(12.,40.,6),.35); s.p(240.9,whoosh(1.7,240,900,.5,.8,82,(-.6,.2)),.35); s.p(239.5,st((np.sin(TAU*120*tt(4.0))*.03+np.sin(TAU*240.7*tt(4.0))*.015).astype('f4')),.6)
    r=rng('nu'); [s.p(247.3+11.8*u,zap(.4,i%7,.16),.22*r.uniform(.3,1),r.uniform(-.9,.9),space=.3) for i,u in enumerate(np.sort(r.random(44)))]
    for i,h in enumerate((7.58,9.08,10.43)): s.p(247.17+h,zap(.8,9+i),.9,space=.4); s.p(247.17+h,tink(3000,.6,1.5,i),.6,space=.4)
    for i,h in enumerate((.75,3.84,5.19)): s.p(259.21+h,zap(1.,12+i),1.,space=.4); s.p(259.21+h,thud(.5,70,.3,30+i),.6); s.p(259.21+h,tink(3400,.6,1.5,i+3),.6,space=.4)
    [s.p(t,x,.55,0,room=.25) for t,x in ticking(265.2,266.35,24.,9.,1150.,.6,2)]; s.p(265.2,motor(1.2,62,.35,.05,.3,.01,600,6),.5); s.p(266.42,clunk(.6,3,330.),.8,room=.3); s.p(266.6,swish(.5,.5,15),.5); s.p(267.05,lampon(.8),.9)
    s.suit(268.4,274.7,4.6,.6,62,.6,5); s.p(270.84,zap(1.,20,.25),.9,space=.6); s.p(270.86,tink(3520,.8,2.4,9),.9,space=.6); s.p(274.7,rise(.0+2.5,.35,70,500,9),.7)
def fx_d(s):
    s.p(277.27,crack(1.,1,(120,1800),1.),1.1,cave=.3); s.p(277.35,debris(1.8,.6,21,(350,1800),30),1.,cave=.25); s.p(277.3,rumble(2.4,40.,7),.8)
    s.suit(279.6,284.4,3.8,.5,72,.5,6); [s.p(t,clang(980.,.5,.6,i),.55*g,p,cave=.5) for i,(t,g,p) in enumerate(((281.35,.35,.5),(281.95,.8,.4),(282.35,.9,.35),(282.8,.8,.3),(283.25,.45,.3)))]; s.p(281.9,walla(1.5,3,.8),.8,.35,cave=.4); s.p(282.6,wood(300,.6,3),.5,.35,cave=.3)
    s.p(284.6,motor(4.5,41,.5,.8,1.0,.03,260,7),.6); [s.p(284.9+i*.62,clang(420.,.35,.8,i%3),.32,.25,cave=.4) for i in range(6)]; s.p(288.05,whoosh(.8,240,1500,.55,.8,84,(.2,.3)),.4); s.p(288.5,clang(262.,.7,2.6,5),.8,.2,cave=.45); s.suit(285.0,290.6,3.8,.5,72,.5,7)
    s.p(290.95,whoosh(1.6,200,1700,.55,1.,85,(.4,-.2)),.7); s.p(292.55,wood(500,.7,4),.8,room=.3); s.p(292.75,tink(1600,.4,.7,6),.5,room=.3); s.p(293.2,wind(1.8,700,13,.8),.8); s.p(293.25,motor(1.75,58,.4,.1,.1,.02,520,8),.5)
    s.birds(295.0,297.5,.4,5,.8); s.p(295.62,swish(.22,.5,16,500,2500,(0,0),.7),.5); s.p(295.74,pad0(tink(1450,.8,.9,11),thud(.5,140,.2,31,.3)),1.1,room=.25); s.p(296.29,tink(3300,.6,.5,12),.9,-.35,room=.25); s.p(296.54,tink(2900,.6,.6,13),.9,.35,room=.25)
    s.p(298.2,drill(6.0,74,.9,1),.75,.15,cave=.12); s.p(298.2,rumble(6.1,52.,8),.7); [s.p(t,x,.55,-.25,room=.2) for t,x in ticking(298.3,304.0,9.,22.,1700.,.55,3)]; s.p(304.19,clunk(.9,4,160.),1.1,room=.3,cave=.15); s.p(304.3,motor(1.4,60,.4,.02,1.2,.02,400,9),.5)
    s.p(306.2,rumble(12.6,50.,9),.45); s.p(306.2,crackle(12.4,9,(1800,6500),(.01,.03),21,.35),.8); s.p(306.3,drill(8.4,58,.7,2),.50,cave=.1); s.p(310.2,pop(260,.6,1.6,.14),.8,-.3,room=.2)
    for t,d,h in ((314.93,1.3,True),(316.83,.8,False),(317.93,1.4,True)): s.p(t,motor(d,72 if h else 60,.5,.05,.1,.02,600,10),.6); s.p(t+.05,pour(d,True,31+int(d*10),.6),.8,cave=.1); s.p(t+.1,creak(d*.8,.6,150,40+int(d*10),.8),.7,cave=.15)
    s.p(318.8,wind(6.6,430,14,.7),.9); s.p(319.6,creak(.9,.6,170,45,1.2),.55,-.2,hall=.2); s.p(321.95,clang(208.,.6,2.2,6),.7,hall=.35); s.p(323.5,creak(.7,.5,150,46,1.15),.45,.3,hall=.2); [s.p(t,gull(8,.5),.0) for t in (0,) if 0]
    s.suit(325.4,330.4,3.4,.55,78,.6,8); s.p(328.32,ringpass(1.,659.,8),1.1); s.p(332.1,whoosh(2.35,90,1500,.62,1.2,86,(0,0)),1.0,hall=.2); s.p(334.35,tick(1800.,.6,.05,2),.6,room=.3); s.p(335.0,tick(1500.,.5,.05,3),.5,-.4,room=.3)
def fx_e(s):
    s.suit(337.5,341.8,3.4,.5,80,.6,9); s.p(339.15,ringpass(1.,784.,9),1.05); s.p(340.17,crack(.7,3,(600,5000),.7),.7,hall=.3); s.p(340.2,shimmer(1.6,.6,10,fn=lambda u:1-u),.8,hall=.3)
    s.p(342.0,wood(300,.5,5,.3),.6,room=.3); s.p(342.05,crunch(40,.7),.6,room=.2); s.p(342.92,nrm(bp(nz(.12,'apple'),900,5200)*ex(.12,.02),.4),.8,.3,room=.2); s.p(342.94,pop(600,.4,.7,.08),.7,.3); s.p(343.5,swish(2.2,.35,17,160,600,(0,0),.5),.4)
    s.p(346.08,lava(7.98,1.,1),1.0); s.p(346.08,rumble(7.98,46.,10),.8); [s.p(t,cloth(.8,.7,50+i,9.),.5,(-1)**i*.5) for i,t in enumerate((347.0,349.2,351.4,352.9))]; s.auto+=[(354.0,1.),(354.05,0.),(354.9,0.),(355.1,1.)]
    s.p(355.18,creak(.7,.9,240,51,1.3),.9,-.4,room=.4); s.p(355.24,motor(1.2,46,.5,.05,.2,.05,380,11),.7,room=.3); s.p(355.35,cloth(.8,1.,54,12.),.9,.4,room=.3); s.p(355.6,creak(.5,.8,330,52,1.4),.8,.5,room=.4); [s.p(355.9+i*.13,wood(260+70*i,.8,i,.2),.9,(-.8,.7,-.5,.6,.0)[i],room=.45) for i in range(5)]; s.p(356.55,clunk(.7,5,140.),.9,.6,room=.5)
    s.suit(357.0,366.2,4.0,.55,68,.55,10); s.p(357.54,clunk(.7,6,300.),.8,room=.2); s.p(357.56,lampon(.9),.8); s.p(357.2,rumble(7.0,38.,11),.6); s.p(364.3,shimmer(2.0,.6,11,fn=lambda u:1-.7*u),.8,hall=.35)
    s.p(366.4,shimmer(7.6,.35,12,(3000,8200),5),.7,hall=.35); s.p(370.2,tink(3136,.8,1.8,14),.9,hall=.4); s.p(370.35,tink(4180,.6,1.6,15),.7,hall=.4)
    s.p(374.2,rumble(5.,60.,12),.45); s.p(374.2,crackle(6.8,12,(1500,6000),(.01,.03),22,.35,lambda u:1-.7*u),.9,room=.2); [s.p(379.4+u,tink(float(2400+300*(i%4)),.4,.2,i),.45,(-1)**i*.2,room=.3) for i,u in enumerate((0,.35,.6,1.0,1.2,1.75))]; s.p(380.45,pad0(tink(980,.7,.7,16),thud(.6,120,.25,33,.4)),1.,.35,room=.3)
    s.p(384.0,sea(9.2,6,.28)); s.p(384.3,rumble(8.8,42.,13),.7); [s.p(t,creak(1.5,.7,92,60+i,1.12),.6,(-1)**i*.4,cave=.2) for i,t in enumerate((385.0,387.2,389.1,391.0))]; [s.p(t,swish(.7,.5,18+i,300,1400,(-.6,.6),.5),.5) for i,t in enumerate((388.1,389.0,389.9))]
    s.suit(393.3,398.3,3.4,.45,82,.5,11); s.p(393.75,ringpass(1.,880.,10),1.); s.p(395.95,shimmer(2.6,.8,13,(3600,10000),20),.9,space=.3)
    s.p(398.6,crack(.6,5,(500,4200),.8),.7,cave=.2); s.p(400.75,rise(1.6,.8,60,900,12),1.); s.p(400.75,quake(1.65,.8,1),1.); s.p(402.33,boom(34.,3.4,1.,4),1.1,hall=.5); s.p(402.33,crack(1.,6,(150,2600),1.2),1.1,hall=.3); s.p(402.4,paint(2.4,lambda t,f:np.exp(-t/.9)*(hump(f,420,1.4)+.4*hump(f,2400,1.)),'erupt',.9),1.7); s.p(402.6,debris(2.0,.8,23,(300,2400),46),1.2,hall=.2)
    s.suit(404.9,411.5,3.2,.5,88,.55,12); s.p(405.5,shimmer(1.,.6,14,(3600,9000),12),.8,space=.3); s.p(406.45,swish(.35,.8,21,500,3600,(-.3,.7),.5),.7); s.p(406.6,tink(3700,.4,.8,17),.5,.6,space=.3); s.p(408.2,ringpass(1.1,988.,11),1.1)
def count42(s,t0,t1,v=.6,k=0):
    """the 42:00 clock: runs with the ride, stops dead on the word"""
    n=26; [s.p(t0+(t1-t0)*(i/n),tick(1750.*(1 if i%2 else .86),(.20+.26*np.sin(np.pi*i/n))*v,.03,(i+k)%4,.35),1.,.55,room=.18) for i in range(1,n)]; s.p(t1,clunk(.95*v,k,210.),1.1,.35,room=.3); s.p(t1+.01,tink(1760.,.55*v,.9,k),.55,.35,hall=.3)
def fx_f(s):
    s.suit(411.9,418.2,3.2,.5,(88,84),.55,13); s.p(414.9,ringpass(1.,659.,12),1.05); s.p(416.85,crack(.8,7,(500,4200),.8),.8,hall=.35); s.p(416.95,shimmer(1.5,.7,15,(2400,7000),26,lambda u:1-u),.9,hall=.45); s.p(416.5,rise(.45,.5,300,3000,13),.6)
    s.p(418.8,rumble(6.0,50.,14),.55); s.p(420.0,rise(4.4,.5,50,320,14),.8); s.p(421.6,creak(2.2,.9,120,70,1.5),.7,-.3,cave=.25); s.p(423.0,creak(1.5,.9,96,71,1.7),.8,.3,cave=.25)
    r=rng('snap'); [s.p(422.6+2.4*u,wood(float(700+100*r.integers(0,9)),.6,i%6,.07),.55*r.uniform(.4,1),r.uniform(-.7,.7),room=.3) for i,u in enumerate(np.sort(r.random(40)))]; s.p(424.5,pad0(thud(1.,62,.6,40,.5),crack(.8,8,(200,2400),.5)),1.15,cave=.3); s.p(424.6,debris(1.0,.4,24,(900,4200),16),.7,room=.2)
    [s.p(426.4+i*.24,wood(520+45*i,.5,i%6,.12),.5,(-1)**i*.35,room=.3) for i in range(8)]; s.p(428.37,pad0(tink(1318,.9,1.8,20),thud(.7,90,.4,41,.7)),1.,hall=.4); s.p(428.4,shimmer(1.2,.6,16,(2600,7600),24,lambda u:1-u),.8,hall=.4)
    s.p(430.8,motor(3.2,36,.28,.3,.4,.01,240,12),.5); s.p(433.6,wood(380,.4,2),.35,.5,room=.3)
    [s.p(t,wood(760,.35,i,.08),.5,.35,room=.3) for i,t in enumerate((435.6,437.4,438.9))]; [s.p(t,x,.7,-.45,room=.25) for t,x in ticking(434.62,435.40,26,8,1700.,.45,1)]; s.p(435.42,clunk(.5,8,260.),.6,-.45,room=.3); s.p(436.3,cloth(.8,.4,72),.5); s.p(438.2,creak(.5,.3,620,73,1.1),.35,.2)
    s.p(440.9,tink(5200,.35,.12,21),.5,-.1); s.p(441.06,pad0(tink(2350,.8,.7,22),wood(640,.5,3,.1)),1.,room=.3); s.p(441.75,tink(4700,.4,.25,23),.6,.1,room=.2); s.p(442.6,shimmer(1.4,.35,17,(4200,9000),8),.6,hall=.3); s.p(444.25,swish(.2,.5,22,600,2800,(.6,.1),.7),.7); s.p(444.42,pad0(paper(.14,.8,60),wood(560,.6,4,.1)),1.,.35,room=.3)
    s.p(445.8,whoosh(1.85,120,1500,.80,1.1,90,(0,0)),.9); s.p(447.05,thud(.5,70,.5,42,.8),.8,hall=.4); s.p(447.1,shimmer(1.3,.6,18,(3000,8000),20),.8,hall=.4)
    s.p(449.6,glide(300,700,.75,(1,.3),None,1.4),.18,hall=.3); s.p(450.52,splash(.9,4,1.1),1.,room=.25); s.p(450.54,pop(700,.6,2.2),.8); r=rng('drop'); [s.p(450.65+1.5*u,bubble(float(r.uniform(700,1900)),.06,1.7),.3*(1-.5*u),r.uniform(-.8,.8),room=.3) for u in np.sort(r.random(28))]; [s.p(451.9+i*.35,tink([2093,2637,3136,3520][i],.45,1.2,24+i),.5,(-.6,.6,-.2,.3)[i],hall=.45) for i in range(4)]; s.p(454.03,pop(520,.7,1.8),.9,.45,room=.3)
    s.suit(455.7,459.3,3.0,.45,84,.5,14); s.p(457.05,whoosh(.65,200,2200,.5,1.,91,(.3,-.3)),.9); s.p(457.75,rise(.45,.4,90,700,15),.7); s.p(458.25,pad0(thud(.8,80,.4,43,.5),wood(210,.7,5,.3)),1.,-.15,cave=.3)
    s.p(459.8,creak(.8,.5,280,74,1.15),.5,-.2,room=.3); s.p(460.5,whoosh(1.3,300,1500,.55,.9,92,(.8,.3)),.45); s.p(460.95,pour(1.5,False,5,.8),1.,.35,room=.25); s.p(461.3,creak(1.0,.6,240,75,.8),.6,.1,room=.3); s.p(462.05,pad0(tink(880,.6,1.2,28),thud(.4,130,.25,44,.6)),.7,.3,room=.3); s.p(462.6,creak(.8,.35,250,76,1.1),.4,room=.3)
    s.suit(464.8,470.2,3.1,.5,(84,90),.55,15); s.p(467.2,ringpass(1.1,587.,13),1.1); s.p(468.72,crack(.95,9,(180,2600),1.0),1.05,cave=.35); s.p(468.8,debris(1.4,.6,25,(400,2400),28),.9,cave=.25); s.p(468.72,rumble(1.8,42.,15),.7)
    s.p(470.8,rumble(4.6,40.,16),.35); [s.p(t,wood(300,.25,i,.2),.35,(-1)**i*.6,hall=.6) for i,t in enumerate((471.6,473.2))]; s.suit(471.0,474.6,3.2,.45,None,.4,16); s.p(475.03,clunk(.95,9,170.),1.1,hall=.5); [s.p(475.05+i*.11,lampon(.7),.7,(-.7,.7,0)[i],hall=.4) for i in range(3)]; s.p(475.1,st((np.sin(TAU*120*tt(5.4))*.02+np.sin(TAU*240*tt(5.4))*.01).astype('f4')),.35); s.p(477.7,swish(.5,.4,23,300,1200,(0,0),.6),.5)
    r=rng('letters'); [s.p(481.0+i*.62,tink(float(700+60*((i*5)%7)),.35,.6,30+i%5),.30,(-.7+.13*i),room=.4) for i in range(11)]; [s.p(t,creak(.7,.35,420,77+i,1.2),.35,(-1)**i*.5,room=.35) for i,t in enumerate((481.6,483.7,485.6))]
    s.p(487.35,whoosh(.95,300,3200,.93,1.,93,(.6,.35)),1.); s.p(488.26,pad0(thud(1.,58,.7,45,.3),crack(.9,10,(200,2800),.6)),1.25,.3,hall=.35); s.p(488.35,debris(1.3,.6,26,(500,3400),30),.9,.3,room=.3); [s.p(488.56+.022*i,clang(520+70*(i%4),.35,.35,i%4),.45,-.5+.1*i,room=.35) for i in range(11)]; s.p(488.82,clunk(.7,11,240.),.9,room=.35)
    s.suit(489.9,495.3,3.6,.6,72,.5,17); s.p(489.8,rumble(5.6,44.,17),.6); [s.p(t,whoosh(.6,140,900,.5,.9,94+i,((-1)**i*.8,(-1)**i*-.8)),.30) for i,t in enumerate((490.6,491.9,493.2,494.3))]
    s.p(495.3,lava(5.1,.7,2),.65); s.p(495.3,rumble(10.6,36.,18),.8); s.suit(495.6,500.0,3.4,.5,86,.6,18); s.p(496.0,cloth(.5,.8,80),.8); s.p(500.35,whoosh(1.0,200,1400,.5,.9,98,(.4,-.2)),.55); s.p(501.55,thud(.8,58,.6,46,.8),.9,cave=.3); s.p(501.6,wood(180,.5,1,.3),.5,cave=.3)
    s.p(505.7,rumble(5.4,33.,19),.9); s.p(505.7,shimmer(5.0,.4,19,(1800,5200),7),.55,hall=.6); s.suit(505.9,510.6,3.5,.55,(86,96),.65,19); [s.p(t,creak(1.6,.5,70,81+i,1.2),.5,(-1)**i*.5,cave=.4) for i,t in enumerate((506.8,509.0))]
    s.p(510.9,rumble(3.7,30.,20),.8); s.p(511.6,rise(2.93,1.,40,420,16),1.2); s.p(512.4,whoosh(2.3,60,500,.92,1.2,99,(.7,.1)),.9); s.p(514.55,boom(30.,4.2,1.,6),1.35,hall=.6); s.p(514.55,crack(1.,12,(90,1800),1.4),1.2,cave=.4); s.p(514.57,paint(3.0,lambda t,f:np.exp(-t/1.1)*(hump(f,160,1.5)+.5*hump(f,1500,1.4)),'theia',1.),1.9)
    s.p(515.2,shimmer(2.1,.5,20,(900,4200),46,lambda u:1-.7*u),.7,hall=.4); s.p(515.3,whoosh(2.0,500,180,.4,1.1,100,(-.6,.6)),.6); s.p(517.2,thud(.5,95,.5,47,.9),.8,.4,hall=.5); [s.p(518.2+i*.42,thud(.7,60-4*i,.6,48+i,.9),.8,(-.4,.4)[i%2],cave=.4) for i in range(5)]; s.p(517.9,lava(3.1,.6,3),.6)
    s.p(521.1,rumble(8.0,31.,21),.55); s.p(523.9,shimmer(3.2,.7,21,(2000,7000),20,lambda u:np.sin(np.pi*u)),.8,space=.6); s.p(524.7,rise(2.0,.4,120,900,17),.5); s.p(526.9,whoosh(2.3,90,700,.92,1.1,101,(0,0)),.75)
def fx_g(s):
    s.suit(529.3,532.4,2.6,.5,(96,104),.65,20); s.p(529.2,rise(3.55,.9,60,900,18),1.1); s.p(529.2,rumble(3.6,46.,22),.8); s.p(532.72,boom(33.,3.6,.95,7),1.2,hall=.35); s.p(532.72,splash(.9,5,1.6),1.1,cave=.4); s.p(532.75,paint(1.8,lambda t,f:np.exp(-t/.5)*hump(f,300*np.exp(-t*.8)+60,1.3),'plunge',.9),1.6)
    s.p(533.1,iron(4.9,1.,2),1.1); s.p(533.2,lava(4.7,.55,4),.7); s.suit(534.5,537.8,3.2,.5,82,.6,21)
    s.p(538.7,cloth(.4,.4,83),.4); s.p(539.0,tink(900,.35,.4,31),.4,-.3,room=.3); s.p(539.05,clang(420.,.25,.5,3),.35,.5,room=.3); s.p(539.85,pour(3.55,False,6,.9),1.05,-.45,room=.25); s.p(539.95,pour(3.45,True,7,1.),1.05,.45,room=.25)
    s.p(543.5,pour(2.25,True,8,1.05),1.1,.05,room=.2); s.p(543.8,creak(1.9,.5,180,84,.8),.6,room=.3); [s.p(t,x,.5,.1,room=.2) for t,x in ticking(543.85,545.7,10,20,1300.,.45,2)]; s.p(545.86,clunk(.9,12,130.),1.05,room=.3); s.p(546.25,creak(.4,.4,150,85,1.1),.4,room=.3)
    s.p(547.0,iron(7.6,.95,3),1.); s.suit(547.2,554.2,3.3,.5,80,.6,22); s.p(550.4,whoosh(2.7,110,900,.45,1.,102,(-.8,.2)),.75); s.p(551.0,st((np.sin(TAU*180*tt(3.2))*.03+np.sin(TAU*361*tt(3.2))*.012).astype('f4')*np.sin(np.pi*tt(3.2)/3.2).astype('f4')),.7,-.3); [s.p(551.6+i*.23,glide(1900,1900,.07),.10,-.3,space=.5) for i in (0,1,3)]
    s.p(554.5,lava(4.8,.75,5),.75); r=rng('lamp'); [s.p(554.6+4.5*u,bubble(float(r.uniform(110,240)),.26,1.7),.55*r.uniform(.5,1),r.uniform(-.3,.3),room=.3) for u in np.sort(r.random(14))]; s.p(556.17,swish(.4,.5,24,300,2400,(-.4,-.4),.6),.8,room=.2); s.p(556.35,pop(420,.6,2.),.8,-.4,room=.3); s.p(558.02,swish(.4,.5,25,2400,300,(.4,.4),.3),.8,room=.2); s.p(558.2,pop(420,.6,.5),.8,.4,room=.3)
    s.p(559.3,motor(6.2,31,.5,.8,.5,.03,240,13),.8); s.p(559.4,iron(6.2,.9,4),.8); s.p(560.0,whoosh(5.2,70,420,.8,1.1,103,(-.5,.5)),.7)
    s.p(565.6,electric(2.4,.9,1),.75); s.p(566.0,rise(1.92,.6,200,2600,19),.7); s.p(565.6,iron(4.6,.7,5),.7); s.p(567.92,zap(1.,30,.4),.9,hall=.4); s.p(567.92,boom(48.,2.2,.6,8),.8,hall=.4); s.p(567.95,electric(2.1,.6,2),.6)
    r=rng('needles'); [s.p(570.15+4.6*u,tink(float(3000+200*r.integers(0,10)),.4,.16,i%5),.30*r.uniform(.3,1),r.uniform(-.9,.9),room=.3) for i,u in enumerate(np.sort(r.random(70)))]; [s.p(t,creak(.3,.25,900,86+i,1.4),.25,(-1)**i*.5,room=.3) for i,t in enumerate((570.6,571.9,573.0))]; s.p(570.1,rumble(4.9,48.,23),.35)
    s.p(575.0,whoosh(3.4,70,700,.62,1.1,104,(0,0)),.8,hall=.2); s.p(576.95,electric(4.0,.55,3),.45); s.p(576.95,shimmer(3.4,.4,22,(1600,5200),12),.6,space=.5); s.p(581.0,wind(3.9,1100,20,.5,1.1,.5),.7,-.4); s.p(581.19,whoosh(2.2,400,1900,.4,1.,105,(-.9,.5)),.5)
    s.p(584.9,iron(4.5,.85,6),.85); s.suit(585.0,589.0,3.6,.5,78,.55,23); [s.p(585.35+i*.42,nrm(modal(np.array([f,f*2.01,f*3.02]),[1,.4,.2],[1.8,1.1,.6],1.9,8.,40+i,.4),.3),.45,.2+.15*i,space=.5) for i,f in enumerate((329.6,415.3,493.9))]
def fx_h(s):
    s.p(589.3,iron(3.5,.7,7),.6); s.p(589.9,shimmer(1.1,.9,23,(2400,8000),46,lambda u:u),1.,.4,hall=.35); s.p(591.0,pop(600,.7,1.8),.9,.4,hall=.3); s.p(592.0,shimmer(.8,.6,24,(2400,8000),30,lambda u:1-u),.8,.4,hall=.3); s.p(592.1,swish(.6,.5,26,900,300,(.4,.2),.5),.6)
    [s.p(t,x,.6,-.55,room=.3) for t,x in ticking(592.85,594.1,14,14,1500.,.45,3)]; s.p(592.85,motor(1.3,70,.3,.1,.1,.01,500,14),.45,-.5); s.p(594.16,pad0(clunk(.7,13,330.),zap(.5,31,.3)),1.,-.45,room=.3); s.p(594.50,pad0(paper(.1,.8,61),thud(.7,150,.2,53,.4)),1.,-.5,room=.3)
    s.p(594.95,drill(.55,92,.8,3),.9,.2,room=.2); s.p(594.9,motor(.6,88,.5,.02,.03,.02,900,15),.6,.2); s.p(595.48,clang(300.,.95,1.6,7),1.1,.2,room=.35); s.p(595.5,crack(.6,13,(600,4200),.3),.7,.2); s.p(595.99,pad0(paper(.1,.8,62),thud(.7,150,.2,54,.4)),1.,.35,room=.3)
    s.p(596.9,motor(2.8,28,.3,.1,.2,.01,300,16),.6); [s.p(t,x,.5,-.4,room=.3) for t,x in ticking(596.95,599.6,4,4,1250.,.4,1)]
    for i in range(13): s.p(597.24+i*.172,pencil(.15,1.,90+i),1.1*(1-.03*i),(-1)**i*.35,room=.2)
    s.p(597.24,thud(.5,90,.3,55,.4),.8,room=.3); s.p(597.2,quake(2.4,.6,2),.6)
    s.p(600.12,quake(3.4,1.,3),1.1); s.p(600.16,nrm(modal(np.array([55.,110.,164.,221.,331.,467.]),[1,.8,.55,.45,.3,.2],[7.,6.,5.,4.,3.,2.],7.5,3.,60,.6),.5),1.05,hall=.55); [s.p(603.0+.3*i,whoosh(1.2,90,420,.4,1.,106+i,(-.3,.3)),.25) for i in (0,2)]; s.p(605.3,shimmer(2.6,.45,25,(1400,4200),18),.7,hall=.4); [s.p(607.5+.17*i,tink([1319,1480,1760,1976,2217][i],.55,.9,32+i),.7,(-.6+.3*i),hall=.4) for i in range(5)]
    s.p(610.6,swish(.8,.3,27,200,900,(-.4,.2),.5),.4); s.p(611.3,pad0(wood(330,.7,2,.16),thud(.5,120,.25,56,.6)),.9,.2,room=.3); s.p(612.44,quake(2.2,1.,4),1.2,.2); s.p(612.44,boom(44.,2.2,.7,9),.8,.2,hall=.3); [s.p(612.6+.5*i,whoosh(.9,110,500,.35,1.,109+i,(.2,.2)),.35) for i in range(3)]; s.p(614.6,whoosh(1.4,200,1900,.5,1.,112,(.6,-.6)),.9); s.p(615.9,pad0(wood(420,.7,3,.14),paper(.15,.6,63)),.9,-.1,room=.3); [s.p(616.05+.1*i,wood(560+80*i,.45,i,.09),.55,-.1+.1*i,room=.3) for i in range(4)]
    s.p(616.85,pencil(1.4,.7,103,4.),.8,.2,room=.3); [s.p(t,x,.35,.6,hall=.3) for t,x in ticking(616.9,621.8,1.0,1.0,1050.,.5,0)]; s.p(618.6,cloth(.8,.5,87),.5); s.p(619.82,pencil(1.22,1.2,104,3.),1.3,.05,room=.15); s.p(621.08,tick(1400.,.6,.05,2),.7,.25,room=.2)
    s.p(622.0,rumble(4.6,42.,24),.4); s.p(623.0,shimmer(2.4,.35,26,(1400,4000),16),.55,hall=.4); s.p(626.55,thud(.6,70,.5,57,.8),.8,cave=.2); s.p(627.4,shimmer(1.8,.35,27,(1400,4000),16),.5,hall=.4); s.p(628.7,swish(.6,.4,28,700,200,(-.7,-.7),.4),.6); s.p(628.8,swish(.6,.4,29,700,200,(.7,.7),.4),.6); s.p(629.1,thud(.6,60,.5,58,1.),.8,cave=.3); [s.p(632.6+.26*i,tink([1976,2349,2637,2960,3136,3520,3951][i],.6,1.,37+i),.75,(-.8 if i%2 else .8),hall=.45) for i in range(7)]
    s.p(634.6,st((np.sin(TAU*210*tt(1.15))*.016).astype('f4')),.8); [s.p(634.75+.13*i,tick(2300.,.4,.03,i%4,.2),.5,.05,room=.2) for i in range(6)]; s.p(635.76,pad0(pop(900,.8,.4,.14),zap(.4,32,.2)),1.,room=.3); s.p(635.8,shimmer(.7,.5,28,(3000,8000),24,lambda u:1-u),.7,room=.3)
    for i,t in enumerate((636.45,636.70,636.98,637.25,637.50,637.80,638.05,638.33,638.60,638.90,639.15,639.42)): s.p(t,card(i,.85),.95,(-.5,.4,-.1,.6,-.6,.2,.0,-.3,.5,-.2,.35,0)[i],room=.25)
    for i,t in enumerate((640.45,641.60,642.62)): s.p(t-.02,pad0(thud(.8,140-12*i,.28,60+i,.5),paper(.2,.8,64+i),wood(240+30*i,.5,i,.14)),1.1,(-.1,-.5,.5)[i],room=.3); [s.p(t+.28+.13*j,card(20+3*i+j,.6),.6,(-.1,-.5,.5)[i],room=.25) for j in range(3)]
    s.birds(644.0,652.6,.95,6,1.7); s.p(644.0,wind(8.8,900,21,.6,1.2,.4),.28); [s.p(t,crunch(50+i,.4),.45,(.5-.1*i),room=.05) for i,t in enumerate((644.5,645.15,645.8,646.45,647.1))]; [s.p(t,card(30+i,.5),.5,(-.4,.3,-.1,.5)[i]) for i,t in enumerate((649.0,650.0,650.9,651.8))]; s.p(647.0,whoosh(3.5,120,360,.5,.8,113,(.6,-.6)),.2); s.p(651.0,st((np.sin(TAU*(190+6*np.sin(TAU*5*tt(1.5)))*tt(1.5))*.02).astype('f4')*np.sin(np.pi*tt(1.5)/1.5).astype('f4')),.35,.6)
    s.p(653.23,shimmer(2.2,.9,29,(2200,7600),30,lambda u:np.sin(np.pi*u)),.95,hall=.45); s.p(654.4,rise(1.0,.4,200,1700,20),.6); s.p(654.7,whoosh(1.4,150,800,.4,1.,114,(0,0)),.6); s.p(655.6,pad0(tink(740,.7,1.8,44),thud(.4,110,.3,63,.8)),.8,hall=.4); s.p(657.95,pad0(tink(1760,.9,2.4,45),tink(2637,.6,2.,46)),1.,hall=.55); s.p(657.95,boom(58.,2.0,.5,10),.7,hall=.4)
    s.p(661.0,paper(.35,.6,67),.6,-.3,room=.3); s.p(661.7,paper(.3,.5,68),.5,.4,room=.3); s.p(663.2,swish(.38,.6,30,300,1500,(0,0),.85),.8); s.p(663.60,pad0(thud(1.,82,.45,64,.25),wood(230,.9,4,.2),clang(150.,.3,.4,1)),1.35,room=.35); s.p(664.62,creak(.18,.6,480,88,1.3),.5,room=.3); s.p(664.72,pad0(paper(.12,.7,69),pop(260,.4,1.4)),.8,room=.3); s.p(668.7,tick(1200.,.5,.05,2),.0)
    for i,(t,d) in enumerate(((670.3,.5),(671.45,.55),(672.65,.15))): s.birds(t,t+d+.62,.9,30+i,4.)
    s.p(670.85,crickets(.62,2,.9),.9); s.p(672.0,crickets(.62,3,.9),.9); [s.p(670.3+.415*i,swish(.40,.5,31+i,300,1700,((-1)**i*.6,(-1)**i*-.6),.5),.5) for i in range(6)]; s.p(672.8,iron(4.5,.9,8),.9); s.p(672.9,rise(4.3,.6,50,500,21),.8); s.suit(673.0,677.0,3.2,.5,(86,96),.6,24)
def fx_i(s):
    s.suit(677.3,681.2,3.0,.5,92,.6,25); s.p(677.95,rise(.42,.6,300,3800,22),.7); s.p(678.36,crack(1.,14,(600,5200),1.),1.1,hall=.45); s.p(678.38,shimmer(2.4,.9,30,(1800,8800),36,lambda u:1-.8*u),1.,hall=.55); s.p(678.36,boom(41.,2.8,.8,11),1.,hall=.4)
    s.p(681.6,wood(260,.5,1,.2),.4,-.3,room=.3); s.p(682.2,nrm(paint(.9,lambda t,f:np.sin(np.pi*np.clip(t/.9,0,1))*hump(f,210,.9),'roll',.3),.3),1.,.5,room=.3); s.p(683.10,pad0(wood(190,.9,2,.25),thud(.8,95,.35,65,.5)),1.1,.3,room=.35); s.p(683.86,pad0(wood(640,.7,3,.12),tick(1500.,.5,.05,2)),.9,room=.3); [s.p(t,pad0(paper(.1,.6,70+i),wood(720,.4,i,.08)),.7,(-.3,.3)[i%2],room=.25) for i,t in enumerate((682.75,684.05))]; s.p(684.7,whoosh(2.2,55,420,.55,1.2,115,(0,0)),1.); s.p(685.6,lava(2.7,.6,6),.75); s.p(685.7,rumble(2.6,50.,25),.8); [s.p(t,wood(700,.45,i,.09),.55,(.3,-.3)[i],room=.3) for i,t in enumerate((686.6,687.0))]
    r=rng('jig'); [s.p(688.6+3.2*u**.7,wood(float(900+100*r.integers(0,10)),.5,i%6,.05),.32*(.4+u),r.uniform(-.6,.6),room=.25) for i,u in enumerate(np.sort(r.random(64)))]; s.p(688.5,rise(3.35,.6,80,1300,23),.7)
    [s.p(t,whoosh(.55,120,900,.85,1.,116+i,(p,p*.2)),.8) for i,(t,p) in enumerate(((690.75,-.8),(691.05,.8),(691.35,.0)))]; s.p(691.9,pad0(thud(1.,48,.9,66,.4),wood(140,.9,5,.4)),1.4,cave=.35); s.p(691.92,crack(.8,15,(200,2200),.5),.9,cave=.3); s.p(692.5,thud(.8,55,.5,67,.7),.9,cave=.3); [s.p(693.6+.55*i,creak(.8,.6,84-5*i,89+i,1.2),.6,(-1)**i*.3,cave=.3) for i in range(3)]
    s.p(697.35,wood(520,.4,2,.1),.5,.4,room=.3); s.p(697.5,pencil(5.3,.45,105,2.2),.8,.45,room=.2); s.p(700.95,tick(1300.,.6,.05,1),.6,.5,room=.25)
    r=rng('thr'); [s.p(703.3+3.8*u,nrm(modal(np.array([f,f*2.003,f*3.01]),[1,.35,.15],[1.5,.9,.5],1.6,10.,i%9,.3),.2),.34*r.uniform(.4,1),r.uniform(-.9,.9),space=.5) for i,(u,f) in enumerate(zip(np.sort(r.random(26)),r.choice([110.,146.8,164.8,220.,246.9,293.7,329.6,440.],26)))]; s.p(703.0,whoosh(6.0,60,260,.5,1.1,119,(-.4,.4)),.4); s.suit(703.4,709.0,3.8,.45,(88,76),.6,26)
    s.suit(709.4,713.8,3.2,.5,(100,112),.7,27); s.p(709.4,rise(5.75,.9,50,2600,24),1.1); s.p(709.4,rumble(5.7,44.,26),.8); s.p(711.0,shimmer(4.0,.6,31,(2400,8800),24,lambda u:u),.7,hall=.4); s.auto+=[(715.12,1.),(715.22,1.),(735.8,1.)]
    s.p(715.19,boom(36.,4.4,.75,12),1.,space=.6); s.p(715.19,tink(1318.5,.7,3.0,47),.6,space=.7)
    s.suit(716.7,721.0,5.2,.85,(58,52),.85,28); s.suit(724.9,730.8,5.4,.7,(52,50),.8,29); s.p(721.25,wind(3.6,700,22,.5,1.,.3),.22); s.p(721.3,sea(3.5,7,.35)); s.p(722.0,walla(2.6,5,.6),.5); s.birds(721.3,724.2,.4,8,1.6); r=rng('thr2'); [s.p(724.9+2.4*u,nrm(modal(np.array([f,f*2.003]),[1,.35],[2.,1.2],2.1,14.,i%9,.3),.2),.36*r.uniform(.4,1),r.uniform(-.9,.9),space=.6) for i,(u,f) in enumerate(zip(np.sort(r.random(18)),r.choice([146.8,220.,293.7,329.6,440.,587.3],18)))]
    s.suit(731.1,732.9,4.,.5,50,.7,30); a=[(-.7),(.7),(-.35),(.35),(-.85),(.85),0.,(-.5),(.5),0.]; [s.p(733.03+.045*i,pop(360+45*i,.75,1.8),.85,p,room=.3) for i,p in enumerate(a)]; s.p(734.2,swish(1.2,.35,37,250,900,(-.7,.7),.5),.5)
    s.p(736.0,rise(.9,.5,60,900,25),.7); s.p(736.89,boom(40.,2.6,.8,13),1.,hall=.35); s.p(736.7,whoosh(1.7,90,1600,.35,1.1,120,(0,0)),.9); s.p(737.0,shimmer(3.6,.6,32,(2400,8800),24,lambda u:1-.6*u),.7,hall=.4); s.p(736.9,rumble(7.2,46.,27),.7); s.suit(738.0,743.8,3.2,.5,(104,92),.6,31); s.p(738.6,swish(1.0,.7,38,250,1500,(-.6,.6),.5),.7)
def fx_j(s):
    s.p(744.2,iron(5.8,.9,9),.9); s.suit(744.4,749.6,3.6,.5,84,.55,32); s.p(744.9,swish(1.6,.6,39,150,800,(-.7,.7),.5),.8)
    s.p(750.95,creak(1.3,.6,300,92,1.3),.6,room=.3); s.p(751.0,swish(1.3,.6,40,250,1300,(-.4,.5),.6),.7); s.p(752.31,pad0(tink(1480,.7,1.2,48),wood(520,.5,1,.12)),.9,.3,room=.3)
    [s.p(t,pad0(pop(330,.8,.6,.12),wood(460+60*i,.8,i,.14)),1.,p,room=.3) for i,(t,p) in enumerate(((753.60,-.45),(754.10,.45)))]; s.p(754.62,swish(.35,.5,41,500,2000,(0,0),.7),.6); s.p(754.92,wood(600,.8,3,.16),.9,room=.3); s.p(755.1,pencil(.85,1.1,106,2.),1.1,room=.2)
    s.p(756.6,wind(7.6,800,23,.4,1.2,.4),.10); [s.p(757.0+.0*i,tink(1046,.0,.5,0),.0) for i in (0,)]; s.p(758.18,whistle(.95),.95,-.25,hall=.3); s.p(758.80,train(3.5,1.,1,10),1.25,room=.25); s.p(762.30,clunk(.5,14,220.),.7,.35,room=.3); count42(s,758.82,762.66,1.,0)
    s.p(764.4,sea(4.7,8,.30)); s.p(764.75,whistle(.7),.65,-.4,hall=.3); s.p(765.21,train(2.4,.9,2,8),1.1,room=.25); s.p(766.0,gull(9,.3),.8,.2,hall=.4); count42(s,765.21,767.73,1.,1)
    s.birds(769.3,773.8,.6,9,1.4); s.p(769.84,nrm(paint(2.2,lambda t,f:np.sin(np.pi*np.clip(t/2.2,0,1))**.7*(hump(f,900,.7)+.4*hump(f,2600,.6)),'bead',.2),.2),1.,room=.2); [s.p(769.84+.55*i+.25,tink(1700,.4,.2,49+i),.5,-.6+.4*i,room=.2) for i in range(4)]; s.p(772.02,pad0(tink(1500,.8,.5,53),wood(700,.6,2,.1)),.9,.6,room=.3); count42(s,769.84,772.11,1.,2)
    s.p(774.1,shimmer(3.0,.3,33,(2000,6200),12),.5,space=.4); r=rng('tubes'); [s.p(776.0+1.3*u,tink(float(1200+150*(i%12)),.45,.5,i%5),.30,r.uniform(-.8,.8),room=.35) for i,u in enumerate(np.linspace(0,1,26)**.8)]; s.p(777.45,shimmer(.6,.7,34,(1800,5000),40),.7,room=.3); s.p(777.49,whoosh(2.6,140,900,.5,1.,121,(-.5,.5)),.55); s.p(780.04,pad0(tink(1568,.9,1.8,54),tink(2349,.8,1.6,55),tink(3136,.6,1.4,56)),1.05,hall=.45); s.p(780.04,shimmer(.25,1.,35,(2400,7000),160),.9,hall=.4)
    s.p(781.4,wood(420,.6,1,.12),.6,-.4,room=.3); [s.p(781.56,nrm(paint(3.27,lambda t,f,c=c:np.sin(np.pi*np.clip(t/3.27,0,1))*hump(f,c,.35),('race',i),.2),.12),.9,p,room=.25) for i,(c,p) in enumerate(((420,-.5),(640,-.2),(900,.1),(1300,.4),(1900,.6)))]; [s.p(784.83+.0*i,tink([1046,1318,1568,2093,2637][i],.8,1.4,57+i),.62,(-.6,-.3,0,.3,.6)[i],hall=.4) for i in range(5)]
    r=rng('settle'); [s.p(785.6+.55*u,wood(float(700+100*r.integers(0,8)),.5,i%6,.06),.35,r.choice([-.5,.5]),room=.25) for i,u in enumerate(np.sort(r.random(26)))]; s.p(785.93,whoosh(1.9,120,900,.5,1.,122,(-.5,-.5)),.45); s.p(785.93,whoosh(1.72,140,1100,.5,1.,123,(.5,.5)),.45); [s.p(t,x,.4,-.4,room=.2) for t,x in ticking(785.95,787.95,18,18,1500.,.4,1)]; [s.p(t,x,.4,.4,room=.2) for t,x in ticking(785.97,787.75,18,18,1800.,.4,2)]; s.p(787.79,pad0(tink(2093,.9,1.2,62),clunk(.6,15,260.)),1.,.45,room=.35); s.p(787.98,pad0(tink(1568,.7,1.,63),clunk(.5,16,220.)),.85,-.45,room=.35); s.p(788.4,swish(1.0,.5,42,200,900,(-.2,.2),.5),.5); s.p(789.0,creak(1.3,.6,90,93,1.3),.5,.1,cave=.2)
    r=rng('gone'); [s.p(791.62+1.25*u,pop(float(round(r.uniform(380,1100))),.55,.5,.08),.42,r.uniform(-.8,.8),room=.35) for i,u in enumerate(np.sort(r.random(26)))]
    s.p(793.0,wind(8.2,1100,24,.4,1.1,.4),.35); [s.p(t,whoosh(d,260,f1,.5,1.,124+i,(p,-p)),g) for i,(t,d,f1,p,g) in enumerate(((793.7,1.3,1500,.6,.6),(795.2,1.2,2000,-.7,.75),(796.2,1.1,2200,.7,.7),(797.2,1.0,3200,-.9,.95),(798.0,.8,2400,.7,.6),(799.0,1.1,1700,.5,.7)))]; s.p(793.05,sea(1.6,9,.0)); [s.p(794.0+.62*i,glide(2350,2350,.05),.07,(-.2,.2)[i%2],space=.4) for i in range(11)]; s.p(799.36,cloth(.7,.8,94,14.,800.),.7,.15); count42(s,793.4,799.44,1.,3)
    s.p(801.35,rumble(1.1,44.,28),.5); s.p(802.29,glide(300,1250,1.30,(1,.35,.12),None,1.2),.34,room=.3); s.p(802.3,rise(1.32,.4,250,2600,26),.5); s.p(803.66,pad0(wood(300,.9,1,.22),pop(500,.8,.6)),1.05,-.15,room=.3); s.p(803.85,wood(330,.4,2,.14),.5,-.15,room=.3)
    s.p(805.3,pad0(clang(330.,.6,1.6,2),swish(.35,.6,43,800,3200,(0,0),.5)),.75,-.1,room=.3); s.p(806.9,motor(1.6,105,.5,.12,.2,.02,1000,17),.8); s.p(807.23,drill(1.18,132,1.,4),1.05,room=.25); s.p(807.3,debris(1.3,.5,27,(2400,7200),26),.8,room=.2); s.p(808.45,swish(.4,.5,44,1500,500,(0,0),.3),.6); s.p(808.62,tink(2100,.5,.7,64),.7,room=.3)
    s.suit(810.1,812.6,3.,.25,None,.4,33); s.p(812.76,tick(3200.,.5,.04,1,.2),.8,room=.1); s.p(812.81,tink(4186,.45,.6,65),.55,space=.6); s.p(812.81,whoosh(1.5,300,1400,.5,.7,130,(.1,-.1)),.22); count42(s,812.81,814.29,1.,4)
    s.p(817.0,whoosh(2.2,130,600,.5,1.,131,(-.6,-.6)),.30); s.p(817.0,whoosh(2.2,260,1200,.5,.9,132,(.5,.5)),.24); s.p(816.3,creak(.6,.3,300,95,1.1),.3,room=.3)
def fx_k(s):
    s.suit(822.4,826.9,3.4,.5,(80,74),.55,34); s.p(822.3,rumble(4.8,44.,29),.5); s.p(824.4,rise(.47,.5,300,3000,27),.6); s.p(824.87,crack(.75,16,(600,5000),.7),.9,hall=.35); s.p(824.9,shimmer(1.7,.7,36,(2400,7400),28,lambda u:1-u),.9,hall=.45)
    s.p(827.2,wood(280,.5,2,.18),.5,room=.4); s.p(827.6,tink(1760,.35,.6,66),.35,-.5,room=.4); [s.p(827.8+i*.42,coin(i,.45),.5,.3,room=.35) for i in range(4)]
    for i,(t,n) in enumerate(((829.87,8),(831.17,7),(832.42,6))): s.p(t-.55,nrm(paint(.95,lambda u,f:np.sin(np.pi*np.clip(u/.95,0,1))*(hump(f,1300,.8)+.4*hump(f,4200,.7)),('rake',i),.3),.2),.9,.2-.2*i,room=.3); [s.p(t-.35+.075*j,coin(10*i+j,.75),.62,.35-.09*j,room=.35) for j in range(n)]; s.p(t+.42,wood(340,.7,i,.16),.7,-.1,room=.35)
    s.p(832.9,cash(.8),.75,-.1,room=.4)
    s.p(834.6,wind(4.9,620,25,.6),.55); s.p(834.6,ice_bed(4.9,.9,1),.6); s.p(835.0,whoosh(2.6,150,800,.6,1.,133,(-.4,.4)),.5); s.p(836.6,sea(2.9,10,.35)); s.p(838.35,nrm(modal(np.array([620.,1240.,1860.,2610.,3400.]),[1,.7,.45,.3,.15],[2.4,1.8,1.2,.8,.5],2.6,3.,67,.4),.4),.6,.1,hall=.4); s.p(839.0,nrm(modal(np.array([620.,1240.,1860.,2610.,3400.]),[1,.7,.45,.3,.15],[2.4,1.8,1.2,.8,.5],2.6,3.,68,.4),.4),.4,.1,hall=.4)
    s.p(839.46,rumble(1.2,46.,30),.7); s.p(840.45,whoosh(1.2,700,110,.15,1.1,134,(0,0)),1.1); s.p(840.53,thud(.9,50,.8,68,1.),1.1,hall=.4)
    s.p(840.6,paint(14.2,lambda t,f:(hump(f,120,1.1)+.18*hump(f,480,.8))*(.75+.25*np.sin(TAU*.13*t)),'deep',.95),1.1); s.suit(841.3,844.2,3.4,.5,72,.55,35); r=rng('bub'); [s.p(840.7+13.6*u,bubble(float(r.uniform(260,760)),float(round(r.uniform(.05,.10),2)),1.7),.20*r.uniform(.4,1),r.uniform(-.8,.8),cave=.5) for u in np.sort(r.random(56))]
    [s.p(t,sonar(1.),g,p,cave=.75,space=.3) for t,g,p in ((844.75,.9,-.3),(847.6,.75,.35),(850.0,.55,-.2))]; s.p(844.5,motor(9.9,52,.4,.8,.8,.02,240,18),.65,-.2); s.p(844.6,whoosh(2.2,120,620,.45,.9,135,(-.4,-.4)),.55,cave=.3); s.p(850.35,motor(.6,140,.4,.03,.08,.03,600,19),.5,-.1,cave=.3); s.p(850.87,lp(clunk(.9,17,180.),900)*np.float32(1.4),1.,.05,cave=.5); [s.p(850.95+.09*i,bubble(480+70*i,.07,1.7),.35,.1,cave=.4) for i in range(6)]; s.p(851.95,whoosh(1.1,150,900,.35,1.,136,(.2,.2)),.8,cave=.3)
def fx_l(s):
    s.p(854.6,paint(3.15,lambda t,f:(hump(f,130*(1+.8*t/3),1.1)+.3*hump(f,700*(1+t),.9)*t/3),'up',.95),1.2); s.suit(854.7,857.3,2.2,.5,(100,118),.75,36); s.p(854.6,rise(3.12,1.,70,5200,28),1.35); [s.p(855.0+.36*i-.018*i*i,whoosh(.4,200,1500+250*i,.5,.8,137+i,((-1)**i*.7,(-1)**i*-.7)),.45) for i in range(8)]
    s.p(857.72,boom(34.,4.2,1.,14),1.35,hall=.6); s.p(857.72,crack(1.,17,(300,6000),1.3),1.35,hall=.4); s.p(857.74,paint(3.6,lambda t,f:np.exp(-t/1.0)*(.8*hump(f,500,1.5)+.7*hump(f,3600,1.3)),'burst',1.),2.3,hall=.2); s.p(858.0,debris(3.0,.9,28,(1200,7000),90),1.2,hall=.35); s.p(858.6,shimmer(3.,.5,37,(3000,9000),24),.7,hall=.4)
    d=881.9-857.74; x=wind(d,900,26,.35,.9,.6)+.6*wind(d,300,27,.3); t=tt(d)[:len(x)]; v=np.clip((d-.35-t)/(d-.35),0,1); x=x*(v**1.15)[:,None].astype('f4'); c=np.interp(t,[0,d],[1,.25]); s.p(857.74,x,2.2); fl=cloth(d,1.,96,15.,650.)*(v[:int(d*SR)]**1.4)[:len(cloth(d,1.,96,15.,650.)),None].astype('f4'); s.p(857.9,fl,1.1,.2)
    s.auto+=[(865.40,1.),(865.52,.30),(868.95,.30),(869.05,1.)]; s.suit(860.8,865.2,2.6,.5,(112,104),.5,37)
    s.p(866.9,creak(1.9,.9,190,97,1.2),2.2,-.2,room=.3); [s.p(t,x,2.0,0,room=.3) for t,x in ticking(867.0,868.7,9,9,1300.,.45,2)]; s.suit(869.3,872.8,2.9,.5,98,.45,38); s.suit(873.4,881.0,3.5,.6,(94,72),.6,39); s.p(877.4,ice_bed(4.,.6,2),.4)
    s.suit(882.0,888.6,5.0,.8,(64,54),.8,40); s.suit(889.4,893.2,5.2,.35,None,.5,41); s.p(887.0,shimmer(5.5,.35,38,(3600,9000),6),.5,space=.7); [s.p(t,tink(f,.35,2.0,i),.35,p,space=.8) for i,(t,f,p) in enumerate(((883.9,3520,.5),(885.7,2637,-.6),(890.6,3136,.3),(892.4,3951,-.4)))]
    s.p(893.8,whoosh(3.0,220,1300,.5,.8,150,(-.8,.8)),.40,space=.4); s.p(894.3,shimmer(2.4,.4,39,(4200,9600),14),.5,space=.6); s.p(897.2,paint(13.4,lambda t,f:(.55+.45*np.sin(TAU*.21*t+f*.0009))*hump(f,1900,.55)*.35+.25*(.5+.5*np.sin(TAU*.33*t+1.))*hump(f,900,.4),'aur',1.),.32,space=.5); [s.p(t,zap(.35,40+i,.12),.14,p,space=.7) for i,(t,p) in enumerate(((898.2,.5),(899.4,-.4),(900.7,.2),(909.0,-.5)))]
    s.p(901.7,whoosh(3.0,90,900,.6,1.1,151,(0,0)),.6); s.p(903.95,pad0(tink(1568,.6,1.2,69),pop(500,.4)),.6,space=.4); s.p(904.8,wind(2.4,1300,28,.5,1.,.5),.35); s.p(907.3,nrm(paint(2.5,lambda t,f:np.interp(t,[0,.2,.6,1.0,1.4,1.8,2.2,2.5],[.3,.9,.5,1.,.5,1.,.7,.1])*(hump(f,2400,.6)+.5*hump(f,5200,.6)),'sign',.7),.22),.9,space=.4); s.p(909.8,tink(2794,.8,2.,70),.8,.3,space=.6)
    s.suit(910.6,912.4,3.0,.5,(66,96),.7,42); x=wind(2.7,800,29,.3,.9,.6)*(np.linspace(0,1,int(2.7*SR))**1.6)[:,None].astype('f4'); s.p(911.55,x,2.0); s.p(911.5,cloth(.5,.8,98),.8); s.p(912.2,whoosh(2.2,300,140,.25,1.,152,(0,0)),.5)
    s.p(914.2,whoosh(3.6,80,520,.5,1.1,153,(0,0)),.55); prev=914.2
    for i,t in enumerate((917.90,919.65,920.34,920.86,921.46,921.94,922.50,923.04,923.58,924.12)):
        if i: s.p(prev,whoosh(t-prev,120,700+60*i,.5,1.,154+i,((-1)**i*.3,(-1)**i*-.3)),.45)
        s.p(t,pad0(tink(1318 if i%2 else 1760,.75,1.3,71+i%3),thud(.45,110,.25,70+i%4,.8)),.8*(1-.05*i),space=.35); s.p(t,(ice_bed(.8,.8,3) if i%2 else sea(.9,11,.3)),.35); prev=t
    s.p(924.3,wind(2.95,560,30,.7),.95); s.p(924.3,cloth(2.8,.6,99,11.,520.),.5,.5); s.p(927.2,crack(.9,18,(120,2000),1.3),1.,cave=.35); s.p(927.4,quake(1.6,.9,5),1.); s.p(927.5,debris(1.4,.8,29,(260,2000),46),1.,cave=.3); s.p(928.62,thud(1.,55,.7,74,.4),1.1,cave=.35); s.p(928.95,pour(1.2,True,9,1.),1.1,cave=.2); s.p(929.0,iron(1.4,.8,10),.8); s.p(930.05,pad0(clang(196.,.8,2.6,4),thud(.9,62,.6,75,.3)),1.,cave=.35)
    s.p(930.72,motor(1.0,60,.5,.05,.2,.03,420,20),.6); [s.p(930.8+.2*i,clang(420.,.3,.4,i%3),.35,room=.3) for i in range(4)]; s.p(931.5,whoosh(.85,200,1900,.6,1.,170,(0,0)),.8); s.p(932.2,pad0(wood(520,.8,2,.14),tick(1300.,.6,.05,1)),1.,.2,room=.3)
    s.p(934.1,st((np.sin(TAU*120*tt(1.3))*.014).astype('f4')),.6); [s.p(t,x,.5,-.5,room=.4) for t,x in ticking(934.15,935.2,2.,2.,1050.,.45,0)]; s.p(934.95,whoosh(1.25,160,1700,.6,1.1,171,(0,0)),.9); s.p(935.45,creak(.3,.7,220,100,1.2),.6,room=.3); s.p(935.72,pad0(wood(160,.8,3,.25),thud(.8,70,.4,76,.7)),1.,cave=.3); s.p(935.85,debris(.6,.6,30,(400,2600),18),.7,cave=.2)
    for i,(t,f1,g) in enumerate(((936.27,2600,.95),(937.09,3200,.9),(937.53,1500,.9),(937.69,900,1.),(938.80,4200,.8))): s.p(t-.12,whoosh(.75,200,f1,.25,1.1,172+i,((-1)**i*.5,(-1)**i*-.5)),g,hall=.15)
    s.p(937.69,iron(1.2,1.,11),1.); s.p(938.83,shimmer(1.6,.7,40,(2400,8000),30,lambda u:1-u),.8,hall=.4); [s.p(938.95+.03*i,pop(360+60*i,.6,1.8),.6,p,room=.3) for i,p in enumerate((-.7,.7,-.3,.3,-.8,.8))]; s.p(940.5,whoosh(2.6,90,900,.45,1.2,178,(0,0)),1.,hall=.15); s.p(942.55,pad0(wood(340,.6,1,.2),tick(1100.,.4,.06,3)),.7,room=.35)
def fx_m(s):
    s.p(944.3,sea(12.2,12,.85)); s.p(944.6,wind(11.8,700,31,.5),.12); s.p(946.4,gull(4,.45),1.,.5,hall=.5); s.p(949.0,gull(2,.3),1.,-.6,hall=.5); s.p(952.0,gull(5,.25),1.,.2,hall=.5)
    s.p(947.95,pad0(wood(420,.6,2,.12),cloth(.25,.6,101)),.9,.1,room=.15); s.p(948.85,cloth(.4,.6,102),.6,-.1); s.p(949.4,swish(.35,.5,45,400,1700,(0,0),.7),.5); s.p(950.15,dig(40,1.),1.1,-.05,room=.15); s.p(950.15,thud(.6,72.,.35,77),.7); s.p(951.4,dig(41,.3),.4,.3); s.p(952.5,pad0(tink(1500,.3,.3,72),wood(500,.3,1,.1)),.4,-.5)
    s.auto+=[(953.0,1.)]; s.p(953.5,cloth(.5,.4,103),.4,cave=.2); s.p(955.7,cloth(.5,.7,104),.6,cave=.2)
    for i,t in enumerate((956.45,957.25,958.05,958.85)): s.p(t-.20,swish(.24,.6,46+i,400,2000,(0,0),.85),.6); x=dig(50+i,1.); s.p(t,x if i<2 else lp(x,2600-900*(i-1)),1.25,(-1)**i*.12,cave=.28); s.p(t,thud(.95,66-3*i,.5,78+i,.8),1.05,cave=.2)
    s.p(957.0,rumble(2.2,40.,31),.45)
def fx_n(s):
    T0=959.25; s.p(959.68,pad0(dig(60,1.),thud(1.,58,.6,82,.8)),1.2,cave=.3); s.p(959.85,rise(3.12,1.,60,6000,29),1.25)
    for i,(t,f1) in enumerate(((.95,2600),(1.35,3000),(1.75,1500),(2.10,900),(2.50,900),(2.90,1600),(3.25,2800),(3.50,3400))): s.p(T0+t-.14,whoosh(.46,220,f1,.42,1.,180+i,((-1)**i*.8,(-1)**i*-.8)),.75)
    B=T0+3.75; s.p(B,crack(1.,19,(400,6000),.9),.9,hall=.3); s.p(B,paint(1.8,lambda t,f:np.exp(-t/.4)*(hump(f,700,1.4)+.6*hump(f,4200,1.1)),'nburst',1.),1.3); s.p(B+.1,debris(1.6,.7,31,(1200,6400),44),.9,hall=.3)
    for i,t in enumerate((5.,10.,15.,20.)):
        s.p(T0+t-.28,whoosh(.55,250,2600,.55,1.,190+i,(0,.1)),.8); s.p(T0+t,pop(300,.8,2.4,.14),.9,room=.3); s.p(T0+t+.02,shimmer(.7,.6,50+i,(2800,8000),30,lambda u:1-u),.6,hall=.3); s.p(T0+t+2.2,whoosh(.55,2000,300,.45,1.,195+i,(.1,0)),.7); s.p(T0+t+2.5,pad0(thud(.7,90,.35,84+i,.8),pop(420,.6,.45,.12)),.85,room=.3)
    s.p(T0+6.75,swish(.78,.8,60,300,1700,(-.2,.1),.9),.8); s.p(T0+7.5,pad0(wood(170,1.,2,.3),thud(1.,70,.5,88,.4),crunch(60,.8)),1.15,room=.3); [s.p(T0+7.5+.15625*i,pad0(wood(520+90*i,.9,i,.12),thud(.4,160,.15,89,.4)),.9,-.5+.25*i,room=.3) for i in range(5)]
    s.p(T0+8.125,clunk(.6,18,330.),.7,.3,room=.3); s.p(T0+8.44,pop(420,.8,1.8),.85,.45,room=.3); s.p(T0+8.75,pop(520,.8,1.8),.85,.5,room=.3); s.p(T0+9.375,pencil(1.1,1.1,107,3.),1.,.2,room=.2); s.p(T0+3.8,wind(18.5,620,32,.5),.10); s.p(T0+24.6,cloth(.6,.6,105),.6,.2)
CH={k:v for k,v in list(globals().items()) if k.startswith('fx_')}
def render(c):
    t=time.time(); a,b=chapters()[c]; s=Fx(a,b,c); globals()['fx_'+c](s); x=s.out(); os.makedirs(S_+'/fx',exist_ok=True); np.save(f'{S_}/fx/{c}.npy',x); print(c,'fx',round(time.time()-t,1),'s  peak',round(float(np.abs(x).max()),2),' ',round(lufs(x),1),'LUFS',flush=True)
if __name__=='__main__': [render(c) for c in sys.argv[1:]]
