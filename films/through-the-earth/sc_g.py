"""The ocean of iron, and the magnet it makes."""
from assets import *
from film import shot
from sc_c import fallscene,Marks,streaks
from sc_e import pbr_table
from sc_f import card,card_at,Deep,linmats
def moltenm(sc,h=.6,s=.12,e=1.,sp=.6,bump=.12): return sc.mat(MOLTEN,scale=s,bump=bump,rough=.35,spec=.6,p=(h,sp),emit=e)
def strand(R,r,pitch,H,n=260,ph=0.,m=16):
    """one strand of a twisted column, along y"""
    y=np.linspace(-H/2,H/2,n); a=ph+TAU*y/pitch; w=1+.22*np.sin(y*.21+ph*3)+.12*np.sin(y*.53+ph); return geo.tube(np.c_[R*w*np.cos(a),y,R*w*np.sin(a)],r*(1+.28*np.sin(y*.33+ph*2)),m)
def column(R=2.2,r=1.25,pitch=26.,H=150.,k=4,seed=0): q=np.random.default_rng(seed); return merge(*[strand(R,r*q.uniform(.7,1.15),pitch,H,ph=TAU*i/k+q.uniform(-.3,.3)) for i in range(k)],geo.tube([(0,y,0) for y in np.linspace(-H/2,H/2,30)],r*1.1,14))
class Iron:
    """the open sea of iron: columns turning in a golden haze, sparks rising. the explorer falls through it"""
    def __init__(s,sc,seed=3,n=11,rmin=17.,rmax=95.,dust=900,floor=0.,ceil=None):
        s.sc=sc; q=np.random.default_rng(seed); s.m=[moltenm(sc,h,.13,1.25,.55,.25) for h in (.60,.52,.46)]; ms=[sc.mesh(column(seed=i,pitch=24+5*i)) for i in range(3)]; s.c=[]; a=q.uniform(0,TAU)
        for i in range(n): a+=TAU*.618; r=rmin+(rmax-rmin)*((i+.35)/n)**1.15; sc_=q.uniform(.8,1.5)*(1+r/160); s.c.append((sc.inst(ms[i%3],mat=s.m[min(2,int(3*(r-rmin)/(rmax-rmin)))]),r*np.cos(a),r*np.sin(a),q.uniform(0,TAU),sc_,q.uniform(.10,.18)))
        s.d=Dust(dust,20,60,seed,r=(.010,.045),col='#ffd080',a=.8,k=3.,add=True,rmin=2.2); s.fl=sc.inst(sc.mesh(geo.sphere(300.,220)),T(0,-300.-floor,0),mat=moltenm(sc,.72,.045,1.25,.35,.25)) if floor else None; s.ce=None
        if ceil is not None: g=geo.surf(lambda u,v:((u-.5)*320,7*geo.fbm(np.stack([(u-.5)*9,0*u,(v-.5)*9],-1),4,3)+1.5*geo.fbm(np.stack([(u-.5)*50,0*u,(v-.5)*50],-1),2,5),(v-.5)*320),150,150); g['N']=np.where(g['N'][:,1:2]>0,-g['N'],g['N']); f_=geo.fn(g['V'],g['F']); g['F']=np.where((f_[:,1]>0)[:,None],g['F'][:,::-1],g['F']); s.ce=sc.inst(sc.mesh(g),mat=sc.mat(CLAY,'#5a2410',scale=.25,bump=.5,rough=.8,p=(.5,))); s.c0=ceil
        s.e=Explorer(sc,res=.014); lens(sc,gimax=60,nsh=1,ngi=1,shutter=.34)
    def step(s,t,fallen,per=150.):
        if s.ce is not None: s.sc.set(s.ce,T(0,s.c0+fallen,0))
        for i,x,z,ph,k,w in s.c: y=(fallen*.55+ph*20)%(26*k)-13*k; s.sc.set(i,T(x,y,z)@Ry(ph+w*t)@Sc(k),abs(y)>12.6*k)
    def air(s,p,k=1.,key=1.,fog=1.):
        sc=s.sc; e=s.e; p=np.asarray(p,float); sc.env('#7a2a08','#d8701c','#ffc860',power=.8,k=.36*k); sc.fog('#c4581a',.0125*fog,k=.36*k,mx=.94); d=-p/(np.linalg.norm(p)+1e-6); sd=np.cross(d,(0,1,.01)); sd/=np.linalg.norm(sd); sc.light(0,'point',pos=p*.45+sd*2.4+V3(0,1.9,0),col='#fff0dc',power=30*k*key,rad=.35,range=11,vol=0); sc.light(1,'point',pos=(6,-26,-6),col='#ffb040',power=3000*k,rad=4.); sc.light(2,'point',pos=(-14,20,-12),col='#ff6a2a',power=900*k,rad=4.,shadow=0); sc.light(3,'point',pos=e.lamp(),col='#fff0d8',power=.03,rad=.06,range=.9,shadow=0,vol=0); sc.amb('#b85a1c',.16*k); sc.vol(.0,(1,1,1))
    def parts(s,t,off): return s.d.parts(t,off=off)
@shot('g1','@g',0.)
def g1(k):
    """the rock ends in a glowing sea"""
    v=21.; D0=v*3.55; sc,L,sh,e,d=fallscene(k,['bridhot'],seed=15); sh.bottom=D0-3.; q=np.random.default_rng(2); r=np.linspace(.02,9,40); su=geo.surf(lambda a,b:(b*9*np.cos(a*TAU),.16*geo.fbm(np.stack([b*9*np.cos(a*TAU)*.8,0*a,b*9*np.sin(a*TAU)*.8],-1),3,3)*2,b*9*np.sin(a*TAU)),90,40,True); su['N']=np.where(su['N'][:,1:2]<0,-su['N'],su['N']); f_=geo.fn(su['V'],su['F']); su['F']=np.where((f_[:,1]<0)[:,None],su['F'][:,::-1],su['F']); se=sc.inst(sc.mesh(su),mat=moltenm(sc,.62,.42,1.1,1.6,.4)); cur=[(sc.inst(sc.mesh(su),mat=moltenm(sc,h_,s_,1.1,1.2,.4)),dd,k_) for dd,k_,h_,s_ in ((26.,4.,.66,.20),(60.,9.,.72,.10))]; U=q.uniform(0,1,(700,5)); cam=curve((0,(1.5,2.9,2.0)),(2.0,(.6,3.7,1.7)),(k.dur+.6,(-.5,3.6,1.9)))
    def f(t):
        h=v*t; sh.step(h); y=h-D0; sc.set(se,T(0,y,0)@Ry(.3*t)); e.pose(Rx(1.15)@Rz(.25*np.sin(t*.8)),floaty(t*1.2,1),t,wind=1.); ti=D0/v; b=ez((t-1.2)/2.2); p=cam(t)+hand(t,.04)+shake(t,ti,.16,1.); air(sc,'bridhot',cam=p,head=e.lamp(),below=1.+.5*b); sc.light(1,'point',pos=(0,max(-34.,y+2.2),0),col=mix('#ff8a34','#ffc060',b),power=lerp(7000,1500,ez((t-1.8)/1.6)),rad=1.5); im=t-ti; sc.grade(expo=1.+2.6*ez((im+.02)/.5)+.5*bump(t,ti-.05,ti+.05,ti+.1,ti+.4)); PP=None
        if im>-.02: x=max(im,0)+.02; a=U[:,0]*TAU; vv=np.c_[np.cos(a)*(1.5+4*U[:,1]),3.+11*U[:,2]**.7,np.sin(a)*(1.5+4*U[:,1])]; g=lambda s_:np.c_[.3*np.cos(a),0*a,.3*np.sin(a)]+vv*s_-np.array([0,9.,0])*s_*s_*.5; PP=particles(g(x),g(max(0,x-.04)),.012+.045*U[:,3]**2,lerp(srgb('#ffe0a0')*5,srgb('#ff7a20')*3,U[:,4:5]),.95,True)
        if t>ti: sc.show(se,False)
        if t>ti+.02: sc.env('#8a3208','#d8701c','#ffd070',power=.8,k=.8); sc.fog('#e0801e',.012,k=.9,mx=.95); sc.light(1,'point',pos=(0,-30,0),col='#ffc050',power=5000,rad=3.); sc.light(2,'point',pos=(0,20,0),col='#ff8a3a',power=700,rad=3.,shadow=0); sc.amb('#b85a1c',.2)
        for j,(i_,dd,k_) in enumerate(cur): yy=h-(D0+dd); sc.set(i_,T(0,yy,0)@Ry(j*2.+.2*t)@Sc(k_)); sc.show(i_,yy<3.2)
        sc.look(p,(0,lerp(-1.6,-.6,b),0),lerp(60,66,b),ap=1.8,foc=np.linalg.norm(p)); sc.parts=allparts(d.parts(t,off=lambda q:v*q),PP)
    return sc,f
@shot('g2','g2',-.45)
def g2(k):
    """inside the ocean"""
    sc=k.scene(); I=Iron(sc,3,n=7,rmin=34.,rmax=110.,floor=52.,ceil=9.); e=I.e; v=13.; cam=curve((0,(1.8,2.6,3.2)),(k.dur*.5,(2.9,.7,4.2)),(k.dur+.5,(3.9,-1.0,5.4))); at=curve((0,(-.4,-1.4,-1.)),(k.dur*.5,(-1.0,-.1,-2.)),(k.dur+.5,(-2.2,.9,-3.)))
    def f(t): I.step(t,v*t); e.pose(Ry(.7+.12*t)@Rx(.75+.1*np.sin(t*.6)),{**floaty(t,4),'head':Rx(-.25)@Ry(.7*np.sin(t*.7+.5))},t,wind=.8); p=cam(t)+hand(t,.04); I.air(p,1.+.9*(1-ez(t/.9))); sc.grade(expo=1.+1.6*(1-ez(t/.8))); sc.look(p,at(t),lerp(58,66,ez(t/k.dur)),roll=.10*np.sin(t*.4),ap=1.6,foc=np.linalg.norm(p)); sc.parts=I.parts(t,lambda q:v*q)
    return sc,f
def jug_geo(h=1.05,r=.36):
    """a jug: spout towards -x, handle towards +x; open top"""
    p=np.array([(r*.80,h-.02),(r*.82,h),(r*.70,h*.86),(r*.72,h*.72),(r*.98,h*.40),(r*.92,h*.14),(r*.70,0),(0,0),(0,.03),(r*.64,.04),(r*.86,h*.16),(r*.92,h*.40),(r*.66,h*.72),(r*.64,h*.86),(r*.76,h)]); g=geo.lathe(p,60,40); V=g['V'].copy(); a=np.arctan2(V[:,2],-V[:,0]); k=np.exp(-(a/.42)**2)*clamp((V[:,1]-h*.74)/(h*.26)); V[:,0]-=.20*k; V[:,1]+=.03*k; g=dict(g,V=V); return merge(smooth(dict(V=V,F=g['F'])),geo.tube(spline([(r*.72,h*.90,0),(r*1.30,h*.96,0),(r*1.62,h*.66,0),(r*1.34,h*.36,0),(r*.94,h*.34,0)],30),.036,12))
class Pour:
    """liquid falling from a lip into a vessel"""
    def __init__(s,sc,mat,mask=7,seed=0): s.sc=sc; s.g=geo.tube([(0,-i*.05,0) for i in range(26)],.05,14); s.m=sc.mesh(s.g,True); s.i=sc.inst(s.m,mat=mat,mask=mask); s.mask=mask; s.q=np.random.default_rng(seed).uniform(0,1,(130,5))
    def step(s,t,a,b,on,off=99.,vx=.55,r=.050,col='#8ad0ff',k=1.2,add=False):
        """a: lip, b: where it lands; the stream starts at on and is cut at off"""
        a=np.asarray(a,float); b=np.asarray(b,float); G=6.5; H=max(.02,a[1]-b[1]); T_=np.sqrt(2*H/G); hd=clamp((t-on)/T_); tl=clamp((t-off)/T_); s.sc.show(s.i,hd>0 and tl<1,s.mask); u=np.linspace(tl,max(hd,tl+1e-3),26); dx=(b-a)*V3(1,0,1); P=a+dx*u[:,None]-np.c_[0*u,.5*G*(u*T_)**2,0*u]; wob_=.010*np.sin(np.arange(26)*.9-t*26)*u; P[:,2]+=wob_; rr=r*(1-.42*u)*(1+.10*np.sin(np.arange(26)*1.4-t*31)); g=geo.tube(P,rr,14); s.sc.update(s.m,g['V'],g['N']); PP=None
        if hd>=1 and tl<1: q=s.q; x=(((t*2.2+q[:,0])%1.)*.42)[:,None]; an=q[:,1]*TAU; vv=np.c_[np.cos(an)*(.2+.7*q[:,2]),.6+1.3*q[:,3],np.sin(an)*(.2+.7*q[:,2])]; g_=lambda z:b+vv*z-np.array([0,3.4,0])*z*z; PP=particles(g_(x),g_(np.maximum(0,x-.035)),.006+.012*q[:,4],srgb(col)*k,.9,add)
        return PP
@shot('g2b','g2',3.45)
def g2b(k):
    """two jugs: water, and iron at four thousand degrees. they pour alike"""
    sc=k.scene(); studio(sc,'#141414','#3a3430',y=-8,R=18,floor=False); m=sc.mat; pbr_table(sc,0.,('#5a3a26','#2c180c')); cer=m(CLAY,'#f0ece2',scale=5,bump=.02,rough=.25,spec=.8,p=(.05,)); blk=m(METAL,'#5a5450','#2a2624',metal=.8,rough=.45,spec=.8,scale=5,bump=.10); wa=m(CLAY,'#8ad4f4',flags=GLASS); wa2=m(WATER,'#2a8ac0','#7ad0ec',scale=6.,bump=.06,rough=.05,spec=1.2,flags=REFL,ecol='#2a8ad0',emit=.12); ir=moltenm(sc,.80,2.2,1.2,1.6,.2); J=[sc.inst(sc.mesh(jug_geo()),mat=a) for a in (cer,blk)]; gl=m(CLAY,'#eef8ff',flags=GLASS); vg=geo.lathe([(.42,.80),(.44,.80),(.40,.03),(.36,.0),(0,.0),(0,.05),(.355,.06),(.42,.80)],60,30); V_=[sc.inst(sc.mesh(vg),mat=gl,mask=1),sc.inst(sc.mesh(vg),mat=blk if False else gl,mask=1)]; lv=geo.lathe([(0,1.),(.985,1.),(.97,.0),(0,0)],60,30); L_=[sc.inst(sc.mesh(lv),mat=wa2),sc.inst(sc.mesh(lv),mat=ir)]; P=[Pour(sc,wa2,seed=1),Pour(sc,ir,seed=2)]; X=(-1.02,1.02); c1=.30; C=[card(sc,s,.15,w=1.05,h=.30) for s in ('20 °C','4,000 °C')]; d=Dust(120,3,4,5,a=.4,k=1.)
    def f(t):
        pp=[]
        for j,x in enumerate(X):
            til=1.12*ez((t-c1)/.9); piv=T(x+.52,1.78,0)@Rz(til)@T(.30,-1.03,0); sc.set(J[j],piv); lip=(piv@np.r_[-.47,1.05,0,1])[:3]; fill=clamp((t-c1-1.15)/3.6); h=.04+.60*fill; b=V3(x-.02,h+.04,0); PP=P[j].step(t,lip,b,c1+.78,r=.055,col=('#a0dcff','#ffc060')[j],k=(1.1,4.)[j],add=bool(j)); pp.append(PP); sc.set(V_[j],T(x,0,0)); sc.set(L_[j],T(x,.05,0)@Sc(.385,max(.004,h*(1+.015*np.sin(t*17+j))),.385)); sc.show(L_[j],t>c1+1.1); card_at(sc,C[j],T(x,.16,.62)@Rx(-.20),.15)
        g=1.; p=curve((0,(-1.6,1.35,4.9)),(2.2,(-.3,1.05,4.4)),(k.dur+.4,(.9,.95,4.1)))(t)+hand(t,.012); at=curve((0,(-.3,1.0,0)),(2.2,(0,.84,0)),(k.dur+.4,(.12,.76,0)))(t); sc.light(0,'point',pos=(-3.4,4.2,3.6),col='#ffe8cc',power=66,rad=.5); sc.light(1,'point',pos=(-1.,2.6,-3.4),col='#8ab4ff',power=44,rad=.6); fl=1+.06*np.sin(t*17)+.05*np.sin(t*29); sc.light(2,'point',pos=(1.02,.9,.55),col='#ff8a34',power=5.5*ez((t-c1-.8)/.8)*fl,rad=.25); sc.amb('#5a5450',.20); sc.look(p,at,34,ap=4,foc=np.linalg.norm(p-V3(0,.7,.2))); sc.parts=allparts(d.parts(t),*pp)
    return sc,f
def dial_disc(sc,R=.62,top=150,step=50,unit='kg'):
    """a round scale dial, facing +z; needle angle = kg_angle(v)"""
    g=[color(geo.xf(geo.cyl(R,.04,60,.01),Rx(np.pi/2)),srgb('#f6f0e0'))]; A=lambda v:np.pi*1.25-v/top*np.pi*1.5
    for v in range(0,top+1,step//10): a=A(v); L=.13 if v%step==0 else .09 if v%(step//2)==0 else .05; g.append(color(xf(geo.box(L,.014 if v%step==0 else .008,.01),T((R*.90-L/2)*np.cos(a),(R*.90-L/2)*np.sin(a),.026)@Rz(a)),srgb('#1c242c')))
    for v in range(0,top+1,step): a=A(v); t_=geo.text(str(v),.15,.01,.0,wght=600); g.append(color(xf(t_,T(R*.62*np.cos(a),R*.62*np.sin(a)-.05,.026)),srgb('#1c242c')))
    g.append(color(xf(geo.text(unit,.12,.01,.0,wght=600),T(0,-.36,.026)),srgb('#1c242c'))); return merge(*g),A
@shot('g2c','g2',8.85)
def g2c(k):
    """one beach bucket of it: a hundred kilos"""
    sc=k.scene(); studio(sc,'#141414','#3a3430',y=-8,R=18,floor=False); m=sc.mat; pbr_table(sc,0.,('#5a3a26','#2c180c')); vc=m(CLAY,'#ffffff',scale=6,bump=.02,rough=.5,spec=.3,p=(.05,),flags=VCOL); en=m(CLAY,'#3a8a8a',scale=4,bump=.02,rough=.3,spec=.8,p=(.05,)); st=m(METAL,'#d8dce0','#9aa2a8',metal=1,rough=.25,spec=1.,scale=6,bump=.02,flags=REFL); body=geo.extrude([np.array([(-.95,0),(.95,0),(.66,1.32),(-.66,1.32)])],1.1,.06); sc.inst(sc.mesh(body),mat=en); dg,A=dial_disc(sc); sc.inst(sc.mesh(dg),T(0,.66,.60),mat=vc); sc.inst(sc.mesh(geo.torus(.635,.04,70,12)),T(0,.66,.62)@Rx(np.pi/2),mat=st); sc.inst(sc.mesh(geo.sphere(.60,40)),T(0,.66,.57)@Sc(1,1,.16),mat=m(CLAY,'#f4faff',flags=GLASS),mask=1); nd=sc.inst(sc.mesh(merge(geo.extrude([np.array([(-.10,-.022),(.50,-.004),(.50,.004),(-.10,.022)])],.012,.0),xf(geo.cyl(.045,.03,24,.005),Rx(np.pi/2)))),mat=m(CLAY,'#d8281a',rough=.3,spec=.6)); pl=sc.inst(sc.mesh(merge(geo.cyl(.98,.07,70,.025),xf(geo.cyl(.10,.5,24,0.),T(0,-.26,0)))),mat=st); K=.56; bk=sc.inst(sc.mesh(bucket_geo()),mat=m(CLAY,'#e8402c',scale=4,bump=.02,rough=.25,spec=.7,sss=.2,p=(.04,))); hd=sc.inst(sc.mesh(geo.tube([(1.16*np.cos(a),1.96+.0*a,1.16*np.sin(a)) for a in np.linspace(-.2,np.pi+.2,30)],.035,10)),mat=st); ir=moltenm(sc,.80,1.8,1.2,1.4,.2); lv=sc.inst(sc.mesh(geo.cyl(1.,.02,60,0.)),mat=ir); P=Pour(sc,ir,seed=4); W=keys((0,2),(.35,3),(2.3,98),(2.6,104),(2.9,99.2),(3.2,100.3),(3.6,100)); d=Dust(120,3,4,5,a=.4,k=1.); q=np.random.default_rng(4); la=sc.inst(sc.mesh(merge(geo.lathe([(.50,.30),(.53,.30),(.50,.02),(.30,-.16),(0,-.20),(0,-.16),(.27,-.12),(.46,.04),(.50,.30)],50,40),geo.tube([(.48,.24,0),(1.4,.9,0),(2.6,1.75,0)],.05,10))),mat=m(METAL,'#5a5450','#2a2624',metal=.8,rough=.45,spec=.8,scale=5,bump=.10)); li=sc.inst(sc.mesh(geo.cyl(.47,.02,50,0.)),mat=ir)
    def f(t):
        kg=float(W(t)); dy=-.20*kg/100; B=T(0,1.56+dy,0); sc.set(pl,T(0,1.52+dy,0)); sc.set(bk,B@Sc(K)); sc.set(hd,B@Sc(K)@T(0,0,0)); f_=clamp((t-.38)/2.0); yl=.05+.88*f_; sc.set(lv,B@T(0,yl,0)@Sc(K*(.755+.27*yl/(2.1*K)),1,K*(.755+.27*yl/(2.1*K)))); sc.show(lv,t>.38); a=A(kg); sc.set(nd,T(0,.66,.645)@Rz(a)); til=.95*ez((t+.3)/.5)*(1-ez((t-2.2)/.5)); LP=T(1.0,3.55,0)@Rz(til)@T(0,0,0); sc.set(la,LP); lip=(LP@np.r_[-.52,.30,0,1])[:3]; sc.set(li,LP@T(0,.10,0)@Rz(-til)@Sc(.9)); PP=P.step(t,lip,(0.02,1.62+dy+.86*f_,0),.02,2.35,r=.085,col='#ffc060',k=4.,add=True); fl=1+.06*np.sin(t*17)+.05*np.sin(t*29); p=curve((0,(-1.3,2.7,5.4)),(1.6,(-.6,2.1,4.6)),(k.dur+.4,(.35,1.75,4.5)))(t)+hand(t,.012)+shake(t,2.45,.02,.5); at=curve((0,(.1,1.95,0)),(1.6,(0,1.45,0)),(k.dur+.4,(0,1.12,.2)))(t); sc.light(0,'point',pos=(-3.6,4.6,4.6),col='#ffe8cc',power=92,rad=.5); sc.light(1,'point',pos=(3.,3.2,-3.6),col='#8ab4ff',power=60,rad=.6); sc.light(2,'point',pos=(0,2.75+dy,.3),col='#ff8a34',power=9.*fl*ez((t+.2)/.4),rad=.25,shadow=0); sc.amb('#5a5450',.22); sc.look(p,at,36,ap=4,foc=np.linalg.norm(p-V3(0,.8,.6))); sc.parts=allparts(d.parts(t),PP)
    return sc,f
def iss_geo(sc):
    """a model of the Space Station: truss along x, modules along z, eight wings"""
    m=sc.mat; al=m(METAL,'#e8eaec','#b0b6bc',metal=.6,rough=.35,spec=.9,scale=6,bump=.04); wh=m(CLAY,'#f2f0ea',scale=5,bump=.05,rough=.6,p=(.08,)); go=m(METAL,'#f0b850','#c07a20',metal=1,rough=.22,spec=1.2,scale=3,bump=.02,flags=REFL); dk=m(CLAY,'#2a3038',scale=6,rough=.5,p=(.08,)); g=[]; W=withmat
    for y in (-.12,.12):
        for z in (-.12,.12): g.append(W(geo.tube([(-5.4,y,z),(5.4,y,z)],.018,6),al))
    for i in range(37): x=-5.4+.3*i; g+= [W(geo.tube([(x,-.12,-.12),(x,.12,-.12),(x,.12,.12),(x,-.12,.12),(x,-.12,-.12)],.010,5),al)]; i<36 and g.append(W(geo.tube([(x,-.12,.12),(x+.3,.12,.12)],.009,5),al)); i<36 and g.append(W(geo.tube([(x,.12,-.12),(x+.3,-.12,-.12)],.009,5),al))
    for sx in (-1,1):
        for x in (3.55,5.15):
            for sy in (-1,1):
                c=xf(geo.box(1.05,2.75,.012),T(sx*x,sy*1.62,0)); g.append(W(c,go)); g.append(W(xf(geo.box(.05,2.95,.05),T(sx*x,sy*1.62,.0)),al)); g+=[W(xf(geo.box(1.07,.012,.020),T(sx*x,sy*(.30+.186*j),0)),dk) for j in range(15)]
        g+=[W(xf(geo.box(.5,.02,1.5),T(sx*1.75,0,-1.0+.0)),wh)]
    cyl=lambda r,h,M,mt:g.append(W(xf(geo.cyl(r,h,34,.03),M),mt)); RZ=Rx(np.pi/2)
    cyl(.24,1.35,T(0,-.32,.70)@RZ,wh); cyl(.25,1.1,T(0,-.32,-.62)@RZ,al); cyl(.22,1.5,T(0,-.32,-1.95)@RZ,wh); cyl(.17,.9,T(0,-.32,-3.1)@RZ,al); cyl(.25,1.25,T(.88,-.32,1.18)@Rz(np.pi/2),wh); cyl(.25,1.4,T(-.95,-.32,1.18)@Rz(np.pi/2),al); cyl(.18,.8,T(0,-.86,.1),wh); [cyl(.262,.04,T(0,-.32,z)@RZ,dk) for z in (1.38,.02,-.08,-1.18,-2.7)]; g.append(W(xf(geo.sphere(.20,24),T(0,-1.32,.1)),dk)); g+=[W(xf(geo.box(1.6,.012,.42),T(q*1.15,-.32,-2.3)),go) for q in (-1,1)]
    return merge(*g)
def panels(n=5): return None
@shot('g3','g3',-.45)
def g3(k):
    """the Space Station falls in beside you"""
    sc=k.scene(); I=Iron(sc,5,n=8,rmin=40.,rmax=110.,dust=700,floor=0.); e=I.e; v=75.; st=sc.inst(sc.mesh(iss_geo(sc))); c1=k.card('g3',1)-.25; ME=sc.inst(sc.mesh(merge(color(geo.sphere(1.,20),(1,1,1)))),mat=sc.mat(CLAY,'#ffffff',rough=.4,spec=.6)); sc.show(ME,False); q=np.random.default_rng(5); n=520; A=q.uniform(0,TAU,n); R=q.uniform(3.4,16,n); Y=q.uniform(0,60,n); cam=curve((0,(1.4,1.9,3.0)),(c1,(1.2,.9,3.6)),(k.dur+.5,(.2,1.6,6.0))); at=curve((0,(0,-.9,0)),(c1,(-.1,-.1,-.5)),(k.dur+.5,(-1.5,.10,-3.)))
    def f(t):
        I.step(t,v*t*.6); x=eout((t-c1+.5)/1.9,3); sc.set(st,T(lerp(-2.0,-3.9,x),lerp(34,.75,x)+.10*np.sin(t*.8),-6.8)@Ry(.55)@Rx(.62)@Rz(.16+.02*np.sin(t*.7))@Sc(1.15)); r=floaty(t*1.2,3); w=ez((t-c1-1.1)/.4); r['shL']=Rz(lerp(1.02,2.3,w)+.30*w*np.sin(t*9))@Rx(-.25); r['elL']=Rz(.35+.3*w*np.sin(t*9+.6))@Rx(-.4); r['head']=Rx(-.10)@Ry(.10-1.0*w*0-.7*w); e.pose(T(.55,0,0)@Ry(np.pi-.35-.35*w)@Rx(.55-.3*w),r,t*1.3,wind=1.); p=cam(t)+hand(t,.04)+.010*np.sin(t*np.array([61,53,47])); I.air(p); sc.light(4,'point',pos=(1.5,6.,1.),col='#fff4e0',power=170*x,rad=.6,shadow=0); sc.look(p,at(t),lerp(60,50,ez((t-c1)/2)),ap=1.4,foc=lerp(3.4,7.,ez((t-c1-.2)/1.2))); y=(Y+v*t)%60-30; P=np.c_[R*np.cos(A),y,R*np.sin(A)]; L_=2.2*(.5+q.random()*0); S_=particles(P,P-(0,L_,0),.010+.012*(R/16),srgb('#ffd890')*2.0,.55,True); sc.parts=S_
    return sc,f
def lamp_glass(): return np.array([(.30,2.10),(.36,1.95),(.50,1.30),(.56,.80),(.52,.35),(.42,.0)])
@shot('g4','g4',-.45)
def g4(k):
    """a lava lamp: it rises, it cools, it sinks again"""
    sc=k.scene(); studio(sc,'#120c12','#3a2434',y=-8,R=18,floor=False); m=sc.mat; pbr_table(sc,0.,('#4a2a20','#22100a')); br=m(METAL,'#e8c078','#a87838',metal=1,rough=.22,spec=1.1,scale=6,bump=.02,flags=REFL); p_=spline(np.array([(a,b,0) for a,b in lamp_glass()]),40)[:,:2]; gl=sc.inst(sc.mesh(geo.lathe(p_,70,60)),T(0,.62,0),mat=m(CLAY,'#fff0e4',flags=GLASS),mask=1); sc.inst(sc.mesh(geo.lathe([(0,.64),(.40,.64),(.43,.58),(.30,.36),(.36,.18),(.52,.03),(.52,0),(0,0)],70,40)),mat=br); sc.inst(sc.mesh(geo.lathe([(0,.40),(.10,.39),(.22,.20),(.305,.0),(0,0)],60,40)),T(0,2.70,0),mat=br); q=np.random.default_rng(3); ms=[sc.mesh(geo.sphere(1.,50)) for _ in range(1)]; B=[]
    for i in range(9): B.append((sc.inst(ms[0],mat=moltenm(sc,.80,2.4,1.1,.7,.15)),i/9.+q.uniform(-.03,.03),q.uniform(.12,.20),q.uniform(0,TAU),q.uniform(.03,.14)))
    pool=sc.inst(ms[0],mat=moltenm(sc,.92,2.4,1.2,.7,.15)); top_=sc.inst(ms[0],mat=moltenm(sc,.50,2.4,.9,.7,.15)); d=Dust(120,3,4,5,a=.4,k=1.)
    AR=[(sc.inst(sc.mesh(geo.extrude([np.array([(-.030,-.42),(.030,-.42),(.030,.18),(.10,.18),(0,.36),(-.10,.18),(-.030,.18)])],.03,.008)),mat=m(CLAY,c,ecol=c,emit=e_)),x,s_) for c,e_,x,s_ in (('#ffb040',1.6,-.95,1),('#6a8ac8',.7,.95,-1))]; t0=[k.line('g4')+1.25,k.line('g4')+3.1]
    def f(t):
        sc.set(pool,T(0,.70,0)@Sc(.44,.16+.02*np.sin(t),.44)); sc.set(top_,T(0,2.52,0)@Sc(.30,.12,.30))
        for i,ph,r,a,off in B:
            u=(ph+t*.135)%1.; up=u<.5; w=u*2 if up else 2-u*2; y=.78+1.62*ez(w); sp=np.sin(np.pi*w); rmax=np.interp(y-.62,p_[::-1,1],p_[::-1,0]); x=off*(1 if up else -1)*np.sin(np.pi*w)**.5; st=1+.42*sp*(1 if up else .5); rr=min(r,rmax*.62); sc.set(i,T(x*1.4+.03*np.sin(t*.8+a),y,off*np.sin(a)*.5)@Sc(rr/np.sqrt(st),rr*st,rr/np.sqrt(st))); sc.I['emit'][i]=lerp(1.25,.34,ez(w)) if up else lerp(.16,.34,ez(w))
        for (i,x,s_),tt in zip(AR,t0): a=back((t-tt)/.5,1.5); sc.set(i,T(x,1.62+s_*.10*np.sin(t*2.2),.1)@Rz(0 if s_>0 else np.pi)@Sc(max(1e-3,a)*1.25)); sc.show(i,t>tt)
        p=curve((0,(-1.1,1.35,3.3)),(k.dur*.5,(-.1,1.65,3.7)),(k.dur+.4,(.9,1.95,3.4)))(t)+hand(t,.012); at=curve((0,(0,1.35,0)),(k.dur+.4,(0,1.55,0)))(t); sc.light(0,'point',pos=(-2.8,3.8,3.2),col='#ffe8cc',power=34,rad=.5); sc.light(1,'point',pos=(2.6,2.6,-2.8),col='#a07aff',power=40,rad=.6); sc.light(2,'point',pos=(0,1.2,0),col='#ff7a28',power=3.2+.2*np.sin(t*3),rad=.4,shadow=0); sc.amb('#5a4450',.20); sc.look(p,at,38,ap=4,foc=np.linalg.norm(p-V3(0,1.5,.3))); sc.parts=d.parts(t)
    return sc,f
@shot('g4b','g4',4.40)
def g4b(k):
    """the turning planet winds the iron into columns"""
    sc=k.scene(); sc.env('#02030a','#120a10','#02030a',k=1.); m=sc.mat; G=GlassGlobe(sc,emit=.08); inn=sc.inst(sc.mesh(geo.sphere(.19,70)),mat=m(CLAY,'#fff0d2',scale=9,bump=.08,rough=.4,p=(.2,),ecol='#ffe0b0',emit=1.3)); shell=sc.inst(sc.mesh(geo.sphere(.548,100)),mat=m(CLAY,'#ffd8b0',flags=GLASS),mask=1); q=np.random.default_rng(4); C=[]; H=lambda r:2*np.sqrt(max(.01,.53**2-r*r)); 
    for i in range(7): a=i*TAU/7; r=.345; h=H(r+.05); g=merge(*[geo.tube(np.c_[.060*np.cos(j*TAU/3+y*15),y,.060*np.sin(j*TAU/3+y*15)],.040*np.clip((h/2-np.abs(y))/.10,.15,1),12) for j in range(3) for y in [np.linspace(-h/2,h/2,90)]]); C.append((sc.inst(sc.mesh(g),mat=moltenm(sc,(.72,.56)[i%2],9.,1.2,.9,.15)),a,r,1 if i%2 else -1))
    ST=stars(900,8,k=.8); ax=m(METAL,'#f0c878','#b88840',metal=1,rough=.2,spec=1.,scale=9); po=sc.inst(sc.mesh(merge(geo.cyl(.008,2.7,16,0.),xf(geo.sphere(.028,16),T(0,1.35,0)),xf(geo.sphere(.028,16),T(0,-1.35,0)))),mat=ax); arc=sc.inst(sc.mesh(merge(geo.tube([(.17*np.cos(a),1.18,.17*np.sin(a)) for a in np.linspace(.4,5.2,60)],.011,8),xf(geo.lathe([(0,.075),(.036,0),(0,0)],20,30),T(.17*np.cos(.36),1.18,.17*np.sin(.36))@Rx(-np.pi/2)@Rz(-.0)))),mat=m(CLAY,'#ffe2a0',ecol='#ffd070',emit=1.5)); c1=.2
    def f(t):
        w=ez((t+.2)/1.4); th=.62*t+.0; M=Rz(.20)@Ry(th); G.place(M); [sc.set(i,M) for i in (inn,shell,po)]; sc.set(arc,Rz(.20)@Ry(-1.1*t)); 
        for i,a,r,s_ in C: gr=ez((t-.15-.10*(a/TAU*7))/1.1); sc.set(i,M@Ry(a)@T(r,0,0)@Ry(s_*2.6*t)@Sc(max(1e-3,gr),max(1e-3,gr),max(1e-3,gr)))
        u=ez((t-2.2)/3.4); p=curve((0,(.4,.9,3.9)),(2.4,(-.2,.55,3.2)),(k.dur+.5,(-.35,.16,1.28)))(t)+hand(t,.006); at=curve((0,(0,.02,0)),(2.4,(0,.02,0)),(k.dur+.5,(.03,.0,0)))(t); sc.light(0,'point',pos=(-3.6,3.2,3.2),col='#ffe6c8',power=lerp(70,14,u),rad=.4); sc.light(1,'point',pos=(3.4,1.4,-3.),col='#6a8aff',power=56,rad=.4); sc.light(2,'point',pos=(0,.0,.0),col='#ffb060',power=.9,rad=.2,shadow=0); sc.amb('#5a4a5a',.18); sc.look(p,at,36,ap=2.6,foc=np.linalg.norm(p-at)-.35); sc.parts=starparts(ST,p)
    return sc,f
