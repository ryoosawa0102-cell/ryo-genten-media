"""The upper mantle: no sea of lava, but green stone, creeping, with diamonds in it."""
from assets import *
from film import shot
from sc_c import fallscene,Marks
from sc_b import turned
def pbr_table(sc,y=-1.35,wood=('#6b4426','#3a2212')): m=sc.mat(WOOD,wood[0],wood[1],scale=.9,bump=.10,rough=.42,spec=.45); return sc.inst(sc.mesh(geo.box(30,.4,30)),T(0,y-.2,0),mat=m)
@shot('e1','@e',0.)
def e1(k):
    """the last brown rock thins out over a green glow"""
    v=20.; D0=2.75*v; sc,L,sh,e,d=fallscene(k,['rock',('oliv',D0)],seed=6); M=Marks(sc,[('40 km',D0-15.)],size=1.45,R=4.5,emit=1.7); cam=curve((0,(1.3,3.7,1.4)),(2.2,(.8,3.9,1.5)),(3.7,(2.6,1.4,2.6)),(k.dur+.6,(2.9,.2,2.4))); at=curve((0,(0,-2.8,0)),(2.2,(0,-2.6,0)),(3.7,(0,-.3,0)),(k.dur+.6,(0,.2,0)))
    def f(t): h=v*t; sh.step(h); M.step(h,.5+.1*t); b=ez((h-D0+14)/24); e.pose(Rx(1.15-.1*b)@Rz(.3+.1*np.sin(t*.8)),floaty(t,1),t,wind=.85); p=cam(t)+hand(t,.035); air(sc,'rock','oliv',b,cam=p,head=e.lamp(),below=lerp(1.2,1.,b)); sc.look(p,at(t),lerp(64,56,ez((t-1.5)/2)),ap=1.7,foc=np.linalg.norm(p)); sc.parts=d.parts(t,off=lambda q:v*q)
    return sc,f
def apple(sc,cut=True):
    """an apple with a thin slice of skin lifted; radius about 1. returns (mesh of body, flesh colour side)"""
    def prof(n=90):
        a=np.linspace(0,np.pi,n); r=1.0+.10*np.cos(2*a-.35)*.5-.16*np.exp(-(a/.42)**2)-.13*np.exp(-((np.pi-a)/.36)**2); x=r*np.sin(a)*(1.02-.10*(a/np.pi)); y=r*np.cos(a)*.93; return np.c_[np.maximum(x,0),y]
    p=prof(); return p
@shot('e2','e2',-.45)
def e2(k):
    """the crust is the skin of an apple"""
    sc=k.scene(); studio(sc,'#1a1412','#4a3426',y=-6,R=16,floor=False); m=sc.mat; pbr_table(sc,-.93,('#8a5a32','#4c2c16')); p=apple(sc); n=len(p); red=m(CLAY,'#ffffff',scale=2.2,bump=.015,rough=.16,spec=.9,p=(.0,),flags=VCOL); fl=m(CLAY,'#f6ecc4',scale=7,bump=.05,rough=.55,spec=.25,sss=.5,p=(.05,)); g=geo.lathe(p,110,80); V=g['V']; a=np.arctan2(V[:,2],V[:,0]); s1=geo.fbm(np.c_[np.cos(a)*7,V[:,1]*.7,np.sin(a)*7],3,4); s2=geo.fbm(V*1.1,3,7); g['C']=mix('#b81c14','#e8b23c',np.clip(.32+2.6*s2+1.6*s1+.35*V[:,1],0,1)[:,None])
    # a wedge cut out: two flat faces of flesh, with the skin as a thin red line round the edge
    w0,w1=.18,1.12; lat=lambda pr,z: geo.lathe(pr,110,80,w1,w0+TAU); g2=lat(p,0); V=g2['V']; a=np.arctan2(V[:,2],V[:,0]); s1=geo.fbm(np.c_[np.cos(a)*7,V[:,1]*.7,np.sin(a)*7],3,4); s2=geo.fbm(V*1.1,3,7); g2['C']=mix('#b81c14','#e8b23c',np.clip(.32+2.6*s2+1.6*s1+.35*V[:,1],0,1)[:,None]); parts=[withmat(g2,red)]
    skin=m(CLAY,'#c8241a',rough=.4,spec=.5); core=m(CLAY,'#e6d49a',scale=6,rough=.6,sss=.4,p=(.1,)); seed=m(CLAY,'#3a1c0c',rough=.25,spec=.8,scale=6,p=(.1,))
    for an,sg in ((w0,1),(w1,-1)):
        R=Ry(-an); q=p.copy(); poly=np.r_[q[::-1],[(0,q[0,1])]]; poly=poly[np.r_[True,np.linalg.norm(np.diff(poly,axis=0),axis=1)>1e-6]]; poly=poly if geo.area2(poly)>0 else poly[::-1]; f=lambda c,z,mt:withmat(xf(geo.extrude([c],.004,0.),R@T(0,0,z)),mt); parts+=[f(poly,-.004*sg,skin),f(np.c_[np.maximum(0,poly[:,0]*.985),poly[:,1]*.985],.001*sg,fl),f(np.c_[.30*np.abs(np.sin(np.linspace(0,np.pi,30)))*(1+.25*np.cos(np.linspace(0,TAU,30))),-.02+.40*np.cos(np.linspace(np.pi,0,30))],.004*sg,core),withmat(xf(geo.sphere(1.,16),R@T(.13,-.04,.006*sg)@Sc(.045,.11,.02)),seed)]
    B=sc.inst(sc.mesh(merge(*parts))); st=sc.inst(sc.mesh(merge(geo.tube(spline([(0,.62,0),(.02,.86,0),(.09,1.10,.02),(.20,1.25,.03)],20),np.linspace(.030,.045,20),10))),mat=m(WOOD,'#6a4426','#3a2412',scale=6,bump=.2,rough=.7)); u=np.linspace(0,1,24); lf=geo.surf(lambda a,b:(.10+.62*a,1.06+.20*np.sin(a*2.6)-.10*(2*b-1)**2*np.sin(a*np.pi),(2*b-1)*.20*np.sin(np.pi*a**.8)),24,9); lf=merge(lf,dict(lf,F=lf['F'][:,::-1],N=-lf['N'])); le=sc.inst(sc.mesh(lf),mat=m(CLAY,'#5a9a34',scale=5,bump=.06,rough=.45,spec=.4,sss=.5,p=(.15,)))
    pin=sc.inst(sc.mesh(merge(withmat(geo.cyl(.008,.62,12,0.),m(METAL,'#f0f2f4','#c0c6cc',metal=1,rough=.12,spec=1.2)),withmat(xf(geo.sphere(.050,24),T(0,.33,0)),m(CLAY,'#f2b61e',rough=.15,spec=1.,p=(.02,)))))); rr=np.interp(.62,np.linspace(0,1,n),p[:,0]) ; 
    def surfpt(az,j): r,y=p[j]; tn=p[min(n-1,j+1)]-p[j-1]; nn=np.array([-tn[1],tn[0]]); nn/=np.linalg.norm(nn); nn=nn if nn[0]>0 else -nn; return V3(r*np.cos(az),y,r*np.sin(az)),V3(nn[0]*np.cos(az),nn[1],nn[0]*np.sin(az))
    P,N=surfpt(w0-.0+.006,34); P=P*(1,1,1); t0=1.05
    def f(t):
        [sc.set(i,Ry(.10)) for i in (B,st,le)]; x=ez((t-.35)/.7); q=(Ry(.10)@np.r_[P,1])[:3]; nn=(Ry(.10)[:3,:3]@N); sc.set(pin,T(*(q+nn*(lerp(1.4,.305,x))))@frame_to(nn)); cp=curve((0,(1.9,1.35,4.1)),(1.3,(1.75,.95,2.4)),(k.dur+.5,(1.62,.80,1.45)))(t)+hand(t,.010); at=curve((0,(.0,.05,0)),(1.3,(.55,.30,.12)),(k.dur+.5,q+V3(-.10,-.03,.06)))(t); sc.light(0,'point',pos=(3.2,4.2,3.6),col='#ffe6c4',power=78,rad=.5); sc.light(1,'point',pos=(-3.4,2.2,-2.4),col='#7ab0ff',power=34,rad=.6); sc.light(2,'point',pos=(1.2,1.2,4.),col='#ffe8d0',power=5,rad=.6,shadow=0); sc.amb('#6a5648',.22); sc.look(cp,at,34,ap=5,foc=np.linalg.norm(cp-lerp((.5,.3,.6),q,ez((t-.6)/1.))))
    return sc,f
def cardlava(sc,W=22,n=7):
    """rows of cardboard waves, painted like a cartoon lava sea"""
    q=np.random.default_rng(3); cols=['#ff5a1a','#ff7a1e','#ffa02a','#ff6416','#ffc040','#ff4a12','#ffb034']; I=[]
    for j in range(n):
        x=np.linspace(-W/2,W/2,420); lam=1.55+.12*j; ph=q.uniform(0,TAU); y=.34*np.abs(np.sin(np.pi*x/lam+ph))**.75+.05*np.sin(x*2.3+j); c=np.r_[np.c_[x[::-1],y[::-1]],[(-W/2,-1.6),(W/2,-1.6)]]; c=c if geo.area2(c)>0 else c[::-1]; I.append((sc.inst(sc.mesh(geo.extrude([c],.07,.012)),mat=sc.mat(CLAY,cols[j%7],scale=3,bump=.10,rough=.8,p=(.14,),ecol=cols[j%7],emit=.12)),j))
    return I
@shot('e3','e3',-.45)
def e3(k):
    """what everybody knows: the glowing sea of every cartoon"""
    sc=k.scene(); m=sc.mat; W=cardlava(sc); q=np.random.default_rng(5); bk=m(CLAY,'#8a1e10',scale=.5,bump=.12,rough=.95,p=(.35,),ecol='#ff3a10',emit=.10); back=sc.inst(sc.mesh(geo.box(26,12,.12)),T(0,3.2,-5.2),mat=bk); rk=m(CLAY,'#4a1c16',scale=1.4,bump=.15,rough=.9,p=(.25,)); peaks=[]
    for i,(x,h,w) in enumerate([(-6.2,3.2,2.6),(-3.3,2.0,1.8),(3.6,2.5,2.2),(6.6,3.6,2.8)]): c=np.array([(-w,0),(w,0),(w*.42,h*.62),(w*.22,h),(-w*.18,h*.96),(-w*.5,h*.55)]); peaks.append(sc.inst(sc.mesh(geo.extrude([c],.08,.012)),T(x,-.6,-4.3-.12*i),mat=rk))
    ho=m(CLAY,'#ffb62a',ecol='#ff8a1a',emit=1.1,rough=.6); dr=[sc.inst(sc.mesh(geo.extrude([np.array([(-.10,.95),(-.16,.2),(-.10,-.2),(.10,-.2),(.16,.2),(.10,.95)])*(1,1.2)],.03,.0)),mat=ho) for _ in range(2)]; [sc.set(i,T(x,y,-4.12)) for i,x,y in zip(dr,(3.58,6.58),(1.0,2.0))]
    bub=[(sc.inst(sc.mesh(merge(withmat(geo.extrude([np.c_[r*np.cos(np.linspace(0,TAU,40)[:-1]),r*np.sin(np.linspace(0,TAU,40)[:-1])]],.05,.01),m(CLAY,'#ffd24a',ecol='#ffb030',emit=.7)),withmat(xf(geo.extrude([np.c_[r*.28*np.cos(np.linspace(0,TAU,20)[:-1]),r*.16*np.sin(np.linspace(0,TAU,20)[:-1])]],.02,.0),T(-r*.35,r*.42,.03)@Rz(.6)),m(CLAY,'#fff6d0',ecol='#fff0c0',emit=.8))))),q.uniform(-4.5,4.5),q.integers(1,6),q.uniform(1.2,2.2),q.uniform(0,3)) for r in q.uniform(.13,.34,14)]
    pit=m(WOOD,'#c89a62','#8a5c30',scale=2,bump=.1,rough=.7); fr=sc.inst(sc.mesh(merge(xf(geo.box(17,.6,.4,.05),T(0,5.6,1.6)),xf(geo.box(.6,8,.4,.05),T(-7.6,1.6,1.6)),xf(geo.box(.6,8,.4,.05),T(7.6,1.6,1.6)))),mat=pit); st=sc.inst(sc.mesh(geo.extrude([star2(.55,.24)],.06,.02)),mat=m(CLAY,'#ffd24a',ecol='#ffd24a',emit=.4)); sc.show(st,False)
    e=Explorer(sc,.62,res=.018); sg=sc.inst(sc.mesh(geo.cyl(.012,8,8,0.)),mat=m(CLAY,'#e8e0d0',rough=.6)); b0=k.card('e3',1)
    def f(t):
        for i,j in W: sc.set(i,T(.42*np.sin(t*1.25+j*2.1)*(1 if j%2 else -1),-.35+.24*(j)*.62+.07*np.sin(t*1.7+j*1.3)-.15,1.9-.86*j)@Rz(.012*np.sin(t*1.1+j)))
        for i,x,j,per,o in bub: u=((t+o)%per)/per; sc.set(i,T(x+.05*np.sin(t*5+o),-.5+.15*j+1.0*u,1.9-.86*j-.12)@Sc(max(.001,min(1,u*4))*(1 if u<.92 else max(.001,(1-u)/.08))))
        sw=.16*np.sin(t*1.5); e.pose(T(.1+3.3*np.sin(sw)*.55,1.72+.05*np.sin(t*3),-.75)@Rz(sw)@Ry(-.5+.25*np.sin(t*.8)),{**floaty(t*1.4,2),'shL':Rz(1.5+.3*np.sin(t*4))},t*1.3,wind=.7); top=e.at('chest',(0,1.42,-.10)); sc.set(sg,T(top[0],top[1]+4.0,top[2])); p=curve((0,(-2.4,1.3,6.4)),(k.dur*.55,(.4,1.0,5.4)),(k.dur+.5,(1.5,1.5,6.6)))(t)+hand(t,.02); fl=1+.10*np.sin(t*7.3)+.07*np.sin(t*11.9+1); sc.light(0,'point',pos=(-3.2,6.2,6.4),col='#ffd9a8',power=120,rad=.5); sc.light(1,'point',pos=(0,-.9,.6),col='#ff7a20',power=30*fl,rad=.8); sc.light(2,'point',pos=(4.5,-.3,-2.6),col='#ff5a18',power=26*fl,rad=.8,shadow=0); sc.env('#1c0a08','#3c1408','#200804',k=.7); sc.amb('#8a3a20',.24); sc.look(p,(.1,1.05,-.6),40,ap=3.4,foc=np.linalg.norm(p-V3(.1,1.4,-.7)))
    return sc,f
@shot('e4','e4',-.75)
def e4(k):
    """the painted sea is carried off; behind it there is nothing but black"""
    sc=k.scene(); m=sc.mat; W=cardlava(sc); bk=m(CLAY,'#8a1e10',scale=.5,bump=.12,rough=.95,p=(.35,),ecol='#ff3a10',emit=.10); back=sc.inst(sc.mesh(geo.box(26,12,.12)),mat=bk); pit=m(WOOD,'#c89a62','#8a5c30',scale=2,bump=.1,rough=.7); bt=[sc.inst(sc.mesh(merge(xf(geo.box(.16,3.4,.10,.02),T(x,-.4,-.10)),xf(geo.box(.16,3.4,.10,.02),T(-x,-.4,-.10)))),mat=pit) for x in np.linspace(3,7,7)]; e=Explorer(sc,.62,res=.018); d=Dust(260,5,8,3,a=.6,k=1.2); tk=k.line('e4')+.42
    def f(t):
        for i,j in W: x=t-tk-.05*j; s_=1 if j%2 else -1; dx=s_*(.5*46*max(0,x)**2); M=T(dx+.15*np.sin(j),-.35+.15*j-.15,1.9-.86*j); sc.set(i,M); sc.set(bt[j],M)
        sc.set(back,T(0,3.2+.5*52*max(0,t-tk-.10)**2,-5.2)); y=1.72; e.pose(T(.1,y,-.75)@Ry(-.3+.8*ez((t-tk)/.5)),{**floaty(t*1.2,2),'head':Ry(1.0*np.sin(np.clip((t-tk)*5,0,TAU)))},t*1.3,wind=.7); o=ez((t-tk+.02)/.34); p=V3(1.4-.3*t,1.5,6.4-.3*t)+hand(t,.02)+shake(t,tk,.05,.4); sc.light(0,'point',pos=(-3.2,6.2,6.4),col='#ffd9a8',power=lerp(120,0,ez((t-tk-.55)/.12)),rad=.5); sc.light(1,'point',pos=(0,-.9,.6),col='#ff7a20',power=30*(1-o),rad=.8); sc.light(2,'point',pos=(4.5,-.3,-2.6),col='#ff5a18',power=26*(1-o),rad=.8,shadow=0); sc.light(3,'point',pos=e.lamp()+V3(0,.03,.10),col='#fff0d8',power=.05*o,rad=.04,shadow=0); sc.env('#060404','#0a0605','#040202',k=.6); sc.amb('#5a3a2c',.20*(1-.93*ez((t-tk-.55)/.14))); sc.look(p,(.1,1.35,-.6),40,ap=3.,foc=np.linalg.norm(p-V3(.1,1.4,-.7))); sc.parts=d.parts(t)
    return sc,f
@shot('e5','e5',-.40)
def e5(k):
    """the lights go up: green crystal, on every side"""
    sc,L,sh,e,d=fallscene(k,['oliv'],seed=7); v=11.; on=.62; c1=k.card('e5',2)-.1; cam=curve((0,(2.3,.9,2.9)),(k.dur*.35,(.2,.5,3.7)),(k.dur*.7,(-2.9,.9,2.0)),(k.dur+.6,(-2.4,2.6,-1.6))); at=curve((0,(0,.1,0)),(k.dur*.6,(0,.0,0)),(k.dur+.6,(0,-1.0,0)))
    def f(t):
        sh.step(v*t); fl=ez((t-on)/.10)*(1-.55*bump(t,on+.12,on+.17,on+.2,on+.28)); e.pose(T(0,.05*np.sin(t),0)@Ry(.5+.12*t)@Rx(.75+.1*np.sin(t*.5)),{**floaty(t*.8,3),'head':Rx(-.2)@Ry(.8*np.sin(t*.55))},t*.8,wind=.7); p=cam(t)+hand(t,.03); air(sc,'oliv',cam=p,head=e.lamp(),k=.02+.98*fl,key=1.1+.5*bump(t,c1,c1+.5,k.dur,k.dur+1)); sc.look(p,at(t),lerp(52,62,ez(t/k.dur)),ap=2.2,foc=np.linalg.norm(p)); sc.parts=d.parts(t,off=lambda q:v*q)
    return sc,f
def peridot(r=1.,seed=0):
    """a faceted stone: round-brilliant pattern. table up (+y)"""
    n=8; a=np.arange(n)*TAU/n; b=a+np.pi/n; ring=lambda q,y,o:np.c_[q*np.cos(o),np.full(len(o),y),q*np.sin(o)]; T_=ring(.56,.36,a); S_=ring(.80,.22,b); G1=ring(1.,.04,np.arange(2*n)*np.pi/n); G2=G1-(0,.08,0); P_=ring(.55,-.42,b); C_=np.array([[0,-.86,0]]); V=np.r_[T_,S_,G1,G2,P_,C_]; t,s,g,h,p,c=0,n,2*n,4*n,6*n,7*n; F=[[t,t+i+1,t+i] for i in range(1,n-1)]
    for i in range(n): j=(i+1)%n; g0,g1,g2=g+2*i,g+2*i+1,g+(2*i+2)%(2*n); F+=[[t+i,t+j,s+i],[t+i,s+i,g0],[t+j,g2,s+i],[s+i,g1,g0],[s+i,g2,g1]]; h0,h1,h2=h+2*i,h+2*i+1,h+(2*i+2)%(2*n); F+=[[g0,g1,h0],[h0,g1,h1],[g1,g2,h1],[h1,g2,h2],[h0,h1,p+i],[h1,h2,p+i],[h2,p+j,p+i],[p+i,p+j,c]]
    g_=G(V*r,F); f=geo.fn(g_['V'],g_['F']); cen=g_['V'][g_['F']].mean(1); g_['F']=np.where(((f*cen).sum(1)<0)[:,None],g_['F'][:,::-1],g_['F']); g_=crease(g_,3); g_['UV']=np.c_[0*g_['V'][:,1],clamp((g_['V'][:,1]/r+.86)/1.22)]; g_['C']=np.clip(np.random.default_rng(seed).normal(1,.0,(len(g_['V']),1)),.5,1.5)*np.ones(3); return g_
@shot('e6','e6',-.45)
def e6(k):
    """olivine, and the clear ones that people wear"""
    sc=k.scene(); studio(sc,'#0e1410','#2c4a34',y=-1.4,R=13); m=sc.mat; q=np.random.default_rng(4); ol=m(GEM,'#7ac828','#0a3c12','#e6ff96',scale=1.6,bump=.01,rough=.06,spec=2.4,p=(0,.0,.8,2.4),ecol='#c8ff60',emit=.05); mx=m(CLAY,'#4a4a42',scale=2.4,bump=.5,rough=.9,p=(.6,)); C_=[withmat(geo.rock(1.,5,48,.45,(1.5,.75,1.2)),mx)]
    for i in range(64):
        a=q.uniform(0,TAU); r=np.sqrt(q.random())*1.15; x,z=r*np.cos(a)*1.25,r*np.sin(a); y=.62*np.sqrt(max(.02,1-r*r*.62)); s_=q.uniform(.10,.34)*(1.25-.5*r); nn=V3(x*.55,1.,z*.55)+q.normal(size=3)*.28; g=gemprism(1.,2.3,6,.30+.06*(i%5),i); C_.append(withmat(xf(g,T(x,y-.10,z)@frame_to(nn)@Ry(q.uniform(0,6))@Sc(s_*.8,s_,s_*.8)),ol))
    cl=sc.inst(sc.mesh(merge(*C_))); go=m(METAL,'#ffd98a','#d8a040',metal=1,rough=.12,spec=1.3,scale=4,flags=REFL); gem=m(GEM,'#58b016','#0a3c0c','#d8ff70',scale=.42,bump=.0,rough=.04,spec=1.4,p=(0,.0,1.5,1.6),ecol='#d8ff70',emit=.06,flags=REFL); parts=[withmat(xf(geo.torus(.62,.050,90,20),T(0,-.62,0)@Rx(np.pi/2)),go),withmat(xf(peridot(.36),T(0,.26,0)),gem),withmat(xf(geo.lathe([(.12,-.06),(.20,.02),(.24,.0),(.14,-.12)],40,30),T(0,.03,0)),go)]
    for a in np.arange(6)*TAU/6+.2: parts.append(withmat(geo.tube(spline([(.10*np.cos(a),-.02,.10*np.sin(a)),(.26*np.cos(a),.12,.26*np.sin(a)),(.345*np.cos(a),.27,.345*np.sin(a)),(.30*np.cos(a),.33,.30*np.sin(a))],14),.022,8),go))
    rg=sc.inst(sc.mesh(merge(*parts))); c1=k.card('e6',1)-.05; d=Dust(120,4,6,3,a=.5,k=1.2)
    def f(t):
        x=ez5((t-c1+.35)/1.25); sc.set(cl,T(-3.6*x,-.35,-.6*x)@Ry(.5+.28*t)); sc.set(rg,T(lerp(4.2,.0,x),.42+.03*np.sin(t*1.3),.35)@Ry(-.6+.55*(t-c1))@Rx(.24)); p=curve((0,(.9,2.0,4.4)),(c1,(.2,1.5,3.4)),(k.dur+.5,(-.35,1.35,2.25)))(t)+hand(t,.012); at=lerp((0,.15,0),(0,.50,.3),x); follow(sc,p,at,lerp(50,24,x),lerp(44,30,x)); sc.light(3,'point',pos=(1.6*np.cos(t*1.3),2.2,2.0),col='#fffbe8',power=lerp(9,3.,x),rad=.08,shadow=0); sc.amb('#3a5a40',.24); sc.look(p,at,36,ap=4.4,foc=np.linalg.norm(p-lerp((.1,.55,.5),(0,.66,.55),x))); sc.parts=d.parts(t)
    return sc,f
def bottle_geo(): 
    p=[(0,2.92),(.155,2.92),(.165,2.90),(.165,2.80),(.150,2.78),(.145,2.35),(.17,2.12),(.30,1.86),(.38,1.70),(.40,1.55),(.40,.10),(.37,.02),(.30,.0),(0,.06)]; return geo.lathe(np.array([p[0]]+[tuple(x) for x in spline(np.array([(a,b,0) for a,b in p[1:]]),70)[:,:2]]+[p[-1]]),64,40)
@shot('e7','e7',-.45)
def e7(k):
    """a lump of mantle: glowing where it lives, bottle-green when it is brought home"""
    sc=k.scene(); studio(sc,'#17120f','#4a3322',y=-6,R=16,floor=False); m=sc.mat; pbr_table(sc,-1.0,('#7a4c2a','#40240f')); q=np.random.default_rng(9); hot=m(GEM,'#74c424','#0a3c12','#e2ff96',scale=1.4,bump=.01,rough=.07,spec=2.4,p=(0,.0,.8,2.4),ecol='#ffffff',emit=.05); gl=m(CLAY,'#ff7a28',scale=1.5,ecol='#ff6a18',emit=2.2,rough=.7,p=(.7,),bump=.2); C_=[]
    core=geo.rock(.80,3,44,.35,(1.1,.9,1.)); 
    for i in range(260): u=q.normal(size=3); u/=np.linalg.norm(u); s_=q.uniform(.09,.21)*(1.5 if i%23==0 else 1); g=gemprism(1.,2.5,6,.42+.06*(i%6),i,blunt=0.,col=np.clip(q.normal(1,.2),.6,1.5)*np.exp(q.normal(size=3)*(.25,.08,.2))); C_.append(xf(g,T(*(u*(.80,.66,.74)))@frame_to(u+q.normal(size=3)*.38)@Ry(q.uniform(0,6))@Sc(s_,s_*q.uniform(.7,1.2),s_)))
    G0=merge(*C_); st=sc.inst(sc.mesh(G0),mat=hot); sh=sc.inst(sc.mesh(G0),mat=gl); co=sc.inst(sc.mesh(core),mat=gl); c2=sc.inst(sc.mesh(core),mat=m(CLAY,'#20301a',scale=2,bump=.3,rough=.8,p=(.4,))); bo=sc.inst(sc.mesh(bottle_geo()),mat=m(CLAY,'#5fae3c',flags=GLASS),mask=1); wi=sc.inst(sc.mesh(geo.lathe([(0,1.42),(.375,1.42),(.375,.10),(.33,.05),(0,.09)],48,30)),mat=m(CLAY,'#1c3a10',rough=.2,spec=.8,scale=2,p=(.1,))); la=sc.inst(sc.mesh(merge(xf(geo.lathe([(.408,1.25),(.408,.45)],64,30),np.eye(4)))),mat=m(CLAY,'#f2e8d0',scale=5,bump=.05,rough=.85,p=(.06,))); lab,_=label(sc,'MANTLE',.13,'#2a4a24',depth=.01,wght=700); wx=m(CLAY,'#7a1c18',rough=.35,spec=.6); cap=sc.inst(sc.mesh(geo.lathe([(0,2.94),(.165,2.94),(.178,2.92),(.178,2.42),(.150,2.38)],48,30)),mat=wx); t1=k.card('e7',1)+.15; tc=k.card('e7',1)+1.5; sm=q.uniform(0,1,(60,4))
    B=T(1.75,-1.0,-.55)
    def f(t):
        c=ez((t-t1)/(2.4)); sc.I['emit'][sh]=0; sc.show(sh,False); sc.show(co,c<.98); sc.show(c2,c>=.98); sc.I['emit'][co]=(1-c)**1.6*1.6+.02; fl=1+.05*np.sin(t*9)+.04*np.sin(t*14); u=ez((t-t1)/2.4); mm=sc.mats[hot]; [mm.__setitem__(a_,mix(b_,c_,u)) for a_,b_,c_ in (('col','#ff6a1c','#74c424'),('col2','#a81c04','#0a3c12'),('col3','#ffa040','#e2ff96'),('ecol','#ff4406','#ffffff'))]; mm['emit']=lerp(.95*fl,.05,ez((t-t1)/2.)); mm['p'][3]=lerp(.7,2.4,u); mm['p'][2]=lerp(.5,.8,u); sc._md=True; M=T(-.55,-.18,.25)@Ry(.4+.10*t); [sc.set(i,M) for i in (st,co,c2,sh)]; bx=ez5((t-tc+.4)/1.2); [sc.set(i,T(3.4*(1-bx),0,0)@B) for i in (bo,la,cap,wi)]; sc.set(lab,T(3.4*(1-bx),0,0)@B@Ry(-.42)@T(0,.80,.415)); p=curve((0,(-1.0,1.0,3.4)),(t1,(-.4,1.1,4.0)),(k.dur+.5,(.9,.9,5.2)))(t)+hand(t,.012); at=lerp((-.5,-.15,.2),(.45,.10,0),ez((t-t1)/2.2)); g=1-ez((t-t1)/2.0); sc.light(0,'point',pos=(3.,4.4,4.2),col='#fff0d8',power=lerp(12,88,ez((t-t1+.2)/1.6)),rad=.5); sc.light(1,'point',pos=(-3.8,2.4,-2.8),col='#8ab4ff',power=lerp(8,48,1-g),rad=.6); sc.light(2,'point',pos=(-.55,.9,.9),col='#ff7a28',power=9*g*fl,rad=.4,shadow=0); sc.amb('#6a5648',.10+.14*(1-g)); sc.look(p,at,36,ap=4,foc=np.linalg.norm(p-V3(-.5,-.1,.9))); s_=(sm[:,3]+t*.32)%1; P=np.c_[-.55+(sm[:,0]-.5)*1.2+.1*np.sin(t+sm[:,1]*9),.45+s_*1.7,.25+(sm[:,2]-.5)*1.0]; k_=(g*.5+.5*bump(t,t1,t1+.5,t1+2.2,t1+3.4)); sc.parts=particles(P,P-(0,.012,0),.05+.16*s_,srgb('#ffc8a0')*.10*k_,.10*np.sin(np.pi*s_)[:,None][:,0].mean()*1.,True)
    return sc,f
@functools.lru_cache(None)
def _block(i): g=cube(1.,.7,1.25); r=np.random.default_rng(i); g=dict(g); g['C']=np.tile(np.clip(r.normal(1,.22,(1,1)),.55,1.5)*np.ones(3),(len(g['V']),1)); return g
@shot('e8','e8',-.45)
def e8(k):
    """a continent and its houses, riding on rock that creeps"""
    sc=k.scene(); studio(sc,'#0e1820','#2f5a74',y=-4.6,R=17); m=sc.mat; q=np.random.default_rng(5); W=15.; n=170; u=np.linspace(0,1,n)
    H=2.6; me=geo.surf(lambda a,b:((a-.5)*W*1.7,-.62-b*H,0*a+1.72),150,26); mt=sc.mat(GRAIN,'#7cc238','#3a8a28','#d8f27c',scale=3.0,bump=.03,rough=.35,spec=.5,p=(.6,.55),ecol='#ff7a2a',emit=.10); NB=9; seg=W*1.7/NB; pc=[]
    # the mantle: a belt of grains that travels to the right and dives at the end
    q2=np.random.default_rng(8); blk=[]; ol=m(GEM,'#6cbc22','#0a3a12','#dcff8c',scale=1.,bump=.01,rough=.08,spec=1.8,p=(0,.35,.6,1.4),ecol='#ff9a3a',emit=.10)
    per=6.; N=520
    def belt(seed):
        r=np.random.default_rng(seed); o=[]
        for i in range(N): x=r.uniform(0,per); y=-r.uniform(0,H); z=r.uniform(-1.4,1.5); s_=r.uniform(.11,.24); g=gemprism(1.,2.3,6,.4+.06*(i%6),i%24,blunt=0.); g=dict(g,C=np.tile(np.clip(r.normal(1,.25),.5,1.6)*np.exp(r.normal(size=3)*(.25,.08,.2)),(len(g['V']),1))); A=xf(g,T(x,y,1.36 if i<340 else z)@frame_to(V3(*(r.normal(size=2)*.7),1.) if i<340 else r.normal(size=3))@Sc(s_)); o.append(A)
        return merge(*o)
    bm=sc.mesh(belt(1)); B=[sc.inst(bm,mat=ol) for _ in range(5)]; base=sc.inst(sc.mesh(geo.box(40,H,2.7)),T(0,-.62-H/2,-.05),mat=m(CLAY,'#1c3a10',scale=1.2,bump=.3,rough=.7,p=(.5,),ecol='#ff7a2a',emit=.12))
    # the plate with the land on it
    def plate(x0,x1,seed,sea):
        r=np.random.default_rng(seed); X=np.linspace(x0,x1,160); top=(.02+.0*X) if sea else .42*np.clip(1-np.abs((X-(x0+x1)/2)/((x1-x0)/2))**7,0,1)+.24*np.maximum(0,geo.fbm(np.c_[X*1.1,0*X,0*X],3,seed)+.08)*3; bot=-.62+0*X-(0 if sea else .22*np.exp(-((X-(x0+x1)/2)/1.5)**2)); c=np.r_[np.c_[X[::-1],top[::-1]],np.c_[X,bot]]; c=c if geo.area2(c)>0 else c[::-1]; return geo.extrude([c],3.3,.03),X,top
    g,X,top=plate(-2.9,2.6,4,False); sc_=m(STRATA,'#ffffff',scale=1.6,bump=.3,rough=.85,p=(.25,.12),tex=sc.tex(palette(ROCKC,256,5))); ld=sc.inst(sc.mesh(g),mat=sc_); gs=geo.surf(lambda a,b:(X[0]+.06+a*(X[-1]-X[0]-.12),np.interp(X[0]+a*(X[-1]-X[0]),X,top)+.03+.03*np.sin(b*9+a*7),-1.62+3.24*b),120,30); gs['N']=np.where(gs['N'][:,1:2]<0,-gs['N'],gs['N']); gr=sc.inst(sc.mesh(gs),mat=m(CLAY,'#86a04a',scale=2.5,bump=.25,rough=.9,p=(.35,))); vc=m(CLAY,'#ffffff',scale=7,bump=.04,rough=.6,spec=.25,p=(.08,),flags=VCOL); ho=[]
    hs=[sc.mesh(house(i,w_,r_,.40,.30,.34)) for i,(w_,r_) in enumerate((('#f0e2c4','#c8452f'),('#e8e4dc','#2f6f8f'),('#f2d8a8','#7a9a3a'),('#e8c8b0','#b0502c')))]; ts=[sc.mesh(tree(i,.55)) for i in range(3)]; tx=lambda x:float(np.interp(x,X,top))+.03
    for i in range(34):
        x=q.uniform(-2.5,2.2); z=q.uniform(-1.3,1.35); ho.append((sc.inst(hs[i%4] if i<11 else ts[i%3],mat=vc),T(x,tx(x),z)@Ry(q.uniform(-.5,.5))@Sc(q.uniform(.8,1.15))))
    ch=[(sc.inst(sc.mesh(peg_geo(c,hat=h)),mat=vc),T(x,tx(x),z)@Ry(a)@Sc(.30)) for x,z,a,c,h in ((.35,1.45,.2,'#c8452f','#26303a'),(.62,1.42,-.3,'#2f6fb0','#f2b61e'))]
    sea=m(WATER,'#12607a','#3aa0b8',scale=.8,bump=.06,rough=.08,spec=1.1,flags=REFL); s2=sc.inst(sc.mesh(merge(xf(geo.box(40,.50,3.2),T(0,-.29,0)))),mat=sea); bf=sc.inst(sc.mesh(geo.box(40,.16,3.34)),T(0,-.60,0),mat=m(CLAY,'#5c4636',scale=1.5,bump=.3,rough=.9,p=(.4,)))
    ar=m(CLAY,'#ffd24a',ecol='#ffc030',emit=1.2,rough=.5); ars=[sc.inst(sc.mesh(geo.extrude([np.array([(-.42,-.07),(.12,-.07),(.12,-.19),(.46,0),(.12,.19),(.12,.07),(-.42,.07)])],.06,.012)),mat=ar) for _ in range(6)]; c1=k.card('e8',1); c2=k.card('e8',2); cl=[(sc.inst(sc.mesh(cloud(i,w=1.3)),mat=m(CLAY,'#ffffff',scale=2,bump=.1,rough=1,sss=.6,ecol='#dfe8f4',emit=.14)),x,y,z) for i,(x,y,z) in enumerate(((-1.6,1.9,-.6),(1.2,2.2,.2),(3.6,1.8,-.9)))]
    def f(t):
        mv=.42*max(0,t-c1+.3)*ez((t-c1+.3)/.8); x0=-1.0+mv; bs=.16*t*0+mv
        for j,i in enumerate(B): sc.set(i,T((bs+j*per)%(5*per)-2.5*per,-.66,0))
        [sc.set(i,T(x0,0,0)) for i in (ld,gr)]; [sc.set(i,T(x0,0,0)@M) for i,M in ho+ch]; [sc.set(i,T(x-.25*t,y+.03*np.sin(t+x),z)) for i,x,y,z in cl]
        for j,i in enumerate(ars): a=ez((t-c1-.12*j)/.5); sc.set(i,T((j*1.9-5.2+mv*1.0+5.7)%11.4-5.7,-1.50-.50*(j%2),2.22)@Sc(max(1e-3,a)))
        p=curve((0,(-2.6,1.8,7.0)),(c1,(-1.2,.6,6.6)),(c2,(.4,.9,6.4)),(k.dur+.5,(1.6,1.6,6.0)))(t)+hand(t,.015); at=curve((0,(-1.0,.0,0)),(c1,(-.5,-.85,0)),(c2,(.2,-.45,0)),(k.dur+.5,(1.0,.15,0)))(t); sc.light(0,'point',pos=(-4.5,7.,7.),col='#ffeccc',power=300,rad=.6); sc.light(1,'point',pos=(6,3.5,-5),col='#7ab0ff',power=130,rad=.8); sc.light(2,'point',pos=(at[0],-3.4,3.8),col='#ff9a4a',power=10,rad=.8,shadow=0); sc.amb('#5a7088',.26); sc.look(p,at,38,ap=3.2,foc=np.linalg.norm(p-V3(at[0],0,1.6)))
    return sc,f
def diamond_geo(n=4,seed=0):
    """natural octahedral crystal with slightly bent faces"""
    g=geo.sphere(1.,40); V=g['V']; d=V/np.linalg.norm(V,axis=1,keepdims=True); r=1/(np.abs(d).sum(1)**.94); return crease(dict(V=d*r[:,None],F=g['F']),14)
def diamat(sc,col='#dff0ff',emit=.42): return sc.mat(GEM,col,'#dff0ff','#ffffff',scale=.3,bump=.0,rough=.04,spec=2.6,p=(0,.0,0.,0.),ecol='#ffffff',emit=emit,flags=REFL)
def diamesh(seed=0):
    """an octahedral diamond; every face is broken into six clear or dark splinters, the way a cut stone throws light back"""
    q=np.random.default_rng(9+seed); X=np.array([[1,0,0],[0,1,0],[0,0,1.]]); V=[]; F=[]; C=[]; sh=np.array([[.05,.10,.20],[.12,.26,.46],[.36,.62,.90],[.85,1.0,1.1],[1.9,2.0,2.1]])
    for sx in (1,-1):
        for sy in (1,-1):
            for sz in (1,-1):
                P=[X[0]*sx,X[1]*sy*1.12,X[2]*sz]; P=P if sx*sy*sz>0 else P[::-1]; g_=sum(P)/3*1.10; o=q.permutation([0,1,2,3,4,2])
                for j in range(3):
                    A,B=P[j],P[(j+1)%3]; m_=(A+B)/2*1.02
                    for e_,(u,v) in enumerate(((A,m_),(m_,B))): i=len(V); V+=[u,v,g_]; F.append((i,i+1,i+2)); C+=[sh[o[2*j+e_]]]*3
    V=np.array(V,float); F=np.array(F); n=geo.fn(V,F); N=np.repeat(n,3,0); return dict(V=V,F=F,N=N,UV=np.c_[np.zeros(len(V)),np.full(len(V),.8)],C=np.array(C))
@shot('e9','e9',-.45)
def e9(k):
    """nearly three minutes: diamonds in the wall"""
    sc,L,sh,e,d=fallscene(k,['oliv'],seed=8); q=np.random.default_rng(5); dm=diamat(sc); me=sc.mesh(diamesh()); hh=keys((0,0),(1.9,32),(2.75,43.5),(3.6,46.2),(k.dur+.4,56.)); D0=45.5; M=Marks(sc,[('150 km',21.)],size=1.35,R=4.4,emit=1.4); I=[]; tw=[]
    for i in range(46):
        a=-np.pi/2+q.normal()*.75; dep=D0+q.uniform(-9,7); r=4.75-q.uniform(0,.5); s_=q.uniform(.12,.25)*(1.95 if i<5 else 1.); a=(-np.pi/2+(i-2)*.17) if i<5 else a; dep=D0+(-.9,.4,1.3,-.2,.9)[i] if i<5 else dep; I.append((sc.inst(me,mat=dm),T(r*np.cos(a),0,r*np.sin(a))@axang(q.normal(size=3),q.uniform(0,3))@Sc(s_),dep)); tw.append((r*np.cos(a),r*np.sin(a),q.uniform(0,6),s_))
    cam=curve((0,(.6,3.2,2.6)),(1.9,(1.0,1.6,2.9)),(k.dur+.5,(.5,.3,1.5))); at=curve((0,(0,-1.4,-.4)),(1.9,(-.1,-.7,-2.)),(k.dur+.5,(.1,.1,-4.6)))
    def f(t):
        h=float(hh(t)); sh.step(h); M.step(h,.4); [sc.set(i,T(0,h-dep,0)@m) for i,m,dep in I]; w=h/15; e.pose(T(-1.5,.55,.1)@Ry(np.pi-.5)@Rx(.75),{**floaty(w*1.2,3),'head':Rx(-.1)@Ry(-.5*ez((t-1.8)/.6))},w,wind=.75); p=cam(t)+hand(t,.03); air(sc,'oliv',cam=p,head=e.lamp()); sc.light(4,'point',pos=(1.2,1.4,-1.6),col='#ffffff',power=13*ez((t-1.6)/1.),rad=.10,shadow=0); sc.look(p,at(t),lerp(62,44,ez((t-1.2)/2.4)),ap=2.2,foc=lerp(3.6,6.0,ez((t-1.6)/1.))); g=[]
        for (x,z,ph,s_),(i,m,dep) in zip(tw,I): u=np.sin(t*2.3+ph)**12; y=h-dep; abs(y)<5 and u>.05 and g.append((x*.97,y,z*.97,u*s_))
        gl=particles(np.array(g)[:,:3],None,np.array(g)[:,3]*.55,srgb('#ffffff')*2.2,.8,True) if g else None; sc.parts=allparts(d.parts(t,off=lambda q:float(hh(q))),gl)
    return sc,f
def cone_geo(): return geo.lathe([(.16,1.02),(.20,1.06),(.26,1.04),(.44,.72),(.72,.36),(1.1,.10),(1.6,.0)],80,60)
@shot('e10','e10',-.45)
def e10(k):
    """a pipe from 150 km down: one short, violent eruption"""
    sc=k.scene(); studio(sc,'#10161c','#3a4c5c',y=-6.6,R=20); m=sc.mat; q=np.random.default_rng(7); W=16; tx=sc.tex(palette(ROCKC,256,8)); H=6.4
    def slab(y0,y1,mt,ed=0.): # block with the pipe left open: two halves in front view
        g=[]; 
        for s_ in (-1,1): x0=lambda y:.16+.05*np.sin(y*2.3)+.03*np.sin(y*5.1); ys=np.linspace(y0,y1,40); c=np.r_[np.c_[s_*x0(ys),ys],[(s_*W/2,y1),(s_*W/2,y0)]]; c=c if geo.area2(c)>0 else c[::-1]; g.append(geo.extrude([c],3.,.015))
        return sc.inst(sc.mesh(merge(*g)),mat=mt)
    oliv=m(GRAIN,'#7cc238','#3a8a28','#d8f27c',scale=3.4,bump=.03,rough=.35,spec=.5,p=(.6,.35),ecol='#ff7a2a',emit=.08); slab(-1.5,-.02,m(STRATA,'#ffffff',scale=1.6,bump=.35,rough=.85,p=(.22,.12),tex=tx)); slab(-H,-1.5,oliv); mag=m(MOLTEN,scale=2.2,bump=.05,rough=.4,p=(1.15,1.8),emit=1.1); pipe=sc.inst(sc.mesh(geo.box(.62,1.,.5)),mat=mag); gr=m(CLAY,'#8a9a4c',scale=2.2,bump=.3,rough=.9,p=(.4,)); tp=geo.surf(lambda a,b:((a-.5)*W,.02+.10*geo.fbm(np.stack([(a-.5)*W*.8,0*a,(b-.5)*3],-1),3,3)*(np.abs((a-.5)*W)>1.4),(b-.5)*3),160,30); tp['N']=np.where(tp['N'][:,1:2]<0,-tp['N'],tp['N']); sc.inst(sc.mesh(tp),mat=gr); co=sc.inst(sc.mesh(cone_geo()),mat=m(CLAY,'#6a564a',scale=3,bump=.5,rough=.9,p=(.5,))); vc=m(CLAY,'#ffffff',scale=7,bump=.04,rough=.6,p=(.08,),flags=VCOL)
    for i in range(16): x=q.uniform(-6,6); abs(x)>1.9 and sc.inst(sc.mesh(tree(i,.5)),T(x,.03,q.uniform(-1.2,1.2)),mat=vc)
    dm=diamat(sc,emit=.6); me=sc.mesh(diamesh()); nd=26; I=[sc.inst(me,mat=dm) for _ in range(nd)]; P0=np.c_[q.uniform(-2.4,2.4,nd),-H+q.uniform(.25,2.0,nd),np.full(nd,1.56)]; P0[:6,0]=q.uniform(-.12,.12,6); s_=q.uniform(.045,.10,nd); c1=k.card('e10',1); te=c1+1.55; bl=[sc.mesh(geo.rock(1.,i,14,.4)) for i in range(4)]; cr=sc.inst(sc.mesh(geo.cyl(.23,.04,30,0.)),T(0,1.02,0),mat=m(MOLTEN,scale=3.,bump=.05,rough=.4,p=(1.2,2.),emit=1.6)); fo=q.uniform(0,1,(260,4)); hotr=m(CLAY,'#3a2420',scale=3,bump=.4,rough=.8,ecol='#ff5a18',emit=.8,p=(.8,)); bo=[(sc.inst(bl[i%4],mat=hotr),V3(q.normal()*1.1,q.uniform(3.4,6.6),q.normal()*.8),q.uniform(0,1.6),q.uniform(.04,.13),q.normal(size=3)) for i in range(60)]; sm=q.uniform(0,1,(420,5))
    def f(t):
        x=ez5((t-c1+.05)/1.5); y1=lerp(-H-.3,-.02,x); sc.set(pipe,T(0,(y1-H-.4)/2,.98)@Sc(1,max(.01,y1+H+.4),1)); er=max(0,t-te); pw=ez(er/.25)
        for i,p0,s0,j in zip(I,P0,s_,range(nd)):
            if j<6: u=ez5((t-c1-.10-.04*j)/1.5); y=lerp(p0[1],1.1,u); z=1.56-.35*u; o=max(0,t-te-.03*j); v0=V3((j-2.5)*.42,4.6+.4*j,.8); pos=V3(p0[0]*(1-u),y,z)+(v0*o-V3(0,4.6*o*o,0)); sc.set(i,T(*pos)@axang((1,.3,j),t*5*u+j)@Sc(s0*1.25))
            else: sc.set(i,T(*p0)@axang((1,j,.3),j)@Sc(s0))
        for i,v0,o,r,ax in bo: a=er-o*.9; sc.show(i,a>0); a=max(0,a); y=1.05+v0[1]*a-4.2*a*a; sc.set(i,T(v0[0]*a,max(.05,y),v0[2]*a)@axang(ax,a*7)@Sc(r))
        a=er-sm[:,0]*1.6; ok=a>0; a=np.maximum(a,0); up=1.0+3.4*(1-np.exp(-a*1.3))+.3*a; r=(.12+.75*(1-np.exp(-a*.9)))*(.4+sm[:,1]); th=sm[:,2]*TAU+a*.5; P=np.c_[r*np.cos(th),up*(.45+.55*sm[:,3]),r*np.sin(th)*.8]; Q=P-np.c_[0*a,.05*np.exp(-a),0*a]; hot=np.exp(-a*2.2)[:,None]; col=srgb('#6a6058')*(1-hot)+srgb('#ff8a30')*3*hot; sm_=particles(P[ok],Q[ok],(.07+.26*(1-np.exp(-a*1.2)))[ok],col[ok]*.8,.55) if ok.any() else None; sc.show(cr,t>te-.12); u=((t-te)*(.9+.5*fo[:,3])+fo[:,0])%1.0*1.15; al=(t-te>fo[:,0]*.35)&(t>te); an=fo[:,1]*TAU; vr=.25+.85*fo[:,2]; vy=5.2*(.6+.4*fo[:,3])*np.exp(-er*.16); F0=np.c_[vr*np.cos(an)*u,1.05+vy*u-5.2*u*u,vr*np.sin(an)*u*.8]; u2=u-.035; F1=np.c_[vr*np.cos(an)*u2,1.05+vy*u2-5.2*u2*u2,vr*np.sin(an)*u2*.8]; al&=F0[:,1]>.1; lv=particles(F0[al],F1[al],.022+.02*fo[al,2],lerp(srgb('#ffd070')*5,srgb('#ff4a10')*2,u[al,None]/1.1),.9,True) if al.any() else None; sm_=allparts(sm_,lv) if sm_ is not None or lv is not None else None
        p=curve((0,(1.1,-3.6,6.2)),(c1,(.7,-3.2,7.4)),(te,(.9,.6,8.6)),(k.dur+.5,(-1.0,1.6,8.8)))(t)+hand(t,.015)+shake(t,te,.10,1.4); at=curve((0,(0,-4.6,1.)),(c1,(0,-3.6,1)),(te,(0,.0,.3)),(k.dur+.5,(0,1.45,0)))(t); sc.light(0,'point',pos=p+V3(-4,4.5,.5),col='#ffeccc',power=330,rad=.6); sc.light(1,'point',pos=(6,4,-5),col='#7ab0ff',power=150,rad=.8); sc.light(2,'point',pos=(0,max(-H,min(y1,1.2)),1.9),col='#ff7a28',power=5+22*pw*np.exp(-er*.5),rad=.3,shadow=0); sc.amb('#5a6472',.24); sc.look(p,at,40,ap=3.,foc=np.linalg.norm(p-V3(0,at[1],1.2))); sc.parts=sm_
    return sc,f
@shot('e10b','e10',5.75)
def e10b(k):
    """a hand reaches for one, at six thousand kilometres an hour"""
    sc,L,sh,e,d=fallscene(k,['oliv'],seed=9); q=np.random.default_rng(15); dm=diamat(sc,emit=.45); me=sc.mesh(diamesh()); D0=42.; tm=k.card('e10',3)-.15; hh=keys((0,0),(tm-1.2,D0-9.),(tm-.45,D0-1.55),(tm+.25,D0+.35),(tm+.75,D0+7.),(k.dur+.4,D0+7+(k.dur+.4-tm-.75)*24)); a0=-np.pi/2+.12; big=(sc.inst(me,mat=dm),T(4.0*np.cos(a0),0,4.0*np.sin(a0))@axang((1,.4,.2),.5)@Sc(.27)); I=[]; M=Marks(sc,[('6,000 km/h',D0+34.)],size=1.05,R=4.4,emit=1.5)
    for i in range(40): a=q.uniform(0,TAU); I.append((sc.inst(me,mat=dm),T(4.7*np.cos(a),0,4.7*np.sin(a))@axang(q.normal(size=3),i)@Sc(q.uniform(.05,.12)),D0+q.uniform(-30,60)))
    cam=curve((0,(1.9,1.0,1.9)),(tm,(1.75,.55,-.2)),(tm+1.0,(1.6,1.6,1.6)),(k.dur+.5,(-.6,3.6,1.6))); at=curve((0,(-.1,-.2,-1.2)),(tm,(-.05,.0,-3.0)),(tm+1.0,(0,-.6,-.4)),(k.dur+.5,(0,-2.,0)))
    def f(t):
        h=float(hh(t)); sh.step(h); M.step(h,.3); sc.set(big[0],T(0,h-D0,0)@big[1]); [sc.set(i,T(0,h-dep,0)@m) for i,m,dep in I]; w=h/16; r=floaty(w*1.2,3); re=bump(t,tm-1.3,tm-.3,tm+.35,tm+.8); r['shR']=Rz(-1.02*(1-re)-.15*re)@Rx(-.25*(1-re)-1.62*re); r['elR']=Rz(-.35*(1-re))@Rx(-.5*(1-re)-.05*re); r['haR']=Rx(-.2*re); r['head']=Rx(-.15-.2*re)@Ry(.15*np.sin(t)); e.pose(T(.12,-.25+.2*re,-1.55*re-.5)@Ry(np.pi)@Rx(.55-.2*re),r,w,wind=.8); p=cam(t)+hand(t,.03); air(sc,'oliv',cam=p,head=e.lamp()); sc.light(4,'point',pos=(1.0,.9,-2.2),col='#ffffff',power=6*re,rad=.08,shadow=0); sc.look(p,at(t),lerp(56,64,ez((t-tm)/1.5)),ap=2.4,foc=lerp(3.0,4.0,re)); y=h-D0; u=abs(np.sin(t*3.1))**6; gl=particles(np.array([[4.0*np.cos(a0)*.92,y+.10,4.0*np.sin(a0)*.92]]),None,.16*u+.02,srgb('#ffffff')*2.2,.8,True) if abs(y)<6 else None; sc.parts=allparts(d.parts(t,off=lambda q:float(hh(q))),gl)
    return sc,f
