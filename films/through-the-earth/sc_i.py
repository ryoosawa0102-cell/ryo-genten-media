"""The inner core, and the one place on Earth where nothing pulls you anywhere."""
from assets import *
from film import shot
from sc_c import fallscene,Marks,streaks
from sc_f import card,card_at,Deep,linmats
from sc_g import moltenm,Lines,sparks,Iron
from actors import P0
import physics
GOLD='#ffd070'
def plate(R0,R1,seed=0,amp=1.6):
    """the top of the inner core seen from above: a crystal plain with a round hole"""
    def fn(u,v): r=R0+(R1-R0)*v**2.2; a=u*TAU; x,z=r*np.cos(a),r*np.sin(a); P=np.stack([x*.10,0*x,z*.10],-1); n=geo.fbm(P,4,seed); w=np.clip((r-R0)/6,0,1); return x,amp*w*(np.round(n*7)/7*1.4+.5*n)-(x*x+z*z)/620.,z
    g=geo.surf(fn,300,90,True); g['N']=np.where(g['N'][:,1:2]<0,-g['N'],g['N']); f_=geo.fn(g['V'],g['F']); g['F']=np.where((f_[:,1]<0)[:,None],g['F'][:,::-1],g['F']); return g
@shot('i1','@i',0.)
def i1(k):
    """out of the glowing sea, into the crystal ball"""
    v=22.; D0=v*1.15; sc,L,sh,e,d=fallscene(k,['iron'],seed=21); sh.top=D0; q=np.random.default_rng(3); pl=sc.inst(sc.mesh(plate(5.,130.,2)),mat=sc.mat(CRYSTAL,'#fff2dc','#e8b878',scale=.16,rough=.35,spec=.7,p=(.45,.8),ecol='#ffe0b0',emit=.55)); rm=[]
    for i in range(46): a=TAU*i/46+q.normal()*.05; r=q.uniform(5.2,8.5); rm.append(withmat(xf(gemprism(1.,5.2,6,.12,60+i,blunt=.35),T(r*np.cos(a),-1.2,r*np.sin(a))@Ry(q.uniform(0,6))@Rx(q.normal()*.35)@Rz(q.normal()*.35)@Sc(q.uniform(.22,.60))),L.ironp))
    cr=sc.inst(sc.mesh(merge(*rm))); cam=curve((0,(1.4,2.7,1.9)),(1.6,(.8,2.9,1.6)),(k.dur+.6,(-.9,2.5,1.9))); M=[(sc.inst(sc.mesh(strand(3.,1.5,26,150,ph=i)),mat=moltenm(sc,.58,.13,1.2,.55,.25)),20+7*i,i*2.1) for i in range(5)]
    def f(t):
        h=v*t; sh.step(h); y=h-D0; sc.set(pl,T(0,y,0)); sc.set(cr,T(0,y,0)); [sc.set(i,T(r*np.cos(a),y+76,r*np.sin(a))) for i,r,a in M]; b=ez((t-1.0)/.7); e.pose(Rx(1.15)@Rz(.25*np.sin(t*.8)),floaty(t,3),t,wind=.9); p=cam(t)+hand(t,.045)+shake(t,1.15,.07,.6); air(sc,'iron',cam=p,head=e.lamp(),key=2.6,below=.8); o=1-b
        if o>0: sc.env('#7a2a08','#d8701c','#ffc860',power=.8,k=.36*o); sc.fog(mix('#241a12','#c4581a',o),lerp(.007,.0125,o),mx=lerp(1.,.94,o),k=lerp(1.,.36,o)); sc.amb(mix('#8090b8','#d87830',o),lerp(.05,.30,o))
        sc.look(p,(0,-.8*b,0),62,ap=2.4,foc=np.linalg.norm(p)); sc.parts=allparts(d.parts(t,off=lambda z:v*z),streaks(t,40,3,2.6,v,1.2,'#ffe8c0',1.6))
    return sc,f
def strand(*a,**k):
    from sc_g import strand as s_; return s_(*a,**k)

def pluto_geo():
    """a clay dwarf planet with its pale heart"""
    g=geo.sphere(1.,150); V=g['V']; x,y,z=V.T; n=geo.fbm(V*2.2,5,4); X=(x-.02)/.50; Y=(y-.04)/.50; H=(X*X+Y*Y-1)**3-X*X*Y**3; h=ez((.03-H)/.10)*(z>0); c=srgb('#c9a27c')*(1-ez(n*2.2+.35)[:,None])+srgb('#8a5a3c')*ez(n*2.2+.35)[:,None]; dk=ez((.16-np.abs(y+.34+.1*n))/.10)*(1-h)*ez(.6+n*2); c=c*(1-dk[:,None]*.62); c=c*(1-h[:,None])+srgb('#fff2de')*h[:,None]; w=V*(1+.018*n[:,None]*(1-h[:,None])-.010*h[:,None]); return smooth(dict(g,V=w,C=c))
@shot('i2','i2',-.45)
def i2(k):
    """Pluto, the inner core, and the Sun"""
    sc=k.scene(); m=sc.mat; studio(sc,'#0a0d16','#182038',y=-1.72,R=14.,floor=False,k=.45); c1=k.card('i2',1); rp=2377/2440.; X=1.16
    wo=m(WOOD,'#7a4a26','#3a2210',scale=2.2,bump=.08,rough=.45,spec=.4); sc.inst(sc.mesh(merge(xf(geo.box(5.6,.20,2.0,.03),T(0,-1.30,0)),*[xf(geo.torus(.46,.075,60,14),T(x,-1.13,0)) for x in (-X,X)])),mat=wo)
    pl=sc.inst(sc.mesh(pluto_geo()),mat=m(CLAY,'#ffffff',scale=8,bump=.10,rough=.85,spec=.1,p=(.10,),flags=VCOL)); hot=m(CRYSTAL,'#cfd8ea','#8a94ac',scale=3.4,rough=.25,spec=1.,p=(.55,1.1),ecol='#ff8a30',emit=.30); co=sc.inst(sc.mesh(geo.sphere(1.,150)),mat=hot); cp=card(sc,'PLUTO',.15,.86,.27); cq=card(sc,'2,377 km',.13,.86,.24); ci=card(sc,'INNER CORE',.15,1.24,.27); cj=card(sc,'2,440 km',.13,.86,.24)
    sun=sc.inst(sc.mesh(geo.sphere(15.,200)),mat=m(MOLTEN,scale=.42,bump=.05,rough=.5,p=(.86,.35),emit=1.5)); t1=card(sc,'5,500 °C',.15,.98,.26,'#3a1204','#ffb050'); t2=card(sc,'5,500 °C',.15,.98,.26,'#3a1204','#ffb050'); hp=[sc.I['mat'][x[0]] for x in (t1,t2)]; [sc.mats[h].__setitem__('ecol',srgb('#ff9a30')) for h in hp]; [sc.mats[h].__setitem__('emit',.7) for h in hp]; y0=-1.20
    ru=sc.inst(sc.mesh(merge(withmat(geo.box(3.7,.07,.34,.012),m(WOOD,'#e8c48a','#b8884a',scale=5,bump=.04,rough=.5,spec=.4)),withmat(merge(*[xf(geo.box(.010,.006,.10 if i%5 else .18,0.),T(-1.8+.1*i,.037,.12)) for i in range(37)]),m(CLAY,'#3a2a1c')))))
    d=Dust(200,4,5,3,r=(.003,.009),col='#ffe8c0',a=.6,k=1.2); cam=curve((0,(-2.6,.35,4.6)),(1.9,(-.7,.55,5.4)),(c1,(.7,.42,5.7)),(k.dur+.5,(.5,-.15,6.9))); at=keys((0,(-.7,-.55,0)),(1.9,(0,-.55,0)),(c1,(.1,-.47,0)),(k.dur+.5,(0,-.02,0))) # the numbers stay above the subtitles
    def f(t):
        s_=ez((t-c1+.35)/1.9); g=ez((t-c1-.2)/1.4); a=.10*t; sc.set(pl,T(-X,y0+.03+rp,0)@Ry(-.05+.10*np.sin(t*.4))@Sc(rp)); b=back((t-.75)/.55,1.3); roll=(1-ez((t-.2)/1.25)); sc.set(co,T(X+3.4*roll,y0+.03+1.,.0)@Rz(-3.4*roll)@Ry(a)); u=ez((t-1.55)/.45); ts=np.arctan2(2*(1-rp),2*X); yr=y0+.03+(2+2*rp)/2+.035+1.6*(1-u); sc.set(ru,T(0,yr,0)@Rz(ts*u+.0*t)); sc.show(ru,t>1.3)
        for c,x,z,y,w0 in ((cp,-X,1.02,-1.02,.9),(cq,-X,1.02,-1.30,1.15),(ci,X,1.02,-1.02,1.9),(cj,X,1.02,-1.30,2.15)): q=back((t-w0)/.35,1.5); M=T(x,y-.02,z+.06)@Rx(-.10)@Sc(max(1e-4,q)); card_at(sc,c,M,.15 if c in (cp,ci) else .13); [sc.show(i,q>0) for i in c]
        sc.set(sun,T(0,-13.5+6.2*s_,-19.)@Ry(.03*t)); sc.show(sun,s_>0); sc.mats[hot]['emit']=lerp(.30,1.35,g); sc.mats[hot]['p'][1]=lerp(1.1,3.2,g); sc.mats[hot]['ecol']=mix('#ff8a30','#ffb860',g); sc._md=True
        p=cam(t)+hand(t,.02); follow(sc,p,(0,-.1,0),34*(1-.55*s_),30*(1-s_)); sc.light(4,'point',pos=(0,3.4,-6.5),col='#ffb050',power=520*s_,rad=1.6); sc.light(5,'point',pos=(X,y0+1.,1.6),col='#ff9a40',power=9*g,rad=.5,shadow=0); lab=max(1e-4,back((t-c1-1.0)/.4,1.4));  card_at(sc,t1,T(-2.0,1.78,-1.2)@Ry(.12)@Rz(.03)@Sc(1.45*lab),.15); card_at(sc,t2,T(X,-.58,1.12)@Rx(-.10)@Sc(lab*1.05),.15); [sc.show(i,t>c1+1.) for i in (*t1,*t2)]; sc.amb('#ff9a50',.10*s_); sc.look(p,at(t),40,ap=3.2,foc=np.linalg.norm(p-V3(0,-.1,.9))); sc.parts=d.parts(t)
    return sc,f
def hcp(a,R):
    """closest packing of spheres inside a ball"""
    o=[]; n=int(R/a)+3
    for k_ in range(-n,n+1):
        for j in range(-n,n+1):
            for i in range(-n,n+1): o.append(((i+.5*(j%2)+.5*(k_%2))*a,k_*a*np.sqrt(2/3),(j+(k_%2)/3)*a*np.sqrt(3)/2))
    o=np.array(o); return o[np.linalg.norm(o,axis=1)<R]
def sector(r0,r1,a,th,bev=.02,n=10):
    u=np.linspace(-a/2,a/2,n); return geo.extrude([np.r_[np.c_[r1*np.sin(u[::-1]),r1*np.cos(u[::-1])],np.c_[r0*np.sin(u),r0*np.cos(u)]][::-1]],th,bev)
@shot('i3','i3',-.45)
def i3(k):
    """atoms that want to run, and a planet that will not let them"""
    sc=k.scene(); m=sc.mat; studio(sc,'#0a0c14','#1a2236',y=-6.,R=16.,floor=False,k=.6); q=np.random.default_rng(4); A=.30; P=hcp(A,1.02); n=len(P); Q=hcp(A,2.2); rq=np.hypot(Q[:,0],Q[:,1]); Q=Q[rq<1.08]; Q=Q[np.argsort(np.abs(Q[:,2]-.12)+.02*np.hypot(Q[:,0],Q[:,1]))[:n]]; ia,ib=__import__('scipy.optimize',fromlist=['x']).linear_sum_assignment(np.linalg.norm(P[:,None]-Q[None],axis=2)**2); Q=Q[ib]; at_m=m(METAL,'#dfe6f2','#8e98ac',metal=.85,rough=.24,spec=1.1,scale=5,bump=.01,ecol='#ff7a20',emit=.0,flags=REFL); ms=sc.mesh(geo.sphere(A*.485,26)); I=[sc.inst(ms,mat=at_m) for _ in range(n)]; D=P/(np.linalg.norm(P,axis=1,keepdims=True)+1e-6)+q.normal(size=(n,3))*.55; ph=q.uniform(0,TAU,(n,3)); fr=q.uniform(5.,8.,(n,3)); c0=k.line('i3'); c1=k.card('i3',1); c2=k.card('i3',2); tw=c0+1.75
    N=12; a=TAU/N-.012; lay=(('#c04a14',1.06,1.62,'g'),('#8a4a24',1.65,2.75,None),('#2f6ae0',2.78,3.05,None),('#6fae34',3.08,3.40,None),('#e4d2a8',3.43,3.55,None)); W=[]
    for c,r0,r1,e in lay: W.append(withmat(sector(r0,r1,a,1.5,.03),m(CLAY,c,scale=2.6,bump=.22,rough=.7,spec=.2,p=(.35,),ecol='#ff6a1a',emit=.55 if e else .0)))
    wm=sc.mesh(merge(*W)); wd=[sc.inst(wm) for _ in range(N)]; d=Dust(260,5,7,3,r=(.004,.012),col='#ffd0a0',a=.6,k=1.2); cam=curve((0,(.9,.5,2.5)),(tw,(1.5,1.0,3.9)),(c1-.2,(-.6,1.6,8.6)),(c2-.1,(-1.1,1.0,6.3)),(k.dur+.4,(-.5,.45,3.5))); order=q.permutation(N)
    def f(t):
        hot=ez((t-c0+.1)/.9); melt=.52*ez((t-c0-.35)/1.6); pr=np.array([ez5((t-tw-.12*order[j])/1.25) for j in range(N)]); near=ez((t-tw-1.55)/1.05); go=melt*(1-near); amp=lerp(.004,.050,hot)*lerp(1.,.42,near); push=.045*np.maximum(0,np.sin(ph[:,0]+t*4.2))**6*near*ez((t-c2+.3)/.4); w=np.sin(t*fr+ph)
        X=lerp(P,Q,ez5((t-tw-1.3)/1.5))+D*go*(.65+.35*np.sin(t*1.3+ph[:,:1]))+w*amp+D*push[:,None]*.8
        for i in range(n): sc.set(I[i],T(*X[i]))
        sc.mats[at_m]['emit']=lerp(.0,.55,hot)*(1+.12*np.sin(t*9)); sc._md=True
        for j in range(N): r=5.2*(1-pr[j]); hit=.05*np.exp(-max(0,t-tw-.12*order[j]-1.25)*9)*np.sin((t-tw-.12*order[j]-1.25)*40)*(pr[j]>=1); sq=.018*near*np.sin(t*2.1+j*.5); sc.set(wd[j],Rz(TAU*j/N)@T(0,r+hit+sq*.5,0)); sc.show(wd[j],pr[j]>0)
        p=cam(t)+hand(t,.018)+shake(t,tw+1.3,.05,.8)+hand(t*8,.010*hot*(1-near)); follow(sc,p,(0,0,0),44,44); sc.light(3,'point',pos=(0,0,1.9),col='#ff9a40',power=3.2*hot,rad=.3,shadow=0); sc.look(p,(0,0,0),lerp(46,44,ez(t/2)),ap=2.6,foc=np.linalg.norm(p)-.6); sc.parts=d.parts(t)
    return sc,f
@shot('i4','i4',-.45)
def i4(k):
    """the bead writes down how hard the planet pulls"""
    sc=k.scene(); m=sc.mat; studio(sc,'#0a0f1a','#16243c',y=-6.,R=14.,floor=False,k=.55); E=CutEarth(sc); E.place(np.eye(4)); F=V3(0,0,1); Rr=V3(1,0,0); Up=V3(0,1,0); q=np.random.default_rng(4); x0=1.16; wd=.62; br=m(METAL,'#e8bc68','#a87430',metal=1,rough=.25,spec=1.,scale=10,bump=.02)
    pos=lambda x,y,z=.10:Rr*x+Up*y+F*z; n=260; r=np.linspace(1.,0.,n); G=np.array([physics.grav(a*physics.R) for a in r]); cu=np.array([pos(x0+wd*g/10.69,a) for g,a in zip(G,r)]); sc.inst(sc.mesh(merge(geo.tube([pos(x0,1.06),pos(x0,-.03)],.007,10),geo.tube([pos(x0-.02,0),pos(x0+wd*1.12,0)],.007,10))),mat=br); L=Lines(sc,[cu],.013,m(CLAY,GOLD,ecol='#ffc040',emit=3.2)); th=Lines(sc,[[pos(0,1),pos(1,1)]],.0045,m(CLAY,'#ffffff',ecol='#fff0c8',emit=1.6),5); be=sc.inst(sc.mesh(geo.sphere(.045,30)),mat=m(CLAY,'#ffe070',ecol='#ffc838',emit=3.4)); pen=sc.inst(sc.mesh(geo.sphere(.028,24)),mat=m(CLAY,'#ffffff',ecol='#fff0d0',emit=4.))
    l1,_=label(sc,'GRAVITY',.115,'#ffe6b0',emit=1.3,track=.10); l2,_=label(sc,'0',.10,'#ffe6b0',emit=1.3); sc.inst(sc.mesh(geo.tube([pos(x0+wd*9.82/10.69,1.0),pos(x0+wd*9.82/10.69,.0)],.0028,6)),mat=m(CLAY,'#7a8aa8',ecol='#8aa8e0',emit=.35)); d=Dust(260,4,5,3,r=(.003,.008),col='#cfe0ff',a=.6,k=1.); c0=k.line('i4'); c1=k.card('i4',1); prog=keys((0,1.),(c0-.1,.985),(c1-.15,.555),(k.dur+.1,.10)); cam=curve((0,F*2.6+Rr*1.35+Up*1.10),(c1,F*3.0+Rr*.95+Up*.66),(k.dur+.4,F*2.7+Rr*1.55+Up*.22)); at=curve((0,Rr*.60+Up*.58),(c1,Rr*.60+Up*.38),(k.dur+.4,Rr*.66+Up*.24))
    def f(t):
        y=float(prog(t)); gx=x0+wd*np.interp(-y,-r,G)/10.69; vis=np.where(r>=y,.013,1e-6); C=cu.copy(); j=np.searchsorted(-r,-y); C[j:]=pos(gx,y); L.step(C[None],vis[None]); th.step(np.array([[pos(0,y),pos(gx,y)]])); sc.set(be,T(*pos(0,y,.05))); sc.set(pen,T(*pos(gx,y))); p=cam(t)+hand(t,.012); follow(sc,p,Rr*.35+Up*.4,30,26); sc.light(3,'point',pos=pos(0,y,.22),col='#ffd080',power=.22,rad=.03,shadow=0); face(sc,l1,pos(x0+wd*.5,1.13),p,1.); face(sc,l2,pos(x0,-.15),p,1.); sc.look(p,at(t),40,ap=2.6,foc=np.linalg.norm(p-pos(.6,y))); sc.parts=d.parts(t)
    return sc,f
class World:
    """the whole planet as a glass shell around the explorer, with threads to everything on it"""
    def __init__(s,sc,R=20.,pairs=48,seed=2,things=True,spin=0.):
        m=sc.mat; s.sc=sc; s.R=R; s.spin=spin; s.G=GlassGlobe(sc,emit=.16,tint='#d8ecff',ecol='#ffe0a0'); sc.show(s.G.glass,False); s.G.pin=GlassGlobe.pin.__get__(s.G); q=np.random.default_rng(seed); i=np.arange(pairs)+.5; ph=np.arccos(1-i/pairs); a=TAU*.618034*i; d=np.c_[np.sin(ph)*np.cos(a),np.cos(ph),np.sin(ph)*np.sin(a)]; s.d=np.r_[d,-d]; s.pairs=pairs; s.gold=m(CLAY,GOLD,ecol='#ffc24a',emit=2.6); s.blue=m(CLAY,'#8ac0ff',ecol='#5a9cff',emit=3.2); s.K=22; z=s.d[:,None]*(.06+.94*np.linspace(0,1,s.K)[None,:,None]**1.6)*R; s.Lg=Lines(sc,z,.012,s.gold,5); s.Lb=Lines(sc,z,.012,s.blue,5);
    def place(s,C,rot=None): s.M=T(*C)@(np.eye(4) if rot is None else rot); s.G.place(s.M@Sc(s.R)); s.C=np.asarray(C,float)
    def threads(s,o,k=1.,split=None,fade=None,r=.0085,r0=1.15):
        """o: where they are tied. split: threads whose far end is above o turn blue"""
        D=s.d@s.M[:3,:3].T; E=s.C+D*s.R*.992; o=np.asarray(o,float); u=E-o; L=np.linalg.norm(u,axis=1,keepdims=True); a=o+u/L*r0; u_=np.linspace(0,1,s.K)[None,:,None]**1.6; P=a[:,None]*(1-u_)+E[:,None]*u_; w=np.ones(len(D))*k if fade is None else fade*k; b=np.zeros(len(D)) if split is None else ez((u[:,1]/s.R+.02)/.10)*split; s.Lg.step(P,np.maximum(1e-6,r*w*(1-b))); s.Lb.step(P,np.maximum(1e-6,r*w*b)); s.P=P; s.w=w; s.b=b
    def sparks(s,t,n=420,v=.42,k=1.):
        a=s.b<.5; o=[]
        for sel,c,sd in ((a,'#ffd880',1),(~a,'#8ac4ff',2)):
            j=np.flatnonzero(sel&(s.w>.2))
            if len(j): o.append(sparks(s.P[j],t,max(4,int(n*len(j)/len(s.b))),sd,v,.02,.030,c,2.4*k))
        return allparts(*o) if o else None
def heartlight(sc,e,p,k=1.):
    """light for the glass world: soft key by the camera, warm glow around the explorer"""
    sc.env('#04060e','#0c1428','#04060e',k=.7); sc.amb('#5a78b8',.16*k); sc.fog('#060a16',.012,k=.8); p=np.asarray(p,float); d=-p/(np.linalg.norm(p)+1e-6); sd=np.cross(d,(0,1,.01)); sd/=np.linalg.norm(sd); sc.light(0,'point',pos=p*.5+sd*2.+V3(0,1.6,0),col='#fff0dc',power=26*k,rad=.35,range=12); sc.light(1,'point',pos=-p*.7+V3(0,2.2,0)-sd*2.,col='#7ab0ff',power=30*k,rad=.4,range=14); sc.light(2,'point',pos=(0,0,0),col='#ffd890',power=7*k,rad=.5,shadow=0); sc.light(3,'point',pos=e.lamp(),col='#fff0d8',power=.03,rad=.06,range=.9,shadow=0)
@shot('i4b','i4',5.35)
def i4b(k):
    """the planet closes around you"""
    sc=k.scene(); W=World(sc,seed=3); e=Explorer(sc,res=.014); lens(sc,gimax=40,nsh=1,ngi=1,shutter=.34); c3=k.card('i4',3); dep=keys((0,.86),(c3-.6,.50),(k.dur+.3,.12)); cam=curve((0,(1.3,1.9,2.7)),(c3-.3,(-.9,2.2,3.6)),(k.dur+.4,(-2.2,-.7,3.9))); d=Dust(300,7,12,5,r=(.006,.018),col='#ffe0b0',a=.6,k=1.3,rmin=1.6)
    def f(t): y=float(dep(t)); W.place((0,-W.R*y,0),Ry(.9+.05*t)@Rx(np.pi)); e.pose(Rx(1.1)@Rz(.2*np.sin(t*.7)),floaty(t,5),t,wind=.8); o=e.at('chest',(0,1.22,0)); g=ez((t-.5)/1.); W.threads(o,g,1.); p=cam(t)+hand(t,.035); heartlight(sc,e,p); sc.look(p,(0,.25*ez((t-c3)/2),0),66,ap=2.2,foc=np.linalg.norm(p)); sc.parts=allparts(W.sparks(t,k=g),d.parts(t,off=lambda z:3.*z))
    return sc,f
@shot('i5','i5',-1.35)
def i5(k):
    """the light grows, and then everything stops"""
    v=26.; c=k.line('i5'); sc,L,sh,e,d=fallscene(k,['iron'],seed=22); cam=curve((0,(1.3,2.3,1.6)),(c,(.6,2.6,1.7)),(k.dur+.6,(-1.0,1.6,2.3))); TT=np.linspace(0,k.dur+1,400); sp=1-ez5((TT-c-1.0)/1.7); CU=np.r_[0,np.cumsum((sp[1:]+sp[:-1])/2*np.diff(TT))]; tau=lambda t:np.interp(t,TT,CU)
    def f(t):
        u=tau(t); h=v*u; sh.step(h); g=ez(t/k.dur); w=ez5((t-c-1.6)/1.4); e.pose(Rx(1.15-.5*w)@Rz(.2*np.sin(u*.8)),floaty(u+.25*max(0,t-c-1.),3),u+.12*t,wind=.9*(1-.55*w)); p=cam(t)+hand(t,.03); air(sc,'iron',cam=p,head=e.lamp(),key=2.4,below=.7+1.1*g*g); sc.look(p,(0,-.4*(1-w),0),58,ap=2.4,foc=np.linalg.norm(p)); sc.parts=allparts(d.parts(u,off=lambda z:v*z),streaks(u,40,3,2.6,v,1.2*(1-w),'#e8f0ff',1.5*(1-w)) if w<1 else None); sc.grade(expo=1.+.35*g**3)
    return sc,f
def geode(R,n,seed,s0=.30,sv=.5):
    """a hollow ball lined with crystals that all point at the middle: (wall, crystals)"""
    q=np.random.default_rng(seed); lib=[gemprism(1.,3.6,6,.22+.05*(i%5),40+i,blunt=0.) for i in range(16)]; i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); a=TAU*.618034*i; D=np.c_[np.sin(ph)*np.cos(a),np.cos(ph),np.sin(ph)*np.sin(a)]+q.normal(size=(n,3))*.035; D/=np.linalg.norm(D,axis=1,keepdims=True); s_=np.clip(s0*np.exp(q.normal(size=n)*sv),.12,.58); Y=-D+q.normal(size=(n,3))*.24; Y/=np.linalg.norm(Y,axis=1,keepdims=True); X=np.cross(Y,q.normal(size=(n,3))); X/=np.linalg.norm(X,axis=1,keepdims=True); Z=np.cross(X,Y); O=D*(R+.35*s_[:,None]); st=q.uniform(.8,1.45,n); C=np.clip(q.normal(1.,.20,(n,1)),.45,1.6)*np.clip(1+q.normal(size=(n,3))*.06,.6,1.5); w=q.integers(0,16,n); P=[]
    for j,g_ in enumerate(lib):
        J_=np.flatnonzero(w==j); v=g_['V']; mm=len(v); A=np.stack([X[J_]*s_[J_,None],Y[J_]*(s_*st)[J_,None],Z[J_]*s_[J_,None]],2); Ni=np.stack([X[J_],Y[J_]/st[J_,None],Z[J_]],2); V_=np.einsum('aij,kj->aki',A,v)+O[J_,None]; N_=np.einsum('aij,kj->aki',Ni,g_['N']); N_/=np.linalg.norm(N_,axis=2,keepdims=True); P.append(G((V_).reshape(-1,3),(g_['F'][None]+mm*np.arange(len(J_))[:,None,None]).reshape(-1,3),N=N_.reshape(-1,3),UV=np.tile(g_['UV'],(len(J_),1)),C=np.repeat(C[J_],mm,0)))
    b=geo.sphere(R+.2,90); return dict(b,F=b['F'][:,::-1],N=-b['N']),merge(*P)
class Centre:
    """the still chamber at the middle of the world"""
    def __init__(s,sc,R=8.5,n=2300,seed=5):
        s.sc=sc; L=Look(sc); w,c=geode(R,n,seed); s.i=sc.inst(sc.mesh(merge(withmat(w,L.iron),withmat(c,L.ironp)))); s.e=Explorer(sc,res=.014); s.d=Dust(520,7.5,13,9,r=(.006,.022),col='#fff4e0',a=.8,k=2.2,rmin=1.2); lens(sc,gimax=20,nsh=1,ngi=1,shutter=.34)
    def light(s,p,k=1.,g=1.):
        sc=s.sc; p=np.asarray(p,float); d=-p/(np.linalg.norm(p)+1e-6); sd=np.cross(d,(0,1,.01)); sd/=np.linalg.norm(sd); sc.env('#0a0a10','#0a0a10','#0a0a10',k=.0); sc.amb('#7a8ac8',.05*k); sc.fog('#0c0c14',.010,k=k); sc.light(0,'point',pos=p*.45+sd*2.3+V3(0,1.6,0),col='#f4f2ff',power=36*k,rad=.4,range=7.5); sc.light(1,'point',pos=d*4.2-sd*1.6+V3(0,-1.8,0),col='#fff0d0',power=150*g*k,rad=.8); sc.light(2,'point',pos=-d*2.+sd*4.6+V3(0,-3.6,0),col='#ff9a40',power=60*g*k,rad=.6,shadow=0); sc.light(3,'point',pos=s.e.lamp(),col='#fff0d8',power=.03,rad=.06,range=.9,shadow=0); sc.vol(.0025,(1,1,1),steps=8,mx=30)
@shot('i6','i6',-1.05)
def i6(k):
    """the centre. nothing moves but us"""
    sc=k.scene(); C=Centre(sc); e=C.e; cam=lambda t:(lambda a,r,y:V3(r*np.sin(a),y,r*np.cos(a)))(-.75+.36*t,lerp(2.8,4.7,ez(t/(k.dur+.3))),lerp(-.5,1.5,ez(t/k.dur)))
    def f(t): e.pose(T(0,.03*np.sin(t*.8),0)@Ry(.25)@Rx(.25)@Rz(.12),{**floaty(t*.35,3,1.1),'head':Rx(-.18)@Ry(.25*np.sin(t*.5))},t*.35,wind=.25); p=cam(t)+hand(t,.02); C.light(p,1.); sc.look(p,(0,.05,0),58,.10*np.sin(t*.35),ap=2.2,foc=np.linalg.norm(p)); sc.parts=C.d.parts(t*.12); sc.grade(expo=1.+1.3*(1-ez(t/.55)))
    return sc,f
@shot('i7','i7',-.45)
def i7(k):
    """if you could stop here"""
    sc=k.scene(); C=Centre(sc); e=C.e; cam=curve((0,(-1.5,-.5,2.5)),(k.dur+.4,(.7,.5,2.9)))
    def f(t): e.pose(T(0,.04*np.sin(t*.9),0)@Ry(.15+.20*t)@Rx(.05+.12*np.sin(t*.6))@Rz(.20*np.sin(t*.5)),{**floaty(t*.7,3,1.15),'head':Rx(-.22+.1*np.sin(t*.8))@Ry(-.15)},t*.6,wind=.25); p=cam(t)+hand(t,.02); C.light(p,1.); sc.look(p,(0,.12,0),50,.12*np.sin(t*.4+1),ap=2.,foc=np.linalg.norm(p)-.2); sc.parts=C.d.parts(t*.25)
    return sc,f
def things(sc,G,seed=5,big=1.):
    """mountains, houses, boats, trees and people all over a globe of radius 1. returns where they stand"""
    m=sc.mat; q=np.random.default_rng(seed); vm=m(CLAY,'#ffffff',scale=5,bump=.08,rough=.8,spec=.2,sss=.2,p=(.08,),flags=VCOL); pal=(('#c8452f','#e9b98c','#26303a'),('#2f7aa8','#c98f62','#5a3a22'),('#e0a020','#f0c8a0','#8a4a2a'),('#5a8a3c','#8a5a3a','#1c1c20'),('#8a4a8a','#e9b98c','#d8b060'),('#f0ead8','#c98f62','#2a2a34')); pe=[sc.mesh(peg_geo(*c)) for c in pal]; mt=[]; P=[]
    for i in range(3): g=geo.lathe([(0,1.),(.10,.86),(.26,.60),(.50,.30),(.80,.06),(.95,-.05),(0,-.05)],50,30); V=g['V']; n_=geo.fbm(V*2.6,4,i+3); V=V*(1+.45*n_[:,None]*(1.02-V[:,1:2])); c=np.where((V[:,1]>.55+.25*n_)[:,None],srgb('#fbfdff'),srgb('#84705e')*(1+.6*n_[:,None])); mt.append(sc.mesh(crease(dict(g,V=V,C=c),30)))
    tr=[sc.mesh(tree(j,1.)) for j in range(3)]; ho=[sc.mesh(house(j,*c)) for j,c in enumerate((('#f0e2c4','#c8452f'),('#dfeaf0','#2f6a8a'),('#f2d27c','#8a4a2a')))]; bo=sc.mesh(boat(1.)); I=[]
    for kind,lat,lon,kk in (('m',29,87,.16),('m',46,9,.10),('m',33,3,.09),('m',-32,-70,.13),('m',62,-150,.12),('m',35,138,.10),('m',38,70,.12),('b',30,-34,.11),('b',36,-56,.10),('b',20,-26,.09),('b',44,-20,.10),('b',36,19,.07),('b',12,65,.10),('b',4,-150,.10),('h',52,17,.10),('h',40,-4,.10),('h',42,46,.10),('h',22,79,.10),('h',15,-8,.10),('t',56,38,.12),('t',4,20,.13),('t',54,-105,.12),('t',50,2,.09),('t',24,103,.12)): j=len(P); P.append(ll(lat,lon)); mm={'m':mt[j%3],'b':bo,'h':ho[j%3],'t':tr[j%3]}[kind]; i=sc.inst(mm,mat=vm); G.pin(i,lat,lon,.004,Ry(j*1.3),kk*big); I.append((kind,len(G.kids)-1,kk))
    for lat,lon in ((40,28),(43,33),(37,35),(34,40),(45,38),(30,46),(33,54),(37,58),(28,30),(24,34),(22,22),(16,28),(48,28),(50,36),(28,62),(43,60),(47,70),(28,72),(24,84),(33,100),(27,108),(38,104),(20,100),(12,14),(8,30),(22,2),(17,10),(50,8),(39,-7),(48,46),(41,82)): j=len(P); P.append(ll(lat,lon)); kk=q.uniform(.085,.115); i=sc.inst(pe[j%6],mat=vm); G.pin(i,lat,lon,.004,Ry(j*2.1),kk*big); I.append(('p',len(G.kids)-1,kk))
    return np.array(P),I
@shot('i7b','i7',2.35)
def i7b(k):
    """every ocean, every mountain, everyone"""
    sc=k.scene(); m=sc.mat; G=GlassGlobe(sc,tint='#a8d8ff'); R=4.; P,I=things(sc,G); base=[x[1].copy() for x in G.kids]; go=m(CLAY,GOLD,ecol='#ffc24a',emit=3.2); L=Lines(sc,np.stack([P*.0,P],1),.006,go,6); be=sc.inst(sc.mesh(geo.sphere(.05,30)),mat=m(CLAY,'#fff0c0',ecol='#ffd070',emit=7.)); st=stars(900,3,R=300.,r=(.15,.5),k=1.3); lens(sc,shutter=.3); q=np.random.default_rng(4); ph=q.uniform(0,TAU,len(I))
    lat=keys((0,26.),(1.4,30.),(k.dur+.3,33.)); lon=curve((0,-52.),(.9,-34.),(2.2,12.),(k.dur+.4,54.)); alt=curve((0,1.40),(1.2,1.26),(2.4,1.24),(k.dur+.4,1.42)); al=lambda t:(ll(float(lat(t)),float(lon(t))),float(alt(t)))
    def f(t):
        G.place(Sc(R)); 
        for j,(kd,i,kk) in enumerate(I): hop=.05*abs(np.sin(t*5+ph[j])) if kd=='p' else .015*np.sin(t*2+ph[j]) if kd=='b' else 0; sc.set(G.kids[i][0],Sc(R)@base[i]@T(0,hop,0)@(Rz(.10*np.sin(t*2.2+ph[j])) if kd=='b' else np.eye(4)))
        n,a=al(t); n2,_=al(t+.05); fw=n2-n; fw/=np.linalg.norm(fw)+1e-9; p=n*a*R+hand(t,.02); tg=(n+fw*.62); tg=tg/np.linalg.norm(tg)*R*1.02; L.step(np.stack([P*0+P*.02,P*.997],1)*R,.0075); sc.set(be,np.eye(4)); r=np.cross(fw,n); sc.env('#02040a','#050c1c','#02040a',k=.6); sc.light(0,'sun',dir=(n*.75-fw*.35+r*.75),col='#fff0d8',power=3.6,rad=.02); sc.light(1,'sun',dir=(n*.2+fw*.8-r*.8),col='#6a9cff',power=1.5,rad=.1,shadow=0); sc.light(2,'point',pos=(0,0,0),col='#ffc860',power=120.,rad=.1,shadow=0); sc.amb('#4a6aa8',.14); sc.look(p,tg,56,0.,ap=1.6,foc=np.linalg.norm(p-tg)*.95,up=n); sc.parts=allparts(starparts(st,p),sparks(np.stack([P*.9*R,P*.05*R],1),t,240,3,.55,.03,.018,'#ffd880',2.6))
    return sc,f
@shot('i7c','i7',5.95)
def i7c(k):
    """all of it together is nothing"""
    sc=k.scene(); W=World(sc,seed=4,things=False); e=Explorer(sc,res=.014); lens(sc,gimax=60,nsh=1,ngi=1,shutter=.34); c3=k.card('i7',3); d=Dust(420,11,22,5,r=(.006,.02),col='#ffe8c8',a=.6,k=1.4,rmin=1.2); cam=curve((0,(1.6,.7,3.6)),(1.5,(-.6,1.0,4.2)),(c3,(-2.6,.6,4.6)),(k.dur+.4,(-4.6,2.4,9.5))); od=np.random.default_rng(3).permutation(W.pairs)
    def f(t):
        W.place((0,0,0),Ry(.35+.03*t)); e.pose(T(0,.05*np.sin(t*.7),0)@Ry(.3+.12*t)@Rx(.15+.15*np.sin(t*.3))@Rz(.18*np.sin(t*.4)),floaty(t*.6,3,1.15),t*.5,wind=.25); o=e.at('chest',(0,1.22,0)); g=ez((t+.1)/.6); x_=np.array([(t-c3-.15-.030*od[j])/.16 for j in range(W.pairs)]); fa=np.where(x_<0,1.,0.)+2.2*np.exp(-x_*x_)*(x_>=0); fa=np.where(x_>2.2,0,fa)*g; W.threads(o,1.,None,np.r_[fa,fa],r=.0085); p=cam(t)+hand(t,.03); heartlight(sc,e,p); al=1-ez((t-c3-.2)/1.5); sc.light(2,'point',pos=(0,0,0),col='#ffd890',power=lerp(2.,8.,al),rad=.5,shadow=0); sc.look(p,(0,.05,0),60,.12*np.sin(t*.4),ap=2.2,foc=np.linalg.norm(p)); sc.parts=allparts(W.sparks(t,520,k=g*al) if al>0 else None,d.parts(t*.3))
    return sc,f
def sign_geo(wood,ink):
    c=[(-.09,-.42),(.09,-.42),(.09,.02),(.24,.02),(0,.34),(-.24,.02),(-.09,.02)]; b=withmat(geo.extrude([np.array(c)],.05,.010),wood); t=lambda a:withmat(xf(geo.text('UP',.155,.012,.0,wght=800,align='c'),Ry(a)@T(0,.012,.026)),ink); return merge(b,t(0),t(np.pi))
@shot('i8','i8',-.55)
def i8(k):
    """no down here"""
    sc=k.scene(); C=Centre(sc); e=C.e; m=sc.mat; wo=m(CLAY,'#c42a18',scale=9,bump=.06,rough=.5,spec=.4,p=(.10,)); ink=m(CLAY,'#fff6e0',rough=.6,ecol='#fff0d0',emit=.35); ms=sc.mesh(sign_geo(wo,ink)); g_=(1+5**.5)/2; Dn=np.array([(0,1,g_),(0,1,-g_),(0,-1,g_),(0,-1,-g_),(1,g_,0),(1,-g_,0),(-1,g_,0),(-1,-g_,0),(g_,0,1),(g_,0,-1),(-g_,0,1),(-g_,0,-1)]); Dn=Dn/np.linalg.norm(Dn[0]); Dn=Dn@(Rx(.35)@Rz(.22))[:3,:3].T; I=[sc.inst(ms) for _ in Dn]; c1=k.card('i8',1); q=np.random.default_rng(2); o_=q.permutation(len(Dn))
    def f(t):
        p=V3(.4+.5*np.sin(t*.5),.25*np.sin(t*.4),4.5-.10*t)+hand(t,.02); ro=TAU*1.05*ez5((t-.35)/(k.dur+.5)); e.pose(Ry(.35*t)@Rx(.35*np.sin(t*.8))@Rz(-.55*t),floaty(t*.8,3,1.1),t*.6,wind=.3)
        for j,(i,D) in enumerate(zip(I,Dn)): b=back((t-c1+.75-.075*o_[j])/.35,1.7); P=D*(1.78+.05*np.sin(t*1.3+j)); z=p-P; z=z-D*(z@D); z/=np.linalg.norm(z)+1e-6; x=np.cross(D,z); M=np.eye(4); M[:3,0]=x; M[:3,1]=D; M[:3,2]=z; M[:3,3]=P; sc.set(i,M@Sc(max(1e-4,b*1.25))); sc.show(i,b>0)
        C.light(p,1.); sc.look(p,(0,0,0),54,ro,ap=2.6,foc=np.linalg.norm(p)-.3); sc.parts=C.d.parts(t*.25)
    return sc,f
@shot('i9','i9',-.45)
def i9(k):
    """time comes back"""
    v=46.; c0=k.line('i9')+.05; c1=k.card('i9',1); sc,L,sh,e,d=fallscene(k,['iron'],seed=24,flip=-1,below=.5); TT=np.linspace(0,k.dur+1,500); sp=.02+.98*ez5((TT-c0)/1.0); CU=np.r_[0,np.cumsum((sp[1:]+sp[:-1])/2*np.diff(TT))]; tau=lambda t:np.interp(t,TT,CU); cam=curve((0,(1.3,1.0,2.7)),(c0,(1.2,.8,2.8)),(c0+.85,(1.3,-4.6,1.6)),(c0+2.0,(.2,-3.4,1.9)),(c1-.35,(-1.4,1.4,2.2)),(c1+.6,(-.9,3.5,1.7)),(k.dur+.5,(.1,3.9,1.5)))
    def f(t):
        u=tau(t); h=v*u; sh.step(h); s_=np.interp(t,TT,sp); e.pose(Ry(.3)@Rx(lerp(.15,-1.05,ez((t-c0)/1.1)))@Rz(.18*np.sin(t*.9)),floaty(t,3),t,wind=lerp(.2,.95,s_)); p=cam(t)+hand(t,.03)+shake(t,c0+.1,.10,.9); air(sc,'iron',cam=p,head=e.lamp(),below=0.); D=h+3.; dd=min(D,60.); sc.light(1,'point',pos=(0,-dd,0),col='#fff4e0',power=14000*np.exp(-D/220.)*(dd/34.)**1.2+400,rad=2.5); sc.light(2,'point',pos=(0,44,0),col='#ff9a40',power=2600,rad=2.5,shadow=0); sc.look(p,lerp((0,.0,0),(0,-1.1,0),ez((t-c1+.4)/1.)),62,ap=2.2,foc=np.linalg.norm(p)); gl=particles(V3(0,-D,0)[None],None,np.array([lerp(2.,7.5,ez(D/120))]),srgb('#fff2d8')*2.6,.9,2); sc.parts=allparts(gl,d.parts(u,off=lambda z:-v*z),streaks(u,60,3,2.6,-v,1.4*s_,'#e8f0ff',1.6*s_)); sc.grade(expo=1.+.5*(1-ez(t/.4)))
    return sc,f
