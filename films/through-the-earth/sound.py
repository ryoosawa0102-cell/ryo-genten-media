"""Every sound in the film is computed here: instruments, rooms, noise with a painted spectrum. 48 kHz, float32, stereo."""
import numpy as np, functools, zlib
from scipy import signal as sg
SR=48000; TAU=2*np.pi
def hz(n): return 440.*2**((np.asarray(n,float)-69)/12)
PC=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def nn(s):
    """'F#4' -> 66"""
    if not isinstance(s,str): return s
    p=PC[s[0]]; i=1
    while i<len(s) and s[i] in '#b': p+=1 if s[i]=='#' else -1; i+=1
    return p+12*(int(s[i:])+1)
def rng(*a): return np.random.default_rng(zlib.crc32(repr(a).encode()))
def tt(d): return np.arange(int(d*SR))/SR
def osc(f,t,ph=0.): return np.sin((TAU*((f*t+ph)%1.)).astype('f4'))
def db(x): return 10**(x/20)
def st(x,pan=0.):
    """mono to stereo, equal power; pan -1..1"""
    a=(np.asarray(pan)+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)],1).astype('f4')*1.2
def fade(x,a=.005,b=.02):
    n,m=int(a*SR),int(b*SR); x=x.copy()
    if n: w=np.sin(np.linspace(0,np.pi/2,n))**2; x[:n]*=w if x.ndim==1 else w[:,None]
    if m: w=np.cos(np.linspace(0,np.pi/2,m))**2; x[-m:]*=w if x.ndim==1 else w[:,None]
    return x
def lp(x,f,o=2): return sg.sosfilt(sg.butter(o,f,'low',fs=SR,output='sos'),x,axis=0).astype('f4')
def hp(x,f,o=2): return sg.sosfilt(sg.butter(o,f,'high',fs=SR,output='sos'),x,axis=0).astype('f4')
def bp(x,a,b,o=2): return sg.sosfilt(sg.butter(o,[a,b],'band',fs=SR,output='sos'),x,axis=0).astype('f4')
def env(pts,n):
    """piecewise envelope from (seconds, level) pairs, smooth corners"""
    p=np.array(pts,float); return np.interp(np.arange(n)/SR,p[:,0],p[:,1]).astype('f4')
class Bus:
    def __init__(s,t0,t1): s.t0=t0; s.x=np.zeros((int((t1-t0)*SR)+1,2),'f4')
    def add(s,x,t,g=1.,pan=0.):
        if x is None or not len(x): return
        if x.ndim==1: x=st(x,pan)
        elif pan: a=(pan+1)*np.pi/4; x=x*np.array([np.cos(a),np.sin(a)],'f4')*1.414
        i=int(round((t-s.t0)*SR)); a=max(0,-i); b=min(len(x),len(s.x)-i)
        if b>a: s.x[i+a:i+b]+=x[a:b]*np.float32(g)
# ---------- painted noise ----------
def paint(d,fn,seed=0,width=1.,nfft=2048,hop=512):
    """noise whose spectrum over time is fn(t[:,None],f[None]) (linear magnitude); width 0 mono .. 1 wide"""
    n=int(d*SR); T_=n//hop+3; r=rng('paint',seed); f=np.fft.rfftfreq(nfft,1/SR); t=np.arange(T_)*hop/SR; M=np.broadcast_to(fn(t[:,None],np.maximum(f,1.)[None]),(T_,len(f))).astype('f4'); w=np.hanning(nfft).astype('f4'); k=np.sqrt(np.sum(w**2)*1.); out=[]
    c=[r.normal(size=(T_,len(f)))+1j*r.normal(size=(T_,len(f))) for _ in range(3 if width else 1)]
    for ch in range(2 if width else 1):
        z=c[0] if not width else c[0]*np.sqrt(1-width*.5)+c[1+ch]*np.sqrt(width*.5); y=np.fft.irfft(z*M,nfft,axis=1).astype('f4')*w; o=np.zeros((T_+4)*hop+nfft,'f4')
        for q in range(nfft//hop): seg=y[q::nfft//hop].reshape(-1); o[q*hop:q*hop+len(seg)]+=seg
        out.append(o[nfft//2:nfft//2+n])
    x=np.stack(out,1) if width else out[0]; return (x*k*.055).astype('f4')
def hump(f,c,w): return np.exp(-(np.log2(f/c)/w)**2*.5) # a band w octaves wide round c
def whoosh(d=1.2,f0=300.,f1=2500.,peak=.55,w=.9,seed=0,pan=(-.5,.5),back=.5):
    """air moving past: the band sweeps up to f1 at the peak and falls again"""
    def fn(t,f): u=t/d; e=np.where(u<peak,(np.maximum(u,0)/peak)**2.2,np.maximum(0,1-(u-peak)/(1-peak))**1.8); c=np.where(u<peak,f0*(f1/f0)**(np.minimum(u,peak)/peak),f1*(back)**((u-peak)/(1-peak))); return e*hump(f,c,w)*(c/600)**-.25
    x=paint(d,fn,seed,.6); a=(np.linspace(pan[0],pan[1],len(x))+1)*np.pi/4; x=x*np.stack([np.cos(a),np.sin(a)],1).astype('f4'); return fade(x/(np.abs(x).max()+1e-9)*.55,.01,.05)
def wind(d,c=420.,seed=0,gust=.6,w=.8,bright=.15):
    r=rng('wind',seed); k=max(4,int(d/1.3)+4); g=r.uniform(1-gust,1,k); h=r.uniform(-.5,.5,k)
    def fn(t,f): u=np.interp(t[:,0],np.linspace(0,d,k),g)[:,None]; v=np.interp(t[:,0],np.linspace(0,d,k),h)[:,None]; return u**1.5*(hump(f,c*2**(v+.5*u),w)+bright*hump(f,c*5*2**v,1.0)*.35)
    x=paint(d,fn,('w',seed),.9); return fade(x/(np.sqrt((x**2).mean())+1e-9)*.10,min(1.,d/4),min(1.,d/4))
def rumble(d,c=48.,seed=0,w=.7,wob=.4):
    r=rng('rum',seed); k=max(4,int(d*1.6)+4); g=r.uniform(1-wob,1,k); x=paint(d,lambda t,f:np.interp(t[:,0],np.linspace(0,d,k),g)[:,None]*(hump(f,c,w)+.12*hump(f,c*3.4,.8)),('r',seed),.5,8192,2048); return fade(x/(np.sqrt((x**2).mean())+1e-9)*.14,min(.4,d/4),min(.6,d/3))
# ---------- struck and plucked ----------
def modal(f,a,d,L,detune=0.,seed=0,sp=.35,click=0.):
    """sum of decaying partials; d: seconds to fall by 60 dB; stereo spread by partial"""
    t=tt(L); r=rng('modal',seed,round(float(f[0]),2)); o=np.zeros((len(t),2),'f4')
    for i,(fi,ai,di) in enumerate(zip(f,a,d)):
        if fi>19000 or ai<1e-4: continue
        n=min(len(t),int(di*1.15*SR)+200); e=np.exp(-6.9*t[:n]/di).astype('f4'); x=osc(fi,t[:n],r.random())*e
        if detune: x=.5*x+.5*osc(fi*2**(detune*r.uniform(.6,1.4)/1200),t[:n],r.random())*e
        p=r.uniform(-sp,sp); q=(p+1)*np.pi/4; o[:n,0]+=ai*np.cos(q)*x; o[:n,1]+=ai*np.sin(q)*x
    n=int(.0015*SR); o[:n]*=np.linspace(0,1,n)[:,None].astype('f4'); m=int(min(.05,L*.2)*SR); o[-m:]*=np.linspace(1,0,m)[:,None].astype('f4')
    return o*1.2
@functools.lru_cache(4000)
def piano(n,vel=.5,dur=2.,felt=.7):
    """a small upright with felt between hammers and strings"""
    f0=float(hz(n)); B=1.6e-4*2**((n-60)/15); fc=700+4300*vel**1.4*(1-.55*felt)+f0*1.5; k=np.arange(1,int(min(34,9500/f0))+1); f=f0*k*np.sqrt((1+B*k*k)/(1+B)); a=(np.abs(np.sin(np.pi*k/7.7))+.03)/k**.85/(1+(f/fc)**2.6); a/=np.sqrt((a**2).sum()); T60=min(11.,13.5*2**(-(n-38)/14.)); L=min(T60*.75,dur+.9); t=tt(L); r=rng('piano',n); o=np.zeros((len(t),2),'f4'); base=(n-62)/42
    for fi,ai in zip(f,a):
        if ai<.0016: continue
        T1=T60/(1+(fi/1700)**1.05); m=len(t); e=(.72*np.exp(-6.9*t/(.30*T1))+.28*np.exp(-6.9*t/T1)).astype('f4')
        for q in (-1,1): x=osc(fi*2**(q*r.uniform(.25,.75)/1200),t,r.random()); p=(np.clip(base+q*.30+r.uniform(-.12,.12),-.9,.9)+1)*np.pi/4; o[:,0]+=(ai*.6*np.cos(p))*x*e; o[:,1]+=(ai*.6*np.sin(p))*x*e
    m=int(.0035*SR); o[:m]*=(np.linspace(0,1,m)**.7)[:,None].astype('f4'); h=int(.09*SR); z=r.normal(size=h).astype('f4')*np.exp(-np.arange(h)/(.011*SR)).astype('f4'); z=lp(z,650+1500*vel)*.30+osc(95+n*.6,np.arange(h)/SR)*np.exp(-np.arange(h)/(.018*SR)).astype('f4')*.10; o[:h]+=(z*(.35+.65*vel))[:,None]
    rel=int(dur*SR)
    if rel<len(o): o[rel:]*=np.exp(-np.arange(len(o)-rel)/(.16*SR)).astype('f4')[:,None]
    return fade(o*(.16+.84*vel)**1.25*.62,0,.03)
@functools.lru_cache(2000)
def mbox(n,vel=.5):
    """music box: a steel comb with a wooden floor under it"""
    f=float(hz(n)); k=2**(-(n-76)/30); x=modal([f,f*2.002,f*6.27,f*3.0,f*9.7],[1,.10,.16*vel,.05,.04*vel],[2.3*k,1.0*k,.32*k,.5*k,.10],2.5*k,1.5,n,.25); m=int(.012*SR); c=rng('mb',n).normal(size=m).astype('f4')*np.exp(-np.arange(m)/(.0022*SR)).astype('f4'); x[:m]+=hp(c,2500)[:,None]*.05*vel; return x*(.25+.75*vel)*.34
@functools.lru_cache(2000)
def bell(n,vel=.5,L=4.5):
    f=float(hz(n)); return modal([f,f*2.756,f*5.404,f*8.933,f*1.0015],[1,.34*vel,.13*vel,.05*vel,.5],[L,L*.42,L*.16,L*.07,L*.9],L,0.,n,.5)*(.25+.75*vel)*.26
@functools.lru_cache(2000)
def glass(n,vel=.5,L=5.):
    """rim of a glass / ice: almost pure, slow beats"""
    f=float(hz(n)); x=modal([f,f*2.0035,f*2.62,f*4.21,f*5.9],[1,.16,.16*vel,.09*vel,.04*vel],[L,L*.5,L*.30,L*.16,L*.08],L,2.2,n,.6); return x*(.25+.75*vel)*.26
@functools.lru_cache(2000)
def marimba(n,vel=.5):
    f=float(hz(n)); k=2**(-(n-60)/22); x=modal([f,f*3.98,f*9.4,f*2.0],[1,.22*vel+.04,.07*vel,.03],[1.15*k,.20*k,.07,.3*k],1.25*k+.05,0.,n,.3); m=int(.03*SR); x[:m]+=(lp(rng('ma',n).normal(size=m).astype('f4')*np.exp(-np.arange(m)/(.004*SR)).astype('f4'),1400)*.16*vel)[:,None]; return x*(.2+.8*vel)*.5
@functools.lru_cache(2000)
def pizz(n,vel=.5,L=.9):
    """a few players plucking together"""
    f=float(hz(n)); r=rng('pz',n); o=np.zeros((int((L+.05)*SR),2),'f4')
    for v in range(4):
        k=np.arange(1,int(min(18,7000/f))+1); a=np.sin(np.pi*k*r.uniform(.12,.2))/k**1.15/(1+(f*k/(1400+3000*vel))**2); d=L*(.95)/(1+.33*(k-1)); x=modal(f*k*2**(r.normal()*4/1200),a,d,L,0.,(n,v),.1); i=int(r.uniform(0,.014)*SR); p=(r.uniform(-.6,.6)+1)*np.pi/4; o[i:i+len(x)]+=x*np.array([np.cos(p),np.sin(p)],'f4')*1.4
    return o*(.25+.75*vel)*.42
@functools.lru_cache(2000)
def pluck(n,vel=.5,L=.8,br=1.):
    """a small warm synthetic pluck for pulses"""
    f=float(hz(n)); k=np.arange(1,int(min(14,8000/f))+1); a=1/k**1.05/(1+(f*k/((1150+3600*vel)*br))**2.0); d=L/(1+.55*(k-1)); return modal(f*k,a,d,L,5.,n,.3)*(.25+.75*vel)*.36
@functools.lru_cache(2000)
def harp(n,vel=.5,L=2.6):
    f=float(hz(n)); k=np.arange(1,int(min(20,9000/f))+1); a=np.abs(np.sin(np.pi*k*.31))/k**1.2/(1+(f*k/(1500+3800*vel))**2); L=L*2**(-(n-62)/30); return modal(f*k*(1+1e-4*k*k),a,L/(1+.28*(k-1)),L,1.2,n,.35)*(.25+.75*vel)*.5
@functools.lru_cache(500)
def ubass(n,vel=.6,dur=.8):
    """upright bass, plucked"""
    f=float(hz(n)); t=tt(dur+.18); k=np.arange(1,12); a=np.array([1,.75,.38,.22,.15,.10,.07,.05,.04,.03,.02])/(1+(f*k/(420+500*vel))**1.8); o=np.zeros(len(t),'f4')
    for ki,ai in zip(k,a): o+=ai*osc(f*ki*(1-.004*np.exp(-t/.03)),t)*np.exp(-t*(1.6+.9*ki)).astype('f4')
    m=int(.02*SR); o[:m]+=lp(rng('ub',n).normal(size=m).astype('f4')*np.exp(-np.arange(m)/(.004*SR)).astype('f4'),1100)*.35*vel; r=int(dur*SR); o[r:]*=np.exp(-np.arange(len(o)-r)/(.045*SR)).astype('f4'); return st(np.tanh(o*1.1)*(.2+.8*vel)*.46)
# ---------- bowed, blown, sung: detuned voices reading a band-limited table ----------
@functools.lru_cache(3000)
def _table(n,kind,bright):
    f=float(hz(n)); k=np.arange(1,int(min(300,13000/f))+1); fk=f*k; r=np.random.default_rng(int(n)*7+3)
    if kind=='str': a=1/k**.98/(1+(fk/(2900*bright))**1.7)*(1+.9*hump(fk,290,.35)+.55*hump(fk,520,.3)+.50*hump(fk,1150,.4)+.55*hump(fk,2700,.45)+.30*hump(fk,5200,.4))
    if kind=='pad': a=1/k**1.2/(1+(fk/(1050*bright))**2.0)
    if kind=='saw': a=1/k/(1+(fk/(2200*bright))**1.8)
    if kind=='brass': a=1/k**.75/(1+(fk/(1250*bright))**2.2)*(1+.5*hump(fk,600,.5)+.3*hump(fk,1800,.5))
    if kind=='ah': a=1/k**.9*(.10/(1+(fk/900)**2)+1.0*hump(fk,690,.22)+.62*hump(fk,1120,.17)+.20*hump(fk,2750*bright**.2,.14)+.13*hump(fk,3400,.13))
    if kind=='oo': a=1/k**.9*(.25/(1+(fk/400)**2)+1.0*hump(fk,330,.30)+.30*hump(fk,780,.2)+.05*hump(fk,2600,.15))
    if kind=='clar': a=np.where(k%2==1,1.,.10+.05*k/6)/k**1.0/(1+(fk/(2400*bright))**2.0)
    if kind=='flute': a=np.array([1,.40,.18,.08,.045,.025,.012]+[0]*400)[:len(k)]/(1+(fk/6500)**2)
    if kind=='reed': a=1/k**.55/(1+(fk/(1800*bright))**2.0)*(1+1.1*hump(fk,480,.3)+.7*hump(fk,1000,.3))
    N=4096; z=np.zeros(N//2+1,complex); m=k[k<N//2]; z[m]=a[:len(m)]*np.exp(1j*r.uniform(0,TAU,len(m))); x=np.fft.irfft(z,N); x/=np.sqrt(np.mean(x**2)); return np.r_[x,x[:1]].astype('f4')
def _read(tb,ph): p=(ph%1.)*4096; i=p.astype('i4'); fr=(p-i).astype('f4'); return tb[i]*(1-fr)+tb[i+1]*fr
def voices(n,dur,kind='str',vel=.5,att=.35,rel=.5,nv=7,det=7.,vib=(5.4,9.),bright=1.,seed=0,spread=.85,bend=None,swell=None,breath=0.):
    """n: note; dur: until release; bend: function of seconds giving semitones; swell: [(0..1, level)]"""
    L=dur+rel; t=tt(L); m=len(t); r=rng('v',n,kind,round(dur,2),seed); f=float(hz(n)); o=np.zeros((m,2),'f4'); tb=_table(round(n),kind,bright); tb2=_table(round(n),kind,bright*.55) if kind in('str','brass','reed','saw') else None; base=0. if bend is None else bend(t); cor=float(n)-round(n)
    e=np.interp(t,[0,att*.35,att,dur,dur+rel*.4,L],[0,.45,1,1,.35,0]).astype('f4'); 
    if swell is not None: q=np.array(swell,float); e=e*np.interp(t/dur,q[:,0],q[:,1]).astype('f4')
    ctl=np.arange(0,L+.1,.02)
    for v in range(nv):
        dr=np.interp(t,ctl,np.convolve(r.normal(size=len(ctl)+24),np.ones(25)/25,'valid')*9.); c=(r.uniform(-1,1) if nv>1 else 0.)*det; vr=vib[0]*r.uniform(.9,1.1); vd=vib[1]*r.uniform(.6,1.2)*np.clip((t-.25)/.7,0,1); ph=np.cumsum(f*2**((c+dr+vd*np.sin(TAU*(vr*t+r.random())))/1200+base/12))/SR+r.random(); x=_read(tb,ph)
        if tb2 is not None: w=(np.clip(vel*1.25,0,1)*e**.7 if kind!='saw' else e).astype('f4'); x=x*w+_read(tb2,ph)*(1-w)
        dl=int(r.uniform(0,.03)*SR) if nv>1 else 0
        if dl: x=np.r_[np.zeros(dl,'f4'),x[:-dl]]
        p=(np.clip((2*(v+.5)/nv-1)*spread+r.uniform(-.1,.1),-1,1)+1)*np.pi/4 if nv>1 else np.pi/4; o[:,0]+=x*np.float32(np.cos(p)); o[:,1]+=x*np.float32(np.sin(p))
    o*=(e/np.sqrt(nv)*(.15+.85*vel)*.20)[:,None]
    if kind=='str': z=rng('bow',n,seed).normal(size=(m,2)).astype('f4'); o+=bp(z,2200,8800,1)*(e*(.15+.85*vel)*.0052)[:,None] # rosin
    if breath: z=rng('br',n,seed).normal(size=(m,2)).astype('f4'); o+=bp(z,max(300.,f*.9),min(9000.,f*3.2),1)*(e*breath*.05)[:,None]
    return fade(o,.003,.02)
_vc={}
def held(n,dur,kind,**k):
    """voices(), remembered"""
    key=(n,round(dur,2),kind,repr(sorted(k.items())))
    if key not in _vc:
        if len(_vc)>300: _vc.clear()
        _vc[key]=voices(n,round(dur,2),kind,**k)
    return _vc[key]
def sub(f,dur,att=.1,rel=.4,h=.25):
    t=tt(dur+rel); f=np.broadcast_to(f(t) if callable(f) else f,t.shape); ph=np.cumsum(f)/SR; x=np.sin((TAU*(ph%1)).astype('f4'))+h*np.sin((TAU*((2*ph)%1)).astype('f4')); return st(np.tanh(x)*np.interp(t,[0,att,dur,dur+rel],[0,1,1,0]).astype('f4')*.42)
# ---------- drums and small noises ----------
@functools.lru_cache(200)
def boom(f=46.,L=2.2,vel=.8,seed=0,hit=1.):
    """a very large drum, or a door closing in a mountain"""
    t=tt(L); fr=f*(1+1.5*np.exp(-t/.030)+.25*np.exp(-t/.16)); x=np.sin((TAU*(np.cumsum(fr)/SR%1)).astype('f4'))*np.exp(-t*3.6/L*1.1).astype('f4'); x+=.35*np.sin((TAU*(np.cumsum(fr*1.61)/SR%1)).astype('f4'))*np.exp(-t*9/L).astype('f4'); r=rng('boom',seed); z=r.normal(size=(len(t),2)).astype('f4'); n_=lp(z,260)*np.exp(-t/.10)[:,None].astype('f4')*2.6+bp(z,500,2600)*np.exp(-t/.018)[:,None].astype('f4')*.35*hit; return fade(np.tanh((st(x)+n_*.55)*1.2)*vel*.75,.001,.2)
@functools.lru_cache(200)
def taiko(n=45,vel=.7,seed=0):
    f=float(hz(n)); t=tt(1.3); fr=f*(1+.55*np.exp(-t/.022)); x=np.sin((TAU*(np.cumsum(fr)/SR%1)).astype('f4'))*np.exp(-t/.26).astype('f4')+.45*np.sin((TAU*(np.cumsum(fr*1.59)/SR%1)).astype('f4'))*np.exp(-t/.11).astype('f4')+.25*np.sin((TAU*(np.cumsum(fr*2.14)/SR%1)).astype('f4'))*np.exp(-t/.07).astype('f4'); z=rng('tk',seed).normal(size=len(t)).astype('f4'); return st(np.tanh((x+lp(z,1500)*np.exp(-t/.012).astype('f4')*1.3)*1.1)*vel*.62)
@functools.lru_cache(200)
def kick(vel=.7,f=50.): t=tt(.42); fr=f*(1+2.6*np.exp(-t/.018)); x=np.sin((TAU*(np.cumsum(fr)/SR%1)).astype('f4'))*np.exp(-t/.12).astype('f4'); x[:200]+=rng('k').normal(size=200).astype('f4')*np.exp(-np.arange(200)/40).astype('f4')*.18; return st(np.tanh(x*1.3)*vel*.62)
@functools.lru_cache(400)
def tick(f=2300.,vel=.5,L=.05,seed=0,body=.35):
    """clock, wood, card, key: a short noise through two resonances"""
    t=tt(L+.03); r=rng('tick',seed,f); z=r.normal(size=len(t)).astype('f4')*np.exp(-t/(L*.10)).astype('f4'); x=osc(f,t,.25)*np.exp(-t/(L*.22)).astype('f4')+body*osc(f*.47,t,.25)*np.exp(-t/(L*.4)).astype('f4')+.5*bp(z,f*.6,min(18000,f*2.6)); return st(x*vel*.40)
@functools.lru_cache(400)
def shake_(vel=.5,L=.07,f=6500.,seed=0): t=tt(L); z=rng('sh',seed).normal(size=len(t)).astype('f4'); return st(bp(z,f*.7,min(20000,f*1.9))*(np.minimum(1,t/(L*.28))*np.exp(-np.maximum(0,t-L*.28)/(L*.22))).astype('f4')*vel*.42)
@functools.lru_cache(400)
def clang(f=310.,vel=.6,L=2.4,seed=0,hard=1.):
    """iron on iron"""
    r=rng('clang',seed); q=np.array([1,1.51,1.98,2.44,2.76,3.41,4.07,4.92,5.8,6.9,8.3,9.7])*(1+r.uniform(-.02,.02,12)); a=np.array([.7,.5,.55,.35,.5,.34,.3,.22,.2,.14,.1,.07])*(hard**np.arange(12)); return modal(f*q,a,L/(1+.35*np.arange(12)),L,3.,seed,.5)*vel*.34
def bubble(f=600.,L=.09,up=1.7): t=tt(L); fr=f*(1+(up-1)*(t/L)**1.5); return st(np.sin((TAU*(np.cumsum(fr)/SR%1)).astype('f4'))*(np.minimum(1,t/.004)*np.exp(-t/(L*.35))).astype('f4')*.35)
def crackle(d,rate,f=(1500,6000),L=(.01,.05),seed=0,vel=.5,fn=None):
    """ice, fire, stone: many small breaks. fn(u) scales the rate along the way"""
    r=rng('crk',seed); n=r.poisson(rate*d); o=np.zeros((int((d+.3)*SR),2),'f4'); u=np.sort(r.random(n*3)); u=u[r.random(len(u))<np.array([fn(v) for v in u])][:n] if fn else u[:n]
    for v in u: x=tick(float(np.round(np.exp(r.uniform(np.log(f[0]),np.log(f[1])))/100)*100),.5,float(np.round(r.uniform(*L),2)) or .01,int(r.integers(0,6)),.2); i=int(v*d*SR); p=(r.uniform(-.9,.9)+1)*np.pi/4; m=min(len(x),len(o)-i); o[i:i+m]+=x[:m]*np.array([np.cos(p),np.sin(p)],'f4')*vel*np.float32(min(1.6,r.pareto(2.5)*.5+.35))
    return o
# ---------- rooms ----------
@functools.lru_cache(20)
def ir(kind):
    L,lo,hi,pre,dens={'room':(.9,.9,.45,.006,1.),'hall':(2.6,2.7,1.1,.022,1.),'cave':(5.2,5.6,1.5,.035,1.),'space':(8.5,8.0,3.8,.05,1.),'plate':(1.7,1.6,1.3,.004,1.),'shaft':(3.4,3.6,.9,.012,1.)}[kind]
    x=paint(L,lambda t,f:np.exp(-6.9*t/(hi+(lo-hi)/(1+(f/1400)**1.2)))*(1/(1+(f/10500)**2))*(1-np.exp(-(f/110)**1.5)),kind,1.,1024,256); r=rng('ir',kind); p=int(pre*SR); x=np.r_[np.zeros((p,2),'f4'),x]
    for i in range(14): j=int((pre*.6+r.exponential(.018)+.004*i)*SR); x[j%len(x)]+=r.normal(size=2)*.9*.8**i
    return (x/np.sqrt((x**2).sum()/2)).astype('f4')
def verb(x,kind='hall',wet=.3,dry=1.):
    h=ir(kind); y=np.stack([sg.oaconvolve(x[:,c],h[:,c]) for c in (0,1)],1).astype('f4')[:len(x)]; return x*np.float32(dry)+y*np.float32(wet)
# ---------- level ----------
def kweight(x): 
    b1,a1=[1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585]; b2,a2=[1,-2,1],[1,-1.99004745483398,.99007225036621]; return sg.lfilter(b2,a2,sg.lfilter(b1,a1,x,axis=0),axis=0)
def loud(x,win=.4,hop=.1):
    """loudness over time in LUFS (win .4 momentary, 3 short term)"""
    y=kweight(x); e=(y**2).sum(1) if y.ndim>1 else y**2; c=np.r_[0,np.cumsum(e)]; w=int(win*SR); i=np.arange(0,max(1,len(e)-w),int(hop*SR)); return i/SR+win/2,-.691+10*np.log10((c[np.minimum(i+w,len(e))]-c[i])/w+1e-12)
def lufs(x):
    t,l=loud(x); g=l[l>-70]
    if not len(g): return -99.
    m=10*np.log10(np.mean(10**(g/10))); g=g[g>m-10]; return 10*np.log10(np.mean(10**(g/10)))
def limiter(x,ceil=-1.2,look=.004,rel=.12):
    """look-ahead peak limiter working on the 4x oversampled peak"""
    from scipy.ndimage import maximum_filter1d,uniform_filter1d
    c=db(ceil); pk=np.zeros(len(x),'f4'); B=SR*20
    for i in range(0,len(x),B): a,b=max(0,i-64),min(len(x),i+B+64); u=np.abs(sg.resample_poly(x[a:b],4,1,axis=0)).max(1); u=u[:(b-a)*4].reshape(-1,4).max(1); pk[i:min(len(x),i+B)]=u[i-a:i-a+min(B,len(x)-i)]
    g=np.minimum(1.,c/np.maximum(pk,1e-9)); n=int(look*SR); g=-maximum_filter1d(-g,2*n+1); 
    # release: gain recovers slowly
    G_=np.log(np.maximum(g,1e-4)); q=G_[::48]; o=np.empty(len(q)); s=0.; k=np.exp(-.001/rel)
    m=np.minimum.reduceat(G_,np.arange(0,len(G_),48))
    for i,v in enumerate(m): s=min(v,s*k); o[i]=s
    g=np.exp(np.minimum(np.interp(np.arange(len(x)),np.arange(len(o))*48+24,o),G_)); g=uniform_filter1d(g,n); return (x*g[:,None]).astype('f4')
