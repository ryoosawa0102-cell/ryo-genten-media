"""The blue layer, bridgmanite, and the two shapes at the bottom of the mantle."""
from assets import *
from film import shot
from sc_c import fallscene,Marks
from sc_a import Drum
from sc_e import pbr_table,diamond_geo,diamesh
def linmats(P,Q,r):
    """matrices that stretch a unit cylinder (height 1, centred, along y) from each P to each Q. r: radius (array or number)"""
    D=Q-P; L=np.linalg.norm(D,axis=1); y=D/np.maximum(L,1e-9)[:,None]; a=np.where(np.abs(y[:,:1])<.8,[[1.,0,0]],[[0,0,1.]]); x=np.cross(a,y); x/=np.linalg.norm(x,axis=1,keepdims=True); z=np.cross(x,y); M=np.zeros((len(P),3,4)); r=np.broadcast_to(np.asarray(r,float),L.shape); M[:,:,0]=x*r[:,None]; M[:,:,1]=D; M[:,:,2]=z*r[:,None]; M[:,:,3]=(P+Q)/2; return M.reshape(-1,12)
class Atoms:
    """balls joined by rods, that can go from an open arrangement (0) to a closer one (1)"""
    KIND=[('#e9efe0',.205),('#5fae22',.175),('#f0b428',.125)]; BLUE=['#cfe4ff','#1f62f0','#f0b428']
    def __init__(s,sc,n=(7,5,5),a=.62,b=.475,seed=0,rod=.026):
        q=np.random.default_rng(seed); I=np.stack(np.meshgrid(*[np.arange(i) for i in n],indexing='ij'),-1).reshape(-1,3); s.idx=I; c=(np.array(n)-1)/2; i,j,k=I.T
        s.A=np.c_[(i-c[0])*a+.13*a*(-1.)**(j+k),(j-c[1])*a+.12*a*(-1.)**(i+k),(k-c[2])*a+.13*a*(-1.)**(i+j)]; s.B=np.c_[(i-c[0]+.5*((j+k)%2)-.25)*b,(j-c[1])*b*.88,(k-c[2])*b*.94+((j%2)-.5)*b*.42]; kd=np.where((i+2*j+3*k)%7==0,2,np.where((i+j+k)%2==0,0,1)); s.kd=kd; s.sc=sc; m=sc.mat(CLAY,'#ffffff',scale=6,bump=.012,rough=.16,spec=1.0,p=(.03,),sss=.15); br=sc.mat(METAL,'#d8c8a0','#a08858',metal=1,rough=.25,spec=1.,scale=9,bump=.01); s.c0=np.array([srgb(k_[0]) for k_ in s.KIND])[kd]; s.c1=np.array([srgb(k_) for k_ in s.BLUE])[kd]; s.r=np.array([k_[1] for k_ in s.KIND])[kd]
        me=sc.mesh(geo.sphere(1.,26)); s.i=np.array([sc.inst(me,mat=m) for _ in I]); at={tuple(p):q_ for q_,p in enumerate(I)}; s.bond=np.array([(q_,at[tuple(p+d)]) for q_,p in enumerate(I) for d in np.eye(3,dtype=int) if tuple(p+d) in at]); cy=sc.mesh(geo.cyl(1.,1.,10,0.)); s.b=np.array([sc.inst(cy,mat=br) for _ in s.bond]); s.rod=rod; s.rnd=q.uniform(0,1,len(I)); s.ph=q.uniform(0,TAU,(len(I),3))
    def place(s,w,blue=0.,M=None,t=0.,jit=.0,sq=1.,k=1.,rk=1.):
        """w: how far each atom has moved (number or array); sq: uniform vertical squeeze"""
        w=np.broadcast_to(np.asarray(w,float),(len(s.i),))[:,None]; P=lerp(0,1,0)+s.A*(1-w)+s.B*w; P=P*np.array([1,sq,1])+jit*np.sin(t*np.array([23,19,27])+s.ph); M=np.eye(4) if M is None else M; P=P@M[:3,:3].T+M[:3,3]; g=np.cbrt(abs(np.linalg.det(M[:3,:3]))); s.P=P; R=s.r*g*k; A=np.zeros((len(P),3,4)); A[:,0,0]=A[:,1,1]=A[:,2,2]=R; A[:,:,3]=P; s.sc.I['m'][s.i]=A.reshape(-1,12); s.sc.I['mask'][s.i]&=255; s.sc.I['tint'][s.i]=s.c0+(s.c1-s.c0)*np.broadcast_to(np.asarray(blue,float),(len(P),))[:,None]
        a,b=s.bond.T; L=np.linalg.norm(P[a]-P[b],axis=1)/g; s.sc.I['m'][s.b]=linmats(P[a],P[b],s.rod*g*rk*np.clip((.95-L)/.12,.02,1)); s.sc.I['mask'][s.b]&=255
def rockslab(w,h,d,seed,rough=.10,jag=True):
    """a block of the overlying rock with a broken underside"""
    q=np.random.default_rng(seed); x=np.linspace(-w/2,w/2,70); y=rough*geo.fbm(np.c_[x*1.7,0*x,0*x],3,seed)*3; ed=np.linspace(0,h,24); l=np.c_[-w/2+rough*geo.fbm(np.c_[ed*2,0*ed+4,0*ed],3,seed)*2,ed]; r=np.c_[w/2+rough*geo.fbm(np.c_[ed*2,0*ed+9,0*ed],3,seed)*2,ed]; c=np.r_[np.c_[x[1:-1],y[1:-1]],r,l[::-1]]; c=c if geo.area2(c)>0 else c[::-1]; return geo.extrude([c],d,.02)
@shot('f1','@f',0.)
def f1(k):
    """green goes out, blue comes up"""
    v=18.; c=k.card('f1',1); D0=v*(c+.25); sc,L,sh,e,d=fallscene(k,['oliv',('ring',D0)],seed=10); M=Marks(sc,[('410 km',v*3.35)],size=1.4,R=4.4,emit=1.6); cam=curve((0,(1.4,3.0,1.8)),(2.6,(.9,3.3,1.9)),(3.8,(2.6,1.2,2.4)),(c+.2,(2.9,-1.5,1.3)),(k.dur+.6,(1.5,-2.9,2.0))); at=curve((0,(0,-1.6,0)),(2.6,(0,-2.1,0)),(3.8,(0,-.5,0)),(c+.2,(0,.3,0)),(k.dur+.6,(0,.6,0)))
    def f(t): h=v*t; sh.step(h); M.step(h,.5+.1*t); b=ez((t-c+.35)/.9); e.pose(Rx(.9-.5*ez((t-3)/2))@Rz(.25*np.sin(t*.8)),floaty(t,1),t,wind=.85); p=cam(t)+hand(t,.035); air(sc,'oliv','ring',b,cam=p,head=e.lamp(),k=1-.72*bump(t,c-.45,c-.1,c+.1,c+.6)); sc.look(p,at(t),lerp(60,66,ez((t-3)/2)),ap=2.,foc=np.linalg.norm(p)); sc.parts=d.parts(t,off=lambda q:v*q)
    return sc,f
@shot('f2','f2',-.45)
def f2(k):
    """atoms under the weight of everything above: they give up their places"""
    sc=k.scene(); studio(sc,'#10141a','#2c3a48',y=-4.2,R=15); m=sc.mat; A=Atoms(sc,(8,5,5)); tx=sc.tex(palette(ROCKC,256,5)); st=m(STRATA,'#ffffff',scale=1.6,bump=.4,rough=.85,p=(.22,.12),tex=tx); up=sc.inst(sc.mesh(rockslab(6.2,7.,3.9,3)),mat=st); lo=sc.inst(sc.mesh(rockslab(6.2,3.,3.9,8)),mat=st); c1=k.card('f2',1); c2=k.card('f2',2); cb=c2+2.35; dist=np.linalg.norm(A.A-np.array([2.4,1.2,1.2]),axis=1); dist=dist/dist.max(); tj=c1+.35+2.0*dist+.35*A.rnd; q=np.random.default_rng(2); d=Dust(160,5,7,4,a=.5,k=1.1); db=geo.sphere(1.,30)
    def f(t):
        w=1-np.exp(-np.maximum(0,t-tj)*7)*np.cos(np.maximum(0,t-tj)*15); mean=float(np.mean(ez((t-tj)/.35))); sq=1-.07*ez(t/c1)*(1-mean); trem=.010*ez((t-1.)/(c1-1.))*(1-mean); bl=ez((t-cb-.9*A.rnd*0-1.0*dist)/.55); A.place(w,bl,T(0,0,0),t,trem,sq); H=lerp(2.05*A.A[:,1].max()/1.24*.5*1.0+.20,A.B[:,1].max()+.20,mean); top=lerp((A.A[:,1].max()+.22)*sq,A.B[:,1].max()+.22,mean); bot=-top; j=trem*.8*np.sin(t*31); sc.set(up,T(j,top+.02,0)); sc.set(lo,T(-j*.5,bot-.04,0)@Rz(np.pi))
        p=curve((0,(1.5,.25,2.3)),(c1*.6,(1.6,.5,4.6)),(c1+1.4,(-1.9,.9,6.2)),(c2,(-2.2,.6,5.4)),(k.dur+.5,(-.7,.25,3.3)))(t)+hand(t,.015)+shake(t,c1+2.2,.05,.9); at=curve((0,(0,.0,0)),(c1+1.4,(0,.25,0)),(c2,(0,.1,0)),(k.dur+.5,(0,0,0)))(t); follow(sc,p,at,46,36,kr=.3); sc.light(3,'point',pos=(0,0,0),col=mix('#c8ff80','#5a9aff',ez((t-cb)/1.2)),power=1.6+2.5*bump(t,cb,cb+.5,cb+1.,cb+2.2),rad=.3,shadow=0); sc.amb('#50606e',.22); sc.look(p,at,38,ap=3.6,foc=np.linalg.norm(p-at)-1.1); fall=particles_fall(t,c1+.3,140,top,4,q); sc.parts=allparts(d.parts(t),fall)
    return sc,f
def particles_fall(t,t0,n,y,seed,_):
    """grit shaken out of the roof"""
    q=np.random.default_rng(seed); u=q.uniform(0,2.2,n); x=t-t0-u; ok=(x>0)&(x<1.3)
    if not ok.any(): return None
    P=np.c_[q.uniform(-3,3,n),np.full(n,y),q.uniform(-1.9,2.0,n)]; g=lambda s:P-np.c_[0*u,3.2*np.maximum(s,0)**2,0*u]; return particles(g(x)[ok],g(x-.04)[ok],q.uniform(.008,.022,n)[ok],srgb('#c8a47c')*.9,.8)
def tray(sc,xs,w=1.5,d=1.5,h=.42,wood=('#7a4a26','#4a2a12')):
    m=sc.mat(WOOD,wood[0],wood[1],scale=2.2,bump=.08,rough=.45,spec=.4); W=(xs[-1]-xs[0])+w+.16; x0=(xs[0]+xs[-1])/2; g=[xf(geo.box(W,.10,d+.16,.02),T(x0,.05,0)),*[xf(geo.box(W,h,.08,.02),T(x0,h/2,z)) for z in (-d/2-.04,d/2+.04)],*[xf(geo.box(.08,h,d+.16,.02),T(x,h/2,0)) for x in [xs[0]-w/2-.04]+[(a+b)/2 for a,b in zip(xs,xs[1:])]+[xs[-1]+w/2+.04]]]; sc.inst(sc.mesh(merge(*g)),mat=m); fe=sc.mat(CLAY,'#22303c',scale=9,bump=.25,rough=.95,p=(.25,)); [sc.inst(sc.mesh(geo.box(w-.02,.06,d,.02)),T(x,.12,0),mat=fe) for x in xs]
def card(sc,s,size=.17,w=1.1,h=.34,ink='#26303a',paper='#f4ecd8'):
    """a small paper label; returns the two instances"""
    a=sc.inst(sc.mesh(geo.box(w,h,.02,.004)),mat=sc.mat(CLAY,paper,scale=6,bump=.05,rough=.9,p=(.06,))); b,_=label(sc,s,size,ink,depth=.02,wght=600); return a,b
def card_at(sc,c,M,size=.17): sc.set(c[0],M); sc.set(c[1],M@T(0,-size*.36,.016))
@shot('f3','f3',-.45)
def f3(k):
    """a collector's tray: one compartment is empty"""
    sc=k.scene(); studio(sc,'#14110f','#40302a',y=-8,R=18,floor=False); m=sc.mat; pbr_table(sc,0.,('#5a3a24','#2e1a0c')); xs=[-3.3,-1.65,0.,1.65,3.3]; tray(sc,xs); q=np.random.default_rng(6); Y=.15
    sc.inst(sc.mesh(geo.rock(.46,4,40,.35,(1.2,.8,1.))),T(xs[0],Y+.34,0)@Ry(.4),mat=m(STRATA,'#ffffff',scale=3,bump=.4,rough=.85,p=(1.6,.25),tex=sc.tex(palette(ROCKC,256,3)))); ol=m(GEM,'#66b81c','#063010','#e4ff7a',scale=2.,bump=.01,rough=.07,spec=2.,p=(0,.0,.8,1.6),ecol='#ffd040',emit=.05)
    def pile(x,mat,n,s0,seed,h=2.3): r=np.random.default_rng(seed); g=[xf(gemprism(1.,h,6,.45+.05*(i%6),i,blunt=0.,col=np.clip(r.normal(1,.2),.6,1.5)*np.ones(3)),T(*(V3(r.normal()*.16,.10,r.normal()*.16)))@frame_to(V3(r.normal()*.7,1.,r.normal()*.7))@Sc(s0*r.uniform(.6,1.2))) for i in range(n)]; return sc.inst(sc.mesh(merge(*g)),T(x,Y,0),mat=mat)
    pile(xs[1],ol,26,.17,3); pile(xs[3],m(GEM,'#a8662e','#4c2410','#e8b060',scale=2,bump=.02,rough=.15,spec=1.4,p=(0,.0,.7,1.2),ecol='#ff8a3a',emit=.05),0+1,.24,5); sc.inst(sc.mesh(geo.rock(.44,9,40,.25,(1.,.9,1.))),T(xs[4],Y+.34,0),mat=m(METAL,'#c8c4bc','#7a746a',metal=1,rough=.3,spec=1.1,scale=4,bump=.18,flags=REFL)); names=['0 km','40 km','410 km','',''] ; C=[card(sc,n) for n in names[:3]]
    for c,x in zip(C,xs): card_at(sc,c,T(x,.20,.86)@Rx(-.35))
    lab=['CRUST','MANTLE','?']; d=Dust(120,3,4,5,a=.45,k=1.1); br=m(CLAY,'#ffe2a8',ecol='#ffd890',emit=5.); 
    def f(t):
        x=curve((0,-3.6),(1.5,-1.9),(k.dur+.4,.12))(t); z=curve((0,3.4),(1.8,3.1),(k.dur+.4,2.25))(t); p=V3(x-.35,lerp(1.9,1.75,t/k.dur),z)+hand(t,.012); at=V3(x+.25*(1-ez(t/k.dur)),.22,.1); sc.light(0,'point',pos=(x-1.6,3.6,1.6),col='#ffe4bc',power=40,rad=.35); sc.light(1,'point',pos=(x+3.,2.4,-3.),col='#7aaaff',power=26,rad=.5); sc.light(2,'spot',pos=(0,3.0,.4),dir=(0,1,.13),col='#8ab8ff',power=26*ez((t-1.6)/1.),rad=.15,cone=(9,16),shadow=0); sc.amb('#5a5450',.16); sc.look(p,at,38,ap=5,foc=np.linalg.norm(p-V3(x,.4,.2))); sc.parts=d.parts(t)
    return sc,f
def scope_geo(sc):
    """a small brass microscope, eyepiece towards -x, stage at (0,.52,0)"""
    m=sc.mat; br=m(METAL,'#e0b060','#a07434',metal=1,rough=.2,spec=1.1,scale=8,bump=.01,flags=REFL); bk=m(CLAY,'#14181c',scale=6,bump=.03,rough=.35,spec=.7,p=(.06,)); W=withmat; tube_=T(.02,.98,0)@Rz(.55); return merge(W(xf(geo.box(.62,.08,.44,.02),T(-.05,.04,0)),bk),W(geo.tube(spline([(-.26,.06,0),(-.30,.40,0),(-.26,.78,0),(-.10,.98,0)],24),.05,12),bk),W(xf(geo.box(.34,.03,.30,.01),T(.02,.50,0)),bk),W(xf(geo.cyl(.075,.52,30,.01),tube_),br),W(xf(geo.cyl(.055,.14,26,.01),tube_@T(0,.32,0)),bk),W(xf(geo.lathe([(.03,-.12),(.05,.0),(.05,.10)],24,30),T(.16,.74,0)@Rz(.55)),br),W(xf(geo.cyl(.06,.10,24,.01),T(-.29,.45,0)@Rx(np.pi/2)@Sc(1,3.4,1)),br))
@shot('f3b','f3',2.98)
def f3b(k):
    """2009: a student, a microscope, a brown stone"""
    sc=k.scene(); studio(sc,'#12161c','#34424e',y=-8,R=20,floor=False); m=sc.mat; wd=pbr_table(sc,0.,('#9a6a40','#5a3618')); sc.inst(sc.mesh(scope_geo(sc)),T(.55,0,0)@Ry(.0)@Sc(1.15)); vc=m(CLAY,'#ffffff',scale=7,bump=.05,rough=.65,spec=.2,sss=.15,p=(.08,),flags=VCOL)
    body=merge(color(geo.lathe([(0,1.16),(.16,1.15),(.27,1.05),(.33,.88),(.42,.0),(0,0)],40,40),srgb('#f2f4f4')),color(xf(geo.sphere(.235,34),T(.04,1.38,0)),srgb('#e4b48c')),color(xf(geo.sphere(.255,34),T(-.03,1.44,0)@Sc(1,.95,1.04)),srgb('#3a2214')),color(xf(geo.sphere(.13,24),T(-.22,1.60,0)),srgb('#3a2214')),*[color(xf(geo.sphere(.024,12),T(.262,1.38,.075*z)),(.02,.015,.01)) for z in (-1,1)],*[color(xf(geo.torus(.058,.010,30,8),T(.268,1.38,.078*z)@Ry(np.pi/2)),srgb('#c89a3a')) for z in (-1,1)],color(xf(geo.box(.012,.012,.05),T(.285,1.385,0)),srgb('#c89a3a')),*[color(geo.tube(spline([(.10,.98,.28*z),(.36,.72,.36*z),(.70,.52,.20*z)],18),np.linspace(.085,.06,18),12),srgb('#f2f4f4')*.96) for z in (-1,1)],*[color(xf(geo.sphere(.07,18),T(.74,.50,.19*z)),srgb('#e4b48c')) for z in (-1,1)])
    st=sc.inst(sc.mesh(body),mat=vc); bg=m(GEM,'#a86a30','#2a1206','#ffd090',scale=8,bump=.0,rough=.05,spec=2.5,p=(0,.0,1.2,2.),ecol='#ffb060',emit=.10,flags=REFL); stn=sc.inst(sc.mesh(brownstone()),mat=bg)
    lampm=m(METAL,'#2f6f8f','#1d4a62',metal=.3,rough=.3,spec=.8,scale=6,bump=.02); bulb=m(CLAY,'#fff0c8',ecol='#ffe0a0',emit=9.); sc.inst(sc.mesh(merge(withmat(geo.lathe([(0,.06),(.24,.05),(.26,.0)],40,30),lampm),withmat(geo.tube(spline([(0,.05,0),(.05,.8,0),(-.15,1.35,0),(-.55,1.62,0)],24),.028,10),lampm),withmat(xf(geo.lathe([(.05,.16),(.10,.12),(.24,-.10),(.235,-.10),(.09,.10)],36,30),T(-.62,1.60,0)@Rz(-.35)),lampm),withmat(xf(geo.sphere(.085,20),T(-.66,1.54,0)),bulb))),T(1.75,0,-.62)@Ry(-.55)@Sc(1.25)); bk=[sc.inst(sc.mesh(merge(*[color(xf(geo.box(1.0+.12*(i%3),.13,.72,.01),T(.04*(i%2),.065+.135*i,0)@Ry(.09*((i*7)%5-2))),srgb(c)) for i,c in enumerate(('#8a2f22','#2f5a7a','#c8a24a','#3a5a34','#6a3a5a'))])),T(-1.9,0,-1.25)@Ry(.4),mat=vc)]; mug=sc.inst(sc.mesh(merge(geo.lathe([(0,.04),(.15,.05),(.16,.38),(.18,.38),(.185,.02),(0,.0)],40,30),xf(geo.torus(.10,.026,30,10),T(.24,.2,0)))),T(-.55,0,1.15),mat=m(CLAY,'#d8482f',scale=5,bump=.02,rough=.3,spec=.7,p=(.05,))); yr=Drum(sc,4,.30,colon=0,glow=.35); c1=k.card('f3',1)-.05; q=np.random.default_rng(3); d=Dust(150,3,4,5,a=.45,k=1.1); beam=m(CLAY,'#ffffff',ecol='#ffe8b0',emit=2.)
    win=[(sc.inst(sc.mesh(house(i,'#1c2c3a','#142028',1.1,1.0+.3*(i%3),.5)),mat=vc),T(-3.2+1.35*i,-.5,-4.6)) for i in range(0)]
    def f(t):
        a=-.09+.02*np.sin(t*1.3); sc.set(st,T(-.62,0,0)@Rz(-.20+a*.3)@T(0,.02*np.sin(t*1.7),0)); S0=T(.55+.02*1.15,.52*1.15+.055,0); sc.set(stn,S0@Ry(t*.5)@Sc(.048)); v=[2,0,0,lerp(5.,9.,eout((t-.1)/1.5))]; yr.place(T(-1.85,1.12,-.95)@Ry(.28),v); u=ez5(t/k.dur); p=curve((0,(1.2,1.75,5.0)),(k.dur*.45,(1.9,1.35,3.3)),(k.dur+.4,(1.02,.92,.95)))(t)+hand(t,.012); at=curve((0,(-.35,.85,0)),(k.dur*.45,(-.05,.82,0)),(k.dur+.4,(.575,.665,0)))(t); sc.light(0,'spot',pos=(.98,2.05,-.25),dir=(.42,1.,-.18),col='#ffe2b0',power=30,rad=.10,cone=(30,48)); sc.light(1,'point',pos=(-3.4,3.2,-2.8),col='#7ab0ff',power=52,rad=.5); sc.light(2,'point',pos=(-1.,3.0,3.6),col='#ffd8b0',power=18,rad=.6,shadow=0); sc.light(3,'point',pos=(.57,.45,.0),col='#ffd890',power=.10,rad=.05,shadow=0); sc.amb('#4a5a6a',.18); sc.look(p,at,36,ap=5,foc=np.linalg.norm(p-lerp((-.3,1.,0.),(.575,.66,.04),ez((t-1.5)/2)))); sc.parts=d.parts(t)
    return sc,f
def hullstone(n=26,seed=0,sq=(1.25,.95,1.),rough=.10,sd=.22):
    """an irregular stone with flat faces, every face with its own shade"""
    from scipy.spatial import ConvexHull
    q=np.random.default_rng(seed); P=q.normal(size=(n,3)); P/=np.linalg.norm(P,axis=1,keepdims=True)
    for _ in range(60): D=P[:,None]-P[None]; r2=(D**2).sum(2)+np.eye(n); P+= .02*(D/r2[...,None]**1.5).sum(1); P/=np.linalg.norm(P,axis=1,keepdims=True)
    P=P*(1+rough*q.normal(size=(n,1)))*np.array(sq); h=ConvexHull(P); F=h.simplices.copy(); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); fl=(fn*h.equations[:,:3]).sum(1)<0; F[fl]=F[fl][:,::-1]; V=P[F].reshape(-1,3); N=np.repeat(h.equations[:,:3],3,0); C=np.repeat(np.clip(q.normal(1,sd,(len(F),1)),.45,1.6)*np.exp(q.normal(size=(len(F),3))*.06),3,0); return G(V,np.arange(len(V)).reshape(-1,3),N=N,UV=np.c_[0*V[:,0],np.clip(.6+.25*V[:,1],0,1)],C=C)
def brownstone(): return hullstone(30,12)
def tweezer(sc): 
    st=sc.mat(METAL,'#dfe4e8','#a8b0b6',metal=1,rough=.18,spec=1.1,scale=2,bump=.01,flags=REFL); c=spline(np.array([(0,0,0),(.10,1.2,0),(.42,3.2,0),(.55,6.5,0),(.2,11.,0)]),60); g=geo.tube(c,np.linspace(.05,.34,60),12); g=xf(g,Sc(.55,1,1)); return sc.inst(sc.mesh(g),mat=st),sc.inst(sc.mesh(xf(g,Ry(np.pi))),mat=st)
@shot('f3c','f3',9.45)
def f3c(k):
    """three millimetres, ugly, twenty dollars"""
    sc=k.scene(); studio(sc,'#14110f','#40302a',y=-30,R=60,floor=False); m=sc.mat; sc.inst(sc.mesh(geo.box(80,.4,80)),T(0,-.2,0),mat=m(CLAY,'#28343c',scale=2.4,bump=.22,rough=.95,p=(.2,))); stl=m(METAL,'#d4d8da','#aab0b4',metal=.9,rough=.30,spec=.9,scale=.8,bump=.02); ink=m(CLAY,'#101418',rough=.6,p=(.0,)); g=[withmat(xf(geo.box(26,.22,3.4,.05),T(5.5,.11,0)),stl)]
    for i in range(-14,38): L=1.15 if i%10==0 else .85 if i%5==0 else .55; g.append(withmat(xf(geo.box(.055,.012,L),T(i*.5,.228,-1.66+L/2)),ink)) if i%2==0 else g.append(withmat(xf(geo.box(.04,.012,.36),T(i*.5,.228,-1.66+.18)),ink))
    for i in range(0,6): g.append(withmat(xf(geo.text(str(i),.62,.02,.0,wght=600),T(i,.23,.55)@Rx(-np.pi/2)),ink))
    g.append(withmat(xf(geo.text('mm',.5,.02,.0,wght=600),T(-1.15,.23,.52)@Rx(-np.pi/2)),ink)); sc.inst(sc.mesh(merge(*g)),T(-1.5,0,1.15)); bg=m(GEM,'#8a5224','#3a1a08','#f0b870',scale=.42,bump=.015,rough=.06,spec=2.4,p=(0,.0,1.1,1.7),ecol='#ffb060',emit=.05,flags=REFL); s=sc.inst(sc.mesh(brownstone()),mat=bg); w1,w2=tweezer(sc); tg=m(CLAY,'#f2e4c0',scale=1.4,bump=.08,rough=.9,p=(.08,)); hole=np.c_[.12*np.cos(np.linspace(0,TAU,20)[:-1])-1.35,-.12*np.sin(np.linspace(0,TAU,20)[:-1])]; tag=sc.inst(sc.mesh(geo.extrude([np.array([(-1.7,-.35),(-1.3,-.75),(1.5,-.75),(1.5,.75),(-1.3,.75),(-1.7,.35)]),hole],.05,.01)),mat=tg); num,_=label(sc,'$20',1.02,'#a8281a',depth=.012,wght=700); c2=k.card('f3',2)-.05; td=c2+.15; tp=k.end('f3')-1.25; d=Dust(160,6,8,5,a=.4,k=1.1,r=.02) if False else Dust(160,6,8,5,a=.4,k=1.1)
    def f(t):
        x=ez5((t-td+.9)/.9); y=lerp(2.9,.93,x)+.05*np.sin(t*2)*(1-x); S0=T(0,y,-.62)@Ry(-.4+.35*np.sin(t*.5)*(1-x))@Rz(.15*(1-x)); sc.set(s,S0@Sc(1.2)); o=ez((t-td-.15)/.4); up=5.*ez((t-td-.35)/.8); [sc.set(w,T(sg*(1.36+.5*o),y+.05+up,-.62-.6*up*.3)@Rx(-.55)@Rz(-.0*sg)) for w,sg in ((w1,1),(w2,-1))]
        z=back((t-tp)/.35,1.1); sw=.35*np.exp(-max(0,t-tp)*2.6)*np.sin(max(0,t-tp)*9); M=T(2.55,lerp(6.5,1.18,z),.15)@Rx(-.30)@Rz(.10+sw); sc.set(tag,M); sc.set(num,M@T(.12,-.36,.04)); p=keys((0,(-1.4,3.7,7.4)),(td+.3,(-.8,3.0,7.0)),(k.dur+.4,(.9,3.0,8.2)))(t)+hand(t,.03)+shake(t,tp+.12,.03,.4); at=keys((0,(0,2.2,-.4)),(td+.3,(.0,1.0,-.2)),(k.dur+.4,(.75,1.0,-.1)))(t); sc.light(0,'point',pos=(-5,8.5,3.5),col='#ffe6c0',power=300,rad=.8); sc.light(1,'point',pos=(5.5,5,-6),col='#7ab0ff',power=230,rad=1.); sc.light(2,'point',pos=(2.2,2.4,-3.2),col='#ffc070',power=26,rad=.4,shadow=0); sc.amb('#5a5450',.18); sc.look(p,at,34,ap=5,foc=np.linalg.norm(p-V3(0,y,.2))); sc.parts=d.parts(t)
    return sc,f
@shot('f4','f4',-.45)
def f4(k):
    """into the stone, to the blue speck"""
    sc=k.scene(); sc.env('#1a120c','#4a2c16','#0c0806',k=.8); m=sc.mat; g=brownstone(); gl=m(CLAY,'#e6ae6c',flags=GLASS); sh=sc.inst(sc.mesh(g),mat=gl,mask=1); inn=sc.inst(sc.mesh(xf(g,Sc(.90))),mat=m(CLAY,'#ffe6c4',flags=GLASS),mask=1); q=np.random.default_rng(3); bl=m(GEM,'#2a74ff','#061c78','#a8e0ff',scale=9,bump=.01,rough=.06,spec=2.4,p=(0,.0,1.,2.2),ecol='#2a80ff',emit=1.3); C_=[]
    for i in range(46): u=q.normal(size=3); u/=np.linalg.norm(u); C_.append(xf(gemprism(1.,2.2,6,.5,i,blunt=0.,col=np.clip(q.normal(1,.2),.6,1.4)*np.ones(3)),T(*(u*.05))@frame_to(u)@Sc(q.uniform(.022,.036))))
    A0=V3(.22,-.08,.12); sp=sc.inst(sc.mesh(merge(*C_)),mat=bl); fl=m(CLAY,'#ffe4c0',flags=GLASS); wv=[(sc.inst(sc.mesh(hullstone(12,i,(1.6,.10,1.),.2)),mat=fl,mask=1),T(*(lambda u:u if np.linalg.norm(u-A0)>.30 and np.linalg.norm(np.cross(u-A0,(.2,.18,.96)))>.16 else V3(-.5,.25,-.35)+.1*u)(V3(*q.normal(size=3))*(.42,.30,.36)))@axang(q.normal(size=3),q.uniform(0,3))@Sc(q.uniform(.04,.11))) for i in range(20)]; P=q.normal(size=(500,3))*(.5,.36,.42)
    def f(t):
        [sc.set(i,np.eye(4)) for i in (sh,inn)]; [sc.set(i,M) for i,M in wv]; sc.set(sp,T(*A0)@Ry(t*.5)@Rx(t*.3)); u=ez5((t+.2)/(k.dur+.1)); p=lerp((1.5,1.1,3.6),A0+V3(.10,.09,.42),1-(1-u)**1.6)+hand(t,.006); at=lerp((0,0,0),A0,ez(t/1.2)); sc.light(0,'point',pos=(-2.6,3.4,2.4),col='#ffe2b4',power=52,rad=.4); sc.light(1,'point',pos=(2.6,1.2,-2.8),col='#ffb870',power=44,rad=.4); sc.light(2,'point',pos=A0+V3(.12,.16,.16),col='#9ac4ff',power=.035,rad=.02,shadow=0); sc.amb('#a0683a',.30); sc.fog('#5a3214',.05,k=.6); sc.look(p,at,40,ap=4,foc=max(.25,np.linalg.norm(p-lerp((.3,.3,.9),A0,ez(t/1.5))))); sc.parts=particles(P,None,.0022,srgb('#ffd8a0')*1.3,.5,True)
    return sc,f
@shot('f5','f5',-.45)
def f5(k):
    """not drops: water locked into the stone, about one part in a hundred"""
    sc=k.scene(); studio(sc,'#060c1c','#16305c',y=-9,R=18,floor=False,k=.9); m=sc.mat; A=Atoms(sc,(10,6,5),b=.56,rod=.030); dr=sc.inst(sc.mesh(geo.sphere(1.,60)),mat=m(CLAY,'#d8f4ff',flags=GLASS|REFR),mask=1); c1=k.card('f5',1)-.05; pick=[int(np.argmin(np.linalg.norm(A.B-np.array(p),axis=1))) for p in ((.75,.35,1.05),(-1.55,-.55,1.05),(1.95,-.6,1.05))]; gm=m(CLAY,'#8af0ff',ecol='#5ae8ff',emit=2.2,rough=.2,spec=.8); hm=sc.mesh(geo.sphere(1.,20)); H=[sc.inst(hm,mat=gm) for _ in range(len(pick)*2)]; hal=[sc.inst(sc.mesh(geo.torus(.33,.012,60,8)),mat=gm) for _ in pick]; lb,_=label(sc,'1%',.62,'#bff4ff',emit=1.5,wght=700); t5=k.end('f5')-1.25; q=np.random.default_rng(5); n=360; ds=q.normal(size=(n,3)); ds/=np.linalg.norm(ds,axis=1,keepdims=True); ds*=q.uniform(.3,1,(n,1))**.33; to=q.integers(0,len(pick),n); dl=q.uniform(0,.5,n); ob=k.card('f5',2) if False else c1+1.35; D0=V3(.1,.25,2.35); d=Dust(150,5,6,6,a=.4,k=1.,col='#8ab8ff')
    def f(t):
        M=Ry(.10*np.sin(t*.4))@Rx(.05); A.place(1.,1.,M,t,.006); pop=ez((t-c1)/.10); r=.62*(1+.03*np.sin(t*5))*back(t/.5,.8); sc.show(dr,t<c1+.05,1); sc.set(dr,T(*(D0+V3(0,.05*np.sin(t*2),0)))@Sc(max(1e-3,r)*(1+.05*np.sin(t*7)),max(1e-3,r)*(1-.05*np.sin(t*7)),max(1e-3,r)))
        for j,p_ in enumerate(pick):
            on=back((t-c1-1.0-.18*j)/.35,2.2); P=A.P[p_]; ax=Ry(t*.7+j)@Rz(.5)
            for s_ in (0,1): o=(ax@np.r_[(-.5+s_)*.30,.17,.14,1])[:3]; sc.set(H[2*j+s_],T(*(P+o))@Sc(max(1e-3,.075*on)))
            sc.set(hal[j],T(*P)@Rx(t*.6+j)@Rz(t*.4)@Sc(max(1e-3,on)))
        PP=None
        if t>c1: x=clamp((t-c1-dl*.6)/1.0); u=x*x*(3-2*x); tg=A.P[np.array(pick)][to]; a0=D0+ds*.6; mid=D0+ds*1.5; f_=lambda u:a0*(1-u)**2+2*mid*u*(1-u)+tg*u*u; ok=x<.999; PP=particles(f_(u[:,None])[ok],f_(np.maximum(0,u-.05)[:,None])[ok],.020,srgb('#8af0ff')*1.6,.9,True) if ok.any() else None
        on=back((t-t5)/.35,1.8); P0=A.P[pick[0]]; p=curve((0,(.6,.5,5.6)),(c1,(.35,.45,5.3)),(c1+1.6,(-.6,.2,4.7)),(k.dur+.4,(1.5,.75,3.9)))(t)+hand(t,.012); at=curve((0,(.1,.2,0)),(c1+1.6,(.2,.05,.3)),(k.dur+.4,(1.0,.38,.6)))(t); face(sc,lb,P0+V3(.52,.30,.55),p,on); sc.show(lb,t>t5); sc.light(0,'point',pos=(-4,4.6,5.5),col='#ffe8cc',power=120,rad=.5); sc.light(1,'point',pos=(4.5,1.8,-4.),col='#4a8aff',power=110,rad=.6); sc.light(2,'point',pos=P0+V3(0,0,.3),col='#6ae8ff',power=1.6*max(0,min(1,on+ez((t-c1-1)/.4))),rad=.1,shadow=0); sc.amb('#3a5a9a',.24); sc.look(p,at,38,ap=4,foc=np.linalg.norm(p-lerp(D0,V3(.3,.2,1.),ez((t-c1)/.8)))); sc.parts=allparts(d.parts(t),PP)
    return sc,f
@shot('f6','f6',-.45)
def f6(k):
    """a big IF"""
    sc,L,sh,e,d=fallscene(k,['ring'],seed=11); tm=k.card('f6',1)-1.15; g=geo.text('IF',5.1,.85,.06,wght=800,track=.05); V=g['V']; g=dict(g,V=V-(0,1.8,0),UV=np.c_[0*V[:,0],np.clip(.35+.18*V[:,1],0,1)],C=np.ones((len(V),3))); ic=sc.mat(CLAY,'#fff2d4',scale=1.6,bump=.05,rough=.35,spec=.6,sss=.4,p=(.06,),ecol='#ffd890',emit=.42); w=sc.inst(sc.mesh(g),mat=ic); hh=keys((0,0),(tm-1.6,30),(tm-.2,41),(k.dur+.4,48)); yy=keys((0,-22),(tm-1.7,-11.),(tm-.3,-.10),(tm+.4,.05),(k.dur+.4,.30))
    cam=curve((0,(1.7,2.0,3.3)),(tm-1.,(1.9,.3,3.5)),(k.dur+.5,(1.5,-1.3,4.3))); at=curve((0,(0,-1.6,-.6)),(tm-1.,(.0,-.4,-.9)),(k.dur+.5,(.15,.25,-1.2)))
    def f(t):
        h=float(hh(t)); sh.step(h); sc.set(w,T(-.75,float(yy(t)),-2.3)@Ry(.14+.03*np.sin(t))); u=h/14; e.pose(T(1.75,-.75+.05*np.sin(t),-.15)@Ry(np.pi+.75)@Rx(.12),{**floaty(u*1.2,3),'head':Rx(-.38*ez((t-tm+.5)/.6)-.05)@Ry(-.15)},u,wind=.75); p=cam(t)+hand(t,.03); air(sc,'ring',cam=p,head=e.lamp(),key=.8); sc.light(4,'point',pos=(-2.6,2.2,.6),col='#fff0d0',power=20*ez((t-tm+1.4)/1.),rad=.2); sc.look(p,at(t),lerp(58,50,ez((t-tm+1)/1.5)),ap=2.4,foc=np.linalg.norm(p-V3(.6,0,-.8))); sc.parts=d.parts(t,off=lambda q:float(hh(q)))
    return sc,f
@shot('f6b','f6',3.72)
def f6b(k):
    """as much water below as above: two balls of water on a scale that stands on the pole"""
    sc=k.scene(); sc.env('#02040a','#050b1a','#02030a',k=1.); E=CutEarth(sc); R=3.; E.place(T(0,-R,0)@Ry(-np.pi/4)@Sc(R)); m=sc.mat; br=m(METAL,'#f0c878','#b88840',metal=1,rough=.2,spec=1.1,scale=6,bump=.01,flags=REFL); wa=m(WATER,'#1c78b8','#4ab8e0',scale=3.,bump=.10,rough=.07,spec=1.2,flags=REFL,ecol='#2a8ad0',emit=.10); B=1.15; post=sc.inst(sc.mesh(merge(geo.lathe([(0,1.50),(.03,1.48),(.022,1.40),(.030,.12),(.12,.05),(.13,.0)],30,30),xf(geo.sphere(.05,24),T(0,1.52,0)))),mat=br); beam_=sc.inst(sc.mesh(merge(geo.tube(spline([(-B,.02,0),(-B*.5,.07,0),(0,.0,0),(B*.5,.07,0),(B,.02,0)],40),.020,10),*[xf(geo.sphere(.034,16),T(s_*B,.02,0)) for s_ in (-1,1)])),mat=br); pan=sc.mesh(merge(geo.lathe([(.34,-.62),(.35,-.61),(.28,-.70),(0,-.74),(0,-.75),(.29,-.715)],50,30),*[geo.tube([(0,0,0),(.335*np.cos(a),-.615,.335*np.sin(a))],.004,6) for a in np.arange(3)*TAU/3+.5])); pans=[sc.inst(pan,mat=br) for _ in range(2)]; ball=sc.mesh(geo.sphere(1.,90)); W=[sc.inst(ball,mat=wa) for _ in range(2)]; bt=sc.inst(sc.mesh(boat(.085)),mat=m(CLAY,'#fbf6ea',scale=9,bump=.05,rough=.9,sss=.3,p=(.05,))); ST=stars(900,4,k=.9); q=np.random.default_rng(3); t1=.55; n=420; az=q.uniform(-1.3,1.3,n)*0+q.choice([0,np.pi/2],n); lat=np.radians(q.uniform(20,115,n)); rr=q.uniform(RAD['brid'],RAD['ring'],n)*R; de=q.uniform(0,.9,n); lb1,_=label(sc,'OCEANS',.15,'#f4ecd8',emit=.5); lb2,_=label(sc,'DOWN HERE',.15,'#8ac8ff',emit=.8)
    Rg=T(0,-R,0)@Ry(-np.pi/4); P0=np.c_[np.sin(lat)*np.cos(az)*rr,np.cos(lat)*rr,np.sin(lat)*np.sin(az)*rr]; P0=P0+np.where(az[:,None]<.1,[[0,0,.08]],[[.08,0,0]]); P0=P0@Rg[:3,:3].T+Rg[:3,3]
    def f(t):
        fill=ez((t-t1-.5)/1.5); an=.20*(1-spring((t-t1-1.1),.55,1.9)) if t>t1+1.1 else .20; an+=.012*np.sin(t*2.1); pv=V3(0,1.48,0); sc.set(post,np.eye(4)); Bm=T(*pv)@Rz(an); sc.set(beam_,Bm); r0=.30; rs=[r0,max(.004,r0*np.cbrt(max(0,fill)))]; ends=[]
        for j,s_ in enumerate((-1,1)): e_=(Bm@np.r_[s_*B,.02,0,1])[:3]; sw=.05*np.sin(t*1.6+j); M=T(*e_)@Rz(sw); sc.set(pans[j],M); c=M@T(0,-.73+rs[j],0); sc.set(W[j],c@Sc(rs[j])); ends.append((c,rs[j],e_))
        c,r,_=ends[0]; sc.set(bt,c@T(0,r-.006,0)@Rz(.10*np.sin(t*2.2))@Ry(.5)); tgt=(ends[1][0]@np.r_[0,0,0,1])[:3]; x=clamp((t-t1-de)/1.1); u=(x*x*(3-2*x))[:,None]; mid=P0+(tgt-P0)*.4+V3(.9,1.0,1.4); g=lambda u:P0*(1-u)**2+2*mid*u*(1-u)+tgt*u*u; ok=(x>0)&(x<1); PP=particles(g(u)[ok],g(np.maximum(0,u-.06))[ok],.016,srgb('#7ad0ff')*1.8,.9,True) if ok.any() else None; sc.I['emit'][E.G[2]]=1+5.*bump(t,t1-.4,t1+.3,t1+1.8,t1+3.4)
        p=curve((0,(.2,.35,6.4)),(1.6,(.35,.55,5.6)),(k.dur+.4,(-.25,1.05,4.6)))(t)+hand(t,.012); at=curve((0,(0,-.35,0)),(1.6,(.1,.25,0)),(k.dur+.4,(0,.72,0)))(t); [face(sc,l,V3(s_*B,1.68+s_*B*an*.8,.05),p,ez((t-a)/.5)) for l,s_,a in ((lb1,-1,.5),(lb2,1,t1+1.3))]; follow(sc,p,at,46,50,kr=.3); sc.amb('#30465e',.24); sc.look(p,at,38,ap=2.4,foc=np.linalg.norm(p-at)); sc.parts=allparts(starparts(ST,p),PP)
    return sc,f
@shot('f7','f7',-.45)
def f7(k):
    """blue to brown"""
    v=19.; c=k.end('f7')-1.55; D0=v*c; sc,L,sh,e,d=fallscene(k,['ring',('brid',D0)],seed=12); M=Marks(sc,[('660 km',v*(c-1.35))],size=1.4,R=4.4,emit=1.6); cam=curve((0,(-3.1,-1.1,1.5)),(1.6,(-1.6,.8,3.2)),(3.0,(1.2,3.2,1.9)),(c+.1,(1.5,2.5,2.1)),(k.dur+.6,(3.1,.5,1.6))); at=curve((0,(0,.4,0)),(1.6,(0,-.1,0)),(3.0,(0,-2.0,0)),(c+.1,(0,-1.2,0)),(k.dur+.6,(0,-.2,0)))
    def f(t): h=v*t; sh.step(h); M.step(h,1.2-.1*t); b=ez((t-c+.45)/1.0); e.pose(Ry(-.3*t)@Rx(.55+.45*ez((t-1.5)/2))@Rz(.2*np.sin(t*.7)),floaty(t,2),t,wind=.85); p=cam(t)+hand(t,.035); air(sc,'ring','brid',b,cam=p,head=e.lamp()); sc.look(p,at(t),lerp(56,64,ez((t-1.5)/2)),roll=.16*np.sin(t*.6),ap=2.,foc=np.linalg.norm(p)); sc.parts=d.parts(t,off=lambda q:v*q)
    return sc,f
NAME='BRIDGMANITE'
class Museum:
    """a plinth, a crystal under glass and a brass plate, standing in the middle of what the crystal is made of"""
    def __init__(s,sc,seed=13):
        m=sc.mat; s.sc=sc; s.L=Look(sc); s.sh=s.L.shaft('brid',seed=seed); s.sh.step(0); vc=m(CLAY,'#ffffff',scale=5,bump=.04,rough=.6,p=(.08,),flags=VCOL); wd=m(WOOD,'#8a5a34','#4c2e18',scale=2.2,bump=.05,rough=.35,spec=.5); br=s.br=m(METAL,'#f0c878','#b88840',metal=1,rough=.22,spec=1.1,scale=5,bump=.02,flags=REFL); st=m(CLAY,'#efe8da',scale=3,bump=.05,rough=.55,spec=.25,p=(.10,)); q=np.random.default_rng(4)
        sc.inst(sc.mesh(geo.cyl(3.3,.16,90,.03)),T(0,-.08,0),mat=wd); sc.inst(sc.mesh(geo.torus(3.3,.035,120,10)),T(0,0,0),mat=br); s.pl=sc.inst(sc.mesh(merge(xf(geo.box(1.20,.14,1.20,.02),T(0,.07,0)),xf(geo.box(1.0,1.0,1.0,.02),T(0,.64,0)),xf(geo.box(1.16,.10,1.16,.02),T(0,1.17,0)))),mat=st); s.plate=sc.inst(sc.mesh(geo.box(.86,.24,.03,.012)),T(0,.80,.515),mat=br); [sc.inst(sc.mesh(geo.sphere(.013,12)),T(x,y,.533),mat=br) for x in (-.40,.40) for y in (.71,.89)]
        cu=sc.inst(sc.mesh(geo.lathe([(0,.10),(.26,.095),(.33,.05),(.31,.0),(0,0)],50,40)),T(0,1.22,0),mat=m(CLOTH,'#5a1020',scale=6,bump=.05,rough=.9,p=(0,0,90.,90.))); g=[]
        for i in range(15): u=V3(q.normal()*.5,q.uniform(.4,1),q.normal()*.5); r=q.uniform(.06,.13)*(1.35 if i<2 else 1); g.append(xf(dict(cube(1.,1.35,.9),C=np.tile(np.clip(q.normal(1,.2),.6,1.5)*np.ones(3),(len(cube(1.,1.35,.9)['V']),1))),T(q.normal()*.07,.04+q.uniform(0,.08),q.normal()*.07)@frame_to(u)@Ry(q.uniform(0,6))@Sc(r)))
        s.cr=sc.inst(sc.mesh(merge(*g)),T(0,1.30,0),mat=m(GEM,'#b8743a','#5a2c14','#ffc878',scale=5,bump=.02,rough=.08,spec=2.,p=(0,.0,1.,2.),ecol='#ff9a4a',emit=.08,flags=REFL)); dm=geo.lathe(np.r_[np.c_[.42*np.sin(np.linspace(0.01,np.pi/2,16)),.42+.42*np.cos(np.linspace(0,np.pi/2,16))],[[.42,.0]]],60,60); s.dome=sc.inst(sc.mesh(dm),T(0,1.22,0),mat=m(CLAY,'#f4faff',flags=GLASS),mask=1)
        P=[]; 
        for a in np.arange(6)*TAU/6+np.pi/6: P.append((1.75*np.cos(a),1.75*np.sin(a)))
        po=geo.lathe([(0,.78),(.035,.76),(.028,.70),(.022,.68),(.022,.06),(.13,.035),(.14,.0)],30,30); [sc.inst(sc.mesh(po),T(x,0,z),mat=br) for x,z in P]; rp=m(CLOTH,'#a01c24',scale=8,bump=.1,rough=.8,p=(0,0,200.,20.))
        for i,(a,b) in enumerate(zip(P,P[1:]+P[:1])): 
            if i in (1,): continue
            sc.inst(sc.mesh(geo.tube(spline([(a[0],.70,a[1]),((a[0]+b[0])/2,.46,(a[1]+b[1])/2),(b[0],.70,b[1])],24),.026,10)),mat=rp)
        s.e=Explorer(sc,1.,res=.014); s.d=Dust(260,3.5,7,4,a=.45,k=1.2); lens(sc,gimax=30)
    def light(s,t,p,up=0.,plate=0.):
        """up: how far the lights on the surrounding walls have come on"""
        sc=s.sc; sc.light(0,'spot',pos=(.5,5.2,1.5),dir=(.11,1.,.32),col='#ffeccc',power=lerp(150,120,up),rad=.10,cone=(15,24)); sc.light(1,'point',pos=(-2.4,3.4,2.6),col='#ffd8a8',power=lerp(1.5,64,up),rad=.5); sc.light(2,'point',pos=(0,-3.5,0),col='#ff9440',power=lerp(2,420,up),rad=1.,shadow=0); sc.light(3,'point',pos=(2.6,2.6,-2.6),col='#8ab4ff',power=lerp(4,26,up),rad=.4,shadow=0); sc.light(4,'point',pos=(-.9,1.5,2.3),col='#fff0d8',power=.6+3.2*plate,rad=.2,shadow=0); sc.amb('#70441f',lerp(.03,.12,up)); sc.fog('#1c0a04',.012,k=lerp(.3,1,up)); sc.vol(.010,(1,1,1),steps=8,mx=14)
@shot('f8','f8',-.45)
def f8(k):
    """a museum piece nobody has heard of; then the lights go up on the walls"""
    sc=k.scene(); M=Museum(sc); c1=k.card('f8',1); c2=k.card('f8',2); qm,_=label(sc,'?',.17,'#2a1a10',depth=.02,wght=700)
    def f(t):
        e=M.e; tn=ez((t-c1-.1)/1.2)*(1-ez((t-c2-.2)/1.)); e.pose(T(-1.05,1.05,.62)@Ry(np.pi*.5+.35+.4*tn),{**standing(t,-.12+1.0*tn),'chest':Rx(.16*(1-tn)),'head':Rx(.22-.50*tn)@Ry(-.10+.35*tn)},t,wind=.0,hang=1.); up=ez((t-c1-.15)/1.1); sc.set(qm,T(0,.745,.535)); p=curve((0,(1.55,1.75,2.5)),(c1,(.95,1.55,2.35)),(c1+2.0,(1.7,2.5,3.6)),(c2+.4,(.9,1.35,2.6)),(k.dur+.4,(.16,.92,1.42)))(t)+hand(t,.012); at=curve((0,(-.15,1.25,0)),(c1,(-.2,1.35,0)),(c1+2.0,(-.35,1.55,-.6)),(c2+.4,(-.05,1.1,.2)),(k.dur+.4,(0,.84,.5)))(t); M.light(t,p,up*(1-.55*ez((t-c2)/1.5)),ez((t-c2)/1.2)); sc.look(p,at,lerp(40,46,bump(t,c1,c1+1.6,c2-.6,c2+.8)),ap=3.4,foc=np.linalg.norm(p-lerp((0,1.4,.2),(0,.82,.52),ez((t-c2)/1.)))); sc.parts=M.d.parts(t)
    return sc,f
@shot('f9','f9',-.45)
def f9(k):
    """the letters may not come down until a real piece is found. it comes from the sky"""
    sc=k.scene(); M=Museum(sc); W=[]; g=[geo.text(ch_,.100,.022,.003,wght=700) for ch_ in NAME]; w=np.array([q['w'] for q in g])+.008; x=np.cumsum(w)-w/2-w.sum()/2; ink=sc.mat(CLAY,'#2a1a10',scale=30,rough=.4,spec=.5,p=(.04,)); sg=sc.mat(CLAY,'#f4ecd8',rough=.6); th=sc.mesh(geo.cyl(.0022,3.,6,0.)); W=[(sc.inst(sc.mesh(q),mat=ink),sc.inst(th,mat=sg),x_) for q,x_ in zip(g,x)]; ti=k.end('f9')-.95; tl=ti+.30; hs=hullstone(34,5,(1.2,1.,1.05),.10); crust=sc.mat(CLAY,'#2a2220',scale=5,bump=.6,rough=.8,spec=.3,p=(.7,)); cut=np.array([.35,.2,.9]); cut/=np.linalg.norm(cut); halves=[]
    core=sc.mat(GEM,'#c87a3a','#5a2c14','#ffd08a',scale=7,bump=.02,rough=.08,spec=2.,p=(0,.0,1.,2.),ecol='#ff8a3a',emit=.7,flags=REFL); q=np.random.default_rng(2)
    for sg_ in (1,-1):
        V=hs['V']; d_=V@cut; V2=V-np.outer(np.minimum(0,d_*sg_)*sg_,cut); tr=V2[hs['F']]; ar=np.linalg.norm(np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]),axis=1)>1e-6; hh_=dict(hs,V=V2,F=hs['F'][ar]); g_=[withmat(crease(dict(V=V2,F=hs['F'][ar]),1),crust)]
        fr=frame_to(-cut*sg_); 
        for i in range(60): a,r=q.uniform(0,TAU),.80*np.sqrt(q.random()); pt=(fr@np.r_[r*np.cos(a),0,r*np.sin(a),1])[:3]; g_.append(withmat(xf(dict(cube(1.,1.2,.9),C=np.tile(np.clip(q.normal(1,.25),.5,1.6)*np.ones(3),(len(cube(1.,1.2,.9)['V']),1))),T(*pt)@frame_to(-cut*sg_+q.normal(size=3)*.35)@Ry(q.uniform(0,6))@Sc(q.uniform(.08,.16))),core))
        halves.append((sc.inst(sc.mesh(merge(*g_))),sg_))
    G0=V3(.86,.17,.98); S0=V3(5.,9.,-2.5); SC=.22; tr_=q.uniform(0,1,(240,4)); fl=sc.mat(CLAY,'#ffffff',ecol='#ffb060',emit=9.)
    def f(t):
        e=M.e; im=t-ti; hop=max(0,1-((im-.18)/.18)**2)*.16 if 0<im<.36 else 0; e.pose(T(-1.25,1.05+hop,.75)@Ry(np.pi*.5+.30),{**standing(t,.15+.7*ez(im/.25)),'chest':Rx(.10-.22*ez(im/.15)),'head':Rx(.18-.1*ez(im/.2))@Ry(.10+.55*ez(im/.25)),**({'shL':Rz(-.42+1.6*ez(im/.18)),'shR':Rz(.42-1.6*ez(im/.18))} if im>0 else {})},t,wind=.0,hang=1.)
        for i,(a,b,x_) in enumerate(W):
            u=clamp((t-tl-.045*i)/.16); y=lerp(1.02+.035*np.sin(t*1.6+i*.55),.757,u*u) if t<tl+.045*i+.16 else .757; z=lerp(.585,.534,u); sw=.10*np.sin(t*1.9+i*.8)*(1-u); A=T(x_,y+.09,z)@Rz(sw)@T(0,-.09,0); sc.set(a,A); sc.set(b,T(x_,y+.09+1.5+3*ez((t-tl-.045*i-.2)/.5),z)); sc.show(b,t<tl+.045*i+.8)
        x=clamp(1+im/.55); pos=S0+(G0-S0)*x; op=eout(max(0,im)/.5)*.17
        for i,sg_ in halves: rot=axang((.3,1,.2),(1-x)*7)@Ry(.5); c=pos+sg_*np.array([.6,0,-.45])*op; tilt=axang(np.cross(cut,(0,1,0)),-sg_*1.05*eout(max(0,im)/.5)*0-.0); sc.set(i,T(*c)@tilt@rot@Sc(SC)); sc.show(i,t>ti-.55)
        fx=np.exp(-max(0,im)*5) if im>=0 else 0; p=curve((0,(.95,1.15,1.75)),(ti-2.2,(.30,1.05,1.75)),(ti-.4,(.62,1.30,2.95)),(k.dur+.4,(.66,1.15,2.55)))(t)+hand(t,.010)+shake(t,ti,.07,.7); at=keys((0,(.0,.93,.45)),(ti-2.2,(0,.95,.45)),(ti-.4,(.34,.62,.5)),(k.dur+.4,(.36,.50,.55)))(t); M.light(t,p,.42,1.); sc.light(5,'point',pos=pos+V3(0,.35,.25),col='#ffb060',power=(22*ez((t-ti+.5)/.3) if im<0 else 60*fx+1.6),rad=.12,shadow=0); PP=None
        if im<0 and t>ti-.55: b=tr_[:,0]*.22; Pq=S0+(G0-S0)*(x-b)[:,None]+(tr_[:,1:]-.5)*.30*(b/.22)[:,None]; PP=particles(Pq,Pq-(G0-S0)*.03,.03+.05*tr_[:,1],lerp(srgb('#fff0c0')*4,srgb('#ff6a1a')*2,(b/.22)[:,None]),.6,True)
        elif im>=0: a=tr_[:,0]*TAU; v=V3(1,1,1)*np.c_[np.cos(a),.35+1.5*tr_[:,1],np.sin(a)]*(1.2+1.6*tr_[:,2:3]); g_=lambda s_:G0+v*s_-np.array([0,3.2,0])*s_*s_; ok=(g_(im)[:,1]>.02)&(im<1.4); PP=particles(g_(im)[ok],g_(max(0,im-.04))[ok],.008+.012*tr_[ok,3],lerp(srgb('#ffd080')*3,srgb('#8a5a3a'),ez(im/.8)),.9,im<.5) if ok.any() else None
        sc.look(p,at,40,ap=3.2,foc=np.linalg.norm(p-V3(.0,.8,.52))); sc.parts=allparts(M.d.parts(t),PP)
    return sc,f
LOUNGE={'thL':Rx(-.95)@Rz(.10),'knL':Rx(1.75),'thR':Rx(-1.35)@Rz(.22),'knR':Rx(1.55),'shL':Rz(2.45)@Rx(-.35),'shR':Rz(-2.45)@Rx(-.35),'elL':Rz(1.75)@Rx(-.55),'elR':Rz(-1.75)@Rx(-.55),'chest':Rx(.10),'head':Rx(.28),'foR':Rx(.2)}
@shot('f10','f10',-.60)
def f10(k):
    """two thousand kilometres of the same: one may as well get comfortable"""
    v=24.; sc,L,sh,e,d=fallscene(k,['brid'],seed=14); cam=curve((0,(.3,5.2,2.2)),(k.dur*.5,(-1.0,3.1,2.4)),(k.dur+.5,(-2.0,1.7,2.0)))
    def f(t): h=v*t; sh.step(h); r=dict(LOUNGE); r['knR']=Rx(1.55+.28*np.sin(t*4.2)); r['foR']=Rx(.2+.3*np.sin(t*4.2+.5)); e.pose(T(0,.06*np.sin(t),0)@Ry(.5+.10*t)@Rx(-1.32)@Rz(.05*np.sin(t*.9)),r,t*.9,wind=.6); p=cam(t)+hand(t,.03); air(sc,'brid','bridhot',.30*ez(t/k.dur),cam=p,head=e.lamp()); sc.look(p,(0,-.1,.1),lerp(56,46,ez(t/k.dur)),roll=.1*np.sin(t*.5),ap=2.2,foc=np.linalg.norm(p)); sc.parts=d.parts(t,off=lambda q:v*q)
    return sc,f
VIO=('#5a2a7a','#1c0a34','#c88aff')
def blob_h(d,seed):
    """height of a mound over the unit direction field d (n,3), 0..1, with folds"""
    n=geo.fbm(d*2.6+seed,4,seed); m=geo.fbm(d*7.+seed,3,seed+3); return n,m
def blobcap(c,seed,r0=.548,H=.17,w=.62,nu=150,nv=70):
    """a mound that sits on a ball of radius r0 around the unit direction c; angular half width w"""
    c=np.asarray(c,float); c=c/np.linalg.norm(c); F=frame_to(c)[:3,:3]
    def fn(u,v):
        a=u*TAU; wob=1+.30*np.sin(a*2+seed)+.16*np.sin(a*3+2*seed)+.10*np.sin(a*5+seed*3); th=v*w*wob; d=np.stack([np.sin(th)*np.cos(a),np.cos(th),np.sin(th)*np.sin(a)],-1)@F.T; n,m=blob_h(d.reshape(-1,3),seed); n=n.reshape(u.shape); m=m.reshape(u.shape); e=np.clip(1-v**2.6,0,1)**.55; h=H*e*(.80+1.1*n+.40*m); r=r0-.004+h; return d[...,0]*r,d[...,1]*r,d[...,2]*r
    g=geo.surf(fn,nu,nv,True); cen=g['V'].mean(0); 
    if (geo.fn(g['V'],g['F'])*(g['V'][g['F']].mean(1))).sum(1).mean()<0: g['F']=g['F'][:,::-1]
    return smooth(g)
def viomat(sc,scale=9,emit=.10): return sc.mat(CLAY,VIO[0],scale=scale,bump=.35,rough=.34,spec=.8,sss=.1,p=(.55,),ecol='#a040ff',emit=emit)
@shot('f11','f11',-.45)
def f11(k):
    """through the see-through rock: two dark shapes on the horizon of the core"""
    sc=k.scene(); m=sc.mat; R=90.; R=260.; gy=lambda x,z:-13.-R+np.sqrt(R*R-x*x-(z+30.)**2); core=sc.inst(sc.mesh(geo.sphere(R,420)),T(0,-R-13.,-30.),mat=m(MOLTEN,scale=.13,bump=.10,rough=.4,p=(.54,.5),emit=.9)); vm=m(CLAY,VIO[0],scale=.55,bump=.45,rough=.38,spec=.8,p=(.55,),ecol='#a040ff',emit=.07)
    def mound(seed,W,H,D):
        def fn(u,v): x=(u-.5)*2; z=(v-.5)*2; P=np.stack([x*2.2+seed,0*x,z*1.6],-1); n=geo.fbm(P*1.6,5,seed); w=1+.35*geo.fbm(np.stack([np.arctan2(z,x)*1.1,0*x+seed,0*x],-1),2,seed)*2; r=np.sqrt(x*x+z*z)*w; e=np.clip(1-np.clip(r,0,1)**3.2,0,1)**.6; return x*W,H*e*(.78+1.5*n)-.6,z*D
        g=geo.surf(fn,190,150); g['N']=np.where(g['N'][:,1:2]<0,-g['N'],g['N']); f=geo.fn(g['V'],g['F']); g['F']=np.where((f[:,1]<0)[:,None],g['F'][:,::-1],g['F']); return sc.mesh(g)
    sc.inst(mound(3,25.,12.,12.),T(-25.,gy(-25,-62)-1.2,-62.)@Ry(.25),mat=vm); sc.inst(mound(8,24.,10.5,12.),T(34.,gy(34,-70)-1.2,-70.)@Ry(-.30),mat=vm); e=Explorer(sc,1.,res=.014); q=np.random.default_rng(3); cr=m(GEM,'#c8783a','#5a2208','#ffd08a',scale=.6,bump=.02,rough=.08,spec=2.,p=(0,.0,.8,2.),ecol='#ff8a3a',emit=.06); cb=[sc.mesh(dict(cube(1.,1.3,.8),C=np.tile(np.clip(q.normal(1,.2),.6,1.4)*np.ones(3),(len(cube(1.,1.3,.8)['V']),1)))) for _ in range(6)]; P0=[V3(q.uniform(-34,34),q.uniform(0,44),q.uniform(-46,3)) for i in range(250)]; P0=[p_ for p_ in P0 if np.hypot(p_[0]-.8,p_[2]-1.5)>4.2]; B=[(sc.inst(cb[i%6],mat=cr),p_,q.normal(size=3),q.uniform(0,6),q.uniform(.10,.55)) for i,p_ in enumerate(P0)]; d=Dust(420,16,26,5,a=.6,k=1.6,r=(.01,.04),rmin=2.); lens(sc,gimax=60,shutter=.34); vv=6.
    def f(t):
        for i,p0,ax,ph,s_ in B: y=(p0[1]+vv*t)%44-24; sc.set(i,T(p0[0],y,p0[2])@axang(ax,ph+.25*t)@Sc(s_*min(1,(y+24)/3,(20-y)/3)+1e-3),abs(y)>19.7)
        pt=ez((t-.35)/.8); r=floaty(t,2); r['shR']=Rz(-1.35*pt-1.02*(1-pt))@Rx(-.25-.95*pt); r['elR']=Rx(-.10)@Rz(-.35*(1-pt)); r['haR']=Rx(0); r['head']=Rx(-.02)@Ry(-.30*pt); e.pose(T(-.35,.0,0)@Ry(np.pi-.10)@Rx(.22),r,t,wind=.75); p=curve((0,(.95,1.0,2.7)),(k.dur*.45,(1.5,1.05,3.2)),(k.dur+.5,(3.0,1.7,4.6)))(t)+hand(t,.03); at=curve((0,(-.1,.45,-2.)),(k.dur*.45,(.6,-.5,-8.)),(k.dur+.5,(2.2,-2.0,-14.)))(t); sc.env('#120503','#8a3410','#ff7a2a',k=.55); sc.fog('#5a1c08',.0085,h0=-14.,fall=.03,k=1.,mx=.86); sc.light(0,'point',pos=p+V3(-2.2,2.6,-.4),col='#ffe6c4',power=26,rad=.4,range=9,vol=0); sc.light(1,'point',pos=(3,-15,-48),col='#ff8a34',power=5200,rad=5.); sc.light(2,'point',pos=(-20,26,-30),col='#8a6aff',power=2600,rad=4.,shadow=0); sc.light(3,'point',pos=e.lamp(),col='#fff0d8',power=.03,rad=.06,range=.9,shadow=0,vol=0); sc.amb('#7a3a1c',.13); sc.look(p,at,lerp(52,44,ez(t/k.dur)),ap=1.6,foc=np.linalg.norm(p-V3(-.35,0,0))+1.5*ez(t/2)); sc.parts=d.parts(t,off=lambda q:vv*q*1.3)
    return sc,f
def noafrica(): g=cached('land0.01',lambda:land_geo(.010,'land')); return dict(g,F=g['F'][~isafrica(g['V'])[g['F']].any(1)])
def isafrica(V): r=np.linalg.norm(V,axis=1); lat=np.degrees(np.arcsin(V[:,1]/r)); lon=np.degrees(np.arctan2(V@ll(0,90),V@ll(0,0))); return (lat<37.2)&(lat>-36)&(lon>-18.5)&(lon<51.8)&~((lon>32.6+(30-lat)*.62)&(lat>12.2))&~((lat>36.2)&(lon>12))
def africa():
    """the African part of the paper land"""
    g=cached('land0.014',lambda:land_geo(.014,'land')); V=g['V']; r=np.linalg.norm(V,axis=1); lat=np.degrees(np.arcsin(V[:,1]/r)); n0=ll(0,0); n9=ll(0,90); lon=np.degrees(np.arctan2(V@n9,V@n0)); ok=(lat<37.2)&(lat>-36)&(lon>-18.5)&(lon<51.8)&~((lon>32.6+(30-lat)*.62)&(lat>12.2))&~((lat>36.2)&(lon>12)); return dict(g,F=g['F'][ok[g['F']].all(1)])
AFC=(3.,18.); PAC=(-8.,-160.)
class Deep:
    """a glass Earth with its glowing core and the two shapes on it"""
    def __init__(s,sc,emit=.35,tint='#cfe6f8',land=True):
        m=sc.mat; s.sc=sc; s.G=GlassGlobe(sc,emit=.10,tint=tint) if land else None; s.core=sc.inst(sc.mesh(geo.sphere(.546,140)),mat=m(MOLTEN,scale=5.,bump=.06,rough=.4,p=(.60,.5),emit=.95)); s.vm=viomat(sc,8,emit); s.b=[sc.inst(sc.mesh(blobcap(ll(*c),sd)),mat=s.vm) for c,sd in ((AFC,3),(PAC,7))]
    def place(s,M):
        s.M=M; s.G and s.G.place(M); [s.sc.set(i,M) for i in [s.core]+s.b]
@shot('f11b','f11',4.45)
def f11b(k):
    """as wide as a continent: Africa comes down and is laid on one of them"""
    sc=k.scene(); sc.env('#02030a','#0a0a20','#03030a',k=1.); D=Deep(sc); sc.I['mesh'][D.G.i[0]]=sc.mesh(noafrica()); A0=np.arctan2(ll(*AFC)[0],ll(*AFC)[2]); af=sc.inst(sc.mesh(africa()),mat=sc.mat(CLAY,'#ffe2a0',scale=9,bump=.10,rough=.8,p=(.12,),ecol='#ffc860',emit=.55)); ST=stars(900,8,k=.8); t1=k.line('f11')+0.; t1=.75; hb=sc.mat(CLAY,'#ffe9b8',ecol='#ffe9b8',emit=2.)
    def f(t):
        M=Rx(.10)@Ry(lerp(-.62,.10,ez(t/(k.dur+.3)))-A0); D.place(M); u=ez5((t-t1)/1.7); sc.set(af,M@Sc(lerp(1.012,.748,u))); a=ll(*AFC); c=(M@np.r_[a*.6,1])[:3]; p=curve((0,(-.4,.55,3.35)),(k.dur+.5,(.35,.42,2.35)))(t)+hand(t,.008); at=lerp((0,0,0),(-.02,.04,.2),ez(t/3)); sc.light(0,'point',pos=(-3.6,3.2,3.2),col='#ffe6c8',power=74,rad=.4); sc.light(1,'point',pos=(3.4,1.4,-3.),col='#6a8aff',power=60,rad=.4); sc.light(2,'point',pos=(.9,-1.8,2.2),col='#c08aff',power=9,rad=.4,shadow=0); sc.light(3,'point',pos=(-.2,.75,1.05),col='#d8b0ff',power=.9,rad=.1,shadow=0); sc.amb('#4a3a6a',.22); sc.look(p,at,36,ap=2.6,foc=np.linalg.norm(p-V3(0,0,.75))); sc.parts=starparts(ST,p)
    return sc,f
@shot('f12','f12',-.45)
def f12(k):
    """low over one of them. it does not look as if it belonged here"""
    sc=k.scene(); m=sc.mat; vm=m(CLAY,VIO[0],scale=1.3,bump=.55,rough=.26,spec=1.1,p=(.6,),ecol='#a040ff',emit=.03); hm=m(CLAY,'#7a3aff',ecol='#b060ff',emit=2.6)
    def hgt(x,z): P=np.stack([x*.16,0*x,z*.16],-1); n=geo.fbm(P,5,5); rd=1-np.abs(geo.fbm(P*1.7+9,4,8))*3.2; return 5.5*n+1.9*np.clip(rd,0,1)**2.2
    g=geo.surf(lambda u,v:((u-.5)*110,hgt((u-.5)*110,-v*110+14),-v*110+14),420,420); g['N']=np.where(g['N'][:,1:2]<0,-g['N'],g['N']); f_=geo.fn(g['V'],g['F']); g['F']=np.where((f_[:,1]<0)[:,None],g['F'][:,::-1],g['F']); sc.inst(sc.mesh(g),mat=vm); q=np.random.default_rng(6); L_=[]
    for i in range(70): x,z=q.uniform(-40,40),q.uniform(-80,8); L_.append((x,z,float(hgt(np.array(x),np.array(z))),q.uniform(0,6),q.uniform(.05,.16)))
    cg=sc.mesh(merge(*[xf(gemprism(1.,3.2,6,.5,i,blunt=0.),T(q.normal()*.8,0,q.normal()*.8)@frame_to(V3(q.normal()*.6,1,q.normal()*.6))@Sc(q.uniform(.5,1.))) for i in range(7)])); cm=m(GEM,'#c88aff','#4a1a8a','#f4e0ff',scale=2.,bump=.0,rough=.05,spec=2.4,p=(0,.0,1.,2.4),ecol='#b060ff',emit=.55,flags=REFL); C=[(sc.inst(cg,mat=cm),T(x,y-.05,z)@Ry(ph)@Sc(s_*2.4),(x,y,z),ph) for x,z,y,ph,s_ in L_]; e=Explorer(sc,1.,res=.014); d=Dust(420,16,22,5,a=.6,k=1.4,rmin=2.,col='#e0c0ff'); lens(sc,gimax=60,shutter=.34); zz=lambda t:4.-7.2*t
    def f(t):
        [sc.set(i,M) for i,M,_,_ in C]; z=zz(t); xs=3.2*np.sin(t*.45); gy=max(float(hgt(np.array(xs+dx),np.array(z-dz))) for dx,dz in ((0,0),(0,3),(0,6),(1.5,2),(-1.5,2))); f.y=gy+2.3 if not hasattr(f,'y') or t<.05 else f.y; y=hs(t); e.pose(T(xs,y,z)@Ry(np.pi)@Rz(-.25*np.cos(t*.45))@Rx(1.15),floaty(t,3),t,wind=1.,drift=(0,0,1.)); c=V3(xs*.75+1.5-.5*t*.3,y+1.35,z+4.1)+hand(t,.05); at=V3(xs*.9,y-.55,z-3.5); sc.env('#0a0310','#7a2a20','#2a0a2a',k=.55); sc.fog('#4a1624',.020,k=1.,mx=.92); sc.light(0,'point',pos=V3(xs,y+.4,z-1.6),col='#ffe8c8',power=34,rad=.3,vol=0); sc.light(1,'point',pos=(-30,16,z-46),col='#ff7a40',power=6200,rad=4.); sc.light(2,'point',pos=(24,14,z+4),col='#7a5aff',power=1500,rad=3.,shadow=0); sc.light(3,'point',pos=e.lamp(),col='#fff0d8',power=.03,rad=.06,range=.9,shadow=0,vol=0); sc.amb('#5a3a7a',.12); sc.look(c,at,56,roll=.10*np.cos(t*.45),ap=1.8,foc=4.); sc.parts=d.parts(t,cen=(xs,y,z)) if 'cen' in Dust.parts.__code__.co_varnames else None
    T_=np.linspace(0,k.dur+1,60); Yh=[max(float(hgt(np.array(3.2*np.sin(a*.45)+dx),np.array(zz(a)-dz))) for dx in (-1.5,0,1.5) for dz in (-2,0,2,4,6)) for a in T_]; from scipy.ndimage import gaussian_filter1d as gf; hs_=PchipInterpolator(T_,gf(np.array(Yh),5)+2.6); hs=lambda t:float(hs_(t))
    return sc,f
def lumpy(seed,n=90,a=.10,f=1.6,craters=26,flat=False):
    """a small world: rough sphere with craters; vertex colours light and dark"""
    q=np.random.default_rng(seed); g=geo.sphere(1.,n); d=g['V']; h=a*geo.fbm(d*f+seed,5,seed)
    for _ in range(craters): c=q.normal(size=3); c/=np.linalg.norm(c); r=q.uniform(.08,.30); x=np.arccos(np.clip(d@c,-1,1))/r; h+=np.where(x<1.25,r*(.16*np.exp(-((x-1)/.16)**2)-.20*np.clip(1-x*x,0,1)),0)
    return smooth(dict(g,V=d*(1+h)[:,None],C=np.clip(.75+4.5*(h-h.mean())+.25*geo.fbm(d*5,3,seed),.35,1.5)[:,None]*np.ones(3)))
def splash(n,seed,at,nrm,sp,v=(1.,3.)):
    q=np.random.default_rng(seed); u=q.normal(size=(n,3)); u/=np.linalg.norm(u,axis=1,keepdims=True); u=u*sp+np.asarray(nrm); u/=np.linalg.norm(u,axis=1,keepdims=True); return np.asarray(at)+u*.02,u*q.uniform(*v,(n,1))*q.uniform(.4,1.,(n,1)),q.uniform(0,1,(n,3))
@shot('f13','f13',-.60)
def f13(k):
    """another planet comes in"""
    sc=k.scene(); sc.env('#010208','#06040c','#010208',k=1.); m=sc.mat; E=sc.inst(sc.mesh(lumpy(4,120,.045,2.2,10)),mat=m(MOLTEN,scale=3.4,bump=.25,rough=.45,p=(.47,.22),emit=1.)); vm=m(CLAY,VIO[0],scale=5,bump=.45,rough=.5,spec=.5,p=(.4,),ecol='#a040ff',emit=.02,flags=VCOL); TH=sc.inst(sc.mesh(lumpy(7,110,.05,1.8,34)),mat=vm); ST=stars(1500,14,k=1.); ti=k.dur-.62; n1=V3(.60,.36,.71); n1/=np.linalg.norm(n1); q=np.random.default_rng(2); D=q.normal(size=(220,3)); D/=np.linalg.norm(D,axis=1,keepdims=True); rk=[sc.mesh(geo.rock(1.,i,14,.45)) for i in range(5)]; RK=[(sc.inst(rk[i%5],mat=m(CLAY,'#4a3a44',scale=9,bump=.4,rough=.9,p=(.4,)) if i==0 else 0),q.normal(size=3),q.uniform(.008,.03),V3(*(q.normal(size=3)*(1.9,1.1,1.9)))) for i in range(46)]; mr=sc.I['mat'][RK[0][0]]; [sc.I['mat'].__setitem__(i,mr) for i,_,_,_ in RK]; P0,V0,U=splash(1500,5,n1*1.0,n1,1.1,(1.2,5.2))
    path=lambda t:n1*(1.0+.50*.62)+ (V3(4.6,2.0,2.2)*( (ti-t)/ti)**1.35 if t<ti else V3(0,0,0))
    def f(t):
        im=t-ti; c=path(min(t,ti)); sq=1-.42*ez(im/.45) if im>0 else 1.; c=c-n1*.34*ez(im/.45)*1.; F=frame_to(n1); sc.set(E,Ry(.12*t)@Sc(1+.02*bump(t,ti,ti+.1,ti+.2,ti+.6))); sc.set(TH,T(*c)@F@Sc(1/np.sqrt(sq),sq,1/np.sqrt(sq))@np.linalg.inv(F)@Ry(.5*t)@Sc(.52)); [sc.set(i,T(*(c+(p_+V3(.9,.3,.5)*.3)*(1 if im<0 else 1+im*2)))@axang(ax,t*1.2)@Sc(s_)) for i,ax,s_,p_ in RK]; fl=np.exp(-max(0,im)*2.2)*(im>=0); p=curve((0,(-1.3,1.1,5.4)),(ti*.6,(-.2,.75,4.6)),(k.dur+.4,(.9,.35,3.6)))(t)+hand(t,.012)+shake(t,ti,.10,1.2); at=curve((0,(1.3,.6,.4)),(ti*.6,(.75,.40,.35)),(k.dur+.4,(.55,.30,.4)))(t); sc.light(0,'sun',dir=(-.55,.45,.62),col='#fff0dc',power=2.6,rad=.01); sc.light(1,'point',pos=(0,0,0) if im<0 else n1*1.25,col='#ff8a3a',power=(9 if im<0 else 9+240*fl),rad=.5,shadow=0); sc.light(2,'point',pos=(4,1.5,-4),col='#8a6aff',power=60,rad=.6,shadow=0); sc.amb('#3a2a4a',.10); PP=None
        if im>=0: P=P0+V0*im*.62; Q=P0+V0*max(0,im-.04)*.62; PP=particles(P,Q,.008+.022*U[:,0],lerp(srgb('#fff0c8')*6,srgb('#ff7020')*3,np.clip(im*1.6+U[:,1:2]*.4,0,1)),.95,True); gl=particles(np.array([n1*1.25,n1*1.3]),None,[.6+3.6*ez(im/.4),.3+1.3*ez(im/.2)],np.array([srgb('#ffb060')*2.6,srgb('#fff0d0')*7.])*np.exp(-im*1.0),1.,2); PP=allparts(PP,gl)
        sc.grade(expo=1.+.9*max(0,ez((im)/.55))); sc.look(p,at,38,ap=1.8,foc=np.linalg.norm(p-c)*.5+np.linalg.norm(p)*.5); sc.parts=allparts(starparts(ST,p),PP)
    return sc,f
@shot('f13b','f13',3.62)
def f13b(k):
    """what was thrown off gathers into the Moon"""
    sc=k.scene(); sc.env('#010208','#06040c','#010208',k=1.); m=sc.mat; E=sc.inst(sc.mesh(lumpy(4,120,.045,2.2,10)),mat=m(MOLTEN,scale=3.4,bump=.25,rough=.45,p=(.58,.35),emit=1.)); mo=m(CLAY,'#cfc8c0',scale=6,bump=.35,rough=.9,p=(.25,),flags=VCOL); hot=m(MOLTEN,scale=4.,bump=.3,rough=.5,p=(.9,.4),emit=1.); gm=sc.mesh(lumpy(9,100,.04,2.,46)); MO=sc.inst(gm,mat=mo); MH=sc.inst(gm,mat=hot); ST=stars(1500,14,k=1.); q=np.random.default_rng(3); n=5200; r0=q.uniform(1.35,3.1,n)**1.0; a0=q.uniform(0,TAU,n); z0=q.normal(size=n)*.07; sz=.004+.014*q.random(n)**2; w=1.5*r0**-1.5; RM=2.45; dl=q.uniform(0,.9,n); tilt=Rz(-.16)@Rx(.14); am=lambda t:-1.05+.42*t; gs=q.normal(size=(n,3)); gs/=np.linalg.norm(gs,axis=1,keepdims=True); hue=q.random((n,1))
    def pos(t): 
        u=ez((t-.15-dl)/1.25)[:]; a=a0+w*t*1.4; da=(am(t)-a+np.pi)%TAU-np.pi; aa=a+da*u; r=lerp(r0,RM,0)*(1-u)+RM*u; sp=.27*(.2+1.2*(1-u)); return np.c_[r*np.cos(aa),z0*(1-u),r*np.sin(aa)]+gs*(sp*u)[:,None],u
    def f(t):
        sc.set(E,Ry(.2*t)); P,u=pos(t); Q,_=pos(t-.045); P=P@tilt[:3,:3].T; Q=Q@tilt[:3,:3].T; g=ez((t-.45)/1.5); c=(tilt@np.r_[RM*np.cos(am(t)),0,RM*np.sin(am(t)),1])[:3]; x=ez((t-1.35)/1.0); Mm=T(*c)@Ry(1.2+.3*t); sc.set(MO,Mm@Sc(max(1e-3,.29*np.cbrt(g)*(1 if x>.0 else .99)))); sc.set(MH,Mm@Sc(max(1e-3,.292*np.cbrt(g)*(1-.05*x)))); sc.I['emit'][MH]=1.0*(1-x); sc.show(MH,x<.98); p=curve((0,(-.6,1.7,5.4)),(k.dur+.4,(1.1,.75,4.9)))(t)+hand(t,.012); at=curve((0,(.0,.0,0)),(k.dur+.4,(.72,-.05,.6)))(t); sc.light(0,'sun',dir=(-.55,.45,.62),col='#fff0dc',power=2.6,rad=.01); sc.light(1,'point',pos=(0,0,0),col='#ff8a3a',power=9,rad=.5,shadow=0); sc.light(2,'point',pos=(4,1.5,-4),col='#8a6aff',power=60,rad=.6,shadow=0); sc.amb('#3a2a4a',.10); keep=u<.995; keep&=(np.linalg.norm(P-c,axis=1)>.0); hc=np.exp(-t*.5); col=lerp(srgb('#8a7a80')*.9,srgb('#ff9a4a')*2.6,(np.clip(hc*1.15-hue*.55,0,1))); al=.95*(1-.9*ez((t-1.7)/.8)*(1-u)); PP=particles(P[keep],Q[keep],sz[keep],col[keep],1.,False); PP['a']=al[keep]; sc.grade(expo=1.+1.1*np.exp(-t*4.5)); sc.look(p,at,38,ap=1.6,foc=np.linalg.norm(p-c)); sc.parts=allparts(starparts(ST,p),PP)
    return sc,f
@shot('f13c','f13',6.35)
def f13c(k):
    """what stayed behind, sank"""
    sc=k.scene(); sc.env('#02030a','#0c0a18','#02030a',k=1.); m=sc.mat; hotm=lambda h,s_,e_:m(MOLTEN,scale=s_,bump=.06,rough=.4,p=(h,.30),emit=e_); E=CutEarth(sc,looks=dict(crust=hotm(.34,12,.8),oliv=hotm(.36,8,.8),ring=hotm(.36,8,.8),brid=hotm(.36,6,.8),outer=hotm(.72,5,.7)),outside=False); sh=geo.lathe(np.c_[np.sin(np.linspace(1e-4,np.pi-1e-4,90)),np.cos(np.linspace(1e-4,np.pi-1e-4,90))],120,80,np.pi/2,2*np.pi); E.G.append(sc.inst(sc.mesh(sh),mat=hotm(.45,3.4,1.))); vm=m(CLAY,VIO[0],scale=6,bump=.40,rough=.32,spec=.9,p=(.55,),ecol='#a040ff',emit=.12); q=np.random.default_rng(8); rk=[sc.mesh(geo.rock(1.,i,26,.45)) for i in range(6)]; L_=[]
    for j in range(2):
        for i in range(34): a1=(.62 if j==0 else .72)*np.pi+q.normal()*.16; a0=a1+q.normal()*.34; L_.append((sc.inst(rk[i%6],mat=vm),j,a0,a1,q.uniform(.0,.75),q.uniform(.035,.085),q.normal(size=3),q.uniform(.00,.15)))
    M0=T(0,0,0)@Ry(-np.pi/4)@Sc(1.6)
    def f(t):
        E.place(M0)
        for i,j,a0,a1,dl,s_,ax,hh_ in L_:
            u=ez5((t-dl*.55-.05)/1.9); r=lerp(.985,.560+hh_,u); a=lerp(a0,a1,u); a=np.clip(a,.12,np.pi-.12); az=0. if j==0 else np.pi/2; off=.035; P=V3(np.sin(a)*r,np.cos(a)*r,off) if j==0 else V3(off,np.cos(a)*r,np.sin(a)*r); st=1+.5*np.sin(np.pi*u); d_=V3(np.sin(a),np.cos(a),0) if j==0 else V3(0,np.cos(a),np.sin(a)); sc.set(i,M0@T(*P)@frame_to(d_)@Sc(s_*(1.1),s_*st*.8,s_*(1.1))@axang(ax,1.+u*1.5))
        p=curve((0,(.5,1.35,5.2)),(k.dur+.4,(-.2,.1,3.9)))(t)+hand(t,.01); at=curve((0,(0,.10,0)),(k.dur+.4,(0,-.35,.2)))(t); sc.light(0,'point',pos=(-3.4,4.2,4.6),col='#ffe6c8',power=120,rad=.4); sc.light(1,'point',pos=(3.4,1.4,-3.),col='#6a8aff',power=70,rad=.4); sc.light(2,'point',pos=(0,-.8,2.6),col='#c08aff',power=16,rad=.3,shadow=0); sc.amb('#6a3a4a',.16); sc.look(p,at,36,ap=2.4,foc=np.linalg.norm(p-at)-.4); sc.parts=None
    return sc,f
@shot('f14','f14',-.45)
def f14(k):
    """another world, buried inside this one"""
    sc=k.scene(); sc.env('#02030a','#0a0a20','#03030a',k=1.); D=Deep(sc,emit=.35); m=sc.mat; gh=sc.inst(sc.mesh(lumpy(7,110,.03,1.8,34)),mat=m(CLAY,'#c8a0ff',flags=GLASS),mask=1); c1=k.card('f14',1); q=np.random.default_rng(4); n=2600; j=q.integers(0,2,n); C2=[ll(*AFC),ll(*PAC)]; P0=np.array([C2[i] for i in j])+q.normal(size=(n,3))*.36; P0/=np.linalg.norm(P0,axis=1,keepdims=True); P0*=q.uniform(.57,.68,(n,1)); g=q.normal(size=(n,3)); g/=np.linalg.norm(g,axis=1,keepdims=True); P1=g*.765*(1+.02*q.normal(size=(n,1))); dl=q.uniform(0,.8,n); ST=stars(900,8,k=.8); A0=np.arctan2(ll(*AFC)[0],ll(*AFC)[2]); e=Explorer(sc,.030,res=.02); rm=m(CLAY,'#d8b0ff',ecol='#c080ff',emit=2.4); eq=[sc.inst(sc.mesh(geo.torus(.775,.0028,160,6)),mat=rm) for _ in range(3)]
    def f(t):
        M=Rx(.14)@Ry(1.25+.10*t-A0); D.place(M); x=clamp((t-c1-.35-dl)/1.5); u=(x*x*(3-2*x))[:,None]; w=.12*np.sin(np.pi*u); P=P0*(1-u)+P1*u; P*=(1+w); R=M[:3,:3]; P=P@R.T; vis=ez((t-c1-.2)/.5); gl=ez((t-c1-1.4)/1.2); sc.show(gh,False)
        for i,i_ in enumerate(eq): sc.set(i_,M@[np.eye(4),Rx(np.pi/2),Rz(np.pi/2)@Ry(.5)][i]@Sc(max(1e-3,gl))); sc.show(i_,gl>.01); sc.I['emit'][i_]=gl
        sc.I['emit'][D.b[0]]=sc.I['emit'][D.b[1]]=1+2.2*bump(t,c1-.2,c1+.4,c1+1.5,c1+3); ap=k.dur-2.; dv=ein((t-ap)/2.1,2); p=curve((0,(.1,.35,3.5)),(ap,(-.25,.42,2.9)),(k.dur+.5,(-.05,.25,1.6)))(t)+hand(t,.008); sc.light(0,'point',pos=(-3.6,3.2,3.2),col='#ffe6c8',power=60*(1-.5*gl),rad=.4); sc.light(1,'point',pos=(3.4,1.4,-3.),col='#6a8aff',power=60,rad=.4); sc.light(2,'point',pos=(.0,.0,1.9),col='#c08aff',power=5+4*gl,rad=.3,shadow=0); sc.amb('#4a3a6a',.20); sc.set(gh,M@Sc(.77)); sc.grade(expo=1-.0*gl); sc.look(p,(0,0,0),36,ap=2.4,foc=np.linalg.norm(p)-.65); e.pose(T(0,-20,0),floaty(t),t); sc.parts=allparts(starparts(ST,p),particles(P,None,.0052,srgb('#c890ff')*2.4*(.35+.65*vis)*(.6+.4*np.sin(t*3+dl*20))[:,None],.85*vis,True) if vis>.01 else None)
    return sc,f
