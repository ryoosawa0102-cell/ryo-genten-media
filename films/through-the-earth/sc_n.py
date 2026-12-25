"""NOLCA: out of the other end, into a garden of raked sand where the Earth itself comes up like the sun."""
from host import *
from film import shot
from sc_h import Section
from sc_g import Lines
from looks import lens
T_OUT=3.75 # seconds into the chapter at which we leave the hole; the music starts there, 96 to the minute
HOLE=V3(1.02,0,.34); RH=.43
@shot('n1','@n',0.)
def n1(k):
    """the way we have come, once more, in two and a half seconds"""
    sc=k.scene(); m=sc.mat; lens(sc,shutter=.55,mbN=20); L=240.; HIT=.43; t0=.80; t1=T_OUT; U=.93; R=1.
    q=dict(sand=m(SAND,'#d8b078','#b98a54','#7d5530',scale=6,bump=.5,rough=.95),crust=m(CLAY,'#7a4e30',scale=3,bump=.2,p=(.4,)),oliv=m(GRAIN,'#7fbf38','#3c8a26','#d6f27a',scale=3.2,bump=.05,rough=.35,spec=.6,p=(.5,.0),emit=.35),ring=m(GRAIN,'#2f72f0','#123fb4','#8cc6ff',scale=3.6,bump=.05,rough=.3,spec=.7,p=(.5,.0),emit=.50),brid=m(GRAIN,'#8a4a22','#5a2a14','#c0703a',scale=1.7,bump=.08,rough=.45,spec=.4,p=(.45,.25),ecol='#ff6a1a',emit=.25),outer=m(MOLTEN,scale=.55,bump=.05,rough=.4,spec=.3,p=(.60,.35),emit=.9),inner=m(CRYSTAL,'#fff0d2','#ffd9a0',scale=1.6,rough=.3,spec=.6,p=(.4,.6),ecol='#ffd9a0',emit=1.1))
    b=[('sand',0,.8),('crust',.8,1.8),('oliv',1.8,8.5),('ring',8.5,13),('brid',13,55),('outer',55,97),('inner',97,143),('outer',143,185),('brid',185,227),('ring',227,231.5),('oliv',231.5,238.2),('crust',238.2,239.2),('sand',239.2,240)]
    for i,(n,a,c) in enumerate(b):
        ny=max(2,int((c-a)/.25)); y=np.linspace(a,c,ny+1); th=np.linspace(0,TAU,97)[:-1]; TH,Y=np.meshgrid(th,y); rr=R*(1+.10*(geo.fbm(np.stack([np.cos(TH)*1.6,Y*.8,np.sin(TH)*1.6],-1),3,4)*(0. if n in('outer','inner') else 1.)))
        g=G(np.stack([rr*np.cos(TH),Y,rr*np.sin(TH)],-1).reshape(-1,3),geo.grid(96,ny+1,True)); g=smooth(g); V=g['V']; fl=(g['N'][:,0]*V[:,0]+g['N'][:,2]*V[:,2]).mean()>0; g=dict(g,F=g['F'][:,::-1],N=-g['N']) if fl else g; sc.inst(sc.mesh(g),mat=q[n])
    w=lambda t:clamp((t-t0)/(t1-t0)); y=lambda t:L*(1-np.cos(np.pi*U*w(t)))/(1-np.cos(np.pi*U)); st=stars(700,5,ymin=.05,k=1.1); r=np.random.default_rng(3); n=5200; P0_=np.c_[r.uniform(.15,.93,n),r.uniform(0,TAU,n),np.sort(r.uniform(0,L,n))]; P=np.c_[P0_[:,0]*np.cos(P0_[:,1]),P0_[:,2],P0_[:,0]*np.sin(P0_[:,1])]; pc=np.array([srgb({'sand':'#ffe0b0','crust':'#ffd0a0','oliv':'#c8ff80','ring':'#80c0ff','brid':'#ff9a50','outer':'#ffd080','inner':'#fff4e0'}[next(a[0] for a in b if a[1]<=v<=a[2])]) for v in P0_[:,2]]); sc.env('#060d18','#12303c','#12303c',power=.5); ex=mix('#1c4a58','#1c4a58',0)
    lid=sc.inst(sc.mesh(geo.lathe([(1.2,L+.02),(0,L)],40,80)),mat=m(CLAY,'#000000'))
    def f(t):
        c=y(t); s=c/L; hits=np.exp(-max(0,t-HIT)*7.); sh=shake(t,HIT,.05,.5)+shake(t,t0,.02,2.6,9); p=V3(.12*np.sin(t*2.2),c+.02,.10*np.cos(t*1.7))*(1,1,1)+sh*(1,0,1); sc.look(p,p+(.05*np.sin(t*3.1),1,.05*np.cos(t*2.6)),lerp(46,86,seg(t,t0,t0+1.3)-.6*seg(t,t1-.7,t1)),up=(0,0,1),roll=.55*(t-t0) if t>t0 else 0)
        a=.45*np.exp(-max(0,t-HIT)*3.)+ez((t-t0)/.35); i=next(j for j in range(len(b)) if b[j][1]<=c<=b[j][2]+1e-6); cl={'sand':'#ffd8a8','crust':'#ffc890','oliv':'#d0ff90','ring':'#90c4ff','brid':'#ff9a58','outer':'#ffc070','inner':'#fff0d8'}[b[i][0]]
        sc.light(0,'point',pos=p+(0,2.4,0),col=cl,power=5.*a,rad=.1,shadow=0); sc.light(1,'point',pos=p+(0,9.,0),col=cl,power=22.*a,rad=.1,shadow=0); sc.amb(cl,.16*a); sc.fog(mix(cl,'#1c4a58',seg(s,.86,1.)),.030,k=.55*a+.02); sc.show(lid,False)
        sc.parts=allparts(particles(P,P,.0045+.004*r.random(1),pc*1.5*a,.9,True),starparts(st,p),particles(V3(0,L,0)[None],None,-(2.2+2.6*ez(t/.9)),srgb('#ffe9c8')[None]*(1.2+3*hits)*(1-seg(t,1.7,2.2)),1.,True)); sc.grade(expo=1.05,fade=float(t<HIT-.02),fadecol=(0,0,0),sat=1.15)
    return sc,f
# ---------- the garden ----------
STONES=[('oliv',2.62,-1.55,.34),('ring',3.75,-3.6,.40),('brid',1.55,-5.2,.42),('iron',-2.9,-2.6,.40),('inner',-1.35,-6.4,.36),('oliv',-5.2,-5.5,.5),('ring',6.6,-7.5,.5),('brid',-3.0,2.6,.3),('iron',3.3,1.9,.26)]
PAD=V3(0,0,0); RP=.46
def garden():
    """raked sand: rings round the hole, smaller rings round every stone and round the place where the host stands"""
    p0=.135; r=[RH]; 
    while r[-1]<90: x=r[-1]; r.append(x+(p0/11 if x<6 else p0/11*(1+((x-6)/4.2)**1.25)))
    r=np.array(r); na=1100; a=np.arange(na)*TAU/na; Rr,A=np.meshgrid(r,a,indexing='ij'); X=HOLE[0]+Rr*np.cos(A); Z=HOLE[2]+Rr*np.sin(A)
    per=lambda x:np.where(x<6,p0,p0*(1+(np.maximum(x-6,0)/4.2)**1.25)); u=np.linspace(0,90,40000); ph=np.r_[0,np.cumsum((u[1:]-u[:-1])/per(u[1:]))]; f=np.interp(Rr-RH,u,ph); amp=.0135*per(Rr)/p0; amp=np.minimum(amp,.075); own=np.zeros(X.shape,int)
    for i,(x,z,rs,w) in enumerate([(PAD[0],PAD[2],RP,3)]+[(s[1],s[2],s[3]*1.02,5 if s[3]>.3 else 4) for s in STONES]):
        d=np.hypot(X-x,Z-z)-rs; P1=p0*(1. if rs<.45 else 1.1); k=(d<w*P1)&(np.hypot(X-HOLE[0],Z-HOLE[2])>RH+.05); f=np.where(k,d/P1,f); amp=np.where(k,.0135,amp); own=np.where(k,i+1,own); amp=np.where(k&(d<0),0,amp)
    c=.5+.5*np.cos(TAU*f); h=amp*(c**1.5*2-1)*(1+.25*(geo.noise(np.stack([X*2.2,0*X,Z*2.2],-1),2)-.5)); P=np.stack([X,0*X,Z],-1); h+=.05*(geo.fbm(P*.16,2,3))*clamp((Rr-3)/5)+.0025*(geo.fbm(P*9,2,8))*(1-ez((Rr-4)/5)); h-=.03*np.exp(-((Rr-RH)/.035)**2); V=np.stack([X,h,Z],-1).reshape(-1,3); F=geo.grid(na,len(r),True); g=smooth(G(V,F))
    if g['N'][:,1].mean()<0: g=dict(g,F=g['F'][:,::-1],N=-g['N'])
    return dict(V=g['V'].astype('f4'),F=g['F'].astype('i4'),N=g['N'].astype('f4'))
FOV=34.; CPOS=V3(.05,1.12,4.95); CAT=V3(.05,1.085,0.)
def camera(sc,p,a,fov,up,**kw):
    """look() that also returns the camera's own frame, for things that hang in front of the lens"""
    sc.look(p,a,fov,up=up,**kw); f=nrm(np.asarray(a,float)-p); r=nrm(np.cross(f,up)); u=np.cross(r,f); M=np.eye(4); M[:3,0]=r; M[:3,1]=u; M[:3,2]=-f; M[:3,3]=p; return M
def px(x,y,d=3.): f=540/np.tan(np.radians(FOV/2)); return V3((x-960)/f*d,(540-y)/f*d,-d)
def pw(w,d=3.): return w/(540/np.tan(np.radians(FOV/2)))*d
class Card:
    """everything that belongs to the end screen, laid out in 1920x1080 pixels and hung in front of the camera"""
    def __init__(s,sc,jp='BIZUDGothic-Bold.ttf'):
        m=sc.mat; s.sc=sc; cream=m(CLAY,'#efe2c4',scale=9,bump=.03,rough=.7,spec=.2,p=(.05,),ecol='#efe2c4',emit=.10); ink=m(CLAY,'#1d2a30',rough=.7,ecol='#1d2a30',emit=.05); red=m(CLAY,'#b41a0c',scale=9,bump=.02,rough=.5,spec=.25,p=(.05,),ecol='#c0200e',emit=.12); win=m(CLAY,'#050b10',rough=.8,spec=.05,ecol='#0b1922',emit=.30); faint=m(CLAY,'#16323f',rough=.7,ecol='#1c4252',emit=.30); s.gold=m(CLAY,'#ffc24a',ecol='#ffb52e',emit=1.6); D=3.; u=pw(1.,D); s.u=u; s.it={}
        def rr(w,h,r,n=10): a=np.linspace(0,np.pi/2,n); q=np.c_[np.cos(a),np.sin(a)]*r; w,h=w/2-r,h/2-r; return np.r_[q+(w,h),np.c_[-q[::-1,0],q[::-1,1]]+(-w,h),-q+(-w,-h),np.c_[q[::-1,0],-q[::-1,1]]+(w,-h)]
        def put(grp,g,x,y,z=0.,mat=cream): i=sc.inst(sc.mesh(xf(g,T(*(px(x,y,D)*(1,1,0)))@T(0,0,z*u)@Sc(u))),mat=mat); s.it.setdefault(grp,[]).append((i,T(0,0,-D))); return i
        def word(grp,t,x,y,cap,mat,z=0.,align='l',font='Jost.ttf',w=600,track=.0,cap0=.70): put(grp,geo.text(t,cap/cap0,2.2,.0,font,w,track,align),x,y+cap/2,z,mat)
        # the board on its two strings
        put('board',geo.extrude([rr(532,643,14)],16,2.),346,378.5,-9); 
        for y,t,n in ((82,'NEXT VIDEO','01'),(393,'RECOMMENDED','02')): word('board',t,98,y,13,ink,.4,track=.16,w=700); word('board',n,598,y,13,red,.4,'r',track=.10,w=700)
        for y in (236,545): put('board',geo.extrude([rr(498,278,3)],3,.5),347,y,-.2,win)
        for y in (236,545): put('board',xf(geo.torus(92,1.5,120,8),Rx(np.pi/2)),347,y,1.6,faint); [put('board',xf(geo.torus(92*q,.8,100,6),Rx(np.pi/2)),347,y,1.6,faint) for q in (.546,.192)]
        put('board',geo.box(1.6,210,1.6,.2),347,236,1.6,faint); s.dots=[sc.inst(sc.mesh(xf(geo.sphere(5.2,16),Sc(u))),mat=s.gold) for _ in range(2)]
        for x in (150,546): put('board',geo.cyl(1.3,900,8,.1),x,57-450,-8,cream)
        # the round badge: the planet and the way through it
        put('icon',geo.lathe([(0,7),(80,7),(89,5),(90,0),(89,-4),(0,-4)],96,40),180,850,0,cream); s.it['icon'][-1]=(s.it['icon'][-1][0],T(0,0,-D))
        for r_,c,z in ((78,'#101c26',7.5),(62,'#6a4630',9),(60.5,'#6fae3a',10),(55,'#2f6ae0',11),(51,'#a5552a',12),(33,'#f09a2a',13),(12.5,'#fff2d8',14)): put('icon',geo.lathe([(0,z),(r_-.6,z),(r_,z-.6),(r_,z-2)],96,40),180,850,0,m(CLAY,c,scale=9,bump=.02,rough=.6,spec=.2,p=(.08,),ecol=c,emit=.10 if r_>40 else .5))
        fl=Rx(np.pi/2)
        for i,(j,M) in enumerate(s.it['icon']): v=sc.meshv; # lathes stand on their axis: turn them to face us
        s.flat=fl
        s.slot=put('icon',geo.box(5,128,2,.5),180,850,15,m(CLAY,'#101c26',rough=.8)); s.bead=sc.inst(sc.mesh(xf(geo.sphere(5.6,18),Sc(u))),mat=red)
        # the two pills
        put('sub',geo.extrude([rr(322,80,40)],14,2.5),454,845,-7,red); put('sub',geo.extrude([rr(56,40,10)],4,1.),341,846,3,cream); put('sub',geo.extrude([np.array([(-7,-10),(12,0),(-7,10)],float)],3,.4),341,846,6,red); word('sub','チャンネル登録',384,846,22.4,cream,2.,font=jp,w=700,cap0=.78)
        put('like',geo.extrude([rr(197,63,31)],12,2.5),391.5,928.5,-6,cream); hand=[(-15,-13),(-7,-13),(-7,3),(-15,3)]; th=[(-4,-12),(9,-13),(13,-9),(13.5,-5),(15,-2),(14.5,2),(12,4.5),(3.5,5),(5,12),(3.5,16),(0,16),(-1,10),(-4,3.5)]; put('like',geo.extrude([np.array(hand,float)],3,.4),334,929,3,ink); put('like',geo.extrude([np.array(th,float)],3,.4),334,929,3,ink); word('like','高評価',367,929,22.4,ink,2.,font=jp,w=700,cap0=.78)
        # the name
        word('ty','THANK YOU FOR WATCHING',1829,113,15.5,cream,0,'r',track=.245,w=600); put('ty',geo.box(60,2.4,2,.2),1798,134,0,red); s.name=[]
        f=1/.70*79; X=1338.
        W=[]; 
        for c in 'NOLCA': g=geo.text(c,f,9,.008,'Jost.ttf',600,0,'l'); lo,hi=g['V'][:,0].min(),g['V'][:,0].max(); W.append((g,lo,hi))
        gap=(1830-1338-sum(b-a for _,a,b in W))/4
        for i,(g,lo,hi) in enumerate(W): gg=dict(g,V=(g['V']-((lo+hi)/2,39.5,0))*u); s.name.append((sc.inst(sc.mesh(gg),mat=cream),X+(hi-lo)/2)); X+=hi-lo+gap
    def step(s,C,t,drop,pop,letters):
        """drop: 0 above the frame, 1 in place (may overshoot); pop: dict of scales; letters(i): height offset in pixels, or None"""
        sc=s.sc; u=s.u; D=3.
        for g,L in s.it.items():
            if g=='board': top=T(*(px(346,-40,D)*(1,1,0))); dy,ro=drop; M=C@T(0,dy*u,0)@top@Rz(ro)@np.linalg.inv(top)
            else: c={'icon':(180,850),'sub':(454,845),'like':(391.5,928.5),'ty':(1600,113)}[g]; o=T(*(px(*c,D)*(1,1,0))); M=C@o@Sc(max(1e-4,pop.get(g,1.)))@np.linalg.inv(o)
            for i,Q in L:
                if g=='icon' and i!=s.slot: o=T(*(px(180,850,D)*(1,1,0))); sc.set(i,M@Q@o@s.flat@np.linalg.inv(o))
                else: sc.set(i,M@Q)
                sc.show(i,(drop[0]<1200 if g=='board' else pop.get(g,1.)>2e-3))
            if g=='board':
                a=t*TAU/5.; on=drop[0]<1200
                for i,(x,y) in enumerate(((347+92*0,236-92*np.cos(a)),(347+92*np.sin(a),545-92*np.cos(a)))): sc.set(s.dots[i],M@T(*(px(x,y,D)*(1,1,0)))@T(0,0,2.5*u-D)); sc.show(s.dots[i],on)
            if g=='icon': sc.set(s.bead,M@T(*(px(180,850-60*np.cos(t*TAU/5.),D)*(1,1,0)))@T(0,0,18*u-D)); sc.show(s.bead,pop.get(g,1.)>2e-3)
        for i,(j,x) in enumerate(s.name):
            y=letters(i); sc.show(j,y is not None)
            if y is not None: sc.set(j,C@T(*px(x,194.5-y,D)))
OUTS=[5.,10.,15.,20.]; AIRT=2.5
def leap(t):
    """height of the explorer's feet above the sand, and the turn of the body, for a leap that starts at t=0"""
    p=t/AIRT; return -1.05+1.62*4*p*(1-p),np.pi*ez((p-.36)/.36)
@shot('n2','@n',T_OUT)
def n2(k):
    """the other end of the hole"""
    sc=k.scene(); m=sc.mat; lens(sc,shutter=.45); g=cached('garden3',garden); sand=m(SAND,'#dcc6a0','#c9ae84','#8a6a48',scale=26,bump=.35,rough=.95,spec=.05,p=(-90,-80)); sc.inst(sc.mesh(g),mat=sand)
    gem=dict(oliv=m(GEM,'#8fd040','#3f8f2a','#e0ff90',scale=3,rough=.18,spec=1.,p=(.5,.4),emit=.10),ring=m(GEM,'#3f80ff','#1846c0','#a0d0ff',scale=3,rough=.16,spec=1.1,p=(.5,.4),emit=.14),brid=m(GRAIN,'#b06a34','#6a3418','#e09050',scale=5,bump=.10,rough=.4,spec=.5,p=(.45,.25),ecol='#ff6a1a',emit=.25),iron=m(METAL,'#d8a060','#8a5a30',metal=1,rough=.30,spec=1.,scale=6,bump=.05),inner=m(CRYSTAL,'#fff0d2','#ffd9a0',scale=3,rough=.25,spec=.8,p=(.4,.6),ecol='#ffd9a0',emit=.55))
    for i,(kd,x,z,r) in enumerate(STONES):
        if kd in('oliv','ring'):
            q=np.random.default_rng(i+3); G_=[xf(gemprism(r*(.42 if j else .60),r*(1.5 if j else 2.5)*q.uniform(.8,1.15),6,.45,i*9+j),T(r*(.55 if j else 0)*np.cos(j*1.05),-.02,r*(.55 if j else 0)*np.sin(j*1.05))@Rz(-.42*np.cos(j*1.05)*(j>0))@Rx(.42*np.sin(j*1.05)*(j>0))@Ry(q.uniform(0,3))) for j in range(7)]; g_=merge(*[dict(a,UV=None,C=None) for a in G_])
        else: g_=xf(geo.rock(r*1.05,20+i,44,.22 if kd=='iron' else .38,(1,.86,1)),T(0,r*.45,0)@Ry(i))
        sc.inst(sc.mesh(g_),T(x,0,z),mat=gem[kd])
    sc.inst(sc.mesh(geo.lathe([(0,.034),(RP-.03,.034),(RP-.008,.026),(RP,.010),(RP,-.05)],96,40)),T(*PAD),mat=m(CLAY,'#e8a824',scale=7,bump=.05,rough=.6,spec=.3,p=(.10,)))
    # the way we came: sand, green, blue, amber, and light from below
    for a,b,mt in ((0,-.055,sand),(-.055,-.12,m(GRAIN,'#7fbf38','#3c8a26','#d6f27a',scale=26,bump=.02,rough=.35,spec=.5,p=(.5,.0),emit=.35)),(-.12,-.18,m(GRAIN,'#2f72f0','#123fb4','#8cc6ff',scale=28,bump=.02,rough=.3,spec=.6,p=(.5,.0),emit=.55)),(-.18,-.60,m(GRAIN,'#a5552a','#5a2a14','#e08a44',scale=16,bump=.03,rough=.45,spec=.4,p=(.45,.25),ecol='#ff6a1a',emit=.6)),(-.60,-7.,m(MOLTEN,scale=1.6,bump=.05,rough=.4,p=(.58,.35),emit=.8))):
        g_=geo.lathe([(RH+.002,a),(RH-.004,b)],96,80); 
        if (g_['N'][:,0]*g_['V'][:,0]).mean()>0: g_=dict(g_,F=g_['F'][:,::-1],N=-g_['N'])
        sc.inst(sc.mesh(g_),T(*HOLE),mat=mt)
    # the Earth, cut open, coming up behind the horizon
    E=Section(sc,step=.004); RE=11.6; ZE=-60.; XE=15.; [sc.mats[E.c[n]].__setitem__('emit',e) for n,e in (('crust',.25),('oliv',.42),('ring',.62),('brid',.42),('outer',1.25),('inner',2.4))]; sc.mats[E.c['crust']]['ecol']=srgb('#c08040')
    halo=[sc.inst(sc.mesh(xf(geo.lathe([(a+.004,-.02*j),(b,-.02*j),(b,-.02*j-.012)],200,40),Rx(np.pi/2))),mat=m(CLAY,c,scale=9,bump=.05,rough=.9,p=(.08,),ecol=c,emit=e)) for j,(a,b,c,e) in enumerate(((0.9,1.10,'#7a2a1c',.75),(1.05,1.27,'#5a2030',.55),(1.2,1.50,'#3c2242',.45),(1.4,1.82,'#242a4c',.40),(1.7,2.28,'#16294a',.32)),1)]
    H=Host(sc); ty=sc.inst(sc.mesh(spade_geo()),mat=m(CLAY,'#c42814',scale=6,bump=.03,rough=.30,spec=.8,p=(.06,))); ks=.92/6.32; SP=T(.40,-.045,.17)@Rz(-.05)@Rx(.03)@Ry(.12)@Sc(ks); ex=Explorer(sc,.44); st=stars(900,8,ymin=.03,k=1.0); du=Dust(420,7.,3.4,5,(.0015,.004),'#ffcf90',.5,.7,drift=.25); card=Card(sc); sc.env('#050c16','#1d4456','#2a1c18',power=.55,haze=.4); r=np.random.default_rng(9); bn=520; ba,bb,bv,bs=r.uniform(0,TAU,bn),np.sqrt(r.uniform(0,1,bn)),r.uniform(3.2,9.5,bn),r.uniform(.2,1.7,bn); bc=np.where(r.random((bn,1))<.7,srgb('#ffb84e')[None]*2.6,srgb('#ffe9c8')[None]*1.6); bpos=lambda x:HOLE+np.c_[np.cos(ba)*(RH*.8*bb+bs*x),-.6+bv*x-2.6*x*x,np.sin(ba)*(RH*.8*bb+bs*x)]; se=[(r.uniform(0,TAU,150),r.uniform(.2,1,150),r.uniform(.5,1,150)) for _ in OUTS]
    cp=curve((0,V3(HOLE[0],-1.3,HOLE[2])),(.10,V3(HOLE[0],.10,HOLE[2])),(.8,V3(1.10,2.75,1.1)),(1.7,V3(.92,3.55,3.3)),(3.1,V3(.45,2.35,5.1)),(4.9,CPOS),(6.5,CPOS)); th=keys((0,np.pi/2),(.10,np.pi/2*.97),(.85,.10),(1.65,-.66),(3.0,-.33),(4.9,-.0071),(30,-.0071)); fv=keys((0,64),(1.5,52),(4.9,FOV),(30,FOV)); fin=lambda t:seg(t,3.3,4.9)
    def f(t):
        s=t+T_OUT; q=cp(min(t,6.5)); q=lerp(q,CPOS,seg(t,3.6,5.0)); q=q+hand(t,.012,.2,4)*(1-.75*fin(t))+V3(.05*np.sin((t-5)*.16),.012*np.sin((t-5)*.21),0)*seg(t,4.6,7.)+shake(t,0.,.05,.7); a=th(t); d=V3(0,np.sin(a),-np.cos(a)); up=V3(0,np.cos(a),np.sin(a)); yaw=lerp(-.10,0,seg(t,.4,4.4))*bump(t,.3,1.2,2.6,4.6); d=Ry(yaw)[:3,:3]@d; look=q+d*4.95; C=camera(sc,q,look,float(fv(t)),up,foc=4.8,ap=.9*seg(t,2.5,5.)); rise=ez5((t-1.)/20.); ye=lerp(-3.2,.15,.40*seg(t,0,4.5)+.60*rise)
        M=T(XE,ye,ZE)@Sc(RE); E.place(M); [sc.set(i,T(XE,ye,ZE-.3)@Sc(RE*(1+.012*np.sin(s*TAU/5.+j*.9)))) for j,i in enumerate(halo)]
        L=[x for x in OUTS if x<=s<x+AIRT]; ph=(s-OUTS[0])/5.; ey=-1.2; sp=[]
        if L:
            u=s-L[0]; ey,an=leap(u); n=OUTS.index(L[0]); R=T(HOLE[0],ey+1.05*.44,HOLE[2])@Ry((.5+.9*u)*(1 if n%2 else -1))@Rx(an); p=floaty(s*1.4,n,1.); w=bump(u,.75,1.05,1.35,1.6); p['shR']=lerp(p['shR'],Rz(-2.3)@Rx(-.2),w); p['elR']=lerp(p['elR'],Rz(-.45+.5*np.sin(s*9)),w); v=(1.62*4*(1-2*u/AIRT)/AIRT); ex.pose(R,p,scarf_t=s*2.,wind=.3,drift=(0,-.18*v*np.cos(an) if an<np.pi/2 else -.18*v,0))
            for t0 in (0.,AIRT-.18):
                x=u-t0
                if 0<=x<1.1: a_,b_,c_=se[n]; v_=np.c_[np.cos(a_)*b_*1.1,2.6*c_,np.sin(a_)*b_*1.1]; pos=lambda x:HOLE+np.c_[np.cos(a_),0*a_,np.sin(a_)]*RH*.8+v_*x+np.array([0,-4.9,0])*x*x; A,B=pos(x),pos(max(0,x-1/24)); ok=A[:,1]>-.02; sp.append(particles(A[ok],B[ok],.004+.006*b_[ok],srgb('#ffcf80')*(.8+c_[ok,None]),1.,True))
        [sc.show(i,bool(L)) for i in (ex.i,ex.sci)]; sc.show(ex.gl,bool(L),1)
        # the host: watches us come out, then shows the board; keeps an eye on the hole
        up_=bump(t,-.5,.0,2.6,4.2); ar=ez((t-2.2)/1.1)*(1+.05*np.sin(s*1.3))-.9*seg(t,20.4,21.2); w=np.arctan2(HOLE[0],1.1); lk=ez((ey+.9)/.7) if L else 0.; hy=lerp(-.34+.10*np.sin(s*.55),.78,lk)*(1-up_)+.75*up_; hx=lerp(.02,-.10-.16*clamp(ey),lk)-.55*up_; bow=bump(t,20.9,21.5,21.9,22.6); br=.010*np.sin(s*1.9); rot={'hip':Rz(.018)@Ry(-.05),'chest':Ry(-.10*ar+.06*lk)@Rx(br+.30*bow-.08*up_)@Rz(-.02),'neck':Rx(.12*bow),'head':Ry(hy*(1-bow))@Rx(hx+.22*bow)@Rz(.05*np.sin(s*.7)),'shR':Rz(-.70*ar)@Rx(-.10+.25*bow),'elR':Rz(-.52*ar+.03*np.sin(s*1.7))@Rx(-.15-.9*bow),'haR':Rz(.10+.08*np.sin(s*1.3)*ar),'thL':Rz(.035),'thR':Rz(-.045),'knR':Rx(.03)}
        sc.set(ty,SP); H.pose(T(PAD[0],.034,PAD[2])@Ry(-.03),rot,{'L':((SP@np.r_[0,6.32,0,1])[:3],SP[:3,0],1.)},t=s)
        # end screen
        dr=(1-back(clamp((t-3.0)/.75),1.1))*820+(1 if t<3.0 else 0)*600; sw=.075*np.exp(-(t-3.55)*1.5)*np.sin((t-3.55)*TAU*.62) if t>3.55 else 0.; P=lambda t0:float(spring(t-t0,1.7,5.5)) if t>t0 else 0.; card.step(C,s,(dr,sw),dict(icon=P(4.375),sub=P(4.6875),like=P(5.0),ty=ez((t-5.625)/.4)),lambda i:None if t<3.75+.156*i else -(560.*np.exp(-(t-3.75-.156*i)*2.6)*np.cos((t-3.75-.156*i)*TAU*.95)))
        gl=.55+.45*seg(ye,-2.6,1.5); sc.light(0,'spot',pos=(-3.2,4.4,5.2),dir=(3.4,-3.5,-5.2),col='#ffe8cc',power=95,rad=.5,cone=(16,34)); sc.light(1,'point',pos=(XE*.52,1.9+.5*gl,-22.),col='#ff9a48',power=620*gl,rad=.8); sc.light(2,'point',pos=(HOLE[0],-.35,HOLE[2]),col='#ffb050',power=1.1,rad=.18,vol=1); sc.light(3,'point',pos=(C@np.r_[-.2,.6,.4,1])[:3],col='#fff2dc',power=5.5*fin(t),rad=.3,shadow=0,range=4.2,vol=0); sc.light(4,'sun',dir=(-.4,.7,-.3),col='#4a78b0',power=.30,rad=.3,shadow=0); sc.amb('#3a5468',.34); sc.fog('#2a3c4c',.0050,k=.75,glow='#6a2c12',gy=0.,gr=14.,sky=5.)
        bu=None
        if t<2.6: A,B=bpos(t+.05),bpos(max(0,t+.05-1/24)); ok=(A[:,1]>-.3)&(np.linalg.norm(A-q,axis=1)>.7); bu=particles(A[ok],B[ok],.0020+.0034*bb[ok],bc[ok]*(1-ez((t-1.2)/1.3)),1.,True)
        sc.parts=allparts(starparts(st,q),bu,du.parts(s,off=lambda x:x*.22,c=(1.,1.6,-.5)),*sp); sc.grade(expo=1.06,sat=1.16,con=1.10,vig=.45,fade=ez((t-21.55)/.65),fadecol=(0,0,0))
    return sc,f
