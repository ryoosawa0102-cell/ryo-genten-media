"""The music. One tune: it falls until the centre of the Earth and climbs, upside down, afterwards."""
import sys,os,itertools,json,time,numpy as np
from sound import *
S_='/tmp/claude-0/s/442179176133/scratchpad'
Q={'':(0,4,7),'m':(0,3,7),'7':(0,4,7,10),'maj7':(0,4,7,11),'m7':(0,3,7,10),'add9':(0,4,7,2),'madd9':(0,3,7,2),'sus2':(0,2,7),'sus4':(0,5,7),'7sus':(0,5,7,10),'9sus':(0,5,7,10,2),'maj9':(0,4,7,11,2),'m9':(0,3,7,10,2),'m11':(0,3,7,10,5),'6':(0,4,7,9),'m6':(0,3,7,9),'69':(0,4,7,9,2),'dim':(0,3,6),'dim7':(0,3,6,9),'aug':(0,4,8),'5':(0,7),'lyd':(0,4,7,11,6),'mM7':(0,3,7,11),'m7b5':(0,3,6,10),'9':(0,4,7,10,2),'7b9':(0,4,7,10,1)}
def pc(s): p=PC[s[0]]; return (p+s.count('#')-s[1:].count('b'))%12
def ch(sym):
    """'D/F#' -> (bass pitch class, chord tones)"""
    a,_,b=sym.partition('/'); n=2 if len(a)>1 and a[1] in '#b' else 1; r=pc(a[:n]); return (pc(b) if b else r),[(r+i)%12 for i in Q[a[n:]]]
def voice(sym,k=4,lo=55,hi=76,prev=None):
    """the closest voicing to the one before"""
    _,t=ch(sym); c=[n for n in range(lo,hi+1) if n%12 in t]; best=None; mid=(lo+hi)/2
    for v in itertools.combinations(c,min(k,len(c))):
        d=np.diff(v)
        if len(d) and (d.min()<2 or d.max()>9): continue
        miss=len(set(t[:4]))-len({n%12 for n in v}); cost=miss*7+abs(np.mean(v)-mid)*.35+(sum(abs(a-b) for a,b in zip(v,prev))*.55 if prev is not None and len(prev)==len(v) else 0)
        if best is None or cost<best[0]: best=(cost,v)
    return list(best[1]) if best else c[:k]
def low(sym,o=2): b,_=ch(sym); n=b+12*(o+1); return n
GAIN=dict(piano=1.,mbox=.8,bell=.5,glass=.75,marimba=.9,pizz=1.5,pluck=1.9,harp=1.2,ubass=.85,str=.42,pad=.46,ah=.34,oo=.42,brass=.42,clar=.62,flute=.5,saw=.4,reed=.4)
class Score:
    """one chapter: a dry bus and sends into three rooms"""
    def __init__(s,a,b,name): s.a,s.b,s.name=a,b,name; e=b+9; s.dry=Bus(a-1,e); s.snd={k:Bus(a-1,e) for k in ('room','hall','space')}; s.auto=[]; s.r=np.random.default_rng(7); s.prev=None
    def put(s,x,t,g=1.,pan=0.,hall=.25,space=0.,room=0.,dry=1.):
        s.dry.add(x,t,g*dry,pan)
        for k,v in (('hall',hall),('space',space),('room',room)):
            if v: s.snd[k].add(x,t,g*v,pan)
    def n(s,k,t,n,vel=.5,dur=1.,g=1.,pan=0.,hum=.006,**kw):
        """play one note (or a list of notes) on instrument k"""
        if isinstance(n,(list,tuple,np.ndarray)): return [s.n(k,t+i*kw.get('roll',0.),q,vel,dur,g,pan,hum,**{a:b for a,b in kw.items() if a!='roll'}) for i,q in enumerate(n)]
        n=nn(n); sv={q:kw.pop(q) for q in ('hall','space','room','dry') if q in kw}; kw.pop('roll',None); vel=float(np.clip(round(vel*s.r.uniform(.94,1.06),2),.03,1.)); g=g*GAIN.get(k,1.); t=t+s.r.normal()*hum
        if k=='piano': x=piano(n,vel,round(max(.15,dur),1),kw.get('felt',.7))
        elif k in('mbox','marimba'): x=globals()[k](n,vel)
        elif k in('bell','glass','pizz','pluck','harp'): x=globals()[k](n,vel,**{a:b for a,b in kw.items() if a in('L','br')})
        elif k=='ubass': x=ubass(n,vel,round(dur,1))
        else: x=held(n,dur,k,vel=vel,**kw)
        s.put(x,t,g,pan,**sv)
    def mel(s,k,t0,beat,line,vel=.5,oct=0,**kw):
        """'A5:2 F#5:1 r:1' ... returns the time after the last note"""
        t=t0
        for w in line.split():
            a,_,d=w.partition(':'); d=float(d or 1); ac=1.
            if a.endswith('!'): a=a[:-1]; ac=1.25
            if a!='r':
                for q in a.split('+'): s.n(k,t,nn(q)+12*oct,vel*ac,d*beat*kw.get('leg',.95),**{x:y for x,y in kw.items() if x!='leg'})
            t+=d*beat
        return t
    def chords(s,t0,beat,prog,fn):
        """prog: [(symbol, beats)]; fn(t, seconds, symbol, index)"""
        t=t0
        for i,(c,b) in enumerate(prog): fn(t,b*beat,c,i); t+=b*beat
        return t
    def pad(s,t,d,c,kind='str',k=4,lo=55,hi=76,vel=.4,bass=None,att=.5,rel=.9,g=1.,**kw):
        v=voice(c,k,lo,hi,s.prev); s.prev=v
        for i,q in enumerate(v): s.n(kind,t,q,vel,d,g=g,hum=0,att=min(att,d*.6),rel=rel,**kw)
        if bass is not None: s.n(kind,t,low(c,bass),vel*.95,d,g=g*1.15,hum=0,att=min(att,d*.6),rel=rel,**{**kw,'nv':5,'spread':.35})
        return v
    def arp(s,t,d,c,k='pluck',pat='01232123',step=.25,lo=60,hi=84,vel=.4,n=4,acc=.25,dur=None,cres=None,**kw):
        v=voice(c,n,lo,hi); v=v+[q+12 for q in v]; m=int(round(d/step))
        for i in range(m): p=pat[i%len(pat)]; 
        for i in range(m):
            p=pat[i%len(pat)]
            if p in '.-': continue
            e=1. if cres is None else np.interp(i/max(1,m-1),[0,1],cres); s.n(k,t+i*step,v[int(p,36)%len(v)],vel*e*(1+acc*(i%len(pat)==0)),dur or step*1.8,**kw)
    def bass(s,t,d,c,k='ubass',pat='R...5...',step=.25,vel=.55,o=2,dur=None,**kw):
        b,tn=ch(c); r=low(c,o); f=[q for q in tn if (q-b)%12 in (7,6,8,5)]; f=r+((f[0]-b)%12 if f else 12)
        for i in range(int(round(d/step))):
            p=pat[i%len(pat)]; q={'R':r,'5':f,'8':r+12,'4':r-5}.get(p)
            if q is not None: s.n(k,t+i*step,q,vel*(1.1 if i%len(pat)==0 else 1),dur or step*1.9,hall=kw.get('hall',.04),**{a:b_ for a,b_ in kw.items() if a!='hall'})
    def drum(s,t,d,pat,fn,step=.25,vel=.5,g=1.,pan=0.,hum=.004,cres=None,**kw):
        """pat: 'x' hit, 'X' accent, 'o' soft; fn(vel, i) -> sound"""
        m=int(round(d/step))
        for i in range(m):
            p=pat[i%len(pat)]
            if p in '.- ': continue
            v=vel*{'x':1.,'X':1.35,'o':.55}[p]*(1. if cres is None else np.interp(i/max(1,m-1),[0,1],cres)); s.put(fn(float(round(min(1.,v*s.r.uniform(.92,1.08)),2)),i),t+i*step+s.r.normal()*hum,g,pan,**{**dict(hall=.10),**kw})
    def trem(s,t,d,c,k=4,lo=55,hi=76,vel=.4,rate=13.,cres=(.3,1.),bass=None,**kw):
        """tremolo strings"""
        v=voice(c,k,lo,hi); v=([low(c,bass)] if bass is not None else [])+v
        for i,q in enumerate(v):
            x=held(q,d,'str',vel=vel,att=.05,rel=.10,nv=5,bright=1.25); u=np.arange(len(x))/SR; x=x*((.52+.48*np.sin(TAU*(rate+i*.37)*u+i))*np.interp(u,[0,d],cres))[:,None].astype('f4'); s.put(x,t,GAIN['str']*1.15,(i/(len(v)-.99)-.5)*.6,**{**dict(hall=.3),**kw})
    def cut(s,t,rel=.06,back=None):
        """silence from t on, until back"""
        s.auto+=[(t,1.),(t+rel,0.)]+([(back-.02,0.),(back,1.)] if back is not None else [])
    def fades(s,*p): s.auto+=list(p)
    def out(s):
        x=s.dry.x.copy(); 
        for k,w in (('room',.55),('hall',.62),('space',.62)):
            if np.abs(s.snd[k].x).max()>1e-5: x+=verb(s.snd[k].x,k,w,0.)
        if s.auto: p=sorted(s.auto); x*=np.interp(np.arange(len(x))/SR+s.a-1,[q[0] for q in p],[q[1] for q in p]).astype('f4')[:,None]
        return hp(x,28)
# drum voices with a velocity
TK=lambda n=45:(lambda v,i:taiko(n,v,i%3)); KK=lambda v,i:kick(v); SH=lambda v,i:shake_(v,.07 if i%2 else .05,6500.,i%5); HH=lambda v,i:shake_(v,.03,9800.,i%5); RIM=lambda v,i:tick(1750.,v,.05,i%4,.6); CLK=lambda v,i:tick(2700. if i%2 else 2150.,v,.035,i%4,.3); BM=lambda v,i:boom(44.,2.2,v,i%3); CL=lambda f=310.:(lambda v,i:clang(f,v,1.6,i%4))
B96=.625
def spin(s,t0,t1,c,vel=.4,k='pluck',**kw):
    """a figure that gathers speed"""
    v=voice(c,4,60,80); v=v+[q+12 for q in v]; t=t0; i=0
    while t<t1: u=(t-t0)/(t1-t0); s.n(k,t,v[(0,2,1,3,2,4,3,5)[i%8]],vel*(.45+.75*u),.3,**kw); t+=.24*(1-u)+.07*u; i+=1
def ch_a(s):
    b=B96; t=1.17; bar=3*b # the first blow of the spade
    P=[('D',3),('D/C#',3),('Bm7',3),('D/A',3),('G',3),('D/F#',3),('Em7',3),('A7sus',3),('D/F#',2),('Gm6',2.6)]
    s.n('piano',t,[nn('D3'),nn('A3')],.42,2.6,hall=.3)
    s.mel('mbox',t,b,'A5:2 F#5:1 E5:2 D5:1 B4:2 D5:1 A4:3 B5:2 A5:1 F#5:2 E5:1 D5:2 G5:1 E5:3 D5:2 E5:2.6',.62,hall=.30,room=.2)
    def ac(tt_,d,c,i):
        r=low(c,2) if ch(c)[0]>=9 or ch(c)[0]<=4 else low(c,2); v=voice(c,3,57,72,s.prev); s.prev=v; e=.26+.018*i
        if i: s.n('piano',tt_,r,e,d*.95,hall=.22)
        for q in range(1,int(d/b+.01)): s.n('piano',tt_+q*b,v[1:] if q==1 else v[:2],e*.75,b*1.3,hall=.22)
        if i>=4: s.pad(tt_,d+.1,c,'str',3,57,72,.10+.022*i,None,.9,1.2,hall=.4)
    t=s.chords(t,b,P,ac)
    # what if nobody called?
    s.pad(20.4,3.0,'Bblyd','str',4,58,76,.34,1,1.0,.5,hall=.5); s.arp(20.4,2.6,'Bblyd','harp','0123456',.186,62,86,.30,4,hall=.4); s.n('glass',21.0,'E6',.4,3.,space=.4); s.cut(23.78,.10,24.0)
    # straight down
    s.put(boom(42.,2.6,.55,1),23.86,.9,hall=.4); spin(s,24.05,27.45,'Dm9',.55,hall=.25); s.pad(24.0,3.55,'D5','brass',3,38,57,.5,None,3.2,.08,hall=.3,swell=[(0,.1),(1,1.)]); s.put(sub(lambda t:36+12*t,3.5,.6,.08),24.05,.7)
    # out of the planet
    s.put(boom(40.,3.2,.75,2),27.60,.8,hall=.6); s.pad(27.60,2.8,'Dadd9','str',5,57,81,.34,1,.25,1.2,hall=.55,space=.2); s.pad(30.3,2.3,'Gmaj7','str',5,57,81,.28,1,.8,.8,hall=.55,space=.2); s.mel('piano',27.66,b,'A5:2 F#5:1 E5:2 D5:1 B4:2',.42,hall=.5,space=.25); s.mel('bell',27.66,b,'A6:3 E6:3 B5:2',.22,space=.5)
    # you jumped in
    s.n('piano',32.75,[nn('A2'),nn('E3')],.24,2.4,hall=.3); s.drum(33.0,2.0,'o.o.',lambda v,i:tick(1500.,v,.05,i%4,.7),.25,.35,room=.2)
    # all the way through: down to the middle, up on the other side
    t=35.70; b2=.6385
    P=[('D',3),('A/C#',3),('Bm7',3),('G',1.5),('D/F#',1.5),('G',3),('A',3),('Bm7',1.5),('A7sus',1.5)]
    def fl(tt_,d,c,i): u=i/8; s.arp(tt_,d,c,'piano','0123 2321'.replace(' ',''),b2/2,57,79,.30+.10*np.sin(np.pi*u),4,.2,hall=.30); s.arp(tt_,d,c,'pluck','0213',b2/4,64,84,.16+.16*np.sin(np.pi*u),4,.2,hall=.25); s.pad(tt_,d,c,'str',4,55,74,.22+.16*np.sin(np.pi*u),2 if i in(3,4,5) else 1,.5,.8,hall=.4)
    s.put(boom(44.,2.4,.6),35.72,.7,hall=.4); s.chords(t,b2,P,fl); s.mel('str',t,b2,'A5:2 F#5:1 E5:2 D5:1 B4:2 D5:1 A4:3 D5:2 F#5:1 G5:2 A5:1 D6:3',.34,att=.25,rel=.5,hall=.4,nv=5); s.put(boom(38.,3.,.7,1),42.2,.8,hall=.6)
    # the counter
    s.pad(49.1,2.7,'A7sus','str',4,60,76,.20,None,1.6,.10,hall=.3,swell=[(0,.1),(1,1.)]); t=51.86
    s.put(boom(46.,2.,.45),t,.6,hall=.4); s.mel('bell',t,.18,'F#6:1.2 D7:1.2 D6:1.2 D6:3',.5,hall=.4,space=.2); s.mel('piano',t,.18,'F#5:1.2 D6:1.2 D5:1.2 D5:5',.5,hall=.4); s.pad(t,1.6,'Dadd9','str',4,57,74,.24,2,.05,.6,hall=.4)
    # nobody has gone
    s.pad(53.3,2.2,'Bm7','oo',4,57,72,.22,2,.6,.4,hall=.5); s.n('piano',53.4,[nn('B2'),nn('F#3')],.28,2.)
    for i,(t,c) in enumerate(((55.42,'G'),(56.04,'A'),(56.62,'Bm'),(57.25,'C'),(57.88,'D/F#'),(58.50,'Gmaj7'))): s.put(taiko(38+i%2*3,.62+.05*i,i),t,.85,hall=.3); s.pad(t,.42,c,'brass',4,50+i,70+i,.40+.05*i,2,.03,.16,hall=.35); s.pad(t,.45,c,'str',4,60+i,80+i,.45,None,.02,.15,hall=.35); s.n('pluck',t,[nn('D6')+i],.4,hall=.4)
    s.cut(59.06,.05,60.5)
    # the title: nearer and nearer, then straight through it
    t=61.05; b3=5.55/9; s.put(sub(lambda t:30+10*np.minimum(t,1.),5.2,.8,.4),t,.55); s.pad(60.9,.2,'A7sus','str',4,60,76,.1,None,.1,.1)
    for i,(c,m) in enumerate((('D',3),('Bm7',3),('G',1.5),('A7sus',1.5))): u=t+(0,3,6,7.5)[i]*b3; s.pad(u,m*b3,c,'str',5,57,81,.46+.05*i,1,.12,.5,hall=.5); s.pad(u,m*b3,c,'brass',4,50,69,.34+.06*i,2,.15,.4,hall=.4); s.pad(u,m*b3,c,'ah',4,60,76,.30+.05*i,None,.3,.5,hall=.6); s.put(taiko(40,.75,i),u,.9,hall=.35); s.put(boom(44.,2.2,.6,i),u,.7,hall=.4)
    s.mel('str',t,b3,'A5:2 F#5:1 E5:2 D5:1 B5:1.5 E6:1.5',.62,att=.08,rel=.4,hall=.45,nv=9); s.mel('brass',t,b3,'A4:2 F#4:1 E4:2 D4:1 B4:1.5 E5:1.5',.5,att=.08,rel=.3,hall=.4,nv=5); s.drum(t,5.5,'x.oox.xo',TK(47),b3/2,.42,hall=.3,cres=(.6,1.3)); s.cut(66.62,.35)
def ch_b(s):
    # where do you dig? light feet, in G
    b=35/60; t0=70.6; G_=[('G',4),('C/G',4),('Am7',4),('D7',4),('G',4),('C',4),('Em7',4),('Am7',2),('D7',2),('C',4),('G/B',4),('Am7',4),('C',2),('D7',2),('Am7',2),('D7',1.9)]
    s.n('pizz',t0-6*b,'D3',.5,hall=.2); s.n('pizz',t0-5*b,'B2',.5,hall=.2); s.mel('marimba',t0-4*b,b/2,'D5 B4 A4 G4 E4 G4 A4 B4',.5,room=.3,hall=.1); s.bass(t0-4*b,4*b,'D7','pizz','R...5...',b/2,.55,2,hall=.15)
    def gr(t,d,c,i): s.bass(t,d,c,'pizz','R...5.R.' if i%2 else 'R...5...',b/2,.50,2,hall=.15); s.arp(t,d,c,'marimba','.1.2.1.3',b/2,59,79,.30,4,0,room=.3,hall=.10); s.drum(t,d,'o.xoo.xo',SH,b/2,.16,room=.2)
    s.chords(t0,b,G_,gr)
    W=dict(leg=.8,hall=.30,room=.1,nv=1,att=.05,rel=.12,breath=.5,vib=(5.2,14.))
    s.mel('flute',t0+4*b,b/2,'r:4 D6:1 B5:1 A5:1 G5:1',.30,**W); s.mel('flute',t0+12*b,b/2,'E5:1 G5:1 A5:2 F#5:4',.28,**W); s.mel('flute',t0+20*b,b/2,'r:2 G5:1 A5:1 B5:2 D6:2',.30,**W); s.mel('flute',t0+34*b,b/2,'E6:1 D6:1 B5:1 G5:1 A5:2 B5:1 A5:1 G5:4',.30,**W); s.mel('clar',t0+26*b,b/2,'G4:1 A4:1 B4:1 D5:1 E5:3 D5:1',.32,leg=.85,hall=.25,nv=1,att=.03,rel=.1)
    # the sandwich
    s.mel('clar',94.9,b/2,'r:2 D4:1 E4:1 G4:2 A4:2 B4:2 A4:1 G4:1 E4:4',.30,leg=.85,hall=.25,nv=1,att=.03,rel=.1); t=102.77
    s.put(kick(.8),t,.8); s.n('pizz',t,[43,55,59,62,67],.75,hall=.25); s.n('marimba',t,[67,71,74,79],.6,room=.3); s.pad(t,.35,'G6' if 0 else 'G','brass',4,55,72,.55,2,.02,.12,hall=.25); s.mel('flute',t+b,b/2,'D6:1 G6:3',.42,**W); s.n('bell',t+1.5*b,'G6',.4,hall=.3); s.n('pizz',t+2*b,'D3',.5); s.n('pizz',t+3*b,'G2',.6)
    # the ground is moving
    s.pad(105.6,3.2,'Em','str',4,52,69,.26,1,.9,.5,hall=.4); s.pad(108.6,3.3,'Cmaj7','str',4,52,69,.30,1,.6,.5,hall=.4); s.drum(106.4,5.4,'x..o..x.',TK(43),.29,.28,hall=.25,cres=(.5,1.3)); s.arp(107.6,4.2,'Em9','pluck','01',.145,64,76,.20,4,hall=.2,cres=(.3,1.2))
    # everything turns
    b=8.74/16; P=[('Em9',4),('Em9/D',4),('Cmaj7',4),('B7sus' if 0 else 'Bm7',4)]
    def tu(t,d,c,i): s.arp(t,d,c,'pluck','01232101',b/4,62,81,.24,4,.3,hall=.2); s.bass(t,d,c,'ubass','R.R...5.',b/2,.42,2); s.drum(t,d,'xoxo',SH,b/4,.12); s.pad(t,d,c,'str',4,55,71,.17,None,.8,.8,hall=.4)
    s.chords(111.88,b,P,tu); s.mel('clar',111.88+4*b,b,'B4:1.5 A4:.5 G4:2 E4:1.5 G4:.5 F#4:2',.27,leg=.9,hall=.35,nv=1,att=.06,rel=.15)
    # into the wall, thousands of times
    s.pad(120.62,3.0,'Am7','str',4,52,69,.24,1,.7,.4,hall=.35); s.pad(123.6,3.1,'F#m7b5','str',4,52,69,.28,1,.5,.4,hall=.35); s.arp(120.62,6.1,'Am7','pizz','0.12.1',.27,52,71,.34,4,hall=.2)
    # one line does not turn
    s.pad(130.9,3.4,'Cmaj9','str',5,55,79,.26,1,1.2,1.,hall=.5); s.pad(134.2,3.3,'D9sus','str',5,55,79,.32,1,1.,.3,hall=.5); s.mel('glass',131.2,.6,'E6:2 D6:2 G6:2 A6:3',.34,space=.4); s.mel('piano',131.2,.6,'E5:2 D5:2 G5:2 A5:3',.34,hall=.5)
    t=137.75; s.put(boom(41.,3.,.7),t,.8,hall=.5); s.pad(t,1.6,'Gadd9' if 0 else 'D','str',5,57,86,.55,1,.04,1.,hall=.5); s.pad(t,1.4,'D','brass',4,50,69,.5,2,.04,.6,hall=.4); s.n('bell',t,[86,90],.5,hall=.4)
    # the swing: one bar for each half of it
    b=B96; t=139.62; P=[('D',3),('G/D',3),('D',3),('A7sus',3),('Bm7',3),('G',3),('D/F#',3),('A',3),('Bm',3),('F#m7',3),('G',3),('Em7',2.6),('Gm6',4.4),('A7',1.35)]
    def wz(tt_,d,c,i):
        e=.34 if i<8 else .27; r=low(c,2); s.n('piano',tt_,r,e,b*2.4,hall=.25); v=voice(c,3,57,74,s.prev); s.prev=v
        for q in range(1,int(d/b+.01)): s.n('piano',tt_+q*b,v,e*.60,b*.8,hall=.25)
        if i<8: s.n('pizz',tt_,r,.4,hall=.2)
        s.pad(tt_,d,c,'str',3,57,74,.12 if i<4 else .17,None,.8,.9,hall=.4)
    t=s.chords(t,b,P,wz); s.mel('mbox',139.62,b,'D6:2 A5:1 B5:2 G5:1 F#5:2 A5:1 E5:3',.5,hall=.3,room=.2); s.mel('clar',147.12,b,'F#4:2 A4:1 B4:2 D5:1 A4:2 F#4:1 E4:3',.28,leg=.95,hall=.35,nv=1,att=.06,rel=.15)
    s.mel('str',154.62,b,'D5:3 C#5:3 B4:3 G4:2.6 Bb4:2.2 G4:2.2',.30,att=.3,rel=.6,hall=.5,nv=5)
    # from the south: out, and a little higher
    t=166.61; s.pad(165.5,1.06,'A7sus','str',4,60,79,.3,None,1.,.08,hall=.3,swell=[(0,.1),(1,1.)]); s.put(boom(46.,2.2,.55),t,.7,hall=.4); s.pad(t,2.2,'D','str',5,57,86,.42,1,.05,.8,hall=.5); s.arp(t,1.8,'D','harp','01234567',.11,62,86,.42,4,hall=.35); s.pad(t+2.2,2.4,'Gadd9','str',5,57,86,.34,1,.4,1.2,hall=.5); s.mel('bell',t+.35,b/2,'A5:1 D6:1 F#6:1 A6:3 r:1 B6:4',.4,hall=.45); s.mel('piano',t+.35,b/2,'A4:1 D5:1 F#5:1 A5:3 r:1 B5:4',.42,hall=.4)
def ch_c(s):
    # noon at the bottom of the world
    for t,d,c in ((171.6,5.0,'Bmadd9'),(176.4,4.0,'Gmaj9'),(180.2,3.4,'Em9')): s.pad(t,d,c,'str',5,64,88,.20,1,1.6,1.6,hall=.5,space=.25,vib=(5.,4.)); s.n('glass',t+.6,voice(c,2,78,92),.26,4.,space=.5)
    s.mel('piano',172.3,1.0,'F#5:1.5 E5:.5 D5:2 r:1 B4:1.5 D5:.5 A4:3',.30,hall=.5,space=.2)
    # the rules, one by one
    for t,c in ((183.85,'Bm7'),(187.0,'Gmaj7'),(190.5,'Dadd9')): s.n('harp',t,[low(c,2)]+voice(c,4,57,81),.38,2.,roll=.045,hall=.35); s.n('pizz',t,low(c,2),.4,hall=.2); s.pad(t,2.9,c,'str',3,57,72,.13,None,.9,1.,hall=.4)
    # the edge
    s.pad(193.1,2.45,'A7sus','str',5,64,91,.42,2,2.2,.05,hall=.3,swell=[(0,.05),(.6,.4),(1,1.)]); s.pad(193.1,2.45,'A','brass',3,45,62,.45,None,2.3,.05,hall=.3,swell=[(0,.0),(1,1.)]); s.drum(193.6,1.95,'oooo',TK(40),.0975,.5,cres=(.1,1.),hall=.2); s.cut(195.57,.05,201.9)
    # the quiet
    s.pad(202.4,4.6,'Dadd9','pad',4,57,76,.26,2,2.5,2.2,space=.6,hall=.2); s.pad(206.8,5.6,'Gmaj9','pad',4,57,76,.28,2,2.0,1.5,space=.6,hall=.2); s.mel('piano',203.0,1.25,'A5:1.5 E5:1.5 r:1 F#5:1.5 D5:2.5',.22,felt=.9,space=.5,hall=.2)
    # faster
    b=2.28/4; t=212.2; P=[('Bm9',4),('Bm9',4),('Gmaj9',4),('Gmaj9',4),('Em9',4),('Em9',4),('A9sus',4),('A9sus',4),('Bm9',4),('Gmaj9',4)]
    def ru(tt_,d,c,i): e=min(1.,.45+.09*i); s.arp(tt_,d,c,'pluck','0123213243',b/4,62,84,.26*e,4,.3,hall=.25); s.pad(tt_,d,c,'str',4,57,74,.13+.012*i,1 if i>1 else None,.8,1.,hall=.4); s.bass(tt_,d,c,'ubass','R...R.5.',b/2,.36*e,2); i>1 and s.drum(tt_,d,'o.x.',HH,b/4,.12*e)
    s.chords(t,b,P,ru); s.mel('glass',217.75,b,'F#6:2 D6:2 E6:4 r:2 D6:2 B5:4 r:4 C#6:2 E6:2 D6:4',.28,space=.35,hall=.2)
    s.pad(232.6,2.4,'A','str',4,69,90,.30,None,2.2,.1,hall=.4,swell=[(0,.05),(1,1.)])
    # five thousand glass eyes
    b=12.2/24; t=235.0; P=[('Dmaj9',4),('E/D',4),('Dmaj9',4),('Bm7',4),('Gmaj9',4),('A',4)]
    def ic(tt_,d,c,i): s.arp(tt_,d,c,'glass','0314253647',b/4,74,93,.20,4,.4,space=.30,hall=.2,L=2.); s.arp(tt_,d,c,'pluck','0213',b/2,62,81,.22,4,hall=.2); s.pad(tt_,d,c,'str',5,57,81,.30,1,.5,1.,hall=.5); s.pad(tt_,d,c,'oo',4,62,78,.18,None,.8,1.,hall=.5,space=.2)
    s.put(boom(40.,3.4,.6),t,.7,hall=.6); s.chords(t,b,P,ic); s.mel('str',t,b,'A5:3 F#5:1 G#5:4 E5:3 F#5:1 D5:4 B5:3 A5:1 C#6:4',.34,att=.2,rel=.6,hall=.5,nv=7)
    # small, shy, unstoppable
    b=.5; t=247.2; P=[('Bm7',4),('E7',4),('Bm7',4),('Gmaj7',4),('Em7',4),('F#7',4)]
    def nu(tt_,d,c,i): s.arp(tt_,d,c,'pizz','0.2.1.3.' if i%2 else '0.2.31..',b/2,59,79,.38,4,hall=.2); s.bass(tt_,d,c,'pizz','R...5...',b/2,.42,2,hall=.15); s.drum(tt_,d,'..x.',CLK,b/2,.20,room=.3); s.pad(tt_,d,c,'str',3,57,71,.12,None,.5,.6,hall=.3)
    s.chords(t,b,P,nu); W=dict(leg=.55,hall=.3,nv=1,att=.02,rel=.07,breath=.3); s.mel('flute',t+2*b,b/2,'B5 D6 F#6:2',.30,**W); s.mel('flute',t+6*b,b/2,'G#5 B5 D6:2',.28,**W); s.mel('flute',t+13*b,b/2,'G5 B5 D6 F#6:3',.30,**W); s.mel('flute',t+20*b,b/2,'E6 D6 B5 G5 F#5:4',.28,**W)
    # the same road, the other way
    s.pad(259.2,3.4,'Bm9','str',4,55,74,.24,1,.6,.6,hall=.45); s.pad(262.6,2.7,'Gmaj7','str',4,55,74,.26,1,.4,.4,hall=.45); s.arp(259.2,6.0,'Bm9','pluck','3210',.25,62,81,.20,4,hall=.2)
    for i in range(6): s.n('marimba',265.2+i*.5,(74,71,69,66,64,62)[i],.36,room=.3)
    s.cut(268.15,.12,268.6); s.n('glass',270.86,'D7',.7,5.,space=.6); s.n('bell',270.86,'A6',.4,space=.5); s.pad(271.9,2.6,'A7sus','str',3,57,72,.16,None,1.2,.2,hall=.4); s.mel('clar',273.15,.21,'A3:1 B3:1 A3:1 D3:3',.36,leg=.7,nv=1,att=.02,rel=.08,hall=.25)
def ch_d(s):
    # rock
    t=277.27; s.pad(274.95,2.27,'A7sus','str',4,57,76,.32,2,2.0,.05,hall=.3,swell=[(0,.1),(1,1.)]); s.put(boom(38.,3.4,1.,1),t,1.,hall=.5); s.put(taiko(36,.9),t,.9,hall=.4)
    b=.6; P=[('Dm',4),('Dm/C',4),('Bbmaj7',4),('Gm7',2),('A7',2),('Dm',4)]
    def ro(tt_,d,c,i): s.drum(tt_,d,'X..x..x.x..xx.o.',TK(41),b/4,.42,hall=.25); s.drum(tt_,d,'..o...o.',TK(52),b/2,.22,hall=.25,pan=.3); s.pad(tt_,d,c,'str',4,50,67,.26,1,.12,.4,hall=.35); s.bass(tt_,d,c,'ubass','R.R.R.R.',b/2,.40,2); s.arp(tt_,d,c,'pluck','0102',b/4,57,74,.17,4,hall=.2)
    s.chords(t,b,P,ro); s.mel('brass',t+4*b,b,'D4:1.5 F4:.5 E4:2 D4:1.5 C4:.5 Bb3:2',.34,att=.08,rel=.25,hall=.35,nv=4)
    # nineteen years with a drill
    b=13.25/24; t=290.9; P=[('Gm',4),('Dm/F',4),('Eb',4),('D7',4),('Gm/F',4),('Eb',2),('D7',2)]
    def ko(tt_,d,c,i): e=.6+.06*i; s.drum(tt_,d,'x...x...',KK,b/2,.42*e,hall=.08); s.drum(tt_,d,'..x...x.',CL(420.),b/2,.20*e,hall=.25,pan=-.35); s.drum(tt_,d,'....x..x',CL(610.),b/2,.13*e,hall=.25,pan=.35); s.bass(tt_,d,c,'ubass','R...5...',b/2,.46,2); s.arp(tt_,d,c,'pizz','.1.2.1.2',b/2,55,72,.34*e,3,0,hall=.15); s.pad(tt_,d,c,'reed',3,55,70,.13+.018*i,None,.10,.2,hall=.25,nv=3,det=11.)
    s.chords(t,b,P,ko); s.mel('clar',t+8*b,b,'G4:1 Bb4:1 A4:1 G4:1 F#4:2 D4:2 Bb4:1 A4:1 G4:1 D5:1 C5:1 Bb4:1 F#4:1.8',.34,leg=.9,hall=.3,nv=1,att=.03,rel=.1); t=304.17; s.put(clang(180.,.8,3.,2),t,.8,hall=.4); s.put(boom(44.,2.4,.7),t,.8,hall=.4); s.pad(t,1.7,'Gm','str',4,50,70,.30,1,.03,.5,hall=.4); s.n('pizz',t,[43,55,62,67],.6,hall=.25)
    # too hot
    for i,(t,d,c) in enumerate(((306.2,3.3,'Gm'),(309.4,3.3,'Ebmaj7'),(312.6,3.1,'C#dim7'),(315.6,3.2,'D7'))): s.pad(t,d,c,'str',4,48,66,.30,1,.5,.6,hall=.35,bend=lambda x,i=i:-.12*np.maximum(0,x-1.0)*(1+i*.5)); s.drum(t,d,'o...x.....',TK(38),.32,.36,hall=.3)
    s.arp(306.2,12.4,'Gm','pluck','0.1.',.32,55,67,.18,3,hall=.25)
    # and that was where they stopped
    s.pad(319.0,3.2,'Gm9','str',4,55,72,.20,1,1.2,1.,hall=.5); s.pad(322.1,3.2,'Ebmaj7','str',4,55,72,.19,1,1.,.8,hall=.5); s.mel('clar',319.6,.72,'D5:1.5 Bb4:.5 A4:1 G4:3 r:.3 Bb4:1',.28,leg=.98,hall=.5,nv=1,att=.09,rel=.25,vib=(5.,16.))
    # fifty seconds
    t=325.2; b=.55; s.drum(t,3.3,'X..x..x.',TK(41),b/4,.42,hall=.25,cres=(.4,1.2)); s.pad(t,3.3,'Dm','str',4,50,69,.30,1,.3,.3,hall=.35); s.arp(t,3.3,'Dm','pluck','0123',b/4,57,76,.24,4,hall=.2,cres=(.4,1.2)); t=328.52; s.put(boom(40.,2.8,.85),t,.9,hall=.5); s.put(taiko(38,.85),t,.9,hall=.3); s.pad(t,2.0,'Dm9','str',5,50,81,.42,1,.05,.4,hall=.45); s.pad(t,1.6,'D5','brass',3,45,62,.46,2,.05,.4,hall=.4)
    # one part in a thousand
    s.pad(330.75,2.3,'D5','str',2,57,62,.13,None,.8,.2,hall=.4); t=333.3; s.put(boom(34.,4.2,.95,2),t,1.,hall=.7); s.pad(t,3.4,'Bbmaj9','str',6,53,84,.38,1,.35,1.6,hall=.6,space=.2); s.pad(t,3.2,'Bbmaj7','ah',4,60,77,.26,None,.6,1.4,hall=.6,space=.2); s.n('bell',t,'D6',.4,space=.5)
def ch_e(s):
    # through the skin, and the light turns green
    b=.55; t=337.45; s.drum(t,2.7,'X..x..x.x.x.x.xx',TK(41),b/4,.32,hall=.25,cres=(.7,1.2)); s.arp(t,2.7,'Dm9','pluck','0123',b/4,57,76,.22,4,hall=.2,cres=(.6,1.2)); s.pad(t,2.6,'Dm9','str',4,50,69,.26,1,.3,.2,hall=.35)
    t=340.17; s.put(boom(44.,2.6,.55),t,.75,hall=.5); s.pad(t,1.9,'Emaj9','str',5,56,83,.42,1,.10,.9,hall=.5); s.arp(t,1.5,'Emaj9','harp','0123456',.125,64,88,.34,4,hall=.4); s.n('glass',t,[83,88],.34,3.,space=.35)
    # an apple
    b=.5; t=342.05; s.mel('pizz',t,b,'A2 C#4+E4 E3 C#4+E4 D3 D4+F#4 E3 G#4+D4',.46,hall=.15); s.mel('clar',t,b/2,'r:1 E5 C#5 A4 B4:2 C#5 B4 F#4:2 r:1 A4 G#4:2 r:2',.28,leg=.8,hall=.25,nv=1,att=.02,rel=.08); s.arp(t,4.,'A','marimba','..1...2.',b/2,64,81,.24,3,0,room=.3)
    # everybody knows what comes next
    b=.4975; t=346.10; P=[('Cm',4),('Ab',4),('Fm',4),('G7b9',4)]
    def lv(tt_,d,c,i): e=.72+.10*i; s.drum(tt_,d,'X..xX..xX.xxX.xx',TK(38),b/4,.46*e,hall=.3); s.pad(tt_,d,c,'brass',4,48,67,.46*e,1,.06,.25,hall=.35); s.pad(tt_,d,c,'ah',4,60,79,.46*e,None,.12,.35,hall=.5); s.bass(tt_,d,c,'pizz','R.R.R.RR',b/2,.6*e,2); s.arp(tt_,d,c,'pluck','0101',b/4,48,60,.36*e,2,hall=.2); s.put(boom(40.,2.2,.7,i%3),tt_,.7*e,hall=.4); s.pad(tt_,d,c,'str',4,60,79,.42*e,None,.05,.3,hall=.4)
    s.chords(t,b,P,lv); s.mel('brass',t,b,'C4:1.5 D4:.5 Eb4:2 Eb4:1.5 D4:.5 C4:2 F4:1.5 G4:.5 Ab4:2 B4:2 D5:1.95',.66,att=.04,rel=.12,hall=.35,nv=6); s.mel('str',t,b,'C5:1.5 D5:.5 Eb5:2 Eb5:1.5 D5:.5 C5:2 F5:1.5 G5:.5 Ab5:2 B5:2 D6:1.95',.52,att=.04,rel=.12,hall=.35,nv=7); s.cut(354.02,.03,356.0)
    s.n('pizz',356.22,'C3',.42,hall=.2)
    # solid rock, all the way down
    s.pad(357.3,3.2,'C#m9','str',4,52,71,.24,1,1.2,1.,hall=.45); s.pad(360.4,3.0,'Amaj9','str',4,52,71,.26,1,.8,.8,hall=.45); s.pad(363.3,1.0,'B9sus','str',4,54,73,.24,1,.4,.25,hall=.4); s.arp(357.6,5.6,'C#m9','pluck','0.2.1.3.',.30,61,78,.18,4,hall=.3); s.mel('clar',358.1,.62,'G#4:2 F#4:1 E4:2 r:1 C#4:2 E4:1 B3:3',.24,leg=.95,hall=.4,nv=1,att=.08,rel=.2)
    t=364.32; s.pad(t,2.1,'Emaj9','str',6,56,88,.44,1,.30,.9,hall=.55); s.pad(t,2.1,'E','ah',4,59,76,.24,None,.6,.9,hall=.6); s.arp(t,1.9,'Emaj9','harp','01234567',.12,64,88,.40,4,hall=.45); s.mel('bell',t+.1,.42,'B5:1 G#6:3',.34,hall=.5)
    # olivine, peridot
    b=.6567; t=366.33; P=[('E',3),('Amaj7/E',3),('F#m7',3),('B7sus',3)]
    def pe(tt_,d,c,i): s.arp(tt_,d,c,'harp','012321',b/2,59,80,.30,4,.2,hall=.35); s.arp(tt_,d,c,'glass','0213',b/2,76,93,.14,4,0,space=.25,L=2.); s.pad(tt_,d,c,'str',4,56,73,.17,1,.6,.8,hall=.4)
    s.chords(t,b,P,pe); s.mel('mbox',t,b,'B5:2 G#5:1 F#5:2 E5:1 C#6:2 B5:1 A5:2 F#5:1',.46,hall=.35,room=.2)
    # it glows; bring it home, and it is a wine bottle
    s.pad(374.2,2.6,'C#m7','str',4,49,68,.30,1,.5,.5,hall=.35); s.pad(376.7,2.4,'F#m7','str',4,49,68,.28,1,.4,.4,hall=.35); s.trem(374.4,4.5,'C#m7',2,61,71,.16,9.,(1.,.4)); b=.4054; t=379.10
    def cf(tt_,d,c,i): s.n('pizz',tt_,low(c,2),.45,hall=.15); [s.n('pizz',tt_+q*b,voice(c,3,57,72),.28,hall=.15) for q in (1,2)]; s.pad(tt_,d*.96,c,'reed',3,57,72,.17,None,.05,.1,hall=.2,nv=3,det=13.)
    s.chords(t,b,[('A',3),('F#m',3),('Bm7',3),('E7',3)],cf); s.mel('clar',t,b,'E5:2 C#5:1 F#5:2 C#5:1 D5:1 C#5:1 B4:1 E5:2.6',.32,leg=.92,hall=.25,nv=1,att=.03,rel=.1)
    # solid, but never still
    for i,q in enumerate(('E2','B2','E2','C3','E2','B2','E2','C#3','E2','B2','E2','D3','E2','B2','E2')): s.n('pizz',384.35+i*.40,q,.40,hall=.2)
    s.n('str',387.2,'E3',.30,3.0,att=.5,rel=.3,nv=5,bend=lambda x:np.clip(x-.2,0,2.6)*.77,hall=.35); s.n('str',387.2,'B3',.24,3.0,att=.5,rel=.3,nv=5,bend=lambda x:np.clip(x-.2,0,2.6)*.77,hall=.35); s.arp(384.35,5.9,'Em','marimba','..1...2.',.20,59,71,.26,3,0,room=.3)
    s.pad(390.3,1.5,'Aadd9','str',5,57,81,.36,1,.35,.5,hall=.45); s.pad(391.75,1.55,'B','str',5,57,81,.34,1,.25,.5,hall=.45); s.mel('str',390.3,.5,'C#5:1 E5:1 A5:1 G#5:1 F#5:2',.34,att=.12,rel=.3,hall=.45,nv=7)
    # diamonds
    b=.55; s.arp(393.25,2.75,'C#m9','pluck','01230213',b/4,61,81,.26,4,hall=.2); s.pad(393.25,2.7,'C#m9','str',4,52,71,.24,1,.3,.4,hall=.4); s.drum(393.25,2.75,'x..x..x.',KK,b/2,.26,hall=.06); t=395.95; s.arp(t,2.5,'Amaj9','pluck','01230213',b/4,61,81,.24,4,hall=.2); s.pad(t,2.5,'Amaj9','str',5,57,81,.28,1,.3,.7,hall=.5)
    for i,q in enumerate((93,88,97,92,85,95,100,88)): s.n('glass',t+.05+i*.17,q,.30,3.,pan=(-1)**i*.5,space=.35)
    # small, violent volcanoes
    s.pad(398.6,2.1,'F#m9','str',4,54,73,.24,1,.6,.4,hall=.45); s.n('harp',398.95,[54,61,64,69,76],.34,roll=.06,hall=.35); s.trem(400.75,1.58,'C#7',4,56,76,.34,13.,(.2,1.2),1); s.drum(400.75,1.58,'xxxxxxxx',TK(40),.0988,.42,cres=(.2,1.2),hall=.25)
    t=402.35; s.put(boom(40.,3.,.95,1),t,1.,hall=.5); s.put(taiko(36,.9),t,.8,hall=.3); s.pad(t,1.5,'A','brass',4,52,72,.58,1,.03,.7,hall=.4); s.pad(t,2.0,'A','str',5,57,86,.44,1,.03,.8,hall=.45); s.arp(t+.25,1.8,'Aadd9','harp','76543210',.13,64,90,.26,4,hall=.4)
    # you could take one
    s.n('pizz',405.30,[52,64,68],.36,hall=.2); s.n('glass',405.35,'G#6',.34,3.,space=.4); s.n('pizz',405.95,[52,64,69],.32,hall=.2); s.pad(404.8,1.8,'Emaj7','str',3,64,76,.13,None,.6,.3,hall=.4); b=.5; t=406.62
    def rs(tt_,d,c,i): e=.75+.09*i; s.arp(tt_,d,c,'pluck','0123',b/4,61,81,.28*e,4,.3,hall=.2); s.drum(tt_,d,'x.xx',TK(43),b/2,.30*e,hall=.2); s.bass(tt_,d,c,'ubass','RRRR',b/2,.42*e,2); s.pad(tt_,d,c,'str',4,56,76,.24*e,1,.1,.3,hall=.35)
    s.chords(t,b,[('C#m9',4),('Amaj9',4),('B9sus',2.2)],rs)
def ch_f(s):
    # and the green goes out
    b=.5; t=411.72; P=[('Emaj9',4),('C#m9',4),('Amaj9',1.8)]
    def gr(tt_,d,c,i): e=(1.,.8,.55)[i]; s.arp(tt_,d,c,'pluck','01230213',b/4,61,81,.24*e,4,.3,hall=.25); s.pad(tt_,d,c,'str',4,56,76,.26*e,1,.2,.5,hall=.4); s.bass(tt_,d,c,'ubass','R...R.5.',b/2,.38*e,2)
    s.chords(t,b,P,gr); s.pad(416.6,.55,'G#5','str',2,68,76,.18,None,.2,.1,hall=.4); t=417.30; s.put(boom(36.,3.4,.6),t,.8,hall=.6); s.pad(t,2.2,'Dbmaj9','pad',5,49,75,.46,1,.35,1.2,hall=.4,space=.3); s.pad(t,2.2,'Dbmaj9','oo',4,61,77,.26,None,.6,1.2,hall=.5,space=.2); s.n('glass',t,[80,87],.36,4.,space=.4)
    # the weight, and the atoms give up their places
    s.pad(418.95,5.5,'Bbm','brass',3,41,58,.30,1,4.6,.25,hall=.35,swell=[(0,.1),(.6,.45),(1,1.)]); N1=(49,56,65,73,80,89); N2=(58,61,63,65,68,70); t=419.0
    for i in range(9): s.n('marimba',t+i*.37,N1[(0,3,1,4,2,5)[i%6]],.36,pan=(-.7,.7,-.4,.4,-.2,.2)[i%6],room=.3,hall=.2)
    t=422.33; st=.34; i=0
    while t<424.45: u=(t-422.33)/2.1; q=N1[(0,3,1,4,2,5)[i%6]]*(1-u)+N2[(0,3,1,4,2,5)[i%6]]*u; s.n('marimba',t,round(q),.34+.14*u,pan=(-.7,.7,-.4,.4,-.2,.2)[i%6]*(1-u),room=.3,hall=.2); t+=st*(1-.62*u); i+=1
    t=424.50; s.put(boom(42.,2.4,.8,1),t,.9,hall=.45); s.n('marimba',t,N2,.55,room=.3,hall=.2); s.pad(t,1.5,'Bbm9','str',5,56,72,.34,1,.03,.6,hall=.4); s.pad(426.0,2.4,'Gbmaj9','str',4,53,72,.24,1,.6,.5,hall=.45); s.arp(426.1,2.2,'Gbmaj9','glass','0213',.275,73,90,.18,4,space=.3,L=2.5)
    t=428.42; s.pad(t,2.3,'Dbmaj9','str',6,56,84,.36,1,.35,.5,hall=.55); s.pad(t,2.3,'Dbmaj9','oo',4,61,77,.26,None,.5,.5,hall=.5); s.arp(t,2.1,'Dbmaj9','glass','01234567',.13,73,97,.24,4,space=.35)
    # a brown diamond from Brazil: a small mystery
    b=15.08/28; t=430.75; P=[('Bbm',4),('Bbm/Ab',4),('Gb7',4),('F7',4),('Bbm',4),('Ebm7',2),('F7',2),('Bbm6',1)]
    def dt(tt_,d,c,i): s.bass(tt_,d,c,'pizz','R.5.8.5.' if d>b*2 else 'R.5.',b/2,.46,2,hall=.12); s.drum(tt_,d,'..x...x.' ,CLK,b/2,.26,room=.3); s.drum(tt_,d,'x.ox.ox.',HH,b/2,.15); s.arp(tt_,d,c,'marimba','..1...1.',b/2,58,75,.26,3,0,room=.3); s.pad(tt_,d,c,'str',3,56,72,.10,None,.4,.4,hall=.3)
    s.chords(t,b,P,dt); s.mel('clar',t+4*b,b/2,'r:1 F4 Bb4 Db5:2 C5 Bb4 E4:1 r:1 E4 Gb4:3 F4:2 r:2 A4 C5 Eb5:2 D5 Eb5 F5:2 Db5:3 Bb4:1 r:2 Gb4 Ab4 Bb4 Gb4 A4 C5 F4:2',.30,leg=.72,hall=.25,nv=1,att=.015,rel=.07); s.cut(444.22,.05,445.7)
    # inside it, a speck
    t=445.86; s.pad(t,2.8,'Gblyd','str',5,61,85,.30,1,.7,.7,hall=.55); s.arp(t,2.2,'Gblyd','harp','012345678',.115,66,92,.32,4,hall=.45); s.n('glass',t+1.1,[89,96],.36,4.,space=.45); s.pad(t,2.7,'Gblyd','oo',3,66,80,.18,None,1.2,.7,hall=.5)
    # water locked into the stone
    P=[(448.56,1.9,'Dbmaj9'),(450.5,1.9,'Bbm9'),(452.35,1.7,'Gbmaj9'),(454.03,1.6,'Dbadd9')]
    for t,d,c in P: s.pad(t,d,c,'str',4,56,75,.20,1,.4,.8,hall=.45); s.pad(t,d,c,'pad',3,49,68,.26,1,.4,.8,hall=.3)
    r=np.random.default_rng(3); t=448.7
    while t<455.4: c=[c for a,d,c in P if t>=a][-1]; v=voice(c,4,73,92); s.n(('glass','harp','pluck')[r.integers(0,3)],t,v[r.integers(0,4)]+12*int(r.random()<.2),r.uniform(.16,.34),pan=r.uniform(-.7,.7),space=.22,hall=.2); t+=r.choice([.14,.21,.28,.42])
    s.n('bell',454.03,[85,92],.36,hall=.45)
    # and that's a big if
    s.pad(455.7,2.5,'Ebm9','str',4,54,73,.24,1,.5,.4,hall=.4); s.arp(455.7,2.4,'Ebm9','pluck','0213',.20,61,80,.20,4,hall=.25); t=458.25; s.n('pizz',t,[44,56,60,66],.6,hall=.25); s.put(taiko(38,.6),t,.7,hall=.3); s.pad(t,1.35,'Ab7sus','str',4,56,75,.24,1,.05,.3,hall=.4)
    b=.61; t=459.82; s.put(boom(38.,3.2,.55),t,.7,hall=.5)
    for i,(c,u) in enumerate((('Gbmaj9',0),('Dbadd9',4))): s.pad(t+u*b,4*b,c,'str',6,54,82,.42,1,.45,.9,hall=.5); s.pad(t+u*b,4*b,c,'ah',4,61,78,.24,None,.6,.9,hall=.55); s.arp(t+u*b,4*b,c,'harp','01234321',b/3,58,82,.30,4,hall=.35)
    s.mel('str',t,b,'F5:2 Ab5:1 Db6:1 C6:1 Bb5:1 Ab5:2',.40,att=.15,rel=.5,hall=.5,nv=7)
    # six hundred and sixty
    b=.5; t=464.72; 
    def rs(tt_,d,c,i): e=.8+.12*i; s.arp(tt_,d,c,'pluck','01230213',b/4,58,77,.24*e,4,.3,hall=.2); s.drum(tt_,d,'x..x..x.',TK(41),b/2,.26*e,hall=.25); s.bass(tt_,d,c,'ubass','R.RR',b/2,.40*e,2); s.pad(tt_,d,c,'str',4,53,72,.24*e,1,.2,.3,hall=.4)
    s.chords(t,b,[('Bbm9',4),('Gbmaj7',4),('F7sus',.3)],rs); t=468.90; s.put(boom(40.,2.8,.75),t,.9,hall=.5); s.pad(t,1.9,'Cm9','str',5,48,75,.36,1,.06,.6,hall=.45); s.pad(t,1.6,'C5','brass',3,43,60,.34,1,.05,.5,hall=.4); s.drum(t,1.7,'x..x..x.',TK(41),b/4,.34,hall=.25,cres=(1.,.2))
    # you have probably never heard of it
    s.mel('pizz',471.0,.5,'C3 r G2 r C3 r G2 r',.36,hall=.25); s.mel('clar',471.5,.5,'r:1 Eb4:1 D4:1 r:1 G4:1 F#4:1',.26,leg=.6,hall=.35,nv=1,att=.03,rel=.1); b=.70; t=475.05
    s.mel('brass',t,b,'G4+E4:.75 G4+E4:.25 C5+G4:1 E5+C5:1 G5+E5:.95',.50,att=.03,rel=.12,leg=.9,hall=.35,nv=5); s.pad(t,2.75,'C','str',5,55,84,.36,1,.05,.15,hall=.35); s.drum(t,2.8,'X.xxX.x.X.xxXxxx',TK(43),b/4,.38,hall=.25); s.n('bell',t+2*b,[84,88],.3,hall=.3); s.cut(477.82,.04,477.95)
    s.mel('pizz',478.1,.5,'C3 E3 G3 Ab3 B3',.38,hall=.2); s.mel('clar',478.1,.5,'C4 E4 G4 Ab4 B4:.6',.24,leg=.7,hall=.25,nv=1,att=.02,rel=.1)
    # you can't name it until you've found it
    b=.4826; t=481.1; P=[('C',4),('Am',4),('Dm7',4),('G7',1.4)]
    def tp(tt_,d,c,i): s.bass(tt_,d,c,'pizz','R...5...',b/2,.40,2,hall=.15); s.arp(tt_,d,c,'marimba','.1.2.1.2',b/2,60,77,.26,3,0,room=.3); s.drum(tt_,d,'..x.',CLK,b/2,.18,room=.3)
    s.chords(t,b,P,tp); s.mel('clar',t,b/2,'r:2 G4 A4 G4 E4 C4:2 r:1 E4 A4 C5 B4 A4 G4:2 F4 A4 D5:2 C5 A4 B4:3',.26,leg=.65,hall=.25,nv=1,att=.015,rel=.07); s.cut(487.55,.05,488.15)
    t=488.28; s.put(taiko(38,.8),t,.8,hall=.3); t=488.60; s.pad(t,.95,'C','brass',4,55,76,.52,1,.03,.3,hall=.4); s.pad(t,1.0,'C','str',5,60,88,.40,1,.03,.4,hall=.4); s.n('bell',t,[84,88,91],.42,hall=.4)
    # on and on
    P=[(489.85,1.5,'Cm9'),(491.3,1.45,'Cm/Bb'),(492.7,1.4,'Abmaj9'),(494.05,1.5,'Gm7')]
    for i,(t,d,c) in enumerate(P): s.arp(t,d,c,'pluck','0123',.125,56,75,.22-.02*i,4,.3,hall=.3); s.pad(t,d,c,'str',4,51,70,.26,1,.3,.6,hall=.45); s.drum(t,d,'x..x..',TK(39),.25,.22-.02*i,hall=.3)
    # two shapes
    s.n('bell',495.85,'C4',.30,space=.4); s.pad(495.5,2.0,'Cm','oo',4,48,65,.32,1,.9,.8,hall=.6,space=.2); s.pad(497.3,3.6,'F#m','oo',4,49,66,.34,1,.8,1.,hall=.6,space=.2); s.pad(500.7,2.6,'Abmaj7','oo',4,48,67,.36,1,.7,.8,hall=.6,space=.2); s.pad(503.2,2.6,'Em','oo',4,47,67,.34,1,.6,1.,hall=.6,space=.2)
    for t,q in ((497.3,30),(498.9,36),(500.7,32),(503.2,28)): s.put(sub(float(hz(q)),1.4,.25,.9),t,.42)
    s.mel('glass',497.6,.85,'C#6:2 A5:2 F#6:2 r:1 C6:2 Eb6:1 B5:3',.22,space=.4); s.trem(500.8,4.8,'Abmaj7',3,72,88,.10,11.,(.4,1.))
    # not from here
    s.pad(505.8,2.4,'Fm9','str',4,65,87,.18,None,1.,.6,hall=.55,space=.2); s.pad(508.0,2.8,'Dbmaj7','str',4,65,87,.20,None,.7,.5,hall=.55,space=.2); s.pad(505.8,5.0,'F5','pad',2,41,53,.36,None,1.,.6,hall=.4); s.mel('oo',506.2,.62,'C5:2 Db5:1 F4:3 r:.5 G4:1 Ab4:2',.30,att=.2,rel=.4,hall=.6,space=.2,nv=3)
    # another planet
    t=511.0; s.trem(t,3.5,'Fm',5,53,80,.44,14.,(.12,1.35),1); s.pad(t,3.45,'F5','brass',3,41,60,.56,None,3.2,.06,hall=.35,swell=[(0,.05),(.5,.3),(1,1.)]); s.drum(t+.4,3.1,'x...x...x.x.x.x.xxxxxxxx',TK(38),.129,.44,cres=(.3,1.4),hall=.3)
    t=514.55; s.put(boom(30.,5.,1.,2),t,1.25,hall=.7,space=.2); s.put(boom(46.,3.,.9,1),t,.8,hall=.4); s.put(clang(92.,.8,4.,3),t,.7,space=.4); s.pad(t,1.1,'Db','brass',4,44,68,.66,1,.02,1.2,hall=.5,space=.2); s.pad(t,1.1,'Db','ah',4,61,80,.5,None,.03,1.6,hall=.5,space=.3)
    s.mel('mbox',515.75,.36,'F5 Ab5 C6 Eb6 G6:3',.42,hall=.4,space=.2); s.pad(515.7,2.1,'Dbmaj9','str',4,61,84,.18,None,.5,.6,hall=.5); s.mel('str',518.0,.52,'C5:1 Bb4:1 Ab4:1 F4:1 Db4:1 C4:1.6',.36,att=.10,rel=.4,hall=.5,nv=7); s.pad(518.0,3.0,'Fm9','str',4,48,65,.24,1,.4,.6,hall=.45)
    # a world inside this one
    b=.68; P=[('Fm9',3),('Dbmaj7',3),('Bbm7',3),('C7sus',2.6)]
    def el(tt_,d,c,i): s.pad(tt_,d,c,'str',5,53,77,.30,1,.35,.7,hall=.5); s.arp(tt_,d,c,'piano','0123',b/2,56,75,.22,4,.2,hall=.35)
    s.chords(521.1,b,P,el); s.mel('str',521.1,b,'C6:2 Ab5:1 G5:2 F5:1 Db5:2 F5:1 C5:2.6',.38,att=.14,rel=.5,hall=.5,nv=7); s.pad(523.2,5.6,'F5','oo',2,53,65,.22,None,1.,.8,hall=.6)
def ch_g(s):
    # the rock ends
    s.drum(529.2,3.45,'x..x..x.x.x.xxxx',TK(39),.108,.36,cres=(.4,1.3),hall=.3); s.pad(529.2,3.45,'A7b9','brass',4,43,62,.44,1,3.1,.05,hall=.35,swell=[(0,.12),(1,1.)]); s.trem(529.2,3.45,'A7b9',4,57,79,.32,13.,(.2,1.2)); t=532.72
    s.put(boom(33.,4.4,1.,2),t,1.2,hall=.6); s.put(clang(147.,.8,4.,1),t,.8,hall=.4); s.pad(t,1.35,'Dm','brass',5,50,74,.62,1,.02,.6,hall=.45); s.pad(t,1.4,'Dm','ah',4,62,81,.46,None,.03,.8,hall=.5); s.pad(t,1.4,'Dm','str',5,57,86,.46,1,.02,.6,hall=.4)
    # an ocean of iron
    b=.5085; t=534.12; P=[('Dm',4),('Dm/C',4),('Bb',4),('Gm7',2),('A7',2),('Dm',4),('Dm/C',4),('Bb',4),('A7sus',2),('A7',2),('Dm',4),('Gm7',2),('A7',1.8)]
    def ir_(tt_,d,c,i): 
        e=(1.,.9,.72,.72,.72,.7,.72,.9,.95,.95,1.,1.,1.)[min(i,12)]; s.bass(tt_,d,c,'pluck','R.RRR.R5',b/2,.62*e,2,hall=.1); s.bass(tt_,d,c,'ubass','R...R...',b/2,.46*e,2); s.drum(tt_,d,'X.....x.x.......',TK(38),b/4,.46*e,hall=.25); s.drum(tt_,d,'....x.......x..x',CL(233.),b/4,.17*e,hall=.25,pan=-.4); s.drum(tt_,d,'..x...x...x...x.',CL(523.),b/4,.07*e,hall=.25,pan=.4); s.pad(tt_,d,c,'brass',3,50,65,.26*e,None,.12,.3,hall=.3); s.pad(tt_,d,c,'str',4,57,76,.20*e,1,.2,.4,hall=.35)
    s.chords(t,b,P,ir_); s.mel('brass',t,b,'A4:3 F4:1 E4:3 D4:1 Bb3:3 D4:1 A3:4',.40,att=.06,rel=.3,hall=.35,nv=5); s.mel('str',547.04,b,'A5:3 F5:1 E5:3 D5:1 Bb4:2 D5:2 C#5:2.4',.36,att=.10,rel=.4,hall=.4,nv=7)
    # it rises, it cools, it sinks
    s.pad(554.5,1.6,'Dm9','str',4,50,69,.22,1,.3,.5,hall=.4); s.mel('str',556.1,.24,'D4 F4 A4 C5 E5 F5 A5:1.6',.32,att=.08,rel=.25,hall=.4,nv=5); s.mel('str',557.95,.24,'A5 F5 E5 C5 A4 F4 D4:1.6',.32,att=.08,rel=.25,hall=.4,nv=5); s.pad(556.0,1.9,'Bbmaj7','str',4,50,69,.20,1,.3,.4,hall=.4); s.pad(557.9,1.5,'Gm7','str',4,50,69,.20,1,.3,.4,hall=.4)
    b=6.29/18; t=559.33 # columns: everything turns in sixes
    def co(tt_,d,c,i): s.arp(tt_,d,c,'pluck','024135',b/2,58,79,.24+.02*i,4,.3,hall=.25,room=.1); s.pad(tt_,d,c,'str',4,53,72,.22+.03*i,1,.3,.5,hall=.4); s.pad(tt_,d,c,'oo',3,58,72,.14+.02*i,None,.4,.5,hall=.5); s.drum(tt_,d,'x..o..',TK(40),b,.26,hall=.3)
    s.chords(t,b,[('Bbmaj7',6),('Gm9',6),('A7sus',6)],co)
    # a current, a magnet
    s.arp(565.62,2.3,'A7','pluck','0101212323',.0575,57,81,.26,4,0,hall=.2,cres=(.4,1.3)); s.trem(565.62,2.3,'A7',3,69,85,.20,17.,(.3,1.2)); t=567.95; s.put(boom(44.,2.6,.7),t,.8,hall=.45); s.pad(t,2.1,'D','str',6,57,90,.48,1,.10,.5,hall=.5); s.pad(t,2.1,'D','ah',4,62,78,.34,None,.2,.5,hall=.55); s.arp(t,1.6,'Dadd9','harp','01234567',.09,62,90,.40,4,hall=.4); s.n('bell',t,[86,93],.4,hall=.45)
    # every compass that ever pointed north
    b=.4917; t=570.12; s.arp(t,4.9,'Gmaj9','marimba','0213',b/2,67,83,.26,4,.2,room=.3); s.drum(t,4.9,'x.x.',CLK,b/4,.15,room=.3); s.pad(t,2.5,'Gmaj9','str',4,59,78,.20,1,.4,.5,hall=.4); s.pad(t+2.45,2.4,'A9sus','str',5,59,81,.30,1,.4,.12,hall=.4,swell=[(0,.4),(1,1.)]); s.mel('mbox',t+.05,b,'A5:2 D6:2 r:1 E6:1 D6:2 A5:2',.40,hall=.35)
    # the magnet reaches out
    b=9.79/12; t=575.04; magnet(s,t,b,1.); s.cut(584.78,.12,584.9)
    # remember it
    s.mel('piano',585.0,.62,'D5:1 A5:3.5',.42,hall=.5,space=.25); s.mel('glass',585.0,.62,'D6:1 A6:4',.30,space=.45); s.pad(585.6,2.9,'Dadd9','pad',3,57,69,.22,None,1.,.9,hall=.4,space=.2)
def magnet(s,t,b,e,soft=False):
    """the field: heard once at the iron, and again as the aurora"""
    P=[('D',3),('Bm7',3),('Gmaj7',3),('A7sus',1.5),('A',1.5)]
    def mg(tt_,d,c,i):
        s.pad(tt_,d,c,'str',6,57,88,(.36 if soft else .52)*e,1,.35 if soft else .12,.7,hall=.5,space=.15 if soft else 0.); s.pad(tt_,d,c,'ah',5,60,81,(.32 if soft else .40)*e,None,.4,.7,hall=.55,space=.2 if soft else 0.); s.arp(tt_,d,c,'glass' if soft else 'harp','01234321',b/4,69 if soft else 62,93 if soft else 90,(.16 if soft else .32)*e,4,.1,hall=.35)
        if not soft: s.pad(tt_,d,c,'brass',4,50,69,.40*e,1,.15,.4,hall=.4); s.put(taiko(38,.7,i),tt_,.8*e,hall=.35); s.put(boom(42.,2.2,.5,i%3),tt_,.7*e,hall=.4); s.drum(tt_,d,'x..x.x',TK(45),b/2,.24*e,hall=.3)
    s.chords(t,b,P,mg); L='D5:2 A5:1 B5:2 A5:1 G5:1.5 F#5:.5 E5:1 C#6:2.9'
    s.mel('str',t,b,L,(.42 if soft else .58)*e,att=.12,rel=.4,hall=.5,nv=9)
    if soft: s.mel('oo',t,b,L,.30*e,att=.25,rel=.5,hall=.5,space=.25,nv=5)
    else: s.mel('brass',t,b,L,.44*e,oct=-1,att=.10,rel=.3,hall=.4,nv=5)
def ch_h(s):
    # how does anyone know?
    s.mel('pizz',589.45,.42,'G2 r D3 r G2 r D3 r',.40,hall=.2); s.mel('clar',589.87,.42,'B4:1 D5:1 G5:1.5 F#5:.5 C#5:2.4',.28,leg=.85,hall=.3,nv=1,att=.03,rel=.1); s.n('glass',590.95,'C#7',.26,3.,space=.35)
    s.mel('pizz',592.85,.42,'E3 r B2 r',.38,hall=.2); s.mel('clar',594.22,.30,'E4:1 Eb4:2.4',.32,leg=.95,hall=.25,nv=1,att=.03,rel=.12); s.mel('clar',595.55,.30,'C4:1 B3:2.8',.32,leg=.95,hall=.25,nv=1,att=.03,rel=.12)
    # because the Earth shakes
    s.trem(597.2,2.3,'Em',3,52,64,.28,12.,(1.,.3),1); s.drum(597.24,1.3,'xxxxxxxx',TK(36),.09,.34,cres=(1.2,.2),hall=.3)
    t=600.16 # a bell the size of a planet
    for q,v,L in ((38,.8,9.),(50,.5,7.),(57,.34,6.),(66,.24,5.),(74,.2,4.)): s.n('bell',t,q,v,L=L,g=1.5 if q<52 else 1.,space=.4,hall=.3)
    s.pad(t+.2,3.4,'D','pad',4,50,69,.26,1,1.4,1.2,space=.4); s.n('bell',602.2,[62,69],.24,space=.4)
    v=[86,83,81,78,74,71,69,66,62,59,57,54,50]; [s.n('harp',604.1+i*.262,q,.34,hall=.35) for i,q in enumerate(v)]; s.pad(604.1,3.4,'Bm9','str',4,54,73,.20,1,.8,.6,hall=.45); [s.n('harp',607.65+i*.20,q,.30+.01*i,hall=.35) for i,q in enumerate((50,54,57,62,66,69,74,78,81,86))]; s.pad(607.5,2.9,'Gmaj7','str',4,57,78,.24,1,.6,.8,hall=.45)
    # a large earthquake in New Zealand
    s.pad(610.6,2.0,'Em','str',3,52,67,.18,1,.8,.3,hall=.4); t=612.44; s.put(boom(40.,3.,.75),t,.9,hall=.5); s.pad(t,2.3,'Em','str',4,45,64,.32,1,.03,.8,hall=.4); s.pad(614.6,1.1,'Am7','str',4,57,76,.20,1,.3,.4,hall=.4)
    # Inge Lehmann
    s.mel('piano',615.75,.56,'B4:1 D5:1 G5:2 F#5:1 E5:1 B4:2 C5:1 B4:.6',.36,hall=.35); s.chords(615.75,.56,[('G',2),('Em7',4),('Cmaj7',2),('A7sus',2)],lambda t,d,c,i:(s.n('piano',t,low(c,2),.26,d,hall=.3),s.pad(t,d,c,'str',3,55,72,.14,None,.5,.6,hall=.4))); s.pad(619.9,1.8,'F#m7b5','str',4,57,76,.20,1,.5,.5,hall=.4); s.n('glass',620.1,'C6',.26,3.,space=.3)
    # a liquid ball casts a shadow
    b=.584; t=622.0; P=[('Em',4),('Em/D',4),('Cmaj7',4),('Am6',4),('B7sus',1.9)]
    def sh(tt_,d,c,i): e=(1,.95,.8,.7,.5)[i]; s.drum(tt_,d,'x.o.',CLK,b/2,.20*e,room=.3); s.bass(tt_,d,c,'pizz','R...5.R.',b/2,.38*e,2,hall=.15); s.arp(tt_,d,c,'marimba','0.12.1.2',b/2,59,76,.24*e,3,0,room=.3); s.pad(tt_,d,c,'str' if i<2 else 'oo',4,52,71,.15 if i<2 else .26,1 if i>1 else None,.5,.6,hall=.45)
    s.chords(t,b,P,sh); s.cut(632.40,.10,632.55); [s.n('glass',t,q,.40,3.4,space=.4) for t,q in ((632.62,88),(633.0,83),(633.42,91),(633.72,86))]; [s.n('bell',t,q,.22,hall=.4) for t,q in ((632.62,76),(633.42,79))]
    # cards, oatmeal boxes, a summer Sunday
    b=18.13/36; t=634.58; P=[('G',3),('Em7',3),('C',3),('D7',3),('G',3),('Em7',3),('Am7',3),('D7',3),('G',3),('C',3),('G/D',1.5),('D7',1.5),('G',2.6)]
    def wz(tt_,d,c,i):
        r=low(c,2); s.n('pizz',tt_,r,.42,hall=.15); v=voice(c,3,59,74,s.prev); s.prev=v; [s.n('pizz' if i<6 else 'harp',tt_+q*b,v,.22,hall=.2) for q in range(1,int(d/b+.4))]
        if i>=3: s.pad(tt_,d,c,'str',4,57,76,.12+.018*min(i-3,6),None,.4,.6,hall=.4)
    s.chords(t,b,P,wz); s.mel('mbox',t,b,'r:3 D6:1 B5:1 G5:1 E5:2 G5:1 F#5:2 A5:1',.42,hall=.3,room=.2); s.mel('clar',t+12*b,b,'D5:1 B4:1 G4:1 G4:2 B4:1 C5:2 A4:1 F#4:2 A4:1',.28,leg=.92,hall=.3,nv=1,att=.04,rel=.12); s.mel('flute',t+24*b,b,'D6:1 B5:1 G5:1 E6:2 C6:1 B5:1.5 A5:1.5 G5:2.6',.30,leg=.9,hall=.35,nv=1,att=.06,rel=.2,breath=.5); s.mel('str',t+18*b,b,'r:3 r:3 D5:1 B4:1 G4:1 E5:2 G5:1 F#5:1.5 E5:1.5 D5:2.6',.24,att=.12,rel=.4,hall=.4,nv=5)
    # and out came the middle of the Earth
    b=.75; t=653.2; P=[('Cadd9',2),('D/C',2),('Bm7',2.35),('Gmaj9',3.4)]
    def ou(tt_,d,c,i): s.pad(tt_,d,c,'str',5,57,81,.30+.05*i,1,.3,.7,hall=.5); s.arp(tt_,d,c,'harp','01234321',b/3,62,86,.28,4,hall=.35); s.pad(tt_,d,c,'oo',3,62,76,.14+.04*i,None,.5,.7,hall=.5)
    s.chords(t,b,P,ou); s.mel('str',t,b,'E5:1 G5:1 F#5:1 A5:1 B5:2.35 D6:3',.36,att=.12,rel=.5,hall=.5,nv=7); t=657.96; s.n('bell',t,[79,86,90],.42,hall=.5); s.n('glass',t,[86,98],.34,4.,space=.4)
    # one letter, and a small mark
    s.pad(661.0,2.6,'Em9','str',3,59,74,.15,None,.7,.5,hall=.4); s.mel('piano',661.3,.62,'B4:1 G4:1 E4:1.6',.30,hall=.4); t=663.60; s.put(taiko(38,.62),t,.7,room=.3,hall=.15); s.n('pizz',t,[40,47],.5,hall=.15); s.pad(664.4,3.9,'Cmaj9','str',4,57,76,.16,1,.9,1.,hall=.45); s.mel('piano',664.6,.62,'E5:1 D5:1 B4:2 G4:2',.28,hall=.4); s.n('piano',668.66,['G3','D4','B4'],.42,2.2,hall=.4); s.n('mbox',669.16,'D7',.6,hall=.45,space=.2)
    b=2.5/16; s.arp(670.3,2.5,'G','mbox','02134231',b,67,88,.42,4,.2,hall=.3); s.pad(670.3,2.5,'G','str',4,59,76,.20,1,.3,.3,hall=.4)
    s.pad(672.8,2.4,'Em7','str',4,52,71,.26,1,.4,.3,hall=.4); s.pad(675.0,3.2,'A7sus','str',5,52,79,.40,1,.4,.08,hall=.4,swell=[(0,.4),(1,1.)]); s.pad(675.0,3.2,'A5','brass',3,45,64,.40,None,3.,.08,hall=.35,swell=[(0,.05),(1,1.)])
def ch_i(s):
    # crystal
    s.pad(677.2,1.1,'A7sus','str',4,57,81,.36,1,.1,.06,hall=.4); t=678.36; s.put(boom(36.,3.6,.8,1),t,1.,hall=.6); s.pad(t,3.1,'Dsus2','ah',5,57,81,.40,None,.15,1.2,hall=.6,space=.25); s.pad(t,3.1,'D5','str',4,50,81,.32,1,.1,1.,hall=.5,space=.15); [s.n('glass',t+i*.13,q,.36,4.5,pan=(-1)**i*.5,space=.4) for i,q in enumerate((74,81,86,88,93,98))]
    # a little wider than Pluto, as hot as the Sun
    b=.54; t=681.4; s.chords(t,b,[('Bm9',4),('Gmaj9',4)],lambda t,d,c,i:(s.arp(t,d,c,'glass','0213',b/2,74,93,.20,4,space=.3,L=2.4),s.arp(t,d,c,'pluck','0123',b/4,62,81,.16,4,hall=.2),s.pad(t,d,c,'str',4,57,76,.18,1,.5,.6,hall=.45))); t=685.72; s.pad(t,2.8,'Em9','brass',4,52,71,.40,1,.9,.4,hall=.4,swell=[(0,.2),(.6,1.),(1,.8)]); s.pad(t,2.8,'Em9','str',5,59,86,.38,1,.7,.4,hall=.45); s.pad(t,2.8,'Em9','ah',4,59,76,.28,None,.9,.4,hall=.5)
    # it ought to melt; it can't find the room
    t=688.9; i=0; r=np.random.default_rng(8)
    while t<691.75: u=(t-688.9)/2.85; s.n('marimba',t,(62,65,69,72,76,68)[r.integers(0,6)],.22+.30*u,pan=r.uniform(-.5,.5),room=.3); s.n('pizz',t+.05,(50,53,57,62)[r.integers(0,4)],.20+.24*u,pan=r.uniform(-.5,.5),hall=.1); t+=.30*(1-u)+.085*u; i+=1
    s.trem(689.6,2.25,'Dm',3,57,76,.22,14.,(.2,1.)); t=691.92; s.put(boom(38.,3.,.9),t,1.,hall=.5); s.put(taiko(36,.9),t,.8,hall=.3); s.pad(t,1.3,'D5','brass',4,38,62,.58,1,.02,.25,hall=.35)
    s.pad(693.2,3.2,'Dm9','str',5,50,64,.34,1,.3,.7,hall=.35); s.drum(693.3,3.0,'x.......',TK(36),.1875,.36,hall=.35)
    # gravity: level all the way, and now it drains
    D_=lambda t0,by,sec:(lambda x:-by*np.clip((x-t0)/sec,0,1)**1.4); s.n('str',697.5,'D5',.34,6.2,att=.6,rel=.8,nv=7,bend=D_(3.4,12,2.6),hall=.5); s.n('str',697.5,'A4',.30,6.2,att=.6,rel=.8,nv=7,bend=D_(3.4,7,2.6),hall=.5); s.n('str',697.5,'D3',.34,6.2,att=.6,rel=.8,nv=7,bend=D_(3.4,0,2.6),hall=.5); s.n('str',697.5,'F4',.24,6.2,att=.6,rel=.8,nv=7,bend=D_(3.4,3,2.6),hall=.5); s.arp(697.6,3.4,'Dm','piano','0',.85,74,80,.20,1,hall=.4)
    # closing round you
    for i,(t,q) in enumerate(((703.1,43),(703.9,74),(704.7,50),(705.4,81),(706.1,57),(706.85,76),(707.4,64),(707.9,69))): s.n('oo',t,q,.30,709.6-t,att=.7,rel=.35,nv=5,pan=(-1)**i*.4,hall=.55,space=.15); s.n('harp',t,q,.28,hall=.4)
    # faster than ever
    b=.40; t=709.4; s.trem(t,4.7,'Bm7',4,62,86,.34,15.,(.35,1.3)); s.arp(t,4.7,'Bm7','pluck','0123',b/4,59,83,.28,4,.3,hall=.2,cres=(.6,1.4)); s.drum(t,4.7,'X.xxX.xx',TK(40),b/2,.38,hall=.25,cres=(.6,1.4)); s.pad(t,4.7,'A7sus','brass',4,45,64,.50,1,4.3,.04,hall=.35,swell=[(0,.1),(1,1.)]); s.bass(t,4.7,'Bm7','ubass','RRRR',b/2,.44,2); s.cut(714.10,.05,714.25)
    # the centre of the Earth: one note
    s.n('pad','x' and 714.35,'D4',.44,5.0,att=1.0,rel=2.4,nv=5,det=3.,space=.8,hall=.2); s.n('glass',714.6,'D5',.40,6.,space=.7); s.n('oo',715.3,'D4',.26,3.6,att=1.3,rel=1.6,nv=5,space=.7); s.n('piano',716.75,'D4',.30,3.,space=.6)
    # equal, from every side: voices in pairs, mirrored round that D
    for t,o,v in ((718.9,7,.34),(721.5,14,.32),(723.0,21,.26)):
        for sg_ in (-1,1): s.n('str',t,62+sg_*o,v,729.0-t,att=1.4,rel=1.5,nv=7,pan=sg_*.35,hall=.45,space=.3); s.n('oo',t,62+sg_*(o if o<20 else 7),v*.7,729.0-t,att=1.6,rel=1.5,nv=5,pan=-sg_*.35,hall=.4,space=.3)
    s.n('pad',718.9,'D4',.34,10.2,att=1.,rel=2.6,nv=5,det=3.,space=.5)
    for t,o in ((719.6,7),(720.5,14),(721.6,7),(722.5,14),(723.4,21),(724.3,14),(725.2,12),(726.0,21),(726.8,14),(727.6,7),(728.35,0)): s.n('piano',t,sorted({62-o,62+o}),.30,2.2,hall=.3,space=.4)
    s.n('glass',729.4,'D5',.26,5.,space=.6)
    # every way is up
    s.n('pad',731.1,'D4',.24,2.2,att=.5,rel=.6,nv=5,space=.4); SC=[62,64,66,68,69,73,74]
    for k_,(ins,o,st,p_) in enumerate((('harp',0,.17,-.6),('pizz',-12,.255,.6),('glass',12,.34,0.),('marimba',0,.2125,.3))):
        t=733.05+.04*k_; i=0
        while t<736.3: q=SC[i%7]+12*(i//7)+o; u=(t-733.05)/3.3; s.n(ins,t,min(q,100),.18+.22*np.sin(np.pi*min(1,u+.15)),pan=p_,hall=.3); t+=st; i+=1
    # already behind you: the bass begins to climb
    b=.4575; t=736.90; P=[('D',4),('Em7',4),('D/F#',4),('Gmaj7',2),('A7sus',2)]
    def up(tt_,d,c,i): e=.8+.07*i; s.arp(tt_,d,c,'pluck','01230213',b/4,62,83,.28*e,4,.3,hall=.2); s.drum(tt_,d,'X..x..x.',TK(43),b/2,.32*e,hall=.22); s.drum(tt_,d,'xoxo',SH,b/4,.12*e); s.bass(tt_,d,c,'ubass','R.RR.R5.',b/2,.46*e,2); s.pad(tt_,d,c,'str',5,57,81,.30*e,1,.10,.3,hall=.4)
    s.put(boom(42.,2.6,.7),t,.8,hall=.4); s.chords(t,b,P,up); s.mel('str',t,b,'D4:2 F#4:2 G4:2 A4:2 C#5:2 A4:2 D5:3.9',.38,att=.08,rel=.3,hall=.4,nv=7); s.mel('brass',t+8*b,b,'C#4:2 A3:2 D4:3.9',.34,att=.08,rel=.3,hall=.35,nv=5)
def forty(s,t,e=1.,kind='band'):
    """the answer, always the same: four, two, home"""
    d=.19
    if kind=='band': s.mel('bell',t,d,'G6:1 E6:1 D6:5',.46*e,hall=.35); s.mel('pizz',t,d,'G4:1 E4:1 D4+D3+A4+F#4:4',.62*e,hall=.2); s.mel('marimba',t,d,'G5:1 E5:1 D5+A4+F#4:4',.52*e,room=.3); s.pad(t+2*d,.7,'D','str',4,62,81,.34*e,1,.03,.3,hall=.35); s.put(kick(.6*e),t+2*d,.8)
    if kind=='trio': s.mel('mbox',t,d,'G6:1 E6:1 D6:5',.50*e,hall=.3); s.mel('pizz',t,d,'G4:1 E4:1 D4+D3+F#4:4',.52*e,hall=.2); s.mel('clar',t,d,'G5:1 E5:1 D5:3',.30*e,leg=.9,nv=1,att=.01,rel=.1,hall=.25)
    if kind=='toy': s.mel('mbox',t,d,'G6:1 E6:1 D6:5',.56*e,hall=.25,room=.2)
    if kind=='space': s.mel('bell',t,.26,'G6:1 E6:1 D6:6',.40*e,space=.45); s.mel('glass',t,.26,'G5:1 E5:1 D5+A5+F#6:6',.40*e,space=.45); s.pad(t+.5,1.4,'Dadd9','str',5,57,86,.26*e,1,.3,.9,hall=.5,space=.2)
def ch_j(s):
    # falling up; a train with no engine
    b=.57375; t=744.30; P=[('D',4),('G/D',4),('D',2),('A/C#',2),('Bm7',4),('G',4),('D/F#',4),('Em7',4),('A7',4)]
    def tr(tt_,d,c,i,e=1.,full=True):
        w=0 if i<3 else 1 if i<5 else 2; s.drum(tt_,d,'x..xx..x' if w else 'x...x...',KK,b/2,.36*e,hall=.05); s.drum(tt_,d,'xoxoxoxo',SH,b/4,.17*e); s.drum(tt_,d,'....x...',RIM,b/2,.26*e,room=.3); s.bass(tt_,d,c,'ubass','R.R5R.85' if w else 'R..5R...',b/2,.50*e,2); s.arp(tt_,d,c,'marimba','0.21.2.1' if w else '..1...2.',b/2,62,80,.32*e,3,.1,room=.3,hall=.1); s.arp(tt_,d,c,'pluck','0213',b/4,66,83,.17*e,4,.4,hall=.15)
        if w: s.pad(tt_,d,c,'str',4,57,76,.16*e+.05*(w-1),None,.15,.3,hall=.35)
    s.chords(t,b,P,tr); W=dict(leg=.8,hall=.3,room=.1,nv=1,att=.04,rel=.12,breath=.5); s.mel('flute',t+2*b,b/2,'r:1 A4 D5 F#5 G5:2 D5:2 r:2 A5:1 F#5:1 D5:2 E5:2 F#5:4',.30,**W); s.mel('clar',t+16*b,b/2,'B4 D5 G5:2 F#5 E5 D5:2 A4 D5 F#5:2 E5 D5 A4:2',.30,leg=.8,hall=.25,nv=1,att=.02,rel=.08)
    s.mel('str',t+24*b,b,'E5:1 F#5:1 G5:2 A5:1.5 G5:.5 E5:1.6',.36,att=.06,rel=.2,hall=.35,nv=7); s.cut(762.45,.10,762.60); forty(s,762.68)
    # shorter
    b=.5633; t=762.66+2*b
    def tr2(tt_,d,c,i): s.drum(tt_,d,'xoxo',SH,b/4,.13); s.bass(tt_,d,c,'pizz','R..5R...',b/2,.46,2,hall=.12); s.arp(tt_,d,c,'marimba','..1...2.',b/2,62,79,.30,3,.1,room=.3); s.drum(tt_,d,'....x...',RIM,b/2,.20,room=.3)
    s.chords(t,b,[('G',3),('A7',3.6)],tr2); s.mel('reed',t,b/2,'B4 D5 G5:2 F#5 G5 C#5 E5 A5:2 G5 E5',.24,leg=.8,hall=.25,nv=3,det=12.,att=.03,rel=.08); s.cut(767.60,.08,767.70); forty(s,767.75,1.,'trio')
    # and shorter still
    b=.5475; t=767.73+2*b; s.mel('mbox',t,b/2,'B5 D6 G5 D6 A5 C#6 E6 G5 A5 C#6',.40,hall=.25,room=.2); s.mel('pizz',t,b,'G3 D4 A3 E4 A3',.32,hall=.15); s.cut(771.95,.08,772.08); forty(s,772.13,1.,'toy')
    # why: every bead has its own speed and they all land together
    s.pad(774.0,3.5,'Gmaj9','str',4,57,78,.22,1,.7,.5,hall=.45); s.arp(774.0,3.4,'Gmaj9','pluck','0213',.22,66,85,.16,4,hall=.25); s.pad(777.45,2.6,'A7sus','str',4,57,78,.24,1,.4,.2,hall=.45)
    def race(t0,t1,ins,notes,v): 
        for k_,(n_,q) in enumerate(notes): [s.n(ins,t0+(t1-t0)*i/n_,q+(0,2,4,7,9)[i%5]*(1 if i<n_ else 0),v*(.6+.4*i/n_),pan=-.7+1.4*k_/(len(notes)-1),hall=.3) for i in range(n_)]
    race(777.49,780.04,'glass',((3,69),(5,74),(7,78),(9,81)),.22); t=780.05; s.pad(t,1.2,'D','str',5,62,86,.32,1,.03,.5,hall=.45); s.n('bell',t,[81,86,90],.36,hall=.4)
    race(781.56,784.83,'marimba',((4,57),(6,62),(8,66),(10,69),(12,74)),.34); race(781.56,784.83,'pluck',((4,57),(6,62),(8,66),(10,69),(12,74)),.22); s.pad(781.3,3.5,'A7sus','str',4,57,78,.24,1,.5,.05,hall=.4,swell=[(0,.4),(1,1.)]); t=784.85; s.pad(t,.9,'D','str',5,62,86,.36,1,.02,.4,hall=.4); s.n('marimba',t,[50,57,62,66,69,74],.5,room=.3); s.n('bell',t,[86,90],.36,hall=.4); s.put(kick(.6),t,.7)
    # yours is quicker
    b=.52; t=785.95; s.chords(t,b,[('Bm7',4),('Gmaj7',4),('A7sus',2)],lambda t,d,c,i:(s.bass(t,d,c,'pizz','R...5...',b/2,.40,2,hall=.12),s.arp(t,d,c,'marimba','.1.2.1.2',b/2,62,79,.26,3,0,room=.3),s.drum(t,d,'x.o.',CLK,b/2,.20,room=.3),s.pad(t,d,c,'str',4,57,76,.16,None,.3,.4,hall=.4))); s.mel('clar',t+2*b,b/2,'F#4 B4 D5:2 r:2 B4 D5 G5:2 F#5 D5 E5:3',.28,leg=.75,hall=.25,nv=1,att=.02,rel=.08); s.cut(791.12,.08,791.3)
    # forget the tunnels: over the top
    s.pad(791.5,1.55,'A7sus','str',5,57,83,.36,1,.9,.05,hall=.4,swell=[(0,.2),(1,1.)]); b=.5333; t=793.04
    def sa(tt_,d,c,i): s.drum(tt_,d,'x..xx..x',KK,b/2,.42,hall=.05); s.drum(tt_,d,'xoxoxoxo',SH,b/4,.18); s.drum(tt_,d,'....x...',RIM,b/2,.32,room=.3); s.bass(tt_,d,c,'ubass','RR8RRR58',b/2,.54,2); s.arp(tt_,d,c,'pluck','01230213',b/4,62,85,.28,4,.4,hall=.2); s.pad(tt_,d,c,'str',5,57,83,.34,1,.08,.3,hall=.4); s.pad(tt_,d,c,'brass',3,50,66,.24,None,.1,.3,hall=.3)
    s.chords(t,b,[('D',4),('G',4),('Em7',2),('A',1.7)],sa); s.mel('str',t,b,'D5:1.5 E5:.5 F#5:1 A5:1 B5:1.5 A5:.5 G5:1 D5:1 E5:1 G5:1 C#6:1.6',.44,att=.05,rel=.2,hall=.4,nv=9); s.cut(799.22,.10,799.38); forty(s,799.46,1.1)
    # an orange
    b=.5440; t=801.35; P=[('D',2),('A7',2),('Bm7',4),('G',4),('A7',3.8)]
    def og(tt_,d,c,i): s.bass(tt_,d,c,'pizz','R...5...',b/2,.42,2,hall=.12); s.arp(tt_,d,c,'marimba','.1.2.1.2',b/2,64,81,.28,3,0,room=.3); i>1 and s.drum(tt_,d,'..x.',CLK,b/2,.22,room=.3); i>1 and s.arp(tt_,d,c,'mbox','0..2..1.',b/2,74,90,.22,3,0,hall=.2)
    s.chords(t,b,P,og); s.mel('clar',802.25,.115,'A5 G5 F#5 E5 D5 C#5 B4 A4 G4 F#4 E4 D4:3',.26,leg=.9,hall=.2,nv=1,att=.01,rel=.05); s.mel('flute',t+8*b,b/2,'B5 D6 G5:2 A5 B5 D6:2 E6 D6 C#6:2 A5:3',.26,**W)
    # out in empty space, a grain of sand
    s.pad(810.05,4.2,'Gmaj9','pad',4,55,78,.30,1,1.,.5,space=.5); s.pad(810.05,4.2,'Gmaj9','oo',3,62,78,.16,None,1.4,.5,space=.4); s.n('glass',810.6,'B6',.24,4.,space=.5); s.n('glass',811.7,'F#6',.22,4.,space=.5); s.n('mbox',812.83,'D7',.5,space=.45); forty(s,814.32,1.,'space')
    # a big world or a small one
    b=.7375; t=816.35; P=[('D',2),('G/D',1),('A7sus',1),('Bm7',1.2),('G',1.),('A7sus',.6),('D',1.)]
    s.chords(t,b,P,lambda t,d,c,i:(s.pad(t,d,c,'str',5,57,83,.34,1,.12,.5,hall=.45),s.arp(t,d,c,'piano','0123',b/4,57,76,.24,4,.2,hall=.3))); s.mel('str',t,b,'F#5:2 G5:1 E5:1 F#5:1.2',.38,att=.10,rel=.3,hall=.45,nv=7); s.mel('str',819.2,.34,'G5:1 E5:1 D5:3',.42,att=.05,rel=.5,hall=.45,nv=9); s.mel('bell',819.2,.34,'G6:1 E6:1 D6:4',.38,hall=.45); s.mel('piano',819.2,.34,'G4:1 E4:1 D4+D3+A3+F#4:5',.40,hall=.4)
def ch_k(s):
    # the blue again, the green
    b=.45; s.pad(821.3,.95,'Ab7sus','str',4,56,80,.26,None,.8,.08,hall=.35,swell=[(0,.1),(1,1.)])
    def ri(tt_,d,c,e,lo_): s.arp(tt_,d,c,'pluck','01230213',b/4,lo_,lo_+21,.28*e,4,.3,hall=.2); s.drum(tt_,d,'X..x..x.',TK(43),b/2,.30*e,hall=.22); s.bass(tt_,d,c,'ubass','R.RR',b/2,.44*e,2); s.pad(tt_,d,c,'str',5,lo_-4,lo_+22,.34*e,1,.08,.3,hall=.45)
    t=822.27; s.put(boom(40.,2.6,.6),t,.8,hall=.45); ri(t,2.68,'Dbmaj9',1.,61); s.mel('str',t,b,'Ab4:2 C5:1 Db5:2 F5:.9',.36,att=.07,rel=.2,hall=.4,nv=7); t=824.97; s.put(boom(44.,2.6,.65),t,.8,hall=.45); ri(t,2.1,'Emaj9',1.05,64); s.mel('str',t,b,'G#5:2 B5:2.6',.40,att=.07,rel=.3,hall=.4,nv=7); s.arp(t,1.3,'Emaj9','harp','01234567',.11,64,90,.32,4,hall=.4)
    # a strict banker
    b=.4637; t=827.12; P=[('Gm',4),('D7',4),('Gm/F',4),('A7',2),('D7',1.6)]
    def bk(tt_,d,c,i): s.bass(tt_,d,c,'pizz','R...5...',b/2,.48,2,hall=.12); s.arp(tt_,d,c,'pizz','..1...1.',b/2,58,72,.28,3,0,hall=.12); s.n('reed',tt_,low(c,2),.34,b*.7,att=.02,rel=.06,nv=2,hall=.15); s.drum(tt_,d,'x...',CLK,b/2,.24,room=.3)
    s.chords(t,b,P,bk); s.mel('reed',t,b/2,'G3:2 Bb3 A3 G3:2 D4:2 F#3:2 A3 G3 F#3:2 D3:2 G3:2 Bb3 D4 F4:2 Eb4 D4 C#4:2 A3:2 C4:2 F#3:1.4',.40,leg=.7,hall=.2,nv=2,det=5.,att=.02,rel=.06,bright=.8)
    # only a place in the sea
    s.pad(834.5,2.6,'Bm9','str',5,64,88,.22,1,.8,.8,hall=.5,space=.2); s.pad(837.0,2.6,'Gmaj9','str',5,64,88,.22,1,.7,.4,hall=.5,space=.2); s.mel('glass',834.9,.6,'F#6:2 D6:1 E6:2 B5:2 A5:1',.26,space=.4); s.mel('piano',834.9,.6,'F#5:2 D5:1 E5:2 B4:2 A4:1',.26,hall=.45)
    # black water
    t=840.55; s.put(boom(34.,4.,.7,2),t,.9,space=.35); s.pad(t,3.9,'Em','pad',4,40,59,.50,1,.6,1.2,hall=.3,space=.4); s.pad(t,3.9,'Em','oo',3,52,67,.20,None,1.2,1.,space=.4); s.arp(t,3.6,'Em9','pluck','0..2.1..',.18,64,79,.18,4,space=.3,br=.5)
    # you are not the first
    s.pad(844.5,2.9,'Cmaj7','pad',4,43,64,.44,1,.8,1.,space=.35,hall=.2); s.pad(847.3,3.1,'Am9','pad',4,43,64,.44,1,.6,.8,space=.35,hall=.2); s.pad(850.3,2.4,'Cmaj9','str',4,52,74,.24,1,.6,.6,hall=.5); s.mel('clar',845.4,.62,'B4:1 E5:2 D5:1 B4:2 r:.5 C5:1 B4:1 A4:2.2',.24,leg=.96,hall=.45,space=.2,nv=1,att=.08,rel=.25); s.mel('piano',850.9,.62,'G4:1 B4:1 D5:1.6',.30,hall=.45)
    s.trem(852.3,2.4,'A7sus',4,57,76,.24,13.,(.15,1.),1); s.drum(852.3,2.3,'x...x...x.x.x.xx',TK(39),.144,.30,cres=(.3,1.),hall=.3)
def ch_l(s):
    # up
    b=.39; t=854.6; s.trem(t,3.0,'A7sus',5,57,86,.40,15.,(.5,1.4),1); s.arp(t,3.0,'A7sus','pluck','0123456789',b/4,57,83,.30,4,.2,hall=.2,cres=(.6,1.4)); s.drum(t,3.0,'X.xxX.xxX.xxXxxx',TK(41),b/2,.42,hall=.25,cres=(.7,1.4)); s.pad(t,3.0,'A','brass',4,45,66,.54,1,2.8,.03,hall=.35,swell=[(0,.15),(1,1.)]); s.bass(t,3.0,'A7sus','ubass','RRRR',b/2,.46,2); s.cut(857.58,.03,857.70)
    # out of the ice: eight bars that slow down exactly as you do
    t=857.73; s.put(boom(36.,4.4,1.,2),t,1.2,hall=.6); s.put(boom(52.,2.4,.8,1),t,.7,hall=.4); s.put(clang(294.,.5,3.4,2),t,.5,hall=.4)
    BL=[2.35,2.50,2.65,2.85,3.05,3.25,3.50,3.86]; C_=['D','Em7','F#m7','Gmaj7','A','Bm7','Cadd9','A7sus']; M_=['D4:2 F#4:1','G4:2 A4:1','C#5:2 A4:1','D5:3','E5:2 C#5:1','F#5:2 D5:1','G5:2 E5:1','A5:2.9']; e_=[1.,1.,.92,.70,.62,.58,.46,.32]
    for i,(d,c,m,e) in enumerate(zip(BL,C_,M_,e_)):
        bb=d/3; s.pad(t,d,c,'str',6,57,86,.52*e,1,.08 if i==0 else .25,.6,hall=.5); s.mel('str',t,bb,m,.62*e+.06,oct=1 if i<3 else 0,att=.08,rel=.4,hall=.5,nv=9); s.mel('str',t,bb,m,.50*e,oct=0 if i<3 else -1,att=.08,rel=.4,hall=.45,nv=7)
        if i<6: s.pad(t,d,c,'ah',5,60,81,.46*e,None,.12 if i==0 else .3,.6,hall=.55); s.arp(t,d,c,'harp','01234321',bb/2,62,86,.34*e,4,.2,hall=.35)
        if i<3: s.mel('brass',t,bb,m,.58*e,att=.06,rel=.3,hall=.4,nv=6); s.pad(t,d,c,'brass',4,50,69,.44*e,1,.08,.4,hall=.4); s.drum(t,d,'X..x.x',TK(41),bb/2,.44*e,hall=.3); s.put(boom(44.,2.2,.6,i),t,.7*e,hall=.4)
        if 3<=i<6: s.drum(t,d,'x.....',TK(40),bb/2,.30*e,hall=.35)
        if i>=6: s.arp(t,d,c,'glass','0213',bb/2,74,93,.16,4,space=.35); s.arp(t,d,c,'piano','0123',bb/2,57,76,.20*(1.2-.35*(i-6)),4,hall=.35,space=.15)
        t+=d
    # thirty-eight, eleven
    t=881.78; s.cut(881.60,.25,881.74); s.mel('bell',t,.42,'F#6:1 D7:1 D6:1 D6:3',.34,space=.5); s.mel('piano',t,.42,'F#5:1 D6:1 D5:1 D5:4',.36,space=.45,hall=.2); s.pad(882.6,3.6,'Dadd9','pad',3,57,74,.20,None,1.4,1.6,space=.5)
    # standing still on top of the world
    s.n('glass',886.6,'D6',.24,6.,space=.6); s.n('piano',888.0,'A5',.18,3.,space=.5); s.pad(889.2,2.5,'Gmaj9','str',5,59,86,.20,1,1.2,1.2,hall=.55,space=.25); s.pad(891.5,2.6,'Dadd9','str',5,57,86,.20,1,1.,1.4,hall=.55,space=.25); s.mel('piano',889.4,1.05,'B5:1 A5:1 F#5:2.4',.24,space=.45,hall=.2)
    # the star, and a green light
    s.arp(894.3,3.0,'Bm9','glass','0123456',.215,74,96,.15,4,space=.45); s.pad(893.9,3.3,'Bm9','str',4,66,86,.15,None,1.2,1.,hall=.5,space=.25); t=897.35; s.pad(t,2.7,'Emaj9','ah',4,59,78,.24,None,1.2,.9,hall=.5,space=.35); s.pad(t,2.7,'Emaj9','str',5,56,83,.22,1,1.2,.8,hall=.5,space=.2); s.n('glass',t+.4,'B6',.24,4.,space=.45)
    s.mel('piano',900.05,.5,'D5:1 A5:2',.34,hall=.45,space=.2); s.mel('glass',900.05,.5,'D6:1 A6:2',.26,space=.4); s.pad(900.0,1.6,'Dadd9','str',4,57,78,.22,1,.4,.4,hall=.5)
    b=9.1/12; magnet(s,901.58,b,1.,True); v=[74,78,81,86,83,88,85,90,86,93,90,88,95,93,98]; [s.n('harp',907.32+i*.166,q,.26,hall=.4,space=.15) for i,q in enumerate(v)]
    # and then, of course, you fall
    s.cut(910.72,.18,911.45); t=911.55; s.put(boom(40.,2.8,.7),t,.9,hall=.45); s.mel('str',t,.21,'A5 F#5 E5 D5 B4 A4 F#4 D4:2.4',.38,att=.03,rel=.2,hall=.4,nv=7); s.arp(t,1.6,'Bm7','harp','76543210',.10,62,90,.32,4,hall=.35); s.pad(911.6,2.2,'Bm7','str',4,50,71,.26,1,.2,.5,hall=.4)
    # summer, winter, summer, winter
    X=[913.95,917.90,919.65,920.34,920.86,921.46,921.94,922.50,923.04,923.58,924.12]
    for i,t in enumerate(X[:-1]):
        c='D' if i%2 else 'Bm'; d=X[i+1]-t; e=1. if i<3 else .85-.05*i; s.pad(t,d,c,'str',4,57,78,.24*e,1,min(.3,d*.4),.4,hall=.45); s.n('bell',t,(81,86) if i%2 else (71,78),.32*e,hall=.4); s.n('pizz',t,low(c,2),.42*e,hall=.2)
        if d>1: s.arp(t,d,c,'piano','0123214',d/round(d/.30),59,78,.26,4,.2,hall=.35)
        else: s.n('piano',t,voice(c,3,60,78),.28*e,d,hall=.35)
    s.mel('mbox',914.0,.62,'D6:2 A5:1 B5:2 F#5:1',.36,hall=.35); s.pad(924.1,.8,'D5','str',2,62,74,.10,None,.2,.6,hall=.5)
    # nobody is ever going to dig this hole
    b=.80; P=[('Bm7',3),('G',2),('Em7',2),('F#7',2.),('G',2.9)]
    s.chords(924.75,b,P,lambda t,d,c,i:(s.n('piano',t,low(c,2),.28,d,hall=.35),s.pad(t,d,c,'str',4,54,71,.18,1,.6,.8,hall=.45))); s.mel('piano',924.75,b,'F#5:2 D5:1 B4:2 G4:1 B4:1 A#4:2 B4:1 D5:1.6',.32,hall=.45)
    # but the rest of it is true
    s.pad(934.2,2.0,'A7sus','str',5,57,81,.28,1,.5,.1,hall=.45,swell=[(0,.4),(1,1.)]); s.mel('piano',934.5,.42,'D5 E5 F#5 A5:1.6',.34,hall=.45); s.drum(935.2,1.0,'xxxx',TK(40),.125,.26,cres=(.3,1.),hall=.3)
    for i,(t,d,c,e) in enumerate(((936.27,.80,'Emaj9',.9),(937.09,.56,'Dbmaj9',.95),(937.67,1.12,'Dm',1.05))): s.put(boom(44.-i*3,2.2,.7,i),t,.85*e,hall=.4); s.put(taiko(40,.8,i),t,.8*e,hall=.3); s.pad(t,d,c,'str',6,57,86,.50*e,1,.03,.12,hall=.4); s.pad(t,d,c,'brass',4,50,71,(.34 if i<2 else .6)*e,1,.03,.12,hall=.35); s.pad(t,d,c,'ah',4,61,80,.40*e,None,.05,.12,hall=.45); s.arp(t,d,c,'pluck','0123',.07,62,86,.30*e,4,hall=.2)
    t=938.83; s.put(boom(38.,3.,.75),t,.9,hall=.5)
    for sg_ in (-1,1): [s.n('str',t,62+sg_*o,.46,1.65,att=.06,rel=.15,nv=7,pan=sg_*.3,hall=.45,space=.15) for o in (0,7,14,21)]
    s.mel('bell',t,.22,'D6 E6 A6 B6 E7:3',.32,hall=.4,space=.2); t=940.60; s.put(boom(40.,4.,.9,1),t,1.05,hall=.5); s.pad(t,2.35,'D/F#','str',6,57,90,.56,1,.06,.5,hall=.5); s.pad(t,2.35,'D/F#','brass',4,50,69,.46,1,.10,.5,hall=.4); s.pad(t,2.35,'D/F#','ah',5,62,86,.46,None,.10,.6,hall=.55); s.arp(t,2.2,'D','harp','01234567',.12,62,90,.36,4,hall=.4); s.mel('str',t,.60,'F#5:1 A5:1 D6:1.8',.56,att=.06,rel=.4,hall=.45,nv=9)
    t=942.95; s.pad(t,1.9,'Gadd9','str',5,57,83,.26,1,.3,1.6,hall=.55,space=.2); s.n('piano',t,['G3','D4','B4'],.30,2.6,hall=.45)
def ch_m(s):
    # the same tune, and it stops where the digging starts
    b=.61; t=945.05; s.mel('mbox',t,b,'A5:2 F#5:1 E5:2 D5:1 B4:2 D5:1 A4:3 B5:2 A5:1 F#5:2 E5:1',.60,hall=.32,room=.2)
    P=[('D',3),('D/C#',3),('Bm7',3),('D/A',3),('G',3),('D/F#',3)]
    def ac(tt_,d,c,i): v=voice(c,3,57,72,s.prev); s.prev=v; s.n('piano',tt_,low(c,2),.26,d*.95,hall=.25); [s.n('piano',tt_+q*b,v[1:] if q==1 else v[:2],.20,b*1.3,hall=.25) for q in (1,2)]; i>1 and s.pad(tt_,d+.1,c,'str',3,57,72,.09+.02*i,None,.8,.9,hall=.4)
    s.chords(t,b,P,ac)
def ch_n(s):
    T0=959.25; b=B96; bar=4*b
    # down through everything
    t=T0+.80; s.trem(t,2.9,'A7',4,57,81,.34,15.,(.15,1.4)); s.pad(t,2.9,'A7sus','brass',4,45,64,.52,1,2.6,.04,hall=.35,swell=[(0,.05),(1,1.)]); s.arp(t,2.9,'A7','pluck','0123456789',.0725,57,85,.28,4,.1,hall=.2,cres=(.3,1.4)); s.drum(t+.4,2.5,'x...x...x...x...x.x.x.x.xxxxxxxxxxxxxxxx',TK(41),.0625,.42,cres=(.3,1.3),hall=.25); s.cut(T0+3.66,.03,T0+3.73)
    # out the other side: the falling tune and the rising tune together
    t=T0+3.75; P=[('D',4),('G',2),('A',2),('Bm7',4),('G',2),('A7sus',2),('D/F#',4),('G',2),('E7',2),('Em7',2),('A7',2),('G',2),('A7',2)]
    s.put(boom(40.,3.6,1.,2),t,1.05,hall=.45); s.n('bell',t,[86,90,93],.42,hall=.4)
    def bd(tt_,d,c,i): u=(tt_-t)/bar; e=.86+.02*u; s.drum(tt_,d,'x..x..x.x.x...x.' if d>3*b else 'x..x..x.',KK,b/4,.52*e,hall=.05); s.drum(tt_,d,'xoxoXoxo',SH,b/4,.20*e); s.bass(tt_,d,c,'ubass','R..RR.58',b/2,.58*e,2); s.arp(tt_,d,c,'marimba','0.21.2.1',b/2,62,81,.36*e,3,.1,room=.3,hall=.1); s.arp(tt_,d,c,'pluck','0213',b/4,66,85,.22*e,4,.4,hall=.15); s.pad(tt_,d,c,'str',5,57,81,.32*e,1,.05,.2,hall=.38); s.pad(tt_,d,c,'brass',3,50,66,.24*e,None,.05,.2,hall=.3)
    s.chords(t,b,P,bd)
    for k_ in range(8): s.drum(t+k_*bar,bar,'....X.......X..o',lambda v,i:tick(1250.,v,.07,i%4,.8)+tick(1900.,v*.7,.07,i%3,.4),b/4,.62,room=.35,hall=.1)
    UP='D5:1.5 F#5:.5 G5:1 A5:1 | B5:1 A5:.5 G5:.5 E5:1 C#5:1 | D5:1.5 F#5:.5 G5:1 A5:1 | B5:1.5 D6:.5 C#6:2'.replace('|','').split(); UP=' '.join(UP)
    DN='A5:1.5 F#5:.5 E5:1 D5:1 | B5:1.5 G5:.5 G#5:1 E5:1 | G5:1 E5:1 A5:.5 G5:.5 E5:1 | D5:.5 E5:.5 G5:1 E5:1 C#5:1'.replace('|',''); DN=' '.join(DN.split())
    W=dict(leg=.82,hall=.28,room=.1,nv=1,att=.03,rel=.1,breath=.5)
    s.mel('flute',t,b,UP,.42,oct=1 if False else 0,**W); s.mel('str',t,b,UP,.42,att=.05,rel=.2,hall=.38,nv=7); s.mel('str',t+4*bar,b,DN,.50,att=.05,rel=.2,hall=.38,nv=9); s.mel('flute',t+4*bar,b,DN,.40,oct=0,**W); s.mel('clar',t+4*bar,b,'D4:1.5 F#4:.5 G4:1 A4:1 B4:1.5 D5:.5 B4:1 G#4:1 G4:1 B4:1 C#5:1 A4:1 B4:1 D5:1 C#5:1 A4:1',.34,leg=.85,hall=.25,nv=1,att=.02,rel=.08)
    for q,(k_,n_) in enumerate(((0,'D6'),(1,'E6'),(2,'F#6'),(3,'A6'),(4,'D7'))): s.n('mbox',T0+7.5+.15625*k_,n_,.72,g=1.2,hall=.3); s.n('marimba',T0+7.5+.15625*k_,nn(n_)-12,.55,room=.3) # five letters fall into place
    for tt_,n_ in ((8.125,'A6'),(8.4375,'B6'),(8.75,'D7'),(9.375,'F#6')): s.n('bell',T0+tt_,n_,.40,hall=.35)
    for k_ in (5.,10.,15.,20.): u=T0+k_; s.n('harp',u,[62,66,69,74,78,81,86],.40,roll=.035,hall=.3) # each time the explorer flies out of the hole
    s.drum(t+3*bar+2*b,2*b,'x.xxx.xx',TK(47),b/4,.36,hall=.25,cres=(.6,1.2)); s.drum(t+7*bar+2*b,2*b,'x.xxxxxx',TK(47),b/4,.42,hall=.25,cres=(.6,1.3))
    # home
    t=t+8*bar; s.put(boom(42.,3.4,.9,1),t,1.,hall=.45); s.put(kick(.9),t,.8); s.pad(t,1.3,'D','str',6,57,90,.52,1,.02,1.1,hall=.5); s.pad(t,.9,'D','brass',4,50,72,.46,1,.02,.6,hall=.4); s.n('bell',t,[86,90,93],.45,hall=.45); s.n('marimba',t,[50,57,62,66,69,74],.5,room=.3); s.mel('mbox',t+.31,.3125,'G6:1 E6:1 D7:4',.55,hall=.4); s.n('pizz',t+1.25,[38,50],.5,hall=.25)
CH={k:v for k,v in list(globals().items()) if k.startswith('ch_')}
def chapters(): return {c['id']:(c['start'],c['end']) for c in json.load(open(S_+'/timeline.json'))['chapters']}
def render(c):
    t=time.time(); a,b=chapters()[c]; s=Score(a,b,c); globals()['ch_'+c](s); x=s.out(); os.makedirs(S_+'/mus',exist_ok=True); np.save(f'{S_}/mus/{c}.npy',x); print(c,'music',round(time.time()-t,1),'s  peak',round(float(np.abs(x).max()),2),' ',round(lufs(x),1),'LUFS',flush=True)
if __name__=='__main__': [render(c) for c in sys.argv[1:]]
