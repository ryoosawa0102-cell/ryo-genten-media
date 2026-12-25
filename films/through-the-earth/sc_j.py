"""Forty-two minutes, five times over."""
from assets import *
from film import shot
from sc_c import streaks,Marks
from sc_a import Drum,clockvals
from sc_f import card,card_at,LOUNGE
from sc_g import Iron,Lines,sparks,moltenm
from sc_h import Section,rim
from sc_i import GOLD,things
import physics
LON,TOK,PAR=(51.5,-.13),(35.68,139.69),(48.86,2.35)
def loco():
    """a wooden toy train of three pieces along +x, standing on y=0, about 1 unit long: (paint, wood, brass, black)"""
    red,wd,br,bk=[],[],[],[]
    wheel=lambda x,z,r:xf(geo.cyl(r,.035,24,.006),T(x,r,z)@Rx(np.pi/2))
    red+=[xf(geo.box(.30,.05,.17,.01),T(.36,.085,0)),xf(geo.cyl(.068,.20,30,.01),T(.40,.185,0)@Rz(np.pi/2)),xf(geo.box(.12,.17,.16,.012),T(.255,.195,0))]; bk+=[xf(geo.box(.15,.022,.20,.008),T(.255,.29,0)),xf(geo.lathe([(0,.09),(.028,.09),(.020,.05),(.020,0),(0,0)],20,40),T(.46,.245,0)),xf(geo.sphere(.030,16),T(.375,.258,0))]; br+=[xf(geo.cyl(.070,.018,30,.004),T(.505,.185,0)@Rz(np.pi/2)),xf(geo.sphere(.022,14),T(.525,.185,0))]
    for x in (.27,.36,.45): bk+=[wheel(x,.092,.042),wheel(x,-.092,.042)]
    for c0,box in ((-.02,wd),(-.34,wd)):
        box+=[xf(geo.box(.27,.04,.16,.01),T(c0,.082,0))]; wd+=[xf(geo.box(.25,.09,.016,.004),T(c0,.145,z)) for z in (-.072,.072)]+[xf(geo.box(.016,.09,.15,.004),T(c0+x,.145,0)) for x in (-.122,.122)]; bk+=[wheel(c0+x,z,.036) for x in (-.085,.085) for z in (-.088,.088)]; br+=[xf(geo.cyl(.010,.07,10),T(c0+.158,.082,0)@Rz(np.pi/2))]
    return merge(*red),merge(*wd),merge(*br),merge(*bk)
class Train:
    def __init__(s,sc,k=1.):
        m=sc.mat; s.sc=sc; s.k=k; a,b,c,d=loco(); s.i=sc.inst(sc.mesh(merge(withmat(a,m(CLAY,'#d8342a',scale=9,bump=.03,rough=.4,spec=.5,p=(.06,))),withmat(b,m(WOOD,'#e2ae66','#a8702e',scale=5,bump=.05,rough=.5,spec=.35)),withmat(c,m(METAL,'#ecc070','#a87430',metal=1,rough=.22,spec=1.1,scale=12,bump=.02)),withmat(d,m(CLAY,'#23262e',scale=9,rough=.4,spec=.5)))))
        q=np.random.default_rng(2); L=[]; 
        for c0 in (-.02,-.34):
            for j in range(3): L.append(xf(peg_geo(*(('#2f7aa8','#e9b98c','#26303a'),('#e0a020','#c98f62','#8a4a2a'),('#5a8a3c','#f0c8a0','#d8b060'),('#8a4a8a','#8a5a3a','#1c1c20'),('#f0ead8','#c98f62','#2a2a34'),('#c8452f','#f0c8a0','#5a3a22'))[len(L)]),T(c0-.075+.075*j,.10,.02*(-1)**j)@Ry(np.pi/2+q.normal()*.3)@Sc(.155)))
        s.p=sc.inst(sc.mesh(merge(*L)),mat=m(CLAY,'#ffffff',scale=9,rough=.8,sss=.2,p=(.05,),flags=VCOL))
    def at(s,M): s.sc.set(s.i,M@Sc(s.k)); s.sc.set(s.p,M@Sc(s.k))
def rails(L,k=1.,gap=.092,n=None):
    """track along x from 0 to L: (rails, sleepers)"""
    n=n or int(L/(.085*k)); return merge(*[xf(geo.box(L,.010*k,.012*k,0.),T(L/2,-.004*k,z*k)) for z in (gap,-gap)]),merge(*[xf(geo.box(.030*k,.012*k,.27*k,.002*k),T(L*(i+.5)/n,-.016*k,0)) for i in range(n)])
def bigben():
    st,go,dk=[],[],[]; st+=[xf(geo.box(.30,1.55,.30,.012),T(0,.775,0)),xf(geo.box(.37,.40,.37,.015),T(0,1.62,0)),xf(geo.box(.40,.05,.40,.01),T(0,1.84,0))]+[xf(geo.box(.035,1.5,.02,.004),T(x,.75,z)) for x in (-.10,0,.10) for z in (-.155,.155)]+[xf(geo.box(.02,1.5,.035,.004),T(z,.75,x)) for x in (-.10,0,.10) for z in (-.155,.155)]
    dk+=[geo.lathe([(.25,1.86),(.17,2.06),(.10,2.10),(.10,2.18),(.015,2.55),(0,2.55)][::-1],4,10)]; dk[0]=xf(dk[0],Ry(np.pi/4)); go+=[xf(geo.sphere(.03,12),T(0,2.57,0))]; fa=[xf(geo.cyl(.135,.02,40,.004),T(0,1.62,.19)@Rx(np.pi/2)),xf(geo.cyl(.135,.02,40,.004),T(.19,1.62,0)@Rz(np.pi/2))]; h=[xf(geo.box(.012,.10,.008,0.),T(0,1.66,.204)),xf(geo.box(.070,.012,.008,0.),T(.03,1.62,.204))]
    return color(merge(*st),srgb('#d8b878')),color(merge(*dk,*h),srgb('#3a4650')),color(merge(*fa),srgb('#fff8e4')),color(merge(*go),srgb('#e8b040'))
def eiffel(H=2.3):
    """four curved lattice legs, two decks, a mast"""
    w=lambda y:.60*(1-y/H)**2.1*.92+.035; L=[]; ys=np.r_[np.linspace(0,.55,6),np.linspace(.62,1.05,5),np.linspace(1.12,H*.93,13)]; c=lambda y,a,b:(a*w(y),y,b*w(y))
    for a in (1,-1):
        for b in (1,-1): L.append(geo.tube([c(y,a,b) for y in ys],np.linspace(.030,.012,len(ys)),6))
    for y0,y1 in zip(ys[:-1],ys[1:]):
        for (a,b),(e,f) in (((1,1),(-1,1)),((-1,1),(-1,-1)),((-1,-1),(1,-1)),((1,-1),(1,1))):
            if y0<.5: # the open legs: braces stay close to the corner
                q=.42; P=lambda y,a,b,e,f,u:np.array(c(y,a,b))*(1-u)+np.array(c(y,e,f))*u; L+=[geo.tube([P(y0,a,b,e,f,0),P(y1,a,b,e,f,q*.6)],.009,4),geo.tube([P(y0,e,f,a,b,0),P(y1,e,f,a,b,q*.6)],.009,4),geo.tube([P(y0,a,b,e,f,q*.55),P(y1,a,b,e,f,q*.55)],.012,4),geo.tube([P(y0,e,f,a,b,q*.55),P(y1,e,f,a,b,q*.55)],.012,4)]
            else: L+=[geo.tube([c(y0,a,b),c(y1,e,f)],.008,4),geo.tube([c(y0,e,f),c(y1,a,b)],.008,4)]
    for y,h in ((.58,.06),(1.08,.05),(H*.93,.05)): L.append(xf(geo.box(2*w(y)+.08,h,2*w(y)+.08,.008),T(0,y,0)))
    for i in range(4): u=np.linspace(0,np.pi,16); L.append(xf(geo.tube(np.c_[.40*np.cos(u),.10+.38*np.sin(u),np.full(16,w(.3))],.013,5),Ry(i*np.pi/2)))
    L.append(geo.tube([(0,H*.93,0),(0,H*1.06,0)],.012,6)); return color(merge(*L),srgb('#8a5a38'))
def pagoda():
    r,w=[],[]; y=0
    for i in range(5): s_=.36-.045*i; w.append(xf(geo.box(s_*1.05,.20,s_*1.05,.008),T(0,y+.10,0))); g=geo.lathe([(s_*1.32,y+.20),(s_*1.36,y+.235),(s_*.95,y+.29),(s_*.62,y+.36),(0,y+.36)][::-1],4,20); r.append(xf(g,Ry(np.pi/4))); y+=.34
    r.append(geo.tube([(0,y,0),(0,y+.42,0)],.012,8)); r+=[xf(geo.torus(.03-.003*i,.007,16,8),T(0,y+.10+.06*i,0)) for i in range(4)]; return color(merge(*w),srgb('#d8452f')),color(merge(*r),srgb('#33404a'))
def tokyotower(H=2.):
    g=eiffel(H); V=g['V']; k=np.floor(V[:,1]/H*7)%2; return dict(g,C=np.where(k[:,None]>0,srgb('#f6f0e6'),srgb('#e8502a')))
def fuji(): 
    g=geo.lathe([(.09,.62),(.10,.66),(.13,.66),(.24,.48),(.48,.22),(.80,.05),(1.05,-.02)],60,50); V=g['V']; n=geo.fbm(V*(9,2,9),3,4); return dict(g,C=np.where((V[:,1]>.40+.22*n)[:,None],srgb('#fbfdff'),srgb('#5a78a0')))
@shot('j1','@j',0.)
def j1(k):
    """the same fall, seen the other way up"""
    sc=k.scene(); I=Iron(sc,31,n=11,floor=0.); e=I.e; v=17.; cam=curve((0,(.8,-1.8,2.2)),(2.6,(1.3,-.2,2.5)),(k.dur+.5,(-.5,.9,2.8)))
    def f(t):
        I.step(t,-v*t); lz=ez5((t-.9)/2.0); fl=floaty(t,4); r={j:fl.get(j,np.eye(4)) for j in fl}; q=dict(LOUNGE); q['knR']=Rx(1.55+.26*np.sin(t*4.)); q['foR']=Rx(.2+.3*np.sin(t*4.+.5)); po=slerp_pose(r,q,lz); e.pose(T(0,.05*np.sin(t),0)@Ry(.5+.07*t)@Rx(lerp(-1.0,-1.25,lz)),po,t,wind=.85); p=cam(t)+hand(t,.035); I.air(p); sc.light(1,'point',pos=(6,-26,-6),col='#ffb040',power=2200,rad=4.); sc.look(p,(0,.10,0),54,np.pi*(1-ez5((t-.15)/1.9)),ap=2.,foc=np.linalg.norm(p)); sc.parts=I.parts(t,lambda z:-v*z)
    return sc,f
def slerp_pose(a,b,u):
    """blend two poses joint by joint"""
    from scipy.spatial.transform import Rotation as R_,Slerp
    o={}
    for j in set(a)|set(b): A=a.get(j,np.eye(4)); B=b.get(j,np.eye(4)); M=np.eye(4); M[:3,:3]=Slerp([0,1],R_.from_matrix(np.stack([A[:3,:3],B[:3,:3]])))(float(clamp(u))).as_matrix(); o[j]=M
    return o
def tubeglass(L,R,n=40): g=geo.cyl(R,L,n,None) if False else geo.lathe([(R,L/2),(R,-L/2)],n,80); return xf(g,Rz(-np.pi/2)@T(0,L/2,0))
def chordframe(a,b):
    """x from a to b, y outwards, z towards the viewer"""
    A,B=ll(*a),ll(*b); up=A+B; up/=np.linalg.norm(up); x=B-A; x/=np.linalg.norm(x); return A,B,x,up,np.cross(x,up)
@shot('j2','j2',-.45)
def j2(k):
    """the tunnel slides away from the middle"""
    sc=k.scene(); m=sc.mat; G=GlassGlobe(sc,tint='#b8dcff',emit=.05); A,B,x,up,z=chordframe(LON,TOK); th=Lines(sc,[np.linspace((0,-1,0),(0,1,0),16)],.017,m(CLAY,'#ff9a50',ecol='#ffa040',emit=3.4),10); en=[sc.inst(sc.mesh(geo.sphere(.042,24)),mat=m(CLAY,'#ffe0a0',ecol='#ffc040',emit=4.)) for _ in range(2)]; core=sc.inst(sc.mesh(geo.sphere(.10,40)),mat=m(CLAY,'#ffb070',ecol='#ff9a40',emit=1.6)); st=stars(700,5,R=200.,r=(.1,.35),k=1.); d=Dust(200,3,4,3,r=(.002,.006),col='#cfe0ff',a=.5,k=1.); g0=k.line('j2')+.55; g1=k.dur-.35; n0,s0=V3(0,1,0),V3(0,-1,0); cam=curve((0,z*2.9+V3(0,.2,0)-x*1.0),(k.dur*.5,z*2.7+V3(0,.1,0)-x*.2),(k.dur+.4,z*2.35+up*.55+x*.5))
    def slerp(p,q,u): w=np.arccos(np.clip(p@q,-1,1)); return (np.sin((1-u)*w)*p+np.sin(u*w)*q)/np.sin(w)
    def f(t):
        G.place(np.eye(4)); u=ez5((t-g0)/(g1-g0)); P=slerp(n0,A,min(1,u*1.0)); mid=ll(-28,105); Q=slerp(s0,mid,min(1,u*2)) if u<.5 else slerp(mid,B,u*2-1); th.step(np.linspace(P*1.03,Q*1.03,16)[None]); [sc.set(i,T(*(q*1.03))) for i,q in zip(en,(P,Q))]; sc.set(core,Sc(1.+.05*np.sin(t*3))); p=cam(t)+hand(t,.01); follow(sc,p,(0,0,0),24,30); sc.light(3,'point',pos=(0,0,0),col='#ffb060',power=1.4,rad=.05,shadow=0); sc.env('#04070e','#0a1424','#04070e',k=.7); sc.look(p,up*.12*u,40,ap=2.6,foc=np.linalg.norm(p)-.6); sc.parts=allparts(starparts(st,p),d.parts(t))
    return sc,f
@shot('j2a','j2',2.18)
def j2a(k):
    """as straight as a ruler"""
    sc=k.scene(); m=sc.mat; studio(sc,'#0a1020','#1a2c48',y=-6.,R=16.,floor=False,k=.7); A,B,x,up,z=chordframe(LON,TOK); R_=np.eye(4); R_[0,:3]=x; R_[1,:3]=up; R_[2,:3]=z; S=Section(sc,lid=True,rot=R_); h=np.arccos(A@B)/2; a,b=rim(-h),rim(h); L_=np.linalg.norm(b-a); Z=.085; ln=Lines(sc,[np.linspace(a,b,12)+(0,0,Z)],.014,m(CLAY,GOLD,ecol='#ffc040',emit=3.4),8); ru=sc.inst(sc.mesh(merge(withmat(geo.box(L_*1.22,.13,.008,.002),m(WOOD,'#f0cc92','#c08e4c',scale=8,bump=.03,rough=.5,spec=.4)),withmat(merge(*[xf(geo.box(.004,.045 if i%5 else .075,.002,0.),T(-L_*.58+L_*1.16*i/40,.065-(.0225 if i%5 else .0375),.005)) for i in range(41)]),m(CLAY,'#3a2a1c'))))); pn=[needle(sc,.24,.007,'#e03a24') for _ in range(2)]; cl=card(sc,'LONDON',.075,.42,.13); ct=card(sc,'TOKYO',.075,.37,.13); c1=k.card('j2',1); cam=curve((0,(-.8,1.0,3.5)),(1.6,(-.2,.95,3.2)),(k.dur+.4,(.25,.80,2.35))); at=curve((0,(0,.30,0)),(1.6,(0,.48,0)),(k.dur+.4,(0,.66,0))); d=Dust(200,3,4,3,r=(.002,.006),col='#cfe0ff',a=.5,k=1.)
    def f(t):
        o=ein((t-1.05)/1.15,2); S.place(np.eye(4),T(.4*o,-.3*o,3.4*o)@Rx(-.5*o)); [sc.show(i,o<.97) for i in S.lid]; r=eout((t-1.75)/.65); g=ez((t-2.35)/.65); l=ein((t-3.0)/.6,2); sc.set(ru,T(-1.9*(1-r),a[1]-.075+.3*(1-r)+1.1*l,Z+.02+.5*(1-r)+.5*l)@Rz(.35*(1-r)+.25*l)); sc.show(ru,t>1.7); q=np.linspace(0,max(g,1e-3),12)[:,None]; ln.step((a*(1-q)+b*q+(0,0,Z))[None],.014 if g>0 else 1e-6); p=cam(t)+hand(t,.01)
        for j,(q_,w,i,c) in enumerate(((a,c1-.05,pn[0],cl),(b,c1+.45,pn[1],ct))): n=q_/np.linalg.norm(q_); an=(-h,h)[j]; [sc.set(i_,Rz(-an)@T(0,1.+.6*(1-ein((t-w)/.28,2)),.05)) for i_ in (i,)]; sc.show(i,t>w); kk=max(1e-4,back((t-w-.25)/.35,1.5)); P=n*1.35+(0,0,.12); zv=p-P; zv/=np.linalg.norm(zv); xv=np.cross((0,1,0),zv); xv/=np.linalg.norm(xv); M=np.eye(4); M[:3,0]=xv; M[:3,1]=np.cross(zv,xv); M[:3,2]=zv; M[:3,3]=P; card_at(sc,c,M@Sc(kk),.075); [sc.show(i_,t>w+.25) for i_ in c]
        follow(sc,p,(0,.5,0),30,28); sc.look(p,at(t),40,ap=2.6,foc=np.linalg.norm(p-V3(0,.7,.05))); sc.parts=d.parts(t)
    return sc,f
class Chord:
    """the planet cut along the great circle of two towns, the tunnel lying on the cut"""
    def __init__(s,sc,a,b,k=.135):
        m=sc.mat; s.sc=sc; A,B=ll(*a),ll(*b); up=A+B; up/=np.linalg.norm(up); x=B-A; x/=np.linalg.norm(x); z=np.cross(x,up); R_=np.eye(4); R_[0,:3]=x; R_[1,:3]=up; R_[2,:3]=z; s.S=Section(sc,rot=R_); s.h=np.arccos(np.clip(A@B,-1,1))/2; s.k=k; s.A=rim(-s.h); s.B=rim(s.h); s.L=np.linalg.norm(s.B-s.A); s.y=s.A[1]; s.z=.12; rl,sl=rails(s.L,k); M=T(s.A[0],s.y,s.z); s.fix=[sc.inst(sc.mesh(rl),mat=m(METAL,'#d8dee6','#8e98a4',metal=1,rough=.25,spec=1.,scale=20,bump=.01)),sc.inst(sc.mesh(sl),mat=m(WOOD,'#8a5a34','#4a2c16',scale=20,bump=.06,rough=.6)),sc.inst(sc.mesh(tubeglass(s.L,.062)),mat=m(CLAY,'#cfe8ff',flags=GLASS),mask=1)]; s.M=M; s.T=Train(sc,k)
    def place(s,u,extra=None):
        """u: 0 at the first town, 1 at the second"""
        s.S.place(np.eye(4)); [s.sc.set(i,s.M) for i in s.fix[:2]]; s.sc.set(s.fix[2],s.M@T(0,.018,0)); s.p=s.A+V3(1,0,0)*lerp(.075,s.L-.075,u)+V3(0,0,s.z); s.T.at(T(*s.p))
@shot('j2b','j2',6.10)
def j2b(k):
    """downhill to the middle, uphill to Tokyo"""
    sc=k.scene(); m=sc.mat; studio(sc,'#0a1020','#1a2c48',y=-6.,R=16.,floor=False,k=.7); C=Chord(sc,LON,TOK); vm=m(CLAY,'#ffffff',scale=8,bump=.05,rough=.75,spec=.2,sss=.1,p=(.06,),flags=VCOL); h=C.h
    def town(geos,a,k_,dx=0.): M=Rz(-a-dx)@T(0,1.,C.z*.55)@Sc(k_); [sc.inst(sc.mesh(g),M,mat=vm) for g in geos]
    town(bigben(),-h,.105,-.030); town([house(3,'#f0e2c4','#c8452f')],-h,.10,.085); town([house(5,'#dfeaf0','#3a5a78')],-h,.10,-.16); town([house(8,'#f2d8b0','#8a4a2a')],-h,.10,-.25); town([tokyotower()],h,.115,.035); town(pagoda(),h,.15,.16); town([fuji()],h,.16,-.17); town([house(9,'#f0e8dc','#33404a')],h,.10,.27)
    for j,(a,g) in enumerate(((-.42,tree(1,1.)),(-.30,tree(2,1.2)),(-.12,tree(3,1.)),(-.05,tree(4,1.3)),(.12,tree(5,1.1)),(.24,tree(6,1.)))): town([g],a,.075)
    town([fuji()],.36,.13); c2=k.card('j2',2); c3=k.card('j2',3); t0=c2+1.75; t1=c3-.35; u=lambda t:.5-.5*np.cos(np.pi*clamp((t-t0)/(t1-t0))); st=stars(500,6,R=120.,r=(.06,.2),k=1.); d=Dust(160,2,3,3,r=(.0015,.004),col='#ffe8c8',a=.5,k=1.); cd=keys((0,1.15),(t0,.62),(t0+1.6,.78),((t0+t1)/2,1.02),(t1-.9,.74),(t1+.2,.70),(k.dur+.2,.92))
    def f(t):
        q=u(t); C.place(q); p0=C.p; n=p0*(1,1,0); n/=np.linalg.norm(n); ah=V3(1,0,0); p=p0+V3(0,0,1.)*cd(t)+n*(.20+.10*np.sin(t*.5))-ah*.10+hand(t,.004); at=p0+n*.085+ah*lerp(.03,-.02,q); w=clamp((t-t0)/(t1-t0)); sc.light(0,'point',pos=p+n*.55-ah*.5,col='#ffe6c4',power=2.3*(cd(t)/.8)**2,rad=.10); sc.light(1,'point',pos=p0+n*.62+ah*.5+V3(0,0,-.1),col='#8ab8ff',power=1.1,rad=.08); sc.light(2,'point',pos=p0-n*.4+V3(0,0,.55),col='#ff9a50',power=.35,rad=.1,shadow=0); sc.amb('#5a74a8',.16); sc.look(p,at,42,ap=2.4,foc=np.linalg.norm(p-p0),up=n); V=(u(t)-u(t-1/24))*24*C.L; q_=np.random.default_rng(4).uniform(-1,1,(26,3)); xx=(q_[:,0]*.8-t*V*1.6)%1.6-.8; P=np.c_[p0[0]+xx,p0[1]+.018+.045*q_[:,1],p0[2]+.045*q_[:,2]]; ok=(P[:,0]>C.A[0]+.05)&(P[:,0]<C.B[0]-.05); sp=particles(P[ok],P[ok]+(V*.05,0,0),.0011,srgb('#cfe8ff')*1.6*clamp(V/1.2),.9,True) if V>.05 and ok.any() else None; sc.parts=allparts(starparts(st,p),d.parts(t,c=p0),sp)
    return sc,f

def slab(sc,Rc,a,th,cols,x=0.,n=60):
    """a slice of ground with a curved top: cols = [(colour, depth from, depth to)]"""
    from sc_i import sector
    return merge(*[withmat(sector(Rc-d1,Rc-d0,a*2,th,.012,n),sc.mat(CLAY,c,scale=2.4,bump=.22,rough=.85,spec=.1,p=(.30,),sss=.05)) for c,d0,d1 in cols])
def bus():
    g=[color(geo.box(.46,.30,.16,.02),srgb('#c8281e')),*[color(xf(geo.box(.085,.07,.168,.004),T(-.15+.10*i,y,0)),srgb('#dff0ff')) for i in range(4) for y in (-.02,.085)],*[color(xf(geo.cyl(.045,.17,20,.006),T(x,-.15,0)@Rx(np.pi/2)),srgb('#20242c')) for x in (-.14,.14)]]; return xf(merge(*g),T(0,.195,0))
@shot('j3','j3',-.45)
def j3(k):
    """London to Paris: a shallow one, and a slow one"""
    sc=k.scene(); m=sc.mat; Rc=9.; C0=T(0,-Rc,0); a=.40; th=2.4; sc.inst(sc.mesh(slab(sc,Rc,a+.10,th,[('#6a9a40',0,.07),('#8a6238',.07,.42),('#6e4a2c',.42,.85),('#8a5a34',.85,1.30),('#54382a',1.30,1.9)])),C0); vm=m(CLAY,'#ffffff',scale=6,bump=.06,rough=.75,spec=.2,sss=.1,p=(.06,),flags=VCOL); F=th/2; put=lambda g,an,k_,z=-.35,ry=0.:sc.inst(sc.mesh(g if isinstance(g,dict) else merge(*g)),C0@Rz(-an)@T(0,Rc-.01,z)@Ry(ry)@Sc(k_),mat=vm)
    put(bigben(),-.335,.72,-.35,.35); put(bus(),-.285,.62,.45,.1); put(house(3,'#f0e2c4','#c8452f'),-.42,.62,-.2,.2); put(house(5,'#dfeaf0','#3a5a78'),-.24,.58,-.6); put(house(8,'#e8c8a0','#8a4a2a'),-.46,.55,.5,.4); put(eiffel(),.335,.86,-.35,.3); put(house(2,'#f4ead6','#5a6a7a'),.25,.60,-.5,-.2); put(house(6,'#f0dcc0','#46586a'),.43,.62,-.3,-.3); put(house(7,'#ece0cc','#5a6a7a'),.455,.5,.5,-.3); [put(tree(i,1.),an,.42,z) for i,(an,z) in enumerate(((-.19,-.2),(-.21,.6),(.17,-.4),(.20,.55),(.225,.1),(.385,.6),(-.375,.75)))]
    wt=m(WATER,'#2a78a8','#0c3a5c','#d8f0ff',scale=3.2,bump=.35,rough=.08,spec=1.,p=(1.,),flags=REFL); from sc_i import sector; sc.inst(sc.mesh(sector(Rc-.34,Rc+.012,.25,th+.02,.0,40)),C0,mat=wt); bo=[put(boat(1.),0.,.42,-.2),put(boat(1.),0.,.30,.5)]; A,B=(C0@Rz(a*.835)@T(0,Rc,F))[:3,3],(C0@Rz(-a*.835)@T(0,Rc,F))[:3,3]; L=np.linalg.norm(B-A); kt=.50; Zt=F+.10; rl,sl=rails(L,kt); M=T(A[0],A[1]-.10,Zt); sc.inst(sc.mesh(rl),M,mat=m(METAL,'#d8dee6','#8e98a4',metal=1,rough=.25,spec=1.,scale=20,bump=.01)); sc.inst(sc.mesh(sl),M,mat=m(WOOD,'#8a5a34','#4a2c16',scale=9,bump=.06,rough=.6)); sc.inst(sc.mesh(tubeglass(L,.20)),M@T(0,.07,0),mat=m(CLAY,'#cfe8ff',flags=GLASS),mask=1); tr=Train(sc,kt); l1=card(sc,'LONDON',.15,.86,.26); l2=card(sc,'PARIS',.15,.70,.26); card_at(sc,l1,T(A[0]+.35,A[1]-1.02,F+.06),.15); card_at(sc,l2,T(B[0]-.35,B[1]-1.02,F+.06),.15); cl=[sc.inst(sc.mesh(cloud(j,18,1.5)),mat=m(CLAY,'#ffffff',scale=2.,bump=.3,rough=1.,sss=.5,emit=.15)) for j in range(4)]; t0=k.line('j3')+.35; t1=k.card('j3',1)-.10; cam=curve((0,(-2.6,.9,6.3)),(k.dur*.5,(-.2,.8,6.5)),(k.dur+.4,(2.0,.7,6.6))); at=curve((0,(-1.5,.02,0)),(k.dur*.5,(0,-.10,0)),(k.dur+.4,(1.1,-.05,0)))
    def f(t):
        w=clamp((t-t0)/(t1-t0)); u=.5-.5*np.cos(np.pi*w); tr.at(M@T(lerp(.28,L-.24,u),0,0)); day=ez(w); su=V3(lerp(-.75,.8,day),.42+.50*np.sin(np.pi*day),.62); su/=np.linalg.norm(su); wm=1-np.sin(np.pi*day); hz=mix('#8cc8f0','#ffc096',wm*.8); sc.env(mix('#1f68c4','#5a86d0',wm),hz,hz,power=.6,sun=su,haze=.30,disc=1.,k=1.05); sc.light(0,'sun',dir=su,col=mix('#fff0d4','#ffb060',wm),power=4.6,rad=.02); sc.light(1,'sun',dir=(.3,.35,.9),col='#9ac0f0',power=.75,rad=.2,shadow=0); sc.amb('#a8bcd0',.32)
        for j,i in enumerate(cl): sc.set(i,T((j*2.9-4.+7.5*w+.2*t)%11-5.5,2.5+.45*(j%3),-2.4-1.1*(j%2)))
        for j,(i,k_,z,s_) in enumerate(((bo[0],.42,-.2,1.),(bo[1],.30,.55,-1.))): sc.set(i,C0@Rz(-(.07*np.sin(w*5+j*2)))@T(0,Rc+.01+.02*np.sin(t*3+j),z)@Rz(.07*np.sin(t*2.4+j))@Sc(k_))
        p=cam(t)+hand(t,.015); sc.look(p,at(t),40,ap=2.6,foc=np.linalg.norm(p-at(t))-1.0)
    return sc,f
def kitchen(sc,vm):
    """a little house with its front wall off"""
    W,H,D=1.7,1.25,1.3; c=lambda g,h:color(g,srgb(h)); g=[c(xf(geo.box(W,.05,D,.006),T(0,.025,0)),'#c89a62'),c(xf(geo.box(W,H,.05,.006),T(0,H/2,-D/2)),'#f0dcb4'),*[c(xf(geo.box(.05,H,D,.006),T(x,H/2,0)),'#e8c890') for x in (-W/2,W/2)]]
    rf=geo.extrude([np.array([(-W/2-.14,H-.02),(W/2+.14,H-.02),(0,H+.72)])],.06,.006); g+=[c(xf(rf,T(0,0,-D/2)),'#e8c890')]; sl=np.hypot(W/2+.14,.74); an=np.arctan2(.74,W/2+.14); g+=[c(xf(geo.box(sl+.06,.06,D+.18,.010),T(s_*(W/2+.14)/2,H+.36,.02)@Rz(-s_*an)),'#c8452f') for s_ in (-1,1)]+[c(xf(geo.box(.16,.42,.16,.008),T(.48,H+.60,-.3)),'#a85a40')]
    for i in range(9): g.append(c(xf(geo.box(.035,.30,.004,0.),T(-W/2+.12+.18*i,H*.72,-D/2+.028)),'#e2c08a'))
    g+=[c(xf(geo.box(1.05,.42,.36,.010),T(-.26,.26,-D/2+.22)),'#6aa0a8'),c(xf(geo.box(1.09,.03,.40,.006),T(-.26,.485,-D/2+.22)),'#f4ecd8'),*[c(xf(geo.box(.30,.32,.012,.004),T(-.60+.34*i,.26,-D/2+.405)),'#7ab4ba') for i in range(3)],c(xf(geo.box(.34,.95,.36,.014),T(.60,.52,-D/2+.22)),'#f0ece0'),c(xf(geo.box(.015,.30,.02,.003),T(.47,.70,-D/2+.415)),'#8a9098'),c(xf(geo.box(.46,.40,.02,.004),T(-.35,.90,-D/2+.035)),'#8accf0'),*[c(xf(geo.box(a_,b_,.03,.003),T(-.35+x,.90+y,-D/2+.045)),'#ffffff') for a_,b_,x,y in ((.50,.03,0,.20),(.50,.03,0,-.20),(.03,.42,-.24,0),(.03,.42,.24,0),(.02,.40,0,0))]]
    pot=geo.lathe([(.0,.02),(.075,.02),(.080,.03),(.080,.10),(.074,.105),(0,.105)][::-1],24,30); g+=[c(xf(pot,T(-.05,.50,-D/2+.22)),'#d8602a'),c(xf(geo.torus(.018,.006,14,8),T(-.05,.625,-D/2+.22)@Rx(np.pi/2)),'#3a2a20')]
    return sc.inst(sc.mesh(merge(*g)),mat=vm)
def snail():
    s=[]; th=np.linspace(0,TAU*2.6,70); r=.012+.10*(th/th[-1])**1.2; sh=geo.tube(np.c_[r*np.cos(th),r*np.sin(th),0*th],.012+.045*(th/th[-1]),12); body=geo.tube(spline([(-.26,.012,0),(-.12,.03,0),(.06,.035,0),(.17,.05,0),(.215,.12,0)],18),np.r_[np.linspace(.004,.040,7),np.full(8,.040),(.040,.038,.030)],12); ey=[geo.tube([(.215,.14,z*.4),(.245,.21,z)],.006,6) for z in (.018,-.018)]+[xf(geo.sphere(.011,10),T(.245,.215,z)) for z in (.018,-.018)]; return merge(color(xf(sh,T(-.03,.135,0)),srgb('#c8803a')),color(body,srgb('#d8c49a')),color(merge(*ey),srgb('#5a4a34')))
@shot('j4','j4',-.45)
def j4(k):
    """from the kitchen to the house next door, at a snail's pace"""
    sc=k.scene(); m=sc.mat; Rc=26.; th=2.6; C0=T(0,-Rc,0); from sc_h import blades; sc.inst(sc.mesh(slab(sc,Rc,.135,th,[('#5a8a34',0,.045),('#8a6238',.045,.30),('#6e4a2c',.30,.66),('#8a5a34',.66,1.1),('#54382a',1.1,1.5)])),C0); vm=m(CLAY,'#ffffff',scale=6,bump=.05,rough=.75,spec=.2,sss=.1,p=(.05,),flags=VCOL); F=th/2; g=blades(15000,4,-3.3,3.3,-F+.03,F-.03,(.03,.075),lambda x,z:~((abs(x+2.0)<.90)&(z<.75)&(z>-.65))&~((abs(x-2.0)<.72)&(z<.55)&(z>-.75))); g['V'][:,1]+=np.sqrt(Rc*Rc-g['V'][:,0]**2)-Rc; sc.inst(sc.mesh(g),mat=m(CLAY,'#ffffff',rough=.75,spec=.12,sss=.35,flags=VCOL))
    y=lambda x:np.sqrt(Rc*Rc-x*x)-Rc; kit=kitchen(sc,vm); sc.set(kit,T(-2.0,y(2.),.02)@Rz(.077)); sc.inst(sc.mesh(house(6,'#dce8f0','#3a6a8a',1.25,1.05,1.1)),T(2.0,y(2.)-.01,-.1)@Rz(-.077),mat=vm); you=sc.inst(sc.mesh(peg_geo('#e0a020','#e9b98c','#8a4a2a')),mat=vm); nb=sc.inst(sc.mesh(peg_geo('#8a4a8a','#c98f62','#26303a')),mat=vm); X=1.62; A,B=V3(-X,y(X),F),V3(X,y(X),F); L=2*X; cop=m(METAL,'#e08a50','#9a4a20',metal=1,rough=.25,spec=1.1,scale=8,bump=.02); Zt=F+.06; Y0=y(X)-.05; sc.inst(sc.mesh(tubeglass(L,.085)),T(-X,Y0,Zt),mat=m(CLAY,'#cfe8ff',flags=GLASS),mask=1); rg=xf(geo.torus(.088,.014,40,12),Rz(np.pi/2)); [sc.inst(sc.mesh(rg),T(x,Y0,Zt),mat=cop) for x in (-X,-X*.5,0,X*.5,X)]; ma=sc.inst(sc.mesh(geo.sphere(.066,40)),mat=m(CLAY,'#e8402a',scale=14,rough=.15,spec=1.,p=(.35,))); sn=sc.inst(sc.mesh(snail()),mat=vm); fl=[]; q=np.random.default_rng(6)
    for i in range(26): x=q.uniform(-1.0,1.2); z=q.uniform(-1.1,1.1); h=q.uniform(.08,.15); fl+=[color(geo.tube([(x,y(x),z),(x+.01,y(x)+h,z)],.004,5),srgb('#4a8030')),color(xf(geo.sphere(.014,8),T(x+.01,y(x)+h,z)),srgb('#f0b020'))]+[color(xf(geo.sphere(.018,8,.5),T(x+.01+.025*np.cos(a_),y(x)+h,z+.025*np.sin(a_))),srgb(('#fff8ec','#f4a0b8','#ffe070')[i%3])) for a_ in np.arange(6)*TAU/6]
    sc.inst(sc.mesh(merge(*fl)),mat=vm); fc=merge(*[xf(geo.box(.07,.34,.022,.006),T(-.80+.115*i,.17,0)) for i in range(15)],*[xf(geo.box(1.70,.03,.018,.004),T(0,h_,-.014)) for h_ in (.10,.25)]); sc.inst(sc.mesh(fc),T(.0,y(0)-.01,-1.0),mat=m(CLAY,'#f8f4e8',rough=.7)); cl=[sc.inst(sc.mesh(cloud(j+4,18,1.5)),mat=m(CLAY,'#ffffff',scale=2.,bump=.3,rough=1.,sss=.5,emit=.15)) for j in range(4)]; t0=k.line('j4')+.1; t1=k.card('j4',1)-.05; cam=curve((0,(-1.9,.95,4.2)),(k.dur*.45,(-.4,.80,4.4)),(k.dur+.4,(.9,.72,4.6))); at=curve((0,(-1.35,.30,0)),(k.dur*.45,(-.25,.16,0)),(k.dur+.4,(.45,.16,0)))
    def f(t):
        w=clamp((t-t0)/(t1-t0)); u=.5-.5*np.cos(np.pi*w); x=lerp(-X+.10,X-.10,u); sc.set(ma,T(x,Y0-.018,Zt)@Rz(-(x+X)/.066)); xs=lerp(-1.0,1.28,w); sc.set(sn,T(xs,y(xs)+.035,1.05)@Rz(-.02)@Sc(1.15*V3(1+.05*np.sin(t*9),1,1)[0])); sc.set(you,T(-1.45,y(2.)+.03+.02*abs(np.sin(t*3)),.40)@Rz(.06)@Ry(.8)@Sc(.62)); sc.set(nb,T(1.52,y(1.6)+.05*abs(np.sin(t*4))*(t>t1),.70)@Ry(-.6-.25*np.sin(t*1.7))@Sc(.66)); day=ez(w); su=V3(lerp(-.7,.75,day),.45+.45*np.sin(np.pi*day),.62); su/=np.linalg.norm(su); wm=1-np.sin(np.pi*day); hz=mix('#8cc8f0','#ffc096',wm*.8); sc.env(mix('#1f68c4','#5a86d0',wm),hz,hz,power=.6,sun=su,haze=.30,disc=1.,k=1.05); sc.light(0,'sun',dir=su,col=mix('#fff0d4','#ffb060',wm),power=4.6,rad=.02); sc.light(1,'sun',dir=(.3,.35,.9),col='#9ac0f0',power=.75,rad=.2,shadow=0); sc.light(2,'point',pos=(-2.,.95,.05),col='#ffd090',power=1.6,rad=.1); sc.amb('#a8bcd0',.32)
        for j,i in enumerate(cl): sc.set(i,T((j*2.9-4.+7.5*w+.2*t)%11-5.5,2.3+.4*(j%3),-3.4-1.1*(j%2)))
        p=cam(t)+hand(t,.012); sc.look(p,at(t),36,ap=2.8,foc=np.linalg.norm(p-V3(x,Y0,Zt)))
    return sc,f

def fib(n): i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); a=TAU*.618034*i; return np.c_[np.sin(ph)*np.cos(a),np.cos(ph),np.sin(ph)*np.sin(a)]
def glassball(sc,R=1.,tint='#cfe6ff'): return sc.inst(sc.mesh(geo.sphere(R,120)),mat=sc.mat(CLAY,tint,flags=GLASS),mask=1)
@shot('j5','j5',-.45)
def j5(k):
    """a hundred and sixty tunnels from one town: the beads make a sphere that grows until it is the planet"""
    sc=k.scene(); m=sc.mat; studio(sc,'#0a1020','#1c3050',y=-6.,R=16.,floor=False,k=.7); gl=glassball(sc); D=fib(170); A=V3(-.42,.86,.30); A/=np.linalg.norm(A); D=D[(D@A)<.985]; n=len(D); from sc_i import hcp; L0=hcp(.27,.93); do=sc.inst(sc.mesh(merge(*[xf(geo.sphere(.0125,8),T(*p)) for p in L0])),mat=m(CLAY,'#8ab4e8',ecol='#6aa0f0',emit=.55)); c1=k.card('j5',1); t0=c1+.12; t1=t0+2.55; g0=k.line('j5')+1.35; K=14; u=np.linspace(0,1,K)[None,:,None]; ln=Lines(sc,A*(1-u)+D[:,None]*u,.0028,m(CLAY,'#ffffff',ecol='#a8c8ff',emit=.75),4); col=[m(CLAY,c,ecol=c,emit=3.0) for c in ('#ffb040','#ff7a50','#ffd870','#ff5a70')]; bm=sc.mesh(geo.sphere(.021,16)); be=[sc.inst(bm,mat=col[i%4]) for i in range(n)]; st=sc.inst(sc.mesh(geo.sphere(.04,24)),T(*A),mat=m(CLAY,'#ffffff',ecol='#fff0c8',emit=5.)); d=Dust(240,4,5,3,r=(.003,.008),col='#cfe0ff',a=.5,k=1.); cam=lambda t:(lambda a,e,r:V3(r*np.cos(e)*np.sin(a),r*np.sin(e),r*np.cos(e)*np.cos(a)))(-.75+.235*t,.10+.06*t,lerp(3.3,3.05,ez(t/k.dur))); dl=np.linalg.norm(D-A,axis=1)
    def f(t):
        g=ez5((t-g0)/1.1)[None] if np.ndim(t) else np.array([ez5((t-g0-.35*x)/1.0) for x in dl/2]); P=A*(1-u*g[:,None,None])+D[:,None]*u*g[:,None,None]; ln.step(P,.0028*(g>0)+1e-6); w=max(0,(t-t0)/(t1-t0)); x=.5-.5*np.cos(np.pi*w); X=A*(1-x)+D*x; [sc.set(b,T(*q)) for b,q in zip(be,X)]; [sc.show(b,t>g0-.1) for b in be]; p=cam(t)+hand(t,.01); follow(sc,p,(0,0,0),22,30); sc.light(3,'point',pos=A*1.0+(X.mean(0)-A)*.9,col='#ffc070',power=1.6*ez((t-t0)/.6),rad=.3,shadow=0); sc.look(p,(0,.02,0),40,ap=3.,foc=np.linalg.norm(p)-.4); fl=np.exp(-max(0,t-t1)*3.2)*(t>=t1-.04); v=np.sin(np.pi*w)*np.pi/2/(t1-t0); tr=particles(X,A*(1-(x-.05*v))+D*(x-.05*v),.007,srgb('#ffc070')*1.5*min(1,v),.9,True) if w>0 else None; sc.parts=allparts(d.parts(t),tr,particles(D*1.01,None,.10+.10*(1-fl),srgb('#ffd890')*2.6*fl,.9,2) if fl>.01 else None)
    return sc,f
class Plain:
    """a cut planet that is the same all the way through, flat face towards +z"""
    def __init__(s,sc,col='#3a6a8a',rimc='#8ab84a'):
        m=sc.mat; s.sc=sc; g=[withmat(xf(geo.lathe([(0,0),(.975,0),(.978,-.003),(.978,-.02)],180,30),Rx(np.pi/2)),m(CLAY,col,scale=9,bump=.10,rough=.85,p=(.16,))),withmat(xf(geo.lathe([(.972,.010),(.997,.010),(1.,.007),(1.,-.03)],180,30),Rx(np.pi/2)),m(CLAY,rimc,scale=14,bump=.12,rough=.8,p=(.2,)))]; th=np.linspace(1e-4,np.pi-1e-4,60); g.append(withmat(geo.lathe(np.c_[.998*np.sin(th),.998*np.cos(th)],90,80,np.pi,TAU),m(CLAY,rimc,scale=9,bump=.1,rough=.85,p=(.2,)))); s.i=sc.inst(sc.mesh(merge(*g)))
    def place(s,M): s.M=M; s.sc.set(s.i,M)
@shot('j5b','j5',6.22)
def j5b(k):
    """longer, steeper, faster"""
    sc=k.scene(); m=sc.mat; studio(sc,'#0a1020','#1c3050',y=-6.,R=16.,floor=False,k=.7); Pl=Plain(sc); an=np.radians([24,48,78,114,152]); A=rim(-.55,.985,.06); En=[rim(-.55+a,.985,.06) for a in an]; cs=('#7ad0ff','#8aff9a','#ffe060','#ffa040','#ff5a50'); tb=[]
    for E,c in zip(En,cs): L=np.linalg.norm(E-A); d_=(E-A)/L; M=np.eye(4); M[:3,0]=d_; M[:3,1]=np.cross((0,0,1),d_); M[:3,2]=(0,0,1); M[:3,3]=A; sc.inst(sc.mesh(tubeglass(L,.026)),M,mat=m(CLAY,'#cfe8ff',flags=GLASS),mask=1); sc.inst(sc.mesh(xf(geo.box(L,.010,.004,0.),T(L/2,0,-.045))),M,mat=m(CLAY,c,ecol=c,emit=.35)); tb.append(sc.inst(sc.mesh(geo.sphere(.024,24)),mat=m(CLAY,c,ecol=c,emit=2.6)))
    pin=needle(sc,.20,.007,'#e03a24'); [sc.set(i,Rz(.55)@T(0,.985,.05)) for i in ((pin,) if np.isscalar(pin) else pin)]; c2=k.card('j5',2); t0=c2+.50; t1=k.dur-.75; pos=lambda t,E:A+(E-A)*(.5-.5*np.cos(np.pi*clamp((t-t0)/(t1-t0)))); d=Dust(160,3,4,3,r=(.002,.006),col='#cfe0ff',a=.5,k=1.); cam=curve((0,(-.65,.95,1.35)),(t0+.3,(-.45,.85,1.45)),((t0+t1)/2,(-.02,.35,2.65)),(k.dur+.3,(.12,.14,3.25))); at=curve((0,(-.38,.68,0)),(t0+.3,(-.28,.55,0)),((t0+t1)/2,(.0,.14,0)),(k.dur+.3,(.05,-.03,0)))
    def f(t):
        Pl.place(np.eye(4)); R_=[]
        for i,E,c in zip(tb,En,cs):
            X=pos(t,E); sc.set(i,T(*X)); q=np.array([pos(t-j*.018,E) for j in range(20)]); 
            if t0<t<t1+.35: R_.append(particles(q[:-1],q[1:],.013*np.linspace(1,.15,19),srgb(c)*np.linspace(2.4,.1,19)[:,None],.9,True))
            fl=np.exp(-max(0,t-t1)*4)*(t>=t1); 
            if fl>.02: R_.append(particles(E[None],None,.10+.12*(1-fl),srgb(c)*3.*fl,.9,2))
        p=cam(t)+hand(t,.008); follow(sc,p,at(t),24,26); sc.look(p,at(t),40,ap=2.4,foc=np.linalg.norm(p-at(t))); sc.parts=allparts(d.parts(t),*R_)
    return sc,f
@shot('j6','j6',-.45)
def j6(k):
    """an even planet against ours"""
    sc=k.scene(); m=sc.mat; studio(sc,'#0a1020','#1c3050',y=-6.,R=16.,floor=False,k=.7); from sc_i import hcp; X=1.28; P=hcp(.255,.93)@(Rx(.52)@Ry(.37)@Rz(.8))[:3,:3].T; q=np.random.default_rng(3); n=len(P); o=np.argsort(np.linalg.norm(P,axis=1)+q.normal(size=n)*.02); Q=hcp(.128,.60); Q=Q[np.argsort(np.linalg.norm(Q,axis=1))][:n]; w_=m(CLAY,'#8a98ac',scale=9,bump=.05,rough=.6,spec=.3,p=(.10,)); iw=m(METAL,'#ffb060','#c0602a',metal=.8,rough=.3,spec=1.,scale=9,bump=.03,ecol='#ff7a20',emit=.35); sb=sc.mesh(geo.sphere(.066,18)); ax=[np.hypot(p[0],p[2])>.10 for p in P]; [sc.inst(sb,T(-X+p[0],p[1],p[2]),mat=w_) for p,a in zip(P,ax) if a]; H=[sc.inst(sb,mat=iw) for _ in Q]; q0=P[o]
    for x in (-X,X): g=glassball(sc); sc.set(g,T(x,0,0)); sc.inst(sc.mesh(tubeglass(2.02,.055)),T(x,-1.01,0)@Rz(np.pi/2),mat=m(CLAY,'#cfe8ff',flags=GLASS),mask=1)
    be=[sc.inst(sc.mesh(geo.sphere(.05,30)),mat=m(CLAY,'#fff0c0',ecol='#ffe080',emit=4.)) for _ in range(2)]; Dr=[Drum(sc,glow=.34,size=.19) for _ in range(2)]; c1=k.card('j6',1); t0=k.line('j6')-.12; sp=2.05/2531.; prof=physics.fall(physics.R,1.); tp=prof[:,0]; yp=prof[:,1]/physics.R; d=Dust(200,4,5,3,r=(.003,.008),col='#cfe0ff',a=.5,k=1.); cam=curve((0,(-.55,.62,5.1)),(c1-.3,(.25,.45,4.9)),(c1+1.3,(1.05,.30,3.2)),(k.dur+.4,(1.5,.22,2.75))); at=curve((0,(0,.22,0)),(c1-.3,(.1,.20,0)),(c1+1.3,(1.15,.06,0)),(k.dur+.4,(1.26,.02,0)))
    def f(t):
        s_=max(0,t-t0)/sp; ga=ez5((t+.55)/.9)
        for j,i in enumerate(H): B=Q[j]*(1+.012*np.sin(t*7+j)*np.exp(-abs(t-c1-.5)*2)); sc.set(i,T(X,0,0)@T(*lerp(q0[j],B,ga)))
        sc.set(be[0],T(-X,np.cos(np.pi*min(1,s_/2531.)),0)); sc.set(be[1],T(X,float(np.interp(s_,tp,yp)),0)); Dr[0].place(T(-X-.03,1.40,.05)@Rx(-.08),clockvals(s_) if s_<2531 else [4,2,1,1]); Dr[1].place(T(X-.03,1.40,.05)@Rx(-.08),clockvals(s_) if s_<tp[-1] else [3,8,1,1]); p=cam(t)+hand(t,.012); follow(sc,p,at(t),30,34); pu=1+1.6*np.exp(-((t-c1-.9)/.5)**2); sc.light(3,'point',pos=(X,0,.9),col='#ff9a40',power=1.1*pu,rad=.2,shadow=0); sc.look(p,at(t),40,ap=2.8,foc=np.linalg.norm(p-at(t))); fl=[particles(V3(x,-1.,0)[None],None,.35,srgb('#ffe0a0')*3*np.exp(-(s_-T_)*sp*4),.9,2) for x,T_ in ((-X,2531.),(X,tp[-1])) if 0<(s_-T_)*sp<1.2]; sc.parts=allparts(d.parts(t),*fl)
    return sc,f
def satellite():
    go,bl,wh=[],[],[]; go+=[geo.box(.34,.30,.44,.02),xf(geo.cyl(.05,.10,20,.01),T(0,.19,0))]; wh+=[xf(geo.box(.62,.018,.018,.004),T(s_*.42,0,0)) for s_ in (1,-1)]+[xf(geo.lathe([(0,.0),(.10,.02),(.17,.07),(.18,.075),(.10,.03),(0,.012)],36,30),T(0,.24,0)),geo.tube([(0,.24,0),(0,.36,0)],.006,8),xf(geo.sphere(.014,10),T(0,.37,0)),geo.tube([(.1,-.12,-.22),(.16,-.16,-.55)],.005,6),geo.tube([(-.1,-.12,-.22),(-.16,-.16,-.55)],.005,6)]
    for s_ in (1,-1): bl+=[xf(geo.box(.225,.014,.40,.003),T(s_*(.44+.235*i),0,0)) for i in range(3)]; wh+=[xf(geo.box(.012,.016,.41,.0),T(s_*(.323+.235*i),0,0)) for i in range(4)]+[xf(geo.box(.70,.017,.008,0.),T(s_*.675,0,z)) for z in (-.1,0,.1)]
    return merge(*go),merge(*bl),merge(*wh)
@shot('j7','j7',-.45)
def j7(k):
    """forget the tunnels"""
    sc=k.scene(); m=sc.mat; G=GlassGlobe(sc,tint='#b8dcff',emit=.05); q=np.random.default_rng(8); D=fib(56); prs=[(D[a],D[b]) for a,b in q.permutation(56)[:44].reshape(-1,2)]; K=8; u=np.linspace(0,1,K)[:,None]; P0=np.array([a*(1-u)+b*u for a,b in prs]); ln=Lines(sc,P0*1.0,.011,m(CLAY,'#ff9a50',ecol='#ffa848',emit=2.6),8); st=stars(700,5,R=200.,r=(.1,.35),k=1.); c0=k.line('j7'); h=c0+.95; w0=h+.022*np.arange(len(prs)); d=Dust(200,3,4,3,r=(.002,.006),col='#cfe0ff',a=.5,k=1.)
    def f(t):
        G.place(Ry(.9+.10*t)); R_=Ry(.9+.10*t)[:3,:3]; g=ein((t-w0)/.26,2); P=np.array([((a*(1-(x+(1-x)*u))+b*(x+(1-x)*u)) if i%2 else (a*(1-(1-x)*u)+b*(1-x)*u)) for i,((a,b),x) in enumerate(zip(prs,g))]); ln.step(P@R_.T,np.where(g<1,.011,1e-6)); a_=.5-.12*t; p=V3(3.1*np.sin(a_),.55+.1*t,3.1*np.cos(a_))+hand(t,.01); follow(sc,p,(0,0,0),24,30); sc.env('#04070e','#0a1424','#04070e',k=.7); sc.light(3,'point',pos=(0,0,0),col='#ffb060',power=1.2*(1-ez((t-h)/.8)),rad=.2,shadow=0); E=np.array([(b if i%2 else a) for i,(a,b) in enumerate(prs)])@R_.T; x=(t-w0-.24)/.22; ok=(x>0)&(x<1); fl=particles(E[ok]*1.02,None,.03+.09*x[ok],srgb('#ffd8a0')*2.2*(1-x[ok])[:,None],.9,2) if ok.any() else None; sc.look(p,(0,.0,0),40,ap=2.6,foc=np.linalg.norm(p)-.6); sc.parts=allparts(starparts(st,p),d.parts(t),fl)
    return sc,f

def penguin(): b=geo.lathe([(0,1.),(.10,.985),(.17,.92),(.19,.82),(.17,.74),(.25,.58),(.31,.36),(.28,.12),(.18,.02),(0,.0)],40,40); V=b['V']; wh=(V[:,2]>.10)&(V[:,1]<.70)|((V[:,2]>.13)&(V[:,1]<.90)&(V[:,1]>.80)); b=dict(b,C=np.where(wh[:,None],srgb('#fbfaf4'),srgb('#1c222c'))); return merge(b,color(xf(geo.lathe([(0,.13),(.045,0),(0,0)],16,30),T(0,.84,.17)@Rx(np.pi/2)),srgb('#f0a020')),*[color(xf(geo.sphere(.018,10),T(x,.89,.155)),srgb('#ffffff')) for x in (.06,-.06)],*[color(xf(geo.sphere(.10,14),T(s_*.30,.42,0)@Rz(s_*.28)@Sc(.35,2.1,.9)),srgb('#1c222c')) for s_ in (1,-1)],*[color(xf(geo.sphere(.09,12),T(x,.02,.10)@Sc(1,.35,1.5)),srgb('#f0a020')) for x in (.10,-.10)])
def tower(seed):
    q=np.random.default_rng(seed); h=q.uniform(1.2,3.2); w=q.uniform(.34,.55); g=[color(geo.box(w,h,w,.01),srgb(('#d8cdb8','#b8c4d0','#c8a890','#9aa8b8')[seed%4]))]; n=int(h/.16); g+=[color(xf(geo.box(w*1.012,.05,w*.86,0.),T(0,-h/2+.12+.16*i,0)),srgb('#3a5068')) for i in range(n)]+[color(xf(geo.box(w*.86,.05,w*1.012,0.),T(0,-h/2+.12+.16*i,0)),srgb('#3a5068')) for i in range(n)]; g.append(color(geo.tube([(0,h/2,0),(0,h/2+.45*(seed%2),0)],.02,6),srgb('#8a8a8a')) if seed%2 else color(xf(geo.box(w*.5,.12,w*.5,.01),T(0,h/2+.06,0)),srgb('#a89a88'))); return xf(merge(*g),T(0,h/2,0))
@shot('j7b','j7',1.42)
def j7b(k):
    """skimming over the roofs, from pole to pole"""
    sc=k.scene(); m=sc.mat; R=30.; G=Globe(sc,sea='#1f6f9f',h=.010); lens(sc,gimax=40,nsh=1,ngi=1,shutter=.38); q=np.random.default_rng(12); vm=m(CLAY,'#ffffff',scale=2.4,bump=.10,rough=.8,spec=.2,sss=.15,p=(.10,),flags=VCOL); L0=-70.; mt=[]
    for i in range(4): g=geo.lathe([(0,1.),(.10,.86),(.26,.60),(.50,.30),(.80,.06),(.95,-.05),(0,-.05)],56,40); V=g['V']; n_=geo.fbm(V*2.6,4,i+3); V=V*(1+.50*n_[:,None]*(1.02-V[:,1:2])); c=np.where((V[:,1]>.50+.25*n_)[:,None],srgb('#fbfdff'),srgb('#84705e')*(1+.6*n_[:,None])); mt.append(sc.mesh(crease(dict(g,V=V,C=c),30)))
    put=lambda me,lat,lon,kk,ry=0.,h=.008:G.pin(sc.inst(me,mat=vm),lat,lon,h,Ry(ry),kk)
    pg=sc.mesh(penguin()); wav=[]
    for i in range(16): put(pg,q.uniform(-84,-71),L0+q.choice([-1,1])*q.uniform(2.,8.)/max(.10,np.cos(np.radians(77))*1.),q.uniform(.020,.028),q.uniform(0,6)); 
    ic=[sc.mesh(color(geo.rock(1.,i+30,8,.5),srgb('#eef8ff'))) for i in range(3)]; [put(ic[i%3],q.uniform(-66,-57),L0+q.uniform(-10,12),q.uniform(.010,.030),i,.0) for i in range(12)]
    for i in range(46): lat=-52+i*1.32; sd=(-1)**i; put(mt[i%4],lat,L0-1.0+sd*q.uniform(2.6,4.6)+(-1.5 if lat>-18 else 0),q.uniform(.035,.062),i)
    tr=[sc.mesh(tree(j,1.)) for j in range(4)]; [put(tr[i%4],q.uniform(-12,9),L0+q.choice([-1,1])*q.uniform(.6,7),q.uniform(.022,.036),i) for i in range(70)]; [put(tr[i%4],q.uniform(43,58),L0-1+q.choice([-1,1])*q.uniform(.5,7),q.uniform(.020,.032),i) for i in range(60)]
    bo=sc.mesh(boat(1.)); [put(bo,q.uniform(13,37),L0+q.choice([-1,1])*q.uniform(.5,6),q.uniform(.020,.034),q.uniform(0,6),.001) for i in range(20)]; tw=[sc.mesh(tower(i)) for i in range(8)]; [put(tw[i%8],40.6+q.uniform(-1.0,2.2),L0-4.2+q.uniform(-3.4,3.2),q.uniform(.020,.030),q.uniform(-.2,.2)) for i in range(34)]; hs=[sc.mesh(house(j,*c)) for j,c in enumerate((('#f0e2c4','#c8452f'),('#dfeaf0','#2f6a8a'),('#f2d27c','#8a4a2a')))]; [put(hs[i%3],q.uniform(-36,-26),L0+q.uniform(-.5,1.6)*q.choice([-1,1]),q.uniform(.016,.022),q.uniform(0,6)) for i in range(18)]; [put(ic[i%3],q.uniform(72,84),L0+q.uniform(-24,24),q.uniform(.008,.020),i,.002) for i in range(18)]
    fl=sc.inst(sc.mesh(merge(color(geo.tube([(0,0,0),(0,1.,0)],.02,8),srgb('#e8e0d0')),color(xf(geo.box(.42,.26,.02,.004),T(.22,.86,0)),srgb('#d8341f')))),mat=vm); G.pin(fl,89.6,L0,.004,Ry(.4),.050); a,b,c=satellite(); sat=sc.inst(sc.mesh(merge(withmat(a,m(METAL,'#f0b848','#b87820',metal=.9,rough=.30,spec=1.1,scale=14,bump=.25)),withmat(b,m(CLAY,'#1c3c9a',scale=30,rough=.15,spec=1.,p=(.1,))),withmat(c,m(CLAY,'#f2f0ea',rough=.4,spec=.4))))); c1=k.card('j7',1); c2=k.card('j7',2); t0=.0; t1=c2-.12; st=stars(900,3,R=400.,r=(.2,.6),k=1.2)
    lat=lambda t:np.interp(t,TT,LL); TT=np.linspace(-1,k.dur+1,300); w=clamp((TT-t0)/(t1-t0)); LL=-92.+181.6*(w+.03*np.sin(TAU*w)*0); wv=lambda t:1.3*np.sin(t*1.7)+.7*np.sin(t*2.9+1)
    def pt(la,lo): 
        n=ll(min(la,90.) if la<=90 else 180-la,lo if la<=90 else lo+180); return n
    def frame(t):
        la=float(lat(t)); lo=L0+wv(t)*.9*np.cos(np.radians(la))**.5 if abs(la)<89.9 else L0; n=ll(la,lo) if la<=90 else ll(180-la,lo+180); a_=np.radians(la); fw=ll(la+90,L0) if la<=0 else -ll(la-90,L0)*1.; fw=V3(0,1,0)*np.cos(a_)-ll(0,L0)*np.sin(a_); return n,fw/np.linalg.norm(fw)
    hgt=keys((0,.055),(1.4,.050),(3.2,.060),(4.6,.062),(t1,.040),(t1+.6,.075),(k.dur+.3,.16)); back_=keys((0,2.4),(1.2,1.6),(3.,1.8),(t1,1.8),(k.dur+.3,3.4))
    def f(t):
        G.place(Sc(R)); n,fw=frame(t); lev=ez((t-t1)/1.2); sp=n*(R*(1+.034+.035*lev))+fw*7.*ein((t-t1)/1.6,2); n2,_=frame(t+.10); rt=np.cross(fw,n); bank=clamp(((n2-n)@rt)*R*.55,-.6,.6); M=np.eye(4); M[:3,0]=-rt; M[:3,1]=n; M[:3,2]=fw; M[:3,3]=sp; sc.set(sat,M@Rz(-bank)@Rx(.05)@Sc(.80)); n0,f0=frame(t-.05); p=n0*R*(1+float(hgt(t)))-f0*float(back_(t))+rt*.35*np.sin(t*.9)+hand(t,.02)+shake(t%.7,0,.012,.7); at=n*R*(1+.030+.01*lev)+fw*2.6; e0=ll(0,L0+90); su=e0*.62+ll(0,L0)*.55+n*.35; su/=np.linalg.norm(su); sc.env('#0a1c40','#16386c','#0a1c40',k=.85); sc.fog('#7ab4e8',.010,mx=.80,k=.85); sc.light(0,'sun',dir=su,col='#fff0d8',power=4.6,rad=.012); sc.light(1,'sun',dir=-e0*.7+n*.6,col='#6a9ce8',power=1.0,rad=.2,shadow=0); sc.amb('#7a9cc8',.22); sc.look(p,at,62,bank*.35,ap=1.8,foc=np.linalg.norm(p-sp),up=n0); sc.parts=starparts(st,p)
    return sc,f
def orange_geo(seed=2):
    g=geo.sphere(1.,120); V=g['V']; n=geo.fbm(V*1.4,2,seed); d=np.maximum(0,V[:,1]-.90)*1.1; V=V*np.array([1.03,.965,1.03])*(1+.012*n[:,None])-np.c_[0*d,d*.8,0*d]; l=geo.extrude([np.c_[.115*np.sin(np.linspace(0,np.pi,12)),np.linspace(0,.62,12)].tolist()+np.c_[-.115*np.sin(np.linspace(0,np.pi,12))[::-1],np.linspace(0,.62,12)[::-1]].tolist()[1:-1]],.012,.0); LV=l['V']; LV=np.c_[LV[:,0],LV[:,2]+.16*np.sin(LV[:,1]*2.6),LV[:,1]]; return smooth(dict(g,V=V)),merge(color(dict(l,V=LV,N=None) if False else smooth(dict(l,V=LV)),srgb('#3f8a34'))),geo.lathe([(0,.07),(.035,.06),(.045,.0),(0,.0)][::-1],12,30)
class Orange:
    def __init__(s,sc,r):
        m=sc.mat; a,b,c=orange_geo(); s.sc=sc; s.r=r; s.i=[sc.inst(sc.mesh(a),mat=m(CLAY,'#ff8a14',scale=22,bump=.16,rough=.38,spec=.55,sss=.35,p=(.10,))),sc.inst(sc.mesh(b),mat=m(CLAY,'#ffffff',scale=6,bump=.08,rough=.5,spec=.4,sss=.3,flags=VCOL)),sc.inst(sc.mesh(c),mat=m(CLAY,'#5a7a34',rough=.8))]
    def at(s,M): M=M@Sc(s.r); s.sc.set(s.i[0],M); s.sc.set(s.i[1],M@T(.02,.86,0)@Ry(.8)@Rx(-.12)); s.sc.set(s.i[2],M@T(0,.86,0))
@shot('j8','j8',-.45)
def j8(k):
    """the size does not matter"""
    sc=k.scene(); m=sc.mat; studio(sc,'#14101a','#3a2c30',y=-1.0,R=12.,floor=False,k=.6); pbr=sc.inst(sc.mesh(geo.box(9,.3,5.,.02)),T(0,-.15,0),mat=m(WOOD,'#8a5a34','#6a4024',scale=.9,bump=.08,rough=.42,spec=.45)); r=.375; O=Orange(sc,r); O.at(T(.50,r*.955,.0)@Ry(.4)); G=Globe(sc); st=k.line('j8')+.55; en=k.dur-.55; d=Dust(200,3,4,3,r=(.002,.006),col='#ffe8c8',a=.5,k=1.); cam=curve((0,(.6,1.5,6.2)),(st,(.45,1.35,5.7)),(en,(.05,.80,2.9)),(k.dur+.4,(-.05,.72,2.6)))
    def f(t):
        u=ez5((t-st)/(en-st)); s_=np.exp(lerp(np.log(5.2),np.log(r),u)); hop=.10*abs(np.sin((t-en)*9))*np.exp(-max(0,t-en)*6)*(t>en); c=V3(lerp(-1.2,-.42,u),lerp(-1.0,s_,ez(u*1.5))+hop,lerp(-8.6,0.,u)); G.place(T(*c)@Ry(-1.75+.5*t)@Rx(.15)@Sc(s_)); p=cam(t)+hand(t,.012); follow(sc,p,(0,.35,0),30,24); sc.light(3,'sun',dir=(-.5,.6,.65),col='#ffe8c8',power=1.7*(1-u*.6),rad=.05); sc.look(p,lerp((0,.95,-1.),(.02,.40,0),u),42,ap=3.4,foc=np.linalg.norm(p-lerp(V3(.5,.4,0),V3(0,.4,0),u))); sc.parts=d.parts(t)
    return sc,f
def drillbit(r=.045,L=.9):
    fn=lambda u,v:(lambda y,a,R_:(R_*np.cos(a),y,R_*np.sin(a)))(v*L,u*TAU,r*(1-.40*np.abs(np.cos(u*TAU+v*L*30.))**8)*np.clip(v*L/(r*.9),0,1)); g=geo.surf(fn,48,260,True); g['N']=np.where(((g['N']*np.c_[g['V'][:,0],0*g['V'][:,0],g['V'][:,2]]).sum(1)<0)[:,None],-g['N'],g['N']); return g
def drilled(R,r,n=140): a0=np.arcsin(r/R); th=np.linspace(a0,np.pi-a0,n); y1=R*np.cos(a0); return geo.lathe(np.r_[[(r,-y1),(r,y1)],np.c_[R*np.sin(th),R*np.cos(th)][:]],140,40)
def cutball(R,r,a0=0.,a1=np.pi/2,n=120):
    """a drilled ball with the wedge between azimuths a0 and a1 (from +x towards +z) taken out: (skin, cut faces)"""
    q=np.arcsin(r/R); th=np.linspace(q,np.pi-q,n); y1=R*np.cos(q); prof=np.r_[[(r,-y1),(r,y1)],np.c_[R*np.sin(th),R*np.cos(th)]]; g=geo.lathe(prof,140,40,a1,a0+TAU); arc=np.c_[R*np.sin(th),R*np.cos(th)][::-1]; c=np.r_[arc,[(r,y1),(r,-y1)]]; c=c if geo.area2(c)>0 else c[::-1]; f=geo.extrude([c],.004,0.); return g,merge(xf(f,Ry(-a0)@T(0,0,-.002)),xf(f,Ry(-a1)@T(0,0,.002)))
@shot('j8b','j8',2.48)
def j8b(k):
    """as dense as the Earth. drill a hole through it"""
    sc=k.scene(); m=sc.mat; studio(sc,'#14101a','#3a2c30',y=-1.0,R=12.,floor=False,k=.6); sc.inst(sc.mesh(geo.box(9,.3,5.,.02)),T(0,-.15,0),mat=m(WOOD,'#8a5a34','#6a4024',scale=.9,bump=.08,rough=.42,spec=.45)); r=.375; O=Orange(sc,r); O.at(T(.98,r*.955,-.30)@Ry(1.4)); st_=m(METAL,'#aab0ba','#6a707c',metal=.85,rough=.34,spec=1.,scale=3.2,bump=.06); full=sc.inst(sc.mesh(geo.sphere(r,130)),mat=st_); hol=sc.inst(sc.mesh(drilled(r,.050)),mat=st_); cla=m(WOOD,'#7a4a28','#3a2212',scale=5,bump=.08,rough=.5); base=sc.inst(sc.mesh(geo.lathe([(.20,.09),(.30,.105),(.34,.09),(.36,.0),(.16,.0),(.14,.05)][::-1],60,30)),mat=cla); steel=m(METAL,'#eef2f6','#9aa4b0',metal=1,rough=.16,spec=1.2,scale=8,bump=.01,flags=REFL); bit=sc.inst(sc.mesh(drillbit()),mat=steel); ch=sc.inst(sc.mesh(merge(withmat(geo.lathe([(0,.0),(.05,.0),(.085,.07),(.09,.20),(.07,.22),(0,.22)],36,30),steel),withmat(geo.lathe([(.06,.22),(.17,.26),(.18,.62),(.12,.70),(0,.70)],48,30),m(CLAY,'#2f6a5a',scale=6,rough=.35,spec=.6,p=(.05,)))))); c1=k.card('j8',1); t0=c1+2.55; t1=t0+1.15; q=np.random.default_rng(3); U=q.uniform(0,1,(260,5)); wl=sc.inst(sc.mesh(geo.cyl(.030,1.4,16)),mat=m(CLAY,'#fff4d8',ecol='#ffe8b0',emit=5.)); d=Dust(200,3,4,3,r=(.002,.006),col='#ffe8c8',a=.5,k=1.); C=V3(0,.09+r*.975,0); cam=curve((0,(-.7,.85,2.5)),(t0,(-.45,.95,1.75)),(t1,(.05,1.05,1.55)),(k.dur+.4,(.25,1.50,1.10))); top=C[1]+r
    def f(t):
        g=ez((t-t0)/(t1-t0)); lift=ez((t-t1-.10)/.6); ap_=1-ez((t-t0+.9)/.75); tip=lerp(top+.02,C[1]-r-.03,g)+1.5*lift+.9*ap_; sp=t*34; J=.002*np.sin(t*190)*(0<g<1); sc.set(bit,T(J,tip,0)@Ry(sp)); sc.set(ch,T(J,tip+.88,0)@Ry(0.)); done=g>=1; sc.set(full,T(*C)); sc.set(hol,T(*C)); sc.show(full,not done); sc.show(hol,done); [sc.show(i,t>t0-1.) for i in (bit,ch)]; sc.show(wl,False)
        age=t-(t0+U[:,0]*(t1-t0)); ok=(age>0)&(age<.9); an=U[:,1]*TAU; v=.35+.55*U[:,2]; X=np.c_[np.cos(an)*(.05+v*age),np.maximum(.004,top+.02+(.9+.9*U[:,3])*age-.5*7.5*age**2),np.sin(an)*(.05+v*age)]; V_=np.c_[np.cos(an)*v,(.9+.9*U[:,3])-7.5*age,np.sin(an)*v]; sh=particles(X[ok],X[ok]-V_[ok]*.012,.004+.005*U[ok,4],srgb('#d8dce4')*1.1,1.,False) if ok.any() else None
        p=cam(t)+hand(t,.008)+shake(t,t0,.004,1.4,17); follow(sc,p,C,26,24); sc.light(3,'point',pos=(0,.045,0),col='#ffd890',power=.5*lift,rad=.03,shadow=0); sc.look(p,lerp((.12,.52,0),(.0,.62,0),ez((t-t0)/1.)),40,ap=3.6,foc=np.linalg.norm(p-V3(0,top,.1))); sc.parts=allparts(d.parts(t),sh)
    return sc,f
@shot('j8c','j8',8.30)
def j8c(k):
    """a grain of sand, let go in empty space"""
    from sc_f import tweezer
    sc=k.scene(); m=sc.mat; R=1.; ho=.13; st_=m(METAL,'#aab0ba','#6a707c',metal=.85,rough=.34,spec=1.,scale=1.4,bump=.06); cb,cf=cutball(R,ho); ball=sc.inst(sc.mesh(merge(withmat(cb,st_),withmat(cf,m(GRAIN,'#8a94a6','#5a6474','#c8d2e0',scale=11,bump=.03,rough=.4,spec=.5,p=(.35,0.)))))); gl=m(CLAY,'#ffc060',ecol='#ffb040',emit=.0); gr=sc.inst(sc.mesh(geo.rock(.034,3,10,.5)),mat=m(SAND,'#ffdf9a','#f0b850','#c88838',scale=30,bump=.3,ecol='#ffd070',emit=.6)); tz=tweezer(sc); c3=k.card('j8',3); rel=k.card('j8',2)+2.35; T_=2*(c3-rel)*1.0; st=stars(1500,9,R=300.,r=(.15,.6),k=1.5); E=Globe(sc); cam=curve((0,(.6,2.15,1.6)),(rel,(.75,1.85,1.5)),(rel+1.5,(1.9,.95,2.5)),(k.dur+.5,(2.7,.25,3.0))); at=curve((0,(0,1.12,0)),(rel,(0,1.08,0)),(rel+1.5,(0,.15,0)),(k.dur+.5,(0,-.12,0))); y0=1.16; halo=m(CLAY,'#ffffff')
    def f(t):
        w=max(0,t-rel)/(c3-rel); y=y0*np.cos(np.pi*min(w,1.6)); sc.set(ball,Ry(.12-.02*t)); sc.set(gr,T(0,y,0)@Ry(t*1.2)@Rx(t*.8)); o=ez((t-rel+.12)/.4); aw=ein((t-rel-.2)/1.0,2); [sc.set(i,T(aw*1.4,y0+.0+aw*2.4,0)@Rz(-.55)@T((-1)**j*(.030+.030*o),0,0)@Sc(.105)) for j,i in enumerate(tz)]; [sc.show(i,aw<.98) for i in tz]; E.place(T(-16.,-5.,-30.)@Ry(1.+.10*t)@Sc(5.)); p=cam(t)+hand(t,.012); sc.env('#02030a','#060a18','#02030a',k=.55); sc.light(0,'sun',dir=(.62,.50,.60),col='#fff2dc',power=4.2,rad=.012); sc.light(1,'point',pos=(-2.6,-.8,1.8),col='#5a8aff',power=16,rad=.4,shadow=0); sc.light(2,'point',pos=(.16,y,.16),col='#ffc870',power=.30,rad=.02,shadow=0); sc.amb('#3a4a78',.10); rt=Rx(.03*t)@Ry(.018*t); sc.look(p,at(t),42,ap=2.8,foc=np.linalg.norm(p-V3(0,np.clip(y,-1,1.1),0))); fl=(t>=c3)*np.exp(-max(0,t-c3)*3); sc.parts=allparts(starparts(st,p,rt),particles(V3(0,y,0)[None],None,.10,srgb('#ffd890')*(.8+2.4*fl),.9,2))
    return sc,f
@shot('j9','j9',-.45)
def j9(k):
    """one world, one ball, the same beat"""
    sc=k.scene(); m=sc.mat; ho=.10; BX=V3(1.22,0,0); EC=V3(-1.12,0,0); r=.80; st_=m(METAL,'#aab0ba','#6a707c',metal=.85,rough=.34,spec=1.,scale=1.4,bump=.06); cb,cf=cutball(r,ho*.8); ball=sc.inst(sc.mesh(merge(withmat(cb,st_),withmat(cf,m(GRAIN,'#8a94a6','#5a6474','#c8d2e0',scale=11,bump=.03,rough=.4,spec=.5,p=(.35,0.)))))); E=CutEarth(sc); be=[sc.inst(sc.mesh(geo.sphere(z,24)),mat=m(CLAY,c,ecol=c,emit=5.)) for c,z in (('#ffe07a',.038),('#ffd890',.030))]; st=stars(1500,9,R=300.,r=(.15,.6),k=1.5); per=2.95; t0=k.line('j9')-.30; F=Ry(-np.pi/4); cam=curve((0,(1.75,.45,2.5)),(1.7,(.35,.42,4.3)),(k.dur+.4,(-.10,.30,4.9))); at=curve((0,(1.15,.04,0)),(1.7,(.02,-.04,0)),(k.dur+.4,(.02,-.10,0)))
    def f(t):
        ph=lambda q:np.cos(TAU*(q-t0)/per) if q>t0 else 1.; c=ph(t); sc.set(ball,T(*BX)@F@Ry(.10)); E.place(T(*EC)@F@Ry(-.12)); fz=V3(0,0,.05); [sc.set(b,T(*(C+V3(0,K_*1.10*c,0)+fz))) for b,C,K_ in ((be[0],EC,1.),(be[1],BX,r))]; p=cam(t)+hand(t,.012); sc.env('#02030a','#060a18','#02030a',k=.55); sc.light(0,'sun',dir=(.25,.45,.85),col='#fff2dc',power=3.8,rad=.012); sc.light(1,'point',pos=(3.4,-1.2,1.5),col='#5a8aff',power=14,rad=.4,shadow=0); sc.light(2,'point',pos=BX+V3(0,r*1.1*c,.28),col='#ffc870',power=.22,rad=.02,shadow=0); sc.light(3,'point',pos=EC+V3(0,1.1*c,.28),col='#ffc870',power=.30,rad=.02,shadow=0); sc.amb('#3a4a78',.12); sc.look(p,at(t),40,ap=1.6,foc=np.linalg.norm(p-at(t))); L=lambda C,K_:particles(np.array([C+V3(0,K_*1.10*ph(t-j*.020),0)+fz for j in range(1,14)]),None,np.linspace(.030,.006,13)*K_,srgb('#ffd070')*np.linspace(1.5,.1,13)[:,None],.9,True); sc.parts=allparts(starparts(st,p),L(BX,r),L(EC,1.))
    return sc,f
