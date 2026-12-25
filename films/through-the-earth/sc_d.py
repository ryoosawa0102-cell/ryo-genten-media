"""The crust: a gold mine, the deepest hole ever drilled, a rusty lid, and how little of the way that is."""
from assets import *
from film import shot
from sc_c import fallscene,Marks
from sc_a import Drum
def arch(w,h,n=20): r=w/2; a=np.linspace(0,np.pi,n); return np.r_[[(r,0.)],np.c_[r*np.cos(a),h-r+r*np.sin(a)],[(-r,0.)]]
def inside(c,zs,amp=0.,seed=0):
    """the inner face of a passage with outline c (xy), running along z"""
    c=np.asarray(c,float); n=len(c); zs=np.asarray(zs,float); m=c.mean(0); P=np.array([[(x,y,z) for x,y in c] for z in zs]).reshape(-1,3)
    if amp: d=np.c_[P[:,0]-m[0],P[:,1]-m[1],0*P[:,0]]; d/=np.linalg.norm(d,axis=1,keepdims=True); P=P+d*(amp*(geo.fbm(P*1.1,3,seed)+.35)*(P[:,1]>c[:,1].min()+.02))[:,None]
    g=smooth(G(P,geo.grid(n,len(zs),True))); 
    if ((np.c_[m[0]-P[:,0],m[1]-P[:,1],0*P[:,0]]*g['N']).sum(1)).mean()<0: g['F']=g['F'][:,::-1]; g['N']=-g['N']
    return g
def beam(a,b,r,n=8): return geo.tube([a,b],r,n)
def tricone(steel,teeth,spin=(0,0,0),pipe=0.):
    """rolling-cone drill bit, radius 1, teeth touching y=0, stem upwards"""
    g=[withmat(geo.lathe([(0,3.4),(.50,3.4),(.50,2.5),(.82,2.0),(.86,1.5),(.62,1.25),(0,1.2)],40,40),steel)]
    if pipe: g.append(withmat(xf(geo.cyl(.44,pipe,36,.0),T(0,3.3+pipe/2,0)),steel))
    for j in range(3):
        a=j*TAU/3; g.append(withmat(xf(geo.box(.62,1.35,.34,.10),Ry(-a)@T(.80,1.12,0)@Rz(-.10)@Ry(np.pi/2)),steel)); C=Ry(-a)@T(.80,.58,0)@frame_to((-1,-.32,0))@Ry(spin[j]); c=[withmat(geo.lathe([(0,.80),(.14,.76),(.30,.56),(.36,.52),(.46,.30),(.50,.26),(.54,.0),(.46,-.10),(0,-.10)],36,30),steel)]
        for h,rr,n,ti in ((.10,.52,13,.15),(.40,.40,9,.45),(.64,.21,6,.8)): c+=[withmat(xf(geo.lathe([(0,.13),(.045,.11),(.075,.0),(.07,-.05),(0,-.05)],12,50),Ry(-b)@T(rr,h,0)@Rz(-np.pi/2+ti)),teeth) for b in np.arange(n)*TAU/n]
        g+=[xf(q,C) for q in c]
    return merge(*g)
@shot('d1','@d',0.)
def d1(k):
    """the ice ends; rock comes up like a dark floor and opens"""
    v=19.; D0=2.35*v; sc,L,sh,e,d=fallscene(k,['icedeep',('rock',D0)],seed=3); q=np.random.default_rng(7); cam=curve((0,(1.1,3.5,1.4)),(1.8,(1.3,3.0,1.8)),(3.0,(2.4,1.2,2.6)),(k.dur+.6,(2.9,.1,2.2))); at=curve((0,(0,-2.6,0)),(1.8,(0,-2.,0)),(3.0,(0,-.2,0)),(k.dur+.6,(0,.4,0)))
    st=[sc.mesh(geo.rock(1.,60+i,18,.4)) for i in range(5)]; gr=sc.mat(CLAY,'#6b5a4a',scale=2,bump=.3,rough=.8,p=(.5,)); S_=[]
    for i in range(46): a=q.uniform(0,TAU); r=5.05+q.normal()*.12; dep=D0+q.normal()*.8-.2; S_.append((sc.inst(st[i%5],mat=gr),T(r*np.cos(a),0,r*np.sin(a))@Ry(q.uniform(0,6))@Sc(q.uniform(.15,.62)),dep))
    def f(t):
        h=v*t; sh.step(h); [sc.set(i,T(0,h-dep,0)@m) for i,m,dep in S_]; b=ez((h-D0+10)/20); e.pose(Ry(.2)@Rx(1.15-.15*b)@Rz(.25*np.sin(t*.7)),floaty(t,5),t,wind=.85); p=cam(t)+hand(t,.035); air(sc,'icedeep','rock',b,cam=p,head=e.lamp(),key=lerp(.8,1.,b)); sc.look(p,at(t),lerp(64,56,ez(t/3)),ap=1.9,foc=np.linalg.norm(p)); sc.parts=d.parts(t,off=lambda q:v*q)
    return sc,f
GALLERY=(3.1,3.1)
def gallery(sc,L,sh,seed,k=-5,y0=2.4):
    """a mine passage that opens into the shaft at -z; returns the depth of its floor and the things that ride with it"""
    w,h=GALLERY; m=sc.mat; g,_=shaft_geo('rock',5.,8.,6,seed,0)[k%6]; V=g['V']; a=arch(w+.8,h+.5); x,y=np.abs(V[:,0]),V[:,1]-(y0-.35); r=(w+.8)/2; bad=(V[:,2]<0)&(y>0)&(((x<r)&(y<h+.85-r))|((x**2+(y-(h+.85-r))**2)<r*r)); F=g['F'][~bad[g['F']].all(1)]; sh.special[k]=sc.mesh(withmat(dict(g,F=F),L.rock)); D=-(k*8+y0); P=Pass(sc)
    co=m(CLAY,'#b9a88c',scale=1.4,bump=.18,rough=.85,p=(.4,)); wall=m(CLAY,'#8a6442',scale=1.0,bump=.8,rough=.85,spec=.15,p=(.8,)); fl=m(CLAY,'#6a5440',scale=1.6,bump=.4,rough=.9,p=(.6,)); st=m(METAL,'#b8bcc0','#6a5a4a',metal=1,rough=.35,spec=1,scale=5,bump=.05); wo=m(WOOD,'#a87848','#5c3a1e',scale=2,bump=.2,rough=.7); lamp=m(CLAY,'#fff4d8',ecol='#ffdc9a',emit=16.); gold=m(METAL,'#ffd060','#d89a30',metal=1,rough=.2,spec=1.2,scale=5,ecol='#ffb840',emit=.35); ore=m(CLAY,'#5a5048',scale=3,bump=.4,rough=.7,spec=.3,p=(.6,)); red=m(CLAY,'#c8452f',scale=3,bump=.08,rough=.5,spec=.4,p=(.35,)); dk=m(CLAY,'#26241f',scale=3,bump=.1,rough=.6,spec=.3,p=(.3,))
    out=xf(geo.extrude([arch(w+1.5,h+.75)+(0,-.42),arch(w,h)[::-1]],1.6,.06),T(0,0,-4.75)); P.add(sc.inst(sc.mesh(out),mat=co),np.eye(4),D); zs=np.linspace(-4.5,-22,40); P.add(sc.inst(sc.mesh(inside(np.r_[arch(w+.1,h+.05,26)],zs,.55,3)),mat=wall),np.eye(4),D); P.add(sc.inst(sc.mesh(geo.box(w+1.,.1,18)),mat=fl),T(0,-.05,-13),D)
    P.add(sc.inst(sc.mesh(merge(*[withmat(xf(geo.box(.07,.11,17.6),T(x,.10,-12.8)),st) for x in (-.46,.46)],*[withmat(xf(geo.box(1.35,.07,.18,.02),T(0,.035,-4.2-.72*i)),wo) for i in range(24)]))),np.eye(4),D)
    P.add(sc.inst(sc.mesh(merge(*[withmat(xf(geo.sphere(.11,18),T(0,h-.34,z)),lamp) for z in (-6.2,-9.4,-12.8,-16.4,-20.)],*[withmat(xf(geo.torus(.13,.018,20,6),T(0,h-.34,z)),dk) for z in (-6.2,-9.4,-12.8)],withmat(geo.tube(spline([(0,h-.2,-4.4),(.05,h-.2,-6.2),(-.05,h-.25,-7.8),(0,h-.2,-9.4),(0,h-.22,-12.8),(0,h-.2,-20)],50),.016,6),dk)))),np.eye(4),D)
    q=np.random.default_rng(5); tub=geo.extrude([np.array([(-.46,.36),(.46,.36),(.68,1.12),(-.68,1.12)])],1.45,.05); C_=[withmat(xf(tub,np.eye(4)),red),withmat(xf(geo.box(1.46,.07,1.55,.02),T(0,1.12,0)),dk),withmat(xf(geo.box(.7,.12,1.7,.02),T(0,.32,0)),dk)]+[withmat(xf(geo.cyl(.19,.09,28),T(x,.20,z)@Rz(np.pi/2)),st) for x in (-.46,.46) for z in (-.48,.48)]
    for i in range(34): u=q.uniform(-1,1,2); C_.append(withmat(xf(geo.rock(1.,80+i%9,12,.4),T(u[0]*.52,1.16+.24*(1-u[0]**2)*(1-u[1]**2)+q.uniform(-.03,.06),u[1]*.58)@Ry(i)@Sc(q.uniform(.10,.20))),gold if q.random()<.4 else ore))
    cart=P.add(sc.inst(sc.mesh(merge(*C_))),T(-.0,.10,-6.6),D); men=[]
    for x,z,a,c,hh in ((-1.08,-5.6,.25,'#e8782a','#f6cf3a'),(1.10,-7.6,-.35,'#2f6f8f','#f4f0e4')):
        P.add(sc.inst(sc.mesh(peg_geo(c,hat=hh)),mat=m(CLAY,'#ffffff',scale=6,bump=.03,rough=.5,spec=.4,p=(.08,),flags=VCOL)),T(x,0,z)@Ry(a)@Sc(1.72),D); P.add(sc.inst(sc.mesh(merge(withmat(xf(geo.cyl(.045,.04,18),Rx(np.pi/2)),dk),withmat(xf(geo.sphere(.032,14),T(0,0,.02)),lamp)))),T(x,0,z)@Ry(a)@Sc(1.72)@T(0,.90,.155),D); men.append((T(x,0,z)@Ry(a)@Sc(1.72)@T(.20,.545,.02),sc.inst(sc.mesh(xf(geo.capsule(.046,.25,16),T(0,.15,0))),mat=m(CLAY,c,scale=6,bump=.03,rough=.5,spec=.4,p=(.08,)))))
    return D,P,men
@shot('d2','d2',-.45)
def d2(k):
    sc,L,sh,e,d=fallscene(k,['rock'],seed=2); D,P,men=gallery(sc,L,sh,2); hh=keys((0,0),(1.35,D-14),(1.95,D-4.2),(3.75,D+.9),(4.25,D+7.5),(k.dur+.5,D+32)); cam=curve((0,(1.6,2.4,3.5)),(2.0,(1.75,.9,3.7)),(k.dur+.4,(1.0,-.2,3.2)))
    def f(t):
        h=float(hh(t)); sh.step(h); P.step(h); y=h-D; w=h/19.; [sc.set(i,T(0,y,0)@M@Rz(-2.45+.42*np.sin(t*7+j))) for j,(M,i) in enumerate(men)]; r=floaty(w*1.4,2); up=bump(t,1.9,2.4,3.5,3.9); s_=.35*np.sin(t*8)*up; r['shR']=Rz(-1.02-1.2*up)@Rx(-.2*(1-up)); r['elR']=Rz(-.3-.55*up+s_); r['head']=Rx(-.12)@Ry(.4*up); e.pose(T(-1.95,.55,-.3)@Ry(np.pi-.45)@Rx(.45),r,w*1.2,wind=.75); p=cam(t)+hand(t,.03); air(sc,'rock',cam=p,head=e.lamp(),key=.8); near=np.exp(-(y/5.)**2)
        sc.light(4,'point',pos=(0,y+2.55,-6.2),col='#ffd8a0',power=26,rad=.12,range=16); sc.light(5,'point',pos=(0,y+2.3,-10.5),col='#ffcf90',power=30,rad=.15,range=18,shadow=0); sc.look(p,(-.35,lerp(-.8,.4,ez(t/3.2)),-3.4),lerp(60,50,ez((t-1)/1.6)),ap=2.0,foc=lerp(3.8,8.,ez((t-1.5)/.8))); sc.parts=d.parts(t,off=lambda q:float(hh(q)))
    return sc,f
def drillpipe(sc,n=24):
    m=sc.mat; st=m(METAL,'#c4c8cc','#7a6a5c',metal=1,rough=.32,spec=1.1,scale=4,bump=.05,flags=REFL); ti=m(METAL,'#f0f2f4','#b0b4b8',metal=1,rough=.18,spec=1.2,scale=8); r=.115
    g=[withmat(xf(geo.cyl(r,3.0,24,0.),T(0,1.35+1.5+3.*i,0)),st) for i in range(n)]+[withmat(xf(geo.cyl(r*1.45,.34,24,.03),T(0,1.35+3.*i,0)),st) for i in range(1,n+1)]; return sc.inst(sc.mesh(merge(*g,xf(tricone(st,ti),Sc(.38)))))
@shot('d3','d3',-.45)
def d3(k):
    """a steel pipe runs down beside us, and stops"""
    sc,L,sh,e,d=fallscene(k,['rock'],seed=4); pi=drillpipe(sc); D=51.; hh=keys((0,0),(1.9,36),(2.7,45.5),(4.75,52.6),(5.35,62),(k.dur+.5,92)); cam=curve((0,(.3,1.9,3.4)),(2.6,(-.4,.7,2.9)),(4.7,(-.9,.15,2.5)),(k.dur+.5,(-1.5,-.6,2.9)))
    def f(t):
        h=float(hh(t)); sh.step(h); y=h-D; sc.set(pi,T(1.75,y,-2.95)); w=h/19.; tu=ez((t-2.3)/.8); r=floaty(w*1.3,6); r['head']=Rx(-.12)@Ry(-.75*tu); e.pose(T(-.55,.0,-.3)@Ry(np.pi-.55)@Rx(.85),r,w,wind=.8); p=cam(t)+hand(t,.03); air(sc,'rock',cam=p,head=e.lamp(),key=.95); sc.light(4,'point',pos=(.7,min(y,3)+1.1,-1.2),col='#fff0d0',power=9*ez((t-1.)/1.2),rad=.2,range=9); sc.look(p,(lerp(.1,.95,ez((t-1.6)/1.6)),lerp(-.4,.35,ez((t-2.4)/1.6)),-2.),lerp(60,46,ez((t-1.4)/2.4)),ap=2.2,foc=lerp(3.4,5.6,ez((t-1.8)/1.2))); sc.parts=d.parts(t,off=lambda q:float(hh(q)))
    return sc,f
# ---------- Kola ----------
def derrick(h=3.0,b=.55,t=.15):
    red,wh=srgb('#c8402c'),srgb('#f2ead8'); g=[]; n=8; ys=h*(1-(1-np.linspace(0,1,n+1))**1.15); half=lambda y:b+(t-b)*(y/h)
    C=lambda j,y:V3(half(y)*(1 if j in (0,3) else -1),y,half(y)*(1 if j<2 else -1))
    for i in range(n):
        c=red if i%2==0 else wh; a,z=ys[i],ys[i+1]
        for j in range(4): g+=[color(beam(C(j,a),C(j,z),.026),c),color(beam(C(j,z),C((j+1)%4,z),.014,6),c),color(beam(C(j,a),C((j+1)%4,z),.010,6),c),color(beam(C((j+1)%4,a),C(j,z),.010,6),c)]
    g+=[color(xf(geo.box(.42,.12,.42,.02),T(0,h+.05,0)),wh),color(xf(geo.cyl(.07,.1,16),T(0,h+.15,0)),red),color(beam((0,h,0),(0,0,0),.008,6),(.05,.05,.05))]; return merge(*g)
def tundra(sc,W=7.,H=2.4,n=120,seed=3):
    """a slab of northern country on a plinth of rock"""
    u=np.linspace(-W/2,W/2,n); X,Z=np.meshgrid(u,u); P=np.stack([X,0*X,Z],-1); r=np.hypot(X,Z); far=ez((r-1.4)/2.0); Y=(.75*np.maximum(-.12,geo.fbm(P*.42,4,seed)+.06)+.10*geo.fbm(P*1.8,3,seed+3))*far; lake=ez((1.05-np.hypot(X-1.9,(Z-1.7)*1.3))/.35); Y=Y*(1-lake)-.10*lake; nz=geo.fbm(P*1.3,4,seed+7); c=np.array([srgb(x) for x in ('#7f8a48','#a8924a','#b4683a','#8d8578','#59683a')]); w=np.stack([np.ones_like(nz)*.35,np.clip(nz*5+.3,0,1),np.clip(-nz*6-.4,0,1),np.clip((Y-.34)*7,0,1.6),np.clip(geo.fbm(P*2.6,2,seed+9)*6,0,1)],-1); w/=w.sum(-1,keepdims=True); C=(w@c).reshape(-1,3)
    V=np.stack([X,Y,Z],-1).reshape(-1,3); F=geo.grid(n,n)[:,::-1]; g=smooth(G(V,F)); g['F']=g['F'] if g['N'][:,1].mean()>0 else g['F'][:,::-1]; g['N']=np.where(g['N'][:,1:2]<0,-g['N'],g['N']); ed=np.r_[np.c_[np.arange(n),0*np.arange(n)],np.c_[np.full(n-2,n-1),np.arange(1,n-1)],np.c_[np.arange(n)[::-1],np.full(n,n-1)],np.c_[np.zeros(n-2,int),np.arange(1,n-1)[::-1]]]; idx=ed[:,1]*n+ed[:,0]; T_=V[idx]; m_=len(T_); S_=np.r_[T_,T_*(1,0,1)+(0,-H,0)]; sf=G(S_,geo.grid(m_,2,True)); sf=crease(sf,40); out=(sf['N']*np.c_[sf['V'][:,0],0*sf['V'][:,0],sf['V'][:,2]]).sum(1).mean()
    if out<0: sf['F']=sf['F'][:,::-1]; sf['N']=-sf['N']
    m=sc.mat; top=sc.inst(sc.mesh(dict(g,C=C)),mat=m(CLAY,'#ffffff',scale=3.,bump=.35,rough=.9,p=(.35,),flags=VCOL)); side=sc.inst(sc.mesh(sf),mat=m(STRATA,'#ffffff',scale=2.2,bump=.35,rough=.85,p=(.11,.10),tex=sc.tex(palette(ROCKC,256,6)))); sn=dict(g,V=V+np.c_[0*V[:,0],.10*geo.fbm(V*(1.6,0,1.6)+3,3,5)+.012,0*V[:,0]]); sn=smooth(G(sn['V'],g['F'])); snow=sc.inst(sc.mesh(sn),mat=m(SNOW,'#f4f8fc',scale=3,bump=.25,rough=.85,p=(.6,),sss=.2)); wa=sc.inst(sc.mesh(geo.surf(lambda a,b:(1.9+1.15*b*np.cos(TAU*a),0*a-.045,1.7+.9*b*np.sin(TAU*a)),40,3)),mat=m(WATER,'#2a5a78','#5a9ab8',scale=1.5,bump=.05,rough=.05,spec=1.2,flags=REFL)); hgt=lambda x,z:float(Y[np.argmin(abs(u-z)),np.argmin(abs(u-x))]); return [top,side,snow,wa],hgt
@shot('d4','d4',-.45)
def d4(k):
    """down onto the top of the globe, where a drilling tower stands"""
    sc=k.scene(); g=Globe(sc); st=stars(1200,8,R=400,k=1.2); la,lo=69.4,30.6; de=sc.inst(sc.mesh(derrick()),mat=sc.mat(CLAY,'#ffffff',scale=9,bump=.02,rough=.5,spec=.4,p=(.05,),flags=VCOL)); g.pin(de,la,lo,.013,None,.032); tm=sc.mesh([tree(i,1.) for i in range(3)][0]); tr=sc.mat(CLAY,'#ffffff',scale=6,bump=.05,rough=.8,p=(.1,),flags=VCOL); q=np.random.default_rng(3)
    for i in range(46):
        a,b=la+q.normal()*4.5-3,lo+q.normal()*13
        if abs(a-la)+abs(b-lo)*.35>1.7 and landmask()[int((90-a)/180*1024)%1024,int((b+180)/360*2048)%2048]: g.pin(sc.inst(tm,mat=tr),a,b,.013,Ry(q.uniform(0,6)),q.uniform(.018,.034))
    n=ll(la,lo); up=ll(la+68,lo+8); fl=label(sc,'KOLA',.050,'#fff3d6',emit=.6,wght=700)[0]; ho=sc.inst(sc.mesh(geo.torus(.030,.0022,48,8)),mat=sc.mat(CLAY,'#ffcf40',ecol='#ffc030',emit=3.)); g.pin(ho,la,lo,.018)
    def f(t):
        x=ez5((t+.25)/(k.dur+.15)); g.place(np.eye(4)); d=float(np.exp(lerp(np.log(3.2),np.log(1.27),x))); P=ll(lerp(38,55,x),lerp(66,36,x),d)+hand(t,.004); A=lerp((0,0,0),n*1.03,ez(x*1.15)); follow(sc,P,A,44,30); sc.light(3,'sun',dir=ll(30,95),col='#ffe8c8',power=1.0); sc.env('#02050e','#0a1a34','#03060e',k=.7); sc.amb('#4a5a78',.30); up_=lerp((0,1,0),n,x); up_/=np.linalg.norm(up_); rt=np.cross(A-P,up_); rt/=np.linalg.norm(rt); D_=np.linalg.norm(P-n*1.05); face(sc,fl,n*(1.02+.12*min(1,D_))+rt*.17*D_+up_*.03*D_,P,.95*D_*ez((t-.6)/.5),up=up_); sc.look(P,A,36,ap=3.5,foc=np.linalg.norm(P-n*1.02),up=lerp((0,1,0),n,x)); sc.parts=starparts(st,P)
    return sc,f
@shot('d4b','d4',1.95)
def d4b(k):
    """days and winters run past the tower"""
    sc=k.scene(); studio(sc,'#101c28','#2c5470',y=-2.4,R=14); B,h=tundra(sc); m=sc.mat; vc=m(CLAY,'#ffffff',scale=7,bump=.04,rough=.6,spec=.3,p=(.10,),flags=VCOL); de=sc.inst(sc.mesh(derrick()),T(0,.02,0),mat=vc); q=np.random.default_rng(2); sh=sc.inst(sc.mesh(merge(xf(house(1,'#e6dcc6','#8a4a3a',1.1,.42,.7),T(-.95,0,.35)),xf(house(2,'#c8d4d8','#4a5a66',.8,.36,.5),T(.75,0,-.85)@Ry(.6)),color(xf(geo.box(1.5,.10,1.5,.02),T(0,.05,0)),srgb('#9a8f80')))),mat=vc)
    for i in range(46):
        a=q.uniform(0,TAU); r=q.uniform(1.7,3.3); x,z=r*np.cos(a),r*np.sin(a)
        if max(abs(x),abs(z))<3.3 and np.hypot(x-1.9,z-1.7)>1.2: sc.inst(sc.mesh(tree(i%4,1.)) if i<4 else 0,T(x,h(x,z)-.02,z)@Ry(q.uniform(0,6))@Sc(q.uniform(.28,.55)),mat=vc) if i<4 else sc.inst(tm[i%4],T(x,h(x,z)-.02,z)@Ry(q.uniform(0,6))@Sc(q.uniform(.28,.55)),mat=vc)
        if i<4: tm=[int(sc.I['mesh'][sc.n-1])]+(tm if i else []); tm=(tm*4)[:4]
    cm=m(CLAY,'#ffffff',scale=2,bump=.1,rough=1,sss=.6,ecol='#dfe8f4',emit=.12); cl=[(sc.inst(sc.mesh(cloud(i,w=1.7)),mat=cm),q.uniform(-2.8,2.8),2.5+.22*i,q.uniform(0,9)) for i in range(5)]; win=m(CLAY,'#ffe9a8',ecol='#ffcf70',emit=5.); wi=sc.inst(sc.mesh(merge(*[xf(geo.box(.16,.12,.03),T(-.95+x,.26,.71)) for x in (-.3,.0,.3)],xf(geo.sphere(.06,14),T(0,3.24,0)))),mat=win)
    def f(t):
        day=t*.95+.12; a=TAU*day; el=np.sin(a); d=V3(np.cos(a),.62*el+.10,.42); s_=clamp(el*2.5+.35); ye=ez(.5+.5*np.sin(t*2.6+1.2)); sc.set(B[2],T(0,-.16+.20*ye,0)); [sc.set(i,T((x0+3.4*t+4.5)%9-4.5,y,z)@Sc(1.0*min(1,ez((4.5-abs((x0+3.4*t+4.5)%9-4.5))/1.)+.001))) for i,z,y,x0 in cl]
        sc.light(0,'sun',dir=d if d[1]>.02 else V3(d[0],.02,d[2]),col=mix('#ff9a50','#fff0d8',clamp(el*1.6)),power=4.2*s_,rad=.04); sc.light(1,'point',pos=(-4,5,-4),col='#5a8cff',power=70,rad=.6); sc.light(2,'point',pos=(3.5,3.5,6),col='#a8c4ff',power=22,rad=.8,shadow=0); sc.I['emit'][wi]=.15+1.*(1-s_); sc.light(3,'point',pos=(0,3.5,0),col='#ffd890',power=3*(1-s_),rad=.1,shadow=0); sc.amb('#5a6c88',.24); p=curve((0,(4.4,2.3,6.6)),(k.dur+.4,(2.6,1.9,4.9)))(t)+hand(t,.012); sc.look(p,(0,lerp(1.1,1.25,t/2),0),40,ap=3,foc=np.linalg.norm(p-V3(0,1,.3)))
    return sc,f
def plate_geo(): p=[(0,.030),(.62,.030),(.70,.045),(.80,.10),(.98,.155),(1.,.148),(.99,.135),(.80,.075),(.62,.0),(0,.0)]; return geo.lathe(p,72,60)
def cutlery():
    from shapely.geometry import LineString,Point,Polygon,box as sb
    from shapely.ops import unary_union
    h=LineString([(0,-1.0),(0,.15)]).buffer(.052); fo=unary_union([LineString([(0,.1),(0,.35)]).buffer(.035),Polygon([(-.15,.62),(-.13,.46),(-.05,.36),(.05,.36),(.13,.46),(.15,.62)]).buffer(.012)]+[sb(x-.018,.55,x+.018,1.0).buffer(.008) for x in (-.135,-.045,.045,.135)]+[h]); kn=unary_union([h,Polygon([(-.05,.12),(.045,.12),(.055,.8),(.03,.98),(-.02,1.03),(-.06,.95)]).buffer(.012)]); return [geo.extrude([np.array(s.exterior.coords)[:-1][::(1 if geo.area2(np.array(s.exterior.coords)[:-1])>0 else -1)]],.05,.016) for s in (fo,kn)]
@shot('d4c','d4',3.65)
def d4c(k):
    """the mouth of the hole, and a plate that just covers it"""
    sc=k.scene(); m=sc.mat; q=np.random.default_rng(4); n=130; u=np.linspace(-1,1,n); u=np.sign(u)*np.abs(u)**1.7*16; X,Z=np.meshgrid(u,u); P=np.stack([X,0*X,Z],-1); Y=.10*geo.fbm(P*.8,4,3)+.05*geo.fbm(P*3,3,8)-.02; Y=np.where(np.hypot(X,Z)<1.08,-7.,Y); g=smooth(G(np.stack([X,Y,Z],-1).reshape(-1,3),geo.grid(n,n)[:,::-1])); g['F']=g['F'] if g['N'][:,1].mean()>0 else g['F'][:,::-1]; g['N']=np.where(g['N'][:,1:2]<0,-g['N'],g['N']); nz=geo.fbm(P*.7,4,5).reshape(-1,1); g['C']=mix('#6f7440','#a07a48',np.clip(nz*4+.5,0,1)); sc.inst(sc.mesh(g),mat=m(CLAY,'#ffffff',scale=2.6,bump=.7,rough=.95,p=(.6,),flags=VCOL))
    ps=[sc.mesh(geo.rock(1.,i,18,.35,(1,.7,1))) for i in range(5)]; sm=m(CLAY,'#8d8578',scale=3,bump=.25,rough=.8,p=(.5,))
    for i in range(130):
        a=q.uniform(0,TAU); r=1.5+q.pareto(1.6)*.9
        if r<13: sc.inst(ps[i%5],T(r*np.cos(a),0,r*np.sin(a))@Ry(a*3)@Sc(q.uniform(.05,.24)),mat=sm)
    st=m(METAL,'#a8aeb4','#6a5444',metal=1,rough=.36,spec=1,scale=2.4,bump=.10); dk=m(CLAY,'#020202',rough=1); sc.inst(sc.mesh(merge(withmat(geo.lathe([(1.04,.62),(1.16,.62),(1.20,.58),(1.20,.44),(1.12,.42),(1.12,-.3)],80,30),st),withmat(xf(geo.lathe([(1.04,.62),(1.04,-6)],80,30),np.eye(4)),st),*[withmat(xf(geo.cyl(.055,.10,6,.01),T(1.34*np.cos(a),.22,1.34*np.sin(a))),st) for a in np.arange(12)*TAU/12],withmat(geo.lathe([(1.12,.17),(1.46,.17),(1.48,.14),(1.48,.06),(1.12,.02)],80,30),st)))); [sc.inst(sc.mesh(x),mat=dk) for x in (xf(geo.cyl(1.03,.02,60),T(0,-3.4,0)),)]
    por=m(CLAY,'#fbf7ee',scale=2,bump=.01,rough=.10,spec=1.1,p=(.02,),flags=REFL); bl=m(CLAY,'#2458a8',scale=5,bump=.01,rough=.15,spec=1.,p=(.2,)); pl=sc.inst(sc.mesh(merge(withmat(plate_geo(),por),withmat(xf(geo.torus(.90,.012,72,8),T(0,.128,0)@Sc(1,.5,1)),bl),withmat(xf(geo.torus(.80,.007,72,8),T(0,.103,0)@Sc(1,.5,1)),bl)))); si=m(METAL,'#f0f2f4','#c0c6cc',metal=1,rough=.14,spec=1.2,scale=2,flags=REFL); fo,kn=[sc.inst(sc.mesh(x),mat=si) for x in cutlery()]; t0=.78; ev=[t0,t0+.55,t0+.80]
    def drop(x,h=2.6,g=13.): 
        y=h-.5*g*x*x
        if y>0: return y,0.
        x1=x-np.sqrt(2*h/g); w=np.exp(-x1*6); return .0,w
    def f(t):
        x=max(0,t-ev[0]+.62); y,w=drop(x); ph=22*t; sc.set(pl,T(0,.625+y+.05*w,0)@Rx(.10*w*np.cos(ph))@Rz(.10*w*np.sin(ph))@Ry(.8*t)@Sc(1.17) if t>ev[0]-.62 else T(0,60,0))
        for i,tt,xx,r in ((fo,ev[1],-1.95,.07),(kn,ev[2],1.95,-.05)): x=max(0,t-tt+.35); y,w=drop(x,.8); sc.set(i,T(xx,.16+y,.05)@Rx(-np.pi/2+.25*w*np.cos(26*t))@Rz(r)@Sc(1.25) if t>tt-.35 else T(0,60,0))
        p=curve((0,(1.1,3.6,3.7)),(k.dur+.4,(.35,4.3,2.6)))(t)+hand(t,.015)+shake(t,ev[0],.02,.3); sc.env('#7e9cc0','#d8dde0','#5a5a48',power=.5,sun=srgb('#ffe2b0')*.7,haze=.5,k=.62); sc.amb('#8a9cb4',.24); sc.light(0,'sun',dir=(.62,.46,.35),col='#ffe2b8',power=2.7,rad=.05); sc.look(p,(0,.35,-.05),42,ap=3.6,foc=np.linalg.norm(p-V3(0,.6,.3))); sc.grade(expo=.95)
    return sc,f
KY=([1970,1975,1979,1983,1989],[0,7263,9584,12000,12262])
@shot('d4d','d4',6.35)
def d4d(k):
    """nineteen years on the way down: 2 units = 1 km"""
    sc=k.scene(); m=sc.mat; U=2.; W=9.; H=30.; tx=sc.tex(palette(ROCKC,512,9)); fa=geo.surf(lambda u,v:((u-.5)*2*W,.35-v*H,.10*geo.fbm(np.stack([(u-.5)*2*W*.5,-v*H*1.2,0*u],-1),4,5)-.05),120,260); fa['F']=fa['F'] if fa['N'][:,2].mean()>0 else fa['F'][:,::-1]; fa['N']=np.where(fa['N'][:,2:3]<0,-fa['N'],fa['N']); V=fa['V']; hot=clamp((-V[:,1]-14)/12)[:,None]; fa['C']=lerp((1.,1.,1.),(1.35,.82,.62),hot); sc.inst(sc.mesh(fa),mat=m(STRATA,'#ffffff',scale=1.4,bump=.5,rough=.85,spec=.1,p=(.055,.13),tex=tx,flags=VCOL)); gr=m(CLAY,'#74703e',scale=3,bump=.5,rough=.9,p=(.5,)); top=geo.surf(lambda u,v:((u-.5)*2*W,.38+.10*geo.fbm(np.stack([(u-.5)*12,0*u,v*4],-1),3,3)-.35*v*v*0,.12-v*7),80,30); top['N']=np.where(top['N'][:,1:2]<0,-top['N'],top['N']); sc.inst(sc.mesh(top),mat=gr)
    vc=m(CLAY,'#ffffff',scale=7,bump=.04,rough=.6,spec=.3,p=(.10,),flags=VCOL); sc.inst(sc.mesh(derrick(1.9,.36,.10)),T(0,.38,-.45),mat=vc); [sc.inst(sc.mesh(tree(i,.55)),T(x,.38,z),mat=vc) for i,(x,z) in enumerate([(-1.5,-.6),(-2.2,-1.2),(1.7,-.9),(2.6,-.5),(-3.4,-.8),(3.6,-1.4),(-4.6,-1.)])]; sc.inst(sc.mesh(house(1,'#e6dcc6','#8a4a3a',.55,.22,.36)),T(-.8,.38,-.35),mat=vc)
    dk=m(CLAY,'#080504',rough=1.); st=m(METAL,'#d8dcdf','#8a8078',metal=1,rough=.25,spec=1.2,scale=5,bump=.03); hole=sc.inst(sc.mesh(xf(geo.box(1,1,.02),T(0,-.5,0))),mat=dk); rod=sc.inst(sc.mesh(xf(geo.cyl(.020,1.,14,0.),T(0,-.5,0))),mat=st); ti=m(METAL,'#f4f6f8','#b0b4b8',metal=1,rough=.18,spec=1.2,scale=8); bit=sc.inst(sc.mesh(tricone(st,ti))); gl=sc.inst(sc.mesh(geo.sphere(.05,16)),mat=m(CLAY,'#ffffff',ecol='#ff9a40',emit=7.))
    ink=m(CLAY,'#f4ecd8',ecol='#f4ecd8',emit=.30,rough=.5); [sc.set(label(sc,f'{i} km',.20,mat=ink,wght=600,align='l')[0],T(.62,-i*U-.07,.14)) for i in range(1,13)]; tk=sc.mesh(geo.box(.34,.018,.02)); [sc.inst(tk,T(.36,-i*U,.12),mat=ink) for i in range(1,13)]
    Dy=Drum(sc,4,.40,glow=.25,colon=0); Dm=Drum(sc,5,.40,col='#ffd890',glow=.35,colon=0); lm,_=label(sc,'m',.42,'#ffd890',emit=.4,wght=700); t0=k.card('d4',2)+.35; t1=k.card('d4',3)+2.35; ro=lambda v,p:[(lambda y:(np.floor(y)+ez((y%1-.78)/.22)) if j==p-1 else y)(0) for j in range(1)]
    def digits(v,n):
        o=[]; c=v
        for j in range(n): p=10**(n-1-j); y=v/p; fr=y%1; nine=(v%p)/p; o.append(np.floor(y)%10+(clamp((nine-(1-1./p))*p) if p>1 else ez((fr-.6)/.4)))
        return o
    def f(t):
        yr=1970+19*ez(clamp((t-t0)/(t1-t0)))**.92; dep=np.interp(yr,*KY); y=-dep/1000*U; hd=max(.02,-y+.35); sc.set(hole,T(0,.36,.06)@Sc(.13,hd+.02,1)); sc.set(rod,T(0,.36+1.6,.10)@Sc(1,hd+1.6,1)); sc.set(bit,T(0,y-.02,.10)@Ry(9*t)@Sc(.055)); done=ez((t-t1)/.3); sc.set(gl,T(0,y-.02,.06)@Sc(1+.2*np.sin(t*30)*(1-done)))
        cy=y+lerp(1.0,.5,ez((t-t0)/2)); cp=V3(lerp(1.3,.55,ez((t-t0)/3.)),cy+lerp(.7,.15,ez((t-t0)/2.5)),lerp(5.6,5.2,ez(t/5)))+hand(t,.015); at=V3(lerp(.0,-.55,ez((t-t0)/2)),cy-.25,0); vals=digits(yr,4); X0=-1.62; Dy.place(T(X0,cy+.42,.55)@Ry(.22),vals); Dm.place(T(X0,cy-.42,.55)@Ry(.22),digits(dep,5)); sc.set(lm,T(X0+1.22,cy-.55,.62)@Ry(.22)); deep=clamp((-y-10)/14); sc.env('#101c2c','#3c5c78','#0c1018',k=.6*(1-ez((-y-1)/3))+.06); sc.amb('#6a6458',.22); sc.light(0,'point',pos=cp+V3(-1.6,2.2,-.4),col='#ffe8c4',power=52,rad=.35); sc.light(1,'point',pos=cp+V3(3.2,-1.4,-2.2),col=mix('#6a9cff','#ff7a30',deep),power=lerp(18,34,deep),rad=.4); sc.light(2,'point',pos=(0,y-.1,.35),col='#ff8a30',power=lerp(.25,1.4,deep),rad=.08,shadow=0)
        sp=droplets((t%.5),0,26,(0,y,.12),(0,.5,.86),int(t/.5)+5,1.6,.9,4.,(.004,.010),'#ffb050',life=.5,k=3.) if t<t1 and dep>5 else None; sc.look(cp,at,44,ap=2.6,foc=np.linalg.norm(cp-V3(0,at[1],.2))); sc.vol(.006,steps=6,mx=12); sc.parts=sp
    return sc,f
@shot('d5','d5',-.45)
def d5(k):
    """hot, soft rock: whenever the bit is drawn up, the hole closes behind it"""
    sc=k.scene(); m=sc.mat; tx=sc.tex(palette(['#7a3a22','#a85a30','#5c2a1c','#c47a44','#8a4426','#6e4030'],256,12)); mt=m(STRATA,'#ffffff',scale=.9,bump=.35,rough=.55,spec=.35,p=(.060,.16),tex=tx,ecol='#ff4a10',emit=.05,sss=.1); st=m(METAL,'#b8bcc0','#6c5c50',metal=1,rough=.3,spec=1.1,scale=2.2,bump=.05,flags=REFL); ti=m(METAL,'#f4f6f8','#b0b4b8',metal=1,rough=.16,spec=1.3,scale=5,flags=REFL); nv=130; na=30; nf=34; ys=np.linspace(-5.2,5.4,nv); w=(np.linspace(0,1,nf)**1.7)*9; ph=np.linspace(0,np.pi,na); F1=geo.grid(nf,nv); F2=geo.grid(na,nv); nzx=geo.fbm(np.c_[ys*.8,0*ys,0*ys],3,3); nzl=geo.fbm(np.c_[ys*1.3,0*ys+4,0*ys],3,6)
    def shape(yb,cl):
        r=1.03+.10*nzx; q=ez((yb-.1-ys)/2.3)*cl; r=np.maximum(.012,r*(1-1.02*q)+.05*nzl*q); fil=.30*np.exp(-np.minimum(30,w[None]/.30))*(1-q)[:,None]+.02; bul=.34*(q*(1-q)*4)[:,None]*np.exp(-(w[None]/1.1)**2)+.10*q[:,None]*np.exp(-(w[None]/1.4)**2); Y=np.repeat(ys[:,None],nf,1); R=r[:,None]+w[None]; V1=np.stack([-R,Y,-fil+bul],-1); V3_=np.stack([R,Y,-fil+bul],-1); z0=(-.32*(1-q)-.02+bul[:,0])[:,None]; V2=np.stack([-r[:,None]*np.cos(ph)[None],np.repeat(ys[:,None],na,1),z0-r[:,None]*np.sin(ph)[None]],-1); return V1.reshape(-1,3),V2.reshape(-1,3),V3_.reshape(-1,3)
    def geom(yb,cl):
        o=[]; 
        for V,F,nn in zip(shape(yb,cl),(F1,F2,F1),((0,0,1),None,(0,0,1))):
            N=smooth(G(V,F))['N']; ref=np.tile(nn,(len(V),1)) if nn else np.c_[-V[:,0],0*V[:,0],np.full(len(V),.9)]; sg=np.sign((N*ref).sum(1).mean()); o.append((V,F if sg>0 else F[:,::-1],N*sg))
        return o
    o=geom(-1.3,1.); off=np.cumsum([0]+[len(x[0]) for x in o]); me=sc.mesh(dict(V=np.concatenate([x[0] for x in o]),F=np.concatenate([x[1]+q for x,q in zip(o,off)]),N=np.concatenate([x[2] for x in o])),dyn=True); sc.inst(me,mat=mt); bits=[sc.mesh(tricone(st,ti,(a*TAU/13/6*2,a*TAU/13/6*2+.2,a*TAU/13/6*2+.4),pipe=7.)) for a in range(6)]; bi=sc.inst(bits[0]); a0,a1=k.card('d5',2)-.05,k.end('d5'); L,_=label(sc,'180 °C',.80,'#fff0d0',emit=.9,wght=700); d=Dust(150,4,8,3,a=.6,k=1.6,col='#ffb070'); tl=k.card('d5',0)+3.6
    yb=keys((0,-1.0),(a0-1.2,-1.75),(a0,-1.75),(a0+1.3,.9),(a0+1.9,.9),(a0+2.7,-1.1),(a0+3.0,-1.2),(k.dur+.6,2.6))
    def f(t):
        y=float(yb(t)); v=(float(yb(t+.02))-float(yb(t-.02)))/.04; rot=6.*t; sc.I['mesh'][bi]=bits[int(rot*2.2)%6]; g=geom(y,1.); sc.update(me,np.concatenate([x[0] for x in g]),np.concatenate([x[2] for x in g])); sc.set(bi,T(0,y,-.55)@Ry(rot)@Sc(.90)); L_on=back((t-tl)/.5)*(1-ez((t-a0+.6)/.5)); face(sc,L,V3(-3.0,1.15,.62),V3(-.8,1.4,8),L_on)
        p=curve((0,(3.0,1.6,7.2)),(a0-.5,(1.2,.9,5.8)),(k.dur+.5,(-1.2,-.2,5.0)))(t)+hand(t,.012)+.012*np.array([wob(t,8,1),wob(t,9,2),0])*(1 if abs(v)<.6 else .4); at=curve((0,(-.3,.4,0)),(a0-.5,(-.6,.1,0)),(k.dur+.5,(0,-.35,0)))(t); sc.env('#1a0a06','#3c1a10','#140604',k=.5); sc.amb('#6a4a40',.16); sc.light(0,'point',pos=p+V3(-3.0,2.6,-1.6),col='#ffe6c8',power=58,rad=.5); sc.light(1,'point',pos=(4.8,-3.6,2.2),col='#ff6a20',power=20,rad=.6); sc.light(2,'point',pos=(0,y+.15,.55),col='#ff6a18',power=8.,rad=.2,shadow=0); sc.vol(.008,steps=6,mx=14); sc.look(p,at,44,ap=3.,foc=np.linalg.norm(p-V3(0,at[1],.3))); chips=droplets((t%.6),0,30,(0,y+.1,.1),(0,.55,.83),int(t/.6)+9,1.9,1.2,5.,(.008,.022),'#ff9a50',life=.6,k=1.8) if abs(v)<.5 else None; sc.parts=allparts(d.parts(t),chips)
    return sc,f
def rusty(sc): m=sc.mat; return m(METAL,'#9a4a20','#4a2414',metal=.25,rough=.72,spec=.35,scale=2.6,bump=.30),m(METAL,'#7a5a48','#3a2018',metal=.5,rough=.55,spec=.5,scale=5,bump=.22)
@shot('d6','d6',-.45)
def d6(k):
    """what is left: a steel lid, twelve bolts, and the wind"""
    sc=k.scene(); m=sc.mat; q=np.random.default_rng(8); n=150; u=np.linspace(-1,1,n); u=np.sign(u)*np.abs(u)**1.9*60; X,Z=np.meshgrid(u,u); P=np.stack([X,0*X,Z],-1); r=np.hypot(X,Z); Y=.10*geo.fbm(P*.8,4,3)+.06*geo.fbm(P*3,3,8)+.9*geo.fbm(P*.07,3,4)*ez((r-6)/14)-.05; g=smooth(G(np.stack([X,Y,Z],-1).reshape(-1,3),geo.grid(n,n)[:,::-1])); g['F']=g['F'] if g['N'][:,1].mean()>0 else g['F'][:,::-1]; g['N']=np.where(g['N'][:,1:2]<0,-g['N'],g['N']); nz=(geo.fbm(P*.5,4,5)*3.2+.45+.5*np.exp(-((r-1.9)/.5)**2)*0).reshape(-1,1); g['C']=mix('#5c5236','#eef3f8',ez(nz*1.6-.25)); sc.inst(sc.mesh(g),mat=m(CLAY,'#ffffff',scale=2.6,bump=.55,rough=.92,p=(.35,),flags=VCOL)); ru,bo=rusty(sc); co=m(CLAY,'#8f8a80',scale=1.6,bump=.45,rough=.9,p=(.5,))
    sc.inst(sc.mesh(merge(withmat(geo.lathe([(1.02,.30),(1.62,.28),(1.70,.22),(1.76,-.3)],72,30),co),withmat(geo.lathe([(0,.50),(1.18,.50),(1.22,.47),(1.22,.40),(1.20,.37),(1.10,.36),(1.08,.28)],80,30),ru),withmat(xf(geo.torus(.42,.035,40,10),T(0,.52,0)@Sc(1,.6,1)),ru),withmat(xf(geo.box(.80,.05,.10,.012),T(0,.52,0)@Ry(.5)),ru)))); hx=merge(geo.cyl(.082,.085,6,.012),xf(geo.cyl(.040,.15,16,.01),T(0,.045,0)),xf(geo.cyl(.115,.018,24,.004),T(0,-.045,0))); hm=sc.mesh(hx); [sc.inst(hm,T(.98*np.cos(a),.545,.98*np.sin(a))@Ry(q.uniform(0,3)),mat=bo) for a in np.arange(12)*TAU/12]
    por=m(CLAY,'#f4efe4',scale=2,bump=.02,rough=.18,spec=.9,p=(.08,)); bl=m(CLAY,'#2458a8',scale=5,bump=.01,rough=.2,spec=.8,p=(.2,)); sc.inst(sc.mesh(merge(withmat(plate_geo(),por),withmat(xf(geo.torus(.90,.012,72,8),T(0,.128,0)@Sc(1,.5,1)),bl))),T(-1.72,.62,.62)@Ry(-.7)@Rx(1.05)@Sc(.72)); sn=m(SNOW,'#f4f8fc',scale=5,bump=.3,rough=.85,p=(.8,),sss=.2); [sc.inst(sc.mesh(geo.rock(1.,50+i,18,.3,(1.,.35,1.))),T(*c)@Sc(s_),mat=sn) for i,(c,s_) in enumerate([((.35,.50,-.62),.30),((-.55,.50,-.30),.20),((-1.5,.18,1.2),.42),((1.7,.10,.8),.5),((1.2,.12,-1.5),.6),((-1.8,.1,-.9),.55),((.2,.08,2.0),.5)])]
    wd=m(CLAY,'#6a5c4e',scale=1.2,bump=.3,rough=.9,p=(.5,)); ruin=[]; 
    for x,z,w_,h_ in ((-14,-34,9,7),(-2,-40,6,11),(9,-37,12,5),(22,-44,7,8)): ruin.append(xf(geo.box(w_,h_,5),T(x,h_/2,z)))
    for i in range(9): ruin.append(beam((-26+i*7.5,-.5,-30),(-26+i*7.5+.2,q.uniform(4,6),-30.2),.10,6)); 
    sc.inst(sc.mesh(merge(*ruin)),mat=wd); tw=derrick(16,3.2,1.2); sc.inst(sc.mesh(tw),T(-9,-.4,-26)@Rz(.10),mat=m(CLAY,'#7a4a3a',scale=1,bump=.2,rough=.9,p=(.5,),flags=VCOL)); gb=m(CLAY,'#8a7a48',scale=4,bump=.1,rough=.9); bl_=[]
    for i in range(230): a=q.uniform(0,TAU); r0=1.75+q.pareto(1.4)*.8; x,z=r0*np.cos(a),r0*np.sin(a); h_=q.uniform(.12,.42); l=q.normal(size=2)*.10+(.10,.02); bl_.append(geo.tube([(x,-.05,z),(x+l[0]*.5,h_*.6,z+l[1]*.5),(x+l[0]*1.6,h_,z+l[1]*1.6)],[.010,.007,.002],5)) if r0<9 else None
    sc.inst(sc.mesh(merge(*bl_)),mat=gb); fl=q.uniform(-1,1,(520,3))
    def f(t):
        p=curve((0,(2.05,.92,2.0)),(k.dur*.5,(.75,1.35,2.95)),(k.dur+.5,(-.9,2.2,3.7)))(t)+hand(t,.012); at=curve((0,(.75,.50,.45)),(k.dur*.5,(.05,.48,.0)),(k.dur+.5,(-.1,.62,-.5)))(t); D=V3(-.45,.17,-.88); sc.env('#5a7ca8','#f0c8a0','#5a5a58',power=.42,sun=srgb('#ffc080')*1.0,haze=.75,disc=60,k=.62); sc.fog('#e0c0a8',.010,k=.55,sky=9); sc.light(0,'sun',dir=D,col='#ffc890',power=3.4,rad=.03); sc.light(1,'sun',dir=(.5,.7,.6),col='#8ab0e8',power=.40,rad=.5); sc.amb('#7a90b0',.26); w=np.array([4.2,-.25,1.0]); a=lambda t:((fl*(9,2.2,9)+w*t)+(9,2.2,9))%(18,4.4,18)-(9,2.2,9)+(0,1.6,0); A,B=a(t),a(t-1/24); j=np.abs(A-B).max(1)>3; B[j]=A[j]; sc.look(p,at,40,ap=4.2,foc=np.linalg.norm(p-at)-.15); sc.parts=particles(A,B,.006+.006*np.abs(fl[:,0]),srgb('#ffffff')*.9,.75)
    return sc,f
@shot('d7','d7',-.45)
def d7(k):
    """nineteen years, gone by in a blink"""
    sc,L,sh,e,d=fallscene(k,['rock'],seed=5); D=46.; te=k.card('d7',1)+.55; M=Marks(sc,[('12,262 m',D)],size=1.30,R=4.5,emit=1.7); hh=keys((0,0),(te-1.7,D-30),(te-.35,D-9.),(te+.55,D-.5),(te+1.0,D+8),(k.dur+.4,D+60)); cam=curve((0,(1.2,3.9,1.5)),(te,(.9,4.3,1.0)),(k.dur+.5,(-1.0,3.0,1.9)))
    def f(t): h=float(hh(t)); sh.step(h); M.step(h,.35+.05*t); w=h/19; e.pose(Rx(1.15)@Rz(.3+.12*np.sin(t*.6)),{**floaty(w*1.2,1),'head':Rx(-.1)@Ry(.3*np.sin(t))},w,wind=.85); p=cam(t)+hand(t,.035); air(sc,'rock',cam=p,head=e.lamp()); y=h-D; sc.light(4,'point',pos=(0,min(y,2)-.4,0),col='#ffe0a8',power=16*np.exp(-((y+3)/6)**2),rad=.4,shadow=0); sc.look(p,(0,-2.2,0),64,ap=1.4,foc=np.linalg.norm(p)); sc.parts=d.parts(t,off=lambda q:float(hh(q)))
    return sc,f
@shot('d8','d8',-.45)
def d8(k):
    """true scale: twelve kilometres, then the planet"""
    sc=k.scene(); c=CutEarth(sc,step=.0012,h=.0007); st=stars(1400,5,R=500,k=1.4); a=.0022; m=sc.mat; hot=m(CLAY,'#ffffff',ecol='#ffd070',emit=5.); tick=sc.inst(sc.mesh(geo.cyl(.00016,.00193,16,0.)),T(a,1.0004-.00193/2,a),mat=hot); L1,_=label(sc,'12 km',1.,'#fff3d6',emit=1.1,wght=700,align='l'); L2,_=label(sc,'12,700 km',1.,'#fff3d6',emit=.8,wght=700,align='r'); ln=sc.inst(sc.mesh(geo.cyl(1.,1.,12,0.)),mat=m(CLAY,'#ffffff',ecol='#ffe8b0',emit=1.6)); ha=sc.inst(sc.mesh(geo.torus(1.,.10,48,8)),mat=hot); dl=sc.inst(sc.mesh(geo.xf(geo.cyl(1.,1.,12,0.),T(0,-.5+.5,0))),mat=m(CLAY,'#ffffff',ecol='#ffe8b0',emit=1.0)); dt=[sc.inst(sc.mesh(geo.cyl(1.,1.,12,0.)),mat=m(CLAY,'#ffffff',ecol='#ffe8b0',emit=1.0)) for _ in range(2)]; t0=1.45; t1=k.card('d8',1)+1.0
    def f(t):
        c.place(np.eye(4)); x=ez5((t-t0)/(t1-t0)); d=float(np.exp(lerp(np.log(.0105),np.log(4.35),x)-.03*t)); az=np.pi/4+lerp(.30,-.20,x); el=lerp(.18,.10,x); tg=V3(a,lerp(.9990,-0.10,ez5((d-.02)/2.6)) if d>.02 else .9990,a); p=tg+d*V3(np.cos(az)*np.cos(el),np.sin(el),np.sin(az)*np.cos(el))+hand(t,.004)*d; right=np.cross(tg-p,(0,1,0)); right/=np.linalg.norm(right); top=V3(a,1.0004-.0010,a)
        w=.30; face(sc,L1,top*(1-w)+p*w+right*d*.030+V3(0,-.006*d,0),p,.036*d); sc.show(ha,x>.35); face(sc,ha,top,p,.016*d*ez((x-.35)/.2)); sc.set(ha,np.r_[sc.I['m'][ha].reshape(3,4),[[0,0,0,1]]]@Rx(np.pi/2)); g=ez((x-.55)/.40); y1=lerp(.998,-1.0,g); lw=.0016*d; sc.set(ln,T(a+.02*x,(.998+y1)/2,a+.02*x)@Sc(lw,max(1e-6,.998-y1),lw)); q_=ez((x-.90)/.10); xl=V3(a,0,a)+right*-1.22; sc.set(dl,T(*(xl+V3(0,1.-q_,0)))@Sc(lw*.8,max(1e-6,2*q_),lw*.8)); [sc.set(i_,T(*(xl+V3(0,y_,0)))@np.block([[np.c_[right,V3(0,1,0),np.cross(right,(0,1,0))],np.zeros((3,1))],[np.zeros((1,3)),np.ones((1,1))]])@Rz(np.pi/2)@Sc(lw*.8,.10*q_+1e-6,lw*.8)) for i_,y_ in zip(dt,(1.,1-2*q_))]; face(sc,L2,xl-right*.06,p,.155*ez((x-.94)/.06)+1e-5)
        sc.env('#02040c','#0a1630','#03050c',k=.5); sc.amb('#6a6a78',.26); sc.light(0,'point',pos=p+(right*-.55+V3(0,.55,0))*d,col='#fff0dc',power=2.1*d*d,rad=.05*d); sc.light(1,'sun',dir=(-.6,.3,-.7),col='#4a8aff',power=1.6); sc.look(p,tg,40,ap=lerp(5,2.2,x),foc=np.linalg.norm(p-top)); sc.parts=starparts(st,p)
    return sc,f
