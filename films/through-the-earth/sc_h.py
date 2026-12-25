"""How anyone knows: earthquakes, Inge Lehmann, and the oatmeal boxes."""
from assets import *
from film import shot
from sc_c import streaks
from sc_d import tricone
from sc_e import pbr_table
from sc_f import card,card_at,linmats
from sc_g import Iron,Lines,moltenm,sparks
from actors import P0
from PIL import Image,ImageDraw,ImageFont
import waves
march=geo.march
def font(n,s): return ImageFont.truetype(geo.FONTS+'/'+n,s)
def imtex(sc,im): return sc.tex(srgb(np.asarray(im.convert('RGB'))/255.))
def quad(w,h,nu=2,nv=2):
    """a sheet facing +z with a picture on it"""
    u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv)); P=np.stack([(u-.5)*w,(.5-v)*h,0*u],-1).reshape(-1,3); i=(np.arange(nv-1)[:,None]*nu+np.arange(nu-1)).ravel(); F=np.r_[np.c_[i,i+nu,i+1],np.c_[i+1,i+nu,i+nu+1]]; return dict(V=P,F=F,N=np.tile([0,0,1.],(len(P),1)),UV=np.c_[u.ravel(),v.ravel()])
LAYER=dict(oliv=.9937,ring=.9356,brid=.8964,outer=.5462,inner=.1916)
class Section:
    """a planet cut through the middle, flat face towards +z. lid: the front half, which can be taken off"""
    def __init__(s,sc,inner=True,lid=False,rot=None,step=.012):
        m=sc.mat; s.sc=sc; q=dict(crust=m(CLAY,'#8a5f3c',scale=30,bump=.05,p=(.3,)),oliv=m(GRAIN,'#7fbf38','#3c8a26','#d6f27a',scale=42,bump=.02,rough=.35,spec=.5,p=(.5,.0),emit=.10),ring=m(GRAIN,'#2f72f0','#123fb4','#8cc6ff',scale=46,bump=.02,rough=.3,spec=.6,p=(.5,.0),emit=.16),brid=m(GRAIN,'#8a4a22','#5a2a14','#b06a34',scale=24,bump=.03,rough=.45,spec=.4,p=(.45,.25),ecol='#ff6a1a',emit=.05),outer=m(MOLTEN,scale=5.5,bump=.05,rough=.4,spec=.3,p=(.60,.35),emit=.55),inner=m(CRYSTAL,'#fff0d2','#ffd9a0',scale=16,rough=.3,spec=.6,p=(.4,.6),ecol='#ffd9a0',emit=.9)); s.c=q; K=[k for k in RAD if inner or k!='inner']; s.G=[]
        for j,k in enumerate(K):
            r1=RAD[k]; r0=RAD[K[j+1]] if j+1<len(K) else 0.; h=step*j; g=xf(geo.lathe(([(max(r0-.005,0),h)] if r0 else [(0,h)])+[(r1-.003,h),(r1,h-.003),(r1,-.01)],180,30),Rx(np.pi/2)); s.G.append(sc.inst(sc.mesh(g),mat=q[k]))
        sea=m(CLAY,'#1d5f8f',scale=7,bump=.05,rough=.55,spec=.35,p=(.22,)); land=m(CLAY,'#ecdcb4',scale=9,bump=.10,rough=.9,p=(.16,),flags=VCOL); ice=m(CLAY,'#f6fbff',scale=9,bump=.08,rough=.7,sss=.2,p=(.08,),flags=VCOL); th=np.linspace(1e-4,np.pi-1e-4,90); R_=np.eye(4) if rot is None else rot
        def half(sg):
            out=[(geo.lathe(np.c_[.998*np.sin(th),.998*np.cos(th)],90,80,0 if sg>0 else np.pi,np.pi if sg>0 else TAU),sea)]
            for kd,mt in (('land',land),('ice',ice)): g=xf(cached(f'{kd}0.014',lambda:land_geo(.014,kd)),R_); ok=g['V'][:,2]*sg>.0; out.append((dict(g,F=g['F'][ok[g['F']].all(1)]),mt))
            return [sc.inst(sc.mesh(g),mat=mt) for g,mt in out if len(g['F'])]
        s.back=half(-1); s.lid=half(1) if lid else []; s.kids=[]
        if lid: s.lid+= [sc.inst(sc.mesh(xf(geo.lathe([(0,.0),(.996,0),(.996,-.004),(0,-.004)],120,30),Rx(np.pi/2))),mat=q['crust'])]
    def add(s,i,m): s.kids.append([i,m]); return len(s.kids)-1
    def place(s,M,L=None):
        s.M=M; [s.sc.set(i,M) for i in s.G+s.back]; [s.sc.set(i,M@m) for i,m in s.kids]; [s.sc.set(i,M if L is None else L) for i in s.lid]
def rim(a,r=1.,z=.0): return V3(r*np.sin(a),r*np.cos(a),z)
class Rays:
    """seismic rays on the face of a Section, drawn as they travel"""
    def __init__(s,sc,ps,inner=True,reflect=False,col='#bfe8ff',e=2.6,r=.0056,z=.075,n=110,sides=(1,-1)):
        A=[]; T_=[]
        for sd in sides: P,tt=waves.fan(ps,inner,reflect,n,sd); A.append(P); T_.append(tt)
        P=np.concatenate(A); s.T=np.concatenate(T_); s.P=np.concatenate([P,np.full(P.shape[:2]+(1,),z)],-1); s.sc=sc; s.r=r; s.n=n; s.L=Lines(sc,s.P,r,sc.mat(CLAY,'#ffffff',ecol=col,emit=e),6); s.u=np.linspace(0,1,n); s.col=col
    def step(s,M,sec,keep=1.,tail=None,fade=1.):
        """sec: seconds of real travel since the shock"""
        a=s.u[None]*s.T[:,None]; on=clamp((sec-a)/14.); r=s.r*on*keep if tail is None else s.r*on*np.maximum(keep,np.exp(-np.maximum(sec-a,0)/tail)); s.L.step(s.P@M[:3,:3].T+M[:3,3],np.maximum(r*fade,1e-5)); return s
    def front(s,M,sec,r=.011,k=7.,dt=22.,col=None):
        ok=sec<s.T
        if sec<=0 or not ok.any(): return None
        def at(q): u=clamp(q/s.T[ok])*(s.n-1); i=np.minimum(u.astype(int),s.n-2); f=(u-i)[:,None]; P=s.P[ok]; j=np.arange(len(P)); return (P[j,i]*(1-f)+P[j,i+1]*f)+(0,0,.01)
        w=lambda A:A@M[:3,:3].T+M[:3,3]; return particles(w(at(sec)),w(at(max(sec-dt,0))),r,srgb(col or s.col)*k,1.,True)
    def ends(s): return s.P[:,-1],s.T
@shot('h1','@h',0.)
def h1(k):
    """how would anyone know?"""
    sc=k.scene(); I=Iron(sc,14,n=8,rmin=38.,rmax=110.,dust=700,floor=0.); e=I.e; q=np.random.default_rng(3); g=geo.text('?',2.6,.10,.0,wght=700); V,F=g['V'],g['F']; tri=V[F]; ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1); j=q.choice(len(F),900,p=ar/ar.sum()); a,b=q.uniform(0,1,(2,900)); fl=a+b>1; a[fl],b[fl]=1-a[fl],1-b[fl]; W=tri[j,0]+(tri[j,1]-tri[j,0])*a[:,None]+(tri[j,2]-tri[j,0])*b[:,None]; W=W+V3(0,-.9,0); S0=np.c_[q.normal(0,5,900),q.uniform(-14,-5,900),q.normal(0,3,900)]; dl=q.uniform(0,.8,900); ph=q.uniform(0,TAU,900); rr=q.uniform(.012,.030,900); cam=curve((0,(-1.4,.7,4.3)),(k.dur+.4,(-.4,.55,3.6))); C=V3(1.55,.55,-1.2); c0=.15
    def f(t):
        I.step(t,14*t); r=floaty(t*.7,5,.7); w=ez((t-.5)/.9); r['shR']=Rz(lerp(-1.02,-.10,w))@Rx(lerp(-.25,-.95,w)); r['elR']=Rz(lerp(-.35,.75,w))@Rx(lerp(-.5,-2.05,w)); r['shL']=Rz(lerp(1.0,-.10,w))@Rx(lerp(-.2,-.70,w)); r['elL']=Rz(lerp(.35,-1.35,w))@Rx(lerp(-.5,-.75,w)); r['head']=Rx(-.10)@Ry(.42*np.sin(t*.9)*w)@Rz(.16*w+.05*np.sin(t*1.7)); e.pose(T(-.35,-.35,0)@Ry(.12+.05*np.sin(t*.6))@Rx(.10),r,t*.7,wind=.5); p=cam(t)+hand(t,.025); I.air(p,.72,1.)
        def pos(s_): x=ez5((s_-c0-dl*.6)/1.05); o=ez((s_-k.dur+.55)/.6); A=lerp(S0+V3(0,1,0)*(3.2*s_),C+W+.02*np.sin(s_*3+ph)[:,None],x[:,None]); return A+o*(W*1.6+V3(0,2.5,0))
        PP=particles(pos(t),pos(t-.05),rr,lerp(srgb('#ffb040'),srgb('#fff0c0'),ez((t-c0)/1.3))*4.5,1.,True); sc.light(4,'point',pos=C+V3(0,0,.7),col='#ffd890',power=9*ez((t-c0-.6)/.8),rad=.5,shadow=0); sc.look(p,(.30,.42,0),44,ap=2.2,foc=np.linalg.norm(p-V3(0,.4,0))); sc.parts=allparts(I.parts(t,lambda z:14*z),PP)
    return sc,f
def filmcam(sc):
    """an old film camera on a tripod; lens towards +x, optical axis at y=0"""
    m=sc.mat; bk=m(CLAY,'#23262b',scale=7,bump=.10,rough=.55,spec=.5,p=(.1,)); br=m(METAL,'#e8bc68','#a87430',metal=1,rough=.22,spec=1.1,scale=7,bump=.02,flags=REFL); wo=m(WOOD,'#c08a4c','#7a4a22',scale=5,bump=.06,rough=.45,spec=.5); gl=m(CLAY,'#10182a',rough=.05,spec=2.5,flags=REFL); W=withmat; g=[W(geo.box(.46,.36,.24,.02),bk),W(xf(geo.box(.48,.03,.26,.01),T(0,.18,0)),br),W(xf(geo.box(.48,.03,.26,.01),T(0,-.18,0)),br)]
    for x,r,h,mt in ((.28,.095,.14,br),(.37,.080,.10,bk),(.43,.088,.03,br)): g.append(W(xf(geo.cyl(r,h,40,.008),T(x,0,0)@Rz(-np.pi/2)),mt))
    g.append(W(xf(geo.sphere(.072,30),T(.425,0,0)@Sc(.35,1,1)),gl)); re=xf(geo.torus(.17,.022,50,12),Rx(np.pi/2)); sp=[xf(geo.box(.32,.028,.02,.004),Rz(i*np.pi/3)) for i in range(3)]; reel=merge(W(re,br),*[W(x,br) for x in sp],W(xf(geo.cyl(.05,.05,20,.005),Rx(np.pi/2)),bk)); g.append(W(xf(geo.box(.05,.10,.05,.01),T(-.02,-.24,0)),br)); legs=[W(geo.tube([(0,-.26,0),(.42*np.cos(a),-1.55,.42*np.sin(a))],[.026,.018],10),wo) for a in (.4,.4+TAU/3,.4+2*TAU/3)]
    return merge(*g),reel,merge(*legs,W(xf(geo.cyl(.07,.05,24,.01),T(0,-.27,0)),br))
@shot('h1b','h1',2.50)
def h1b(k):
    """no camera, no drill"""
    sc=k.scene(); studio(sc,'#14181f','#3a3a4a',y=-1.62,R=10.,k=.5); m=sc.mat; G=Globe(sc); b,re,lg=filmcam(sc); cb=sc.inst(sc.mesh(b)); rm=sc.mesh(re); rl=[sc.inst(rm) for _ in range(2)]; lgs=sc.inst(sc.mesh(lg)); st=m(METAL,'#c8ccd2','#7a828a',metal=1,rough=.28,spec=1.1,scale=3,bump=.05,flags=REFL); te=m(METAL,'#f0f2f4','#b0b6bc',metal=1,rough=.18,spec=1.4,scale=3,bump=.02,flags=REFL); dr=sc.inst(sc.mesh(tricone(st,te,pipe=14.))); d=Dust(180,4,5,5,a=.4,k=1.); c=k.card('h1',1); hit=c+.52+1.85; fl=c+1.05; q=np.random.default_rng(3); no=[]; mk=m(CLAY,'#e8402c',scale=8,bump=.03,rough=.5,ecol='#ff4a30',emit=.35)
    xm=sc.mesh(merge(xf(geo.box(.46,.085,.03,.01),Rz(.78)),xf(geo.box(.46,.085,.03,.01),Rz(-.78)))); X=[sc.inst(xm,mat=mk) for _ in range(2)]; cam=curve((0,(-1.6,.55,4.9)),(hit-1.0,(-.5,.75,4.6)),(k.dur+.4,(.6,1.25,4.5))); at=curve((0,(-.75,.0,0)),(hit-1.0,(-.45,.25,0)),(k.dur+.4,(-.30,.52,0)))
    def f(t):
        jt=.012*np.exp(-max(0,t-hit)*3)*np.sin((t-hit)*60)*(t>hit); G.place(T(0,jt,0)@Ry(.25*t-1.0)@Rx(.1)); P=T(-2.02+.5*(1-eout((t+.3)/.9)),.02,.55)@Ry(.27); sc.set(cb,P); sc.set(lgs,P); [sc.set(i,P@T(-.13+.30*j,.36,0)@Rz(-t*(5+j)*(t<fl+.9))) for j,i in enumerate(rl)]; y=1.012+max(0,1.7*(1-ein((t-hit+.9)/.9,2))) if t<hit else 1.012+.05*np.exp(-(t-hit)*4)*abs(np.sin((t-hit)*22)); sc.set(dr,T(.02,y,.30)@Rx(.28)@Ry(-t*9*(1-ez((t-hit-.2)/.7)))@Sc(.17)); flash=np.exp(-max(0,t-fl)*9)*(t>fl)
        for i,t0,pos in ((X[0],fl+.55,V3(-1.93,.05,1.0)),(X[1],hit+.45,V3(.42,1.55,.62))): x=back((t-t0)/.28,2.2) if t>t0 else 0; face(sc,i,pos,cam(t),max(1e-4,x)); sc.show(i,t>t0)
        p=cam(t)+hand(t,.012)+shake(t,hit,.03,.5); sc.light(0,'point',pos=(-3.4,4.2,4.4),col='#ffe8cc',power=95,rad=.5); sc.light(1,'point',pos=(3.6,2.6,-3.4),col='#6aa0ff',power=75,rad=.6); sc.light(2,'point',pos=(-1.45,.1,.62),col='#ffffff',power=60*flash,rad=.2); sc.amb('#5a5a68',.20); sc.grade(expo=1+.8*flash); sc.look(p,at(t),38,ap=3.5,foc=np.linalg.norm(p-V3(-.3,.3,.8))); dn=q0=None
        if t>hit: x=t-hit; n=70; an=ph_=np.random.default_rng(4).uniform(0,TAU,n); u=np.random.default_rng(5).uniform(.3,1,(n,2)); g_=lambda z:V3(.02,1.02,.30)+np.c_[np.cos(an)*u[:,0]*.7*z,1.2*u[:,1]*z-2.2*z*z,np.sin(an)*u[:,0]*.7*z]; dn=particles(g_(x),g_(max(0,x-.04)),.012*u[:,0]*max(0,1-x/1.),srgb('#e8d8b0')*.8,.9) if x<1 else None
        sc.parts=allparts(d.parts(t),dn)
    return sc,f
@shot('h2','h2',-.45)
def h2(k):
    """the needle starts to shake"""
    sc=k.scene(); studio(sc,'#12100e','#3a2e24',y=-8,R=18,floor=False); m=sc.mat; pbr_table(sc,-.10,('#5a3a26','#2c180c')); R=.62; W_=1.9; pa=m(CLAY,'#f6f0de',scale=5,bump=.03,rough=.85,sss=.1,p=(.04,)); br=m(METAL,'#e8bc68','#a87430',metal=1,rough=.22,spec=1.1,scale=6,bump=.02,flags=REFL); ink=m(CLAY,'#1a2030',rough=.6); C=T(0,.92,0); DR=C@Rz(np.pi/2); sc.inst(sc.mesh(geo.cyl(R,W_,120,.01)),DR,mat=pa); gr=m(CLAY,'#d8b8a0',rough=.8); gm=sc.mesh(merge(*[xf(geo.torus(R+.001,.0014,120,5),T(0,y,0)) for y in np.arange(-.9,.91,.1)],*[xf(geo.box(.002,W_-.02,.002),Ry(a)@T(R+.0005,0,0)) for a in np.linspace(0,TAU,36,endpoint=False)])); gi=sc.inst(gm,mat=gr); caps=[sc.inst(sc.mesh(merge(geo.cyl(R+.03,.05,90,.012),geo.cyl(.05,.5,24,.0))),C@T(sx*(W_/2+.03),0,0)@Rz(np.pi/2),mat=br) for sx in (-1,1)]; [sc.inst(sc.mesh(merge(geo.box(.08,1.1,.30,.02),xf(geo.box(.16,.08,.7,.02),T(0,-.50,0)))),T(sx*(W_/2+.20),.48,0),mat=br) for sx in (-1,1)]
    n=3400; w=.42; dt=.0112; q=np.random.default_rng(2); PA=.62; X0=.42; t0=.36; gT=m(CLAY,'#16203a',rough=.5,spec=.4); i_=np.arange(n-1); F=np.r_[np.c_[i_,i_+1,i_+n],np.c_[i_+1,i_+n+1,i_+n]]; tr=sc.mesh(dict(V=q.normal(size=(2*n,3)),F=np.r_[F,F[:,::-1]],N=np.ones((2*n,3))),True); ti=sc.inst(tr,mat=gT)
    def amp(s): x=np.maximum(s-t0,0); return .006*np.sin(s*9.1)*np.sin(s*3.7+1)+.004*np.sin(s*23)+(x>0)*(.20*(1-np.exp(-x*5))*np.exp(-x*.55)*(np.sin(x*TAU*4.3)*.75+np.sin(x*TAU*6.9+1)*.35))
    arm=m(METAL,'#d8dce0','#9aa2a8',metal=1,rough=.25,spec=1.1,scale=6,flags=REFL); AR=sc.inst(sc.mesh(merge(geo.tube([(0,0,0),(0,.02,.55)],[.012,.018],10),geo.lathe([(0,.0),(.010,.03),(.012,.06),(0,.06)],14,40))),mat=arm); piv=V3(X0,.92+R*np.sin(PA)+.42,R*np.cos(PA)+.62); post=sc.inst(sc.mesh(geo.cyl(.03,1.8,20,.005)),T(piv[0],piv[1]-.92,piv[2]+.02),mat=br); sc.show(post,False); d=Dust(140,3,4,5,a=.4,k=1.)
    def f(t):
        s=t-np.arange(n)*dt; ph=PA+w*(t-s); tu=np.floor((ph-PA)/TAU); x=X0+amp(s)-.13*(ph-PA)/TAU; r=R+.0035; c=np.c_[x,r*np.sin(ph)+.92,r*np.cos(ph)]; wd=np.gradient(np.c_[x,r*ph],axis=0); wd/=np.linalg.norm(wd,axis=1,keepdims=True)+1e-9; off=np.c_[-wd[:,1],wd[:,0]*np.cos(ph),-wd[:,0]*np.sin(ph)]*.0045; N=np.c_[0*x,np.sin(ph),np.cos(ph)]; sc.update(tr,np.r_[c-off,c+off],np.r_[N,N]); sc.set(gi,C@Rz(np.pi/2)@Ry(w*t)); tip=V3(X0+amp(np.array([t]))[0],.92+(R+.006)*np.sin(PA),(R+.006)*np.cos(PA)); sc.set(AR,T(*tip)@Ry(-np.arctan2(tip[0]-X0,.6))@Rx(-.62)); q_=ez((t-t0)/.1); p=curve((0,(1.15,1.75,2.05)),(k.dur+.4,(.72,1.62,1.55)))(t)+hand(t,.008)+.020*q_*np.exp(-max(0,t-t0)*.5)*np.array([np.sin(t*71),np.sin(t*83+1),np.sin(t*61+2)]); sc.light(0,'point',pos=(-2.6,3.6,2.4),col='#ffe2b8',power=50,rad=.4); sc.light(1,'point',pos=(2.6,2.4,-2.4),col='#7aa8ff',power=36,rad=.5); sc.amb('#5a5048',.20); sc.look(p,(.30,1.28,.36),36,ap=4,foc=np.linalg.norm(p-tip)); sc.parts=d.parts(t)
    return sc,f
PS_M=[7.95*x for x in (10.,14.,20.,28.,37.,45.,52.,60.,69.)]
def raylist(inner=True):
    """a fan of rays that leaves the source evenly"""
    a=np.radians(np.r_[2.2,5.5,8.8,12.,15.2,18.4,21.6,24.5,27.4,30.6,34.5,39.,44.,50.,57.,65.]); return waves.PMAX*np.sin(a)
@shot('h3','h3',-.45)
def h3(k):
    """the planet rings; the waves go down, bend, and come up on the far side"""
    sc=k.scene(); studio(sc,'#070a14','#1c2a44',R=12.,floor=False,k=.6,y=-9); m=sc.mat; RT=Ry(-1.2)@Rz(.6); S=Section(sc,True,True,rot=RT); c1=k.card('h3',1)-.15; c2=k.card('h3',2)-.10; hit=.45; ty=S; Q=Rays(sc,raylist(),True,col='#cfeaff',e=2.4); rg=[sc.inst(sc.mesh(geo.torus(1.,.0032,160,6)),mat=m(CLAY,'#ffe6b0',ecol='#ffd48a',emit=2.2)) for _ in range(4)]; stn=[]; hm=sc.mesh(house(1,roof='#c8452f')); hm2=sc.mesh(house(2,'#e8d8b8','#3a6a9a')); vm=m(CLAY,'#ffffff',scale=9,bump=.03,rough=.6,p=(.06,),flags=VCOL)
    for i,a in enumerate((150,164,180,196,210)): stn.append((sc.inst((hm,hm2)[i%2],mat=vm),np.radians(a)))
    PE,TE=Q.ends(); spd=1212./(c2-c1+.55); d=Dust(160,4,5,5,a=.35,k=1.); cr=sc.inst(sc.mesh(xf(geo.lathe([(.0,.02),(.05,.012),(.10,-.004)],30,60),T(0,1.,0))),mat=m(CLAY,'#ffb060',ecol='#ff8a30',emit=3.)); cam=curve((0,(1.3,1.35,4.6)),(c1,(.35,.55,4.7)),(c2,(-.15,.05,4.35)),(k.dur+.4,(-.5,-.55,3.9))); at=curve((0,(0,.10,0)),(c1,(0,.0,0)),(c2,(0,-.10,0)),(k.dur+.4,(0,-.30,0)))
    def f(t):
        x=max(0,t-hit); a=.050*np.exp(-x*.42)*np.cos(x*TAU*1.35)*(t>hit)*(1-ez((t-c1+.6)/.7)); M=Sc(1+a,1-2*a,1+a); o=ez5((t-c1+.55)/1.25); L=T(-3.6*o,.5*o,2.6*o*(1-.3*o))@Ry(-1.5*o)@M; S.place(M,L); [sc.show(i,o<.995) for i in S.lid]
        for j,i in enumerate(rg): u=((x*.72-j*.25)%1.); on=t>hit+.35*j and t<c1; face(sc,i,(0,0,0),cam(t),1.); sc.set(i,np.r_[sc.I['m'][i].reshape(3,4),[[0,0,0,1]]]@Rx(np.pi/2)@Sc(1.03+1.0*eout(u,2))); sc.I['emit'][i]=(1-u)**1.5*np.exp(-x*.30); sc.show(i,on)
        fl=np.exp(-x*3.5)*(t>hit); sc.set(cr,M@Sc(1)); sc.show(cr,t<c1 and t>hit); sc.I['emit'][cr]=fl
        sec=(t-c1)*spd; Q.step(M,sec,keep=.42,tail=150.); PP=[d.parts(t),Q.front(M,sec),Q.front(M,sec-60,.006,3.)]
        for i,a_ in stn:
            dd=min(a_,TAU-a_); arr=1212.-90*abs(np.degrees(dd)-180)/30; y=max(0,sec-arr)/spd; h=.055*abs(np.sin(y*11))*np.exp(-y*2.2) if y>0 else 0; sc.set(i,M@T(*rim(a_,1.0+h,-.06))@Rz(-a_)@Sc(.15,.15*(1+.2*np.sin(y*24)*np.exp(-y*3)*(y>0)),.15))
            if 0<y<.7: n=26; r_=np.random.default_rng(int(np.degrees(a_))); v=np.c_[r_.normal(0,.35,n),r_.uniform(.3,1.,n),r_.normal(0,.35,n)]; g_=lambda z:(np.c_[v[:,0]*z,v[:,1]*z*.55-.9*z*z,v[:,2]*z])@Rz(-a_)[:3,:3].T+rim(a_,1.0,-.03); PP.append(particles(g_(y),g_(max(0,y-.04)),.008,srgb('#cfeaff')*3*(1-y/.7),.9,True))
        p=cam(t)+hand(t,.012)+shake(t,hit,.05,.9); sc.light(0,'point',pos=(-3.2,4.,4.6),col='#ffe8cc',power=lerp(105,34,ez((t-c1)/.9)),rad=.5); sc.light(1,'point',pos=(3.4,1.6,-3.4),col='#5a90ff',power=90,rad=.6); sc.light(2,'point',pos=(0,1.45,.4),col='#ffa040',power=14*fl,rad=.15,shadow=0); sc.amb('#5a6078',.20); sc.look(p,at(t),36,ap=2.6,foc=np.linalg.norm(p-V3(0,0,.1 if t>c1 else .9))); sc.parts=allparts(*PP)
    return sc,f
@shot('h5','h5',-.60)
def h5(k):
    """liquid to the middle; the shadow it should cast; the sparks inside the shadow"""
    sc=k.scene(); studio(sc,'#060810','#182440',R=12.,floor=False,k=.55,y=-9); m=sc.mat; RT=Ry(-2.4)@Rz(1.0); S=Section(sc,False,False,rot=RT); pg=waves.CMB/waves.vp(waves.CMB+1e-3); c1=k.card('h5',1)-.10; c2=k.card('h5',2)-.05; Q=Rays(sc,raylist(False),False,col='#bfe4ff',e=2.2)
    hh=np.array([waves.ray(p,False)[0][-1] for p in pg*np.linspace(.55,.95,60)]); pc=pg*np.linspace(.55,.95,60)[hh.argmin()]; tha,ra,_=waves.ray(pg*1.0004,False); thb,rb,_=waves.ray(pc,False); ia=len(tha)//2; jb=np.flatnonzero(rb<waves.CMB)[-1]+1; arc=lambda a,b,r,n:np.c_[r*np.sin(np.linspace(a,b,n)),r*np.cos(np.linspace(a,b,n))]
    A=np.c_[ra[ia:]*np.sin(tha[ia:]),ra[ia:]*np.cos(tha[ia:])][::12]/waves.R; B_=np.c_[rb[jb:]*np.sin(thb[jb:]),rb[jb:]*np.cos(thb[jb:])][::-12]/waves.R; poly=np.r_[A,arc(tha[-1],thb[-1],1.,40),B_,arc(thb[jb],tha[ia],waves.CMB/waves.R,30)]; k_=[0]
    for i in range(1,len(poly)):
        if np.linalg.norm(poly[i]-poly[k_[-1]])>.004: k_.append(i)
    poly=poly[k_][:-1]; poly=poly if geo.area2(poly)>0 else poly[::-1]; mir=(poly*[-1,1])[::-1]; dk=m(CLAY,'#0a1236',scale=14,bump=.06,rough=.7,spec=.2,p=(.10,),ecol='#2a3a9a',emit=.10); SH=[sc.inst(sc.mesh(geo.extrude([c_],.012,.0)),mat=dk) for c_ in (poly,mir)]
    aa=np.linspace(tha[-1]+.03,thb[-1]-.03,40); band=[sc.inst(sc.mesh(geo.tube(np.c_[sg*1.035*np.sin(aa),1.035*np.cos(aa),0*aa+.03],.013,10)),mat=m(CLAY,'#5a6ae0',ecol='#5a70ff',emit=1.0)) for sg in (1,-1)]; lb=[label(sc,'SHADOW',.11,'#c4ccff',emit=.9,wght=600,track=.10,align=al)[0] for al in 'lr']
    pi_=waves.ICB/waves.vp(waves.ICB+1e-3); al=np.array([.90,.945,.975,.99]); RF=Rays(sc,pi_*al,True,True,col='#ffd060',e=3.2,r=.005,z=.082); PE,TE=RF.ends(); q=np.random.default_rng(6); spots=[(i,.05+.16*j) for j,i in enumerate((1,5,2,6,0,4,3,7))]; stn=[]; ST=stars(500,3,k=.5); sp=1212./2.6; d=Dust(140,4,5,5,a=.35,k=1.); cam=curve((0,(.9,.75,4.5)),(c1,(.15,.30,4.45)),(c2,(.0,-.10,4.2)),(k.dur+.4,(.55,-.42,3.1))); at=curve((0,(0,.05,0)),(c1,(0,.0,0)),(c2,(0,-.10,0)),(k.dur+.4,(.40,-.42,0)))
    def f(t):
        M=np.eye(4); S.place(M); cyc=[.35,2.6]; sec=(t-.35)*sp if t<c1-.2 else (t-c1+.2)*sp; Q.step(M,sec,keep=.34,tail=130.); g=ez((t-c1-1.25)/.9); [sc.set(i,T(0,0,.036+.0*j-.03*(1-g))) for j,i in enumerate(SH)]; [sc.show(i,g>.02) for i in SH]; b=ez((t-c1-1.7)/.6); [sc.show(i,b>.01) for i in band]
        for i in band: sc.I['emit'][i]=b*(1+.15*np.sin(t*3))
        for i,sg in zip(lb,(1,-1)): am=(tha[-1]+thb[-1])/2; sc.set(i,T(sg*1.13*np.sin(am),1.13*np.cos(am)-.03,.05)@Sc(max(1e-4,back((t-c1-1.95)/.35,1.4)))); sc.show(i,t>c1+1.95)
        PP=[d.parts(t),Q.front(M,sec),starparts(ST,(0,0,4))]; tt=(t-c2-.12); RF.step(M,RF.T.max()*2 if tt>0 else -1,keep=.0 if tt<=0 else .0,tail=None)
        for i,dl in spots:
            x=tt-dl
            if x>0: e_=PE[i]; n=PE[i]/np.linalg.norm(PE[i]*[1,1,0]); PP+= [particles(np.array([e_+V3(0,0,.03)]),None,[.05+.02*np.sin(t*9+i)],srgb('#ffb840')*1.6*(np.exp(-x*1.3)+.45),1.,2),particles(np.array([e_+V3(0,0,.04)]),None,[.016],srgb('#fff0c0')*9,1.,True)]
        p=cam(t)+hand(t,.010); sc.light(0,'point',pos=(-3.2,4.,4.6),col='#ffe8cc',power=36,rad=.5); sc.light(1,'point',pos=(3.4,1.6,-3.4),col='#5a90ff',power=90,rad=.6); sc.amb('#5a6078',.20); sc.look(p,at(t),36,ap=2.4,foc=np.linalg.norm(p-V3(0,0,.1))); sc.parts=allparts(*PP)
    return sc,f
# ---------- the seismologist ----------
def seated(sc,M,coat='#3d6c86',skin='#e6b48c',hair='#4a2e20',glasses=True,res=.0125):
    """a woman sitting at a table, facing +z; seat at y=.48, table top at y=.78. returns .step(t, look, nod, write)"""
    q=np.arange; b=lambda a:np.array(a,float)
    def bodyf(P):
        d=geo.smin(geo.sd_cap(P,b((0,.56,0)),b((0,.80,.0)),.165,.125),geo.sd_cap(P,b((0,.80,0)),b((0,1.02,.01)),.125,.135),.06); d=geo.smin(d,geo.sd_cap(P,b((-.145,1.055,0)),b((.145,1.055,0)),.072),.07); d=geo.smin(d,geo.sd_cap(P,b((0,.54,.02)),b((0,.50,.40)),.185,.150),.08); return geo.smin(d,geo.sd_cap(P,b((0,.48,.42)),b((0,.16,.46)),.150,.175),.06)
    def armf(sx,E,H): return lambda P:geo.smin(geo.sd_cap(P,b((sx*.185,1.045,.0)),b(E),.062,.050),geo.sd_cap(P,b(E),b(H),.050,.036),.03)
    B=merge(color(march(bodyf,(-.36,.0,-.24),(.36,1.20,.68),res),srgb(coat)),color(xf(geo.lathe([(0,.12),(.050,.12),(.053,.0),(.060,-.02),(0,-.02)],24,40),T(0,1.09,.0)),srgb(skin)),color(xf(geo.lathe([(.058,.078),(.066,.080),(.122,.006),(.118,-.012),(.056,.060)],40,30),T(0,1.082,.004)@Rx(.05)),srgb('#f4efe2')))
    A=[]
    for sx,E,H in ((1,(.27,.84,.20),(.13,.835,.46)),(-1,(-.27,.84,.20),(-.10,.840,.47))): A.append(merge(color(march(armf(sx,E,H),(-.40,.72,-.14),(.40,1.16,.56),res),srgb(coat)),color(xf(geo.sphere(.042,20),T(*H)@T(0,.0,.035)@Sc(.9,.72,1.25)),srgb(skin)),color(xf(geo.torus(.038,.011,20,8),T(H[0],H[1],H[2]+.005)@Rx(np.pi/2)),srgb('#f4efe2'))))
    hd=[color(xf(geo.sphere(.122,40,1.12),T(0,1.315,.01)),srgb(skin)),color(march(lambda P:geo.smin(np.maximum(geo.sd_ell(P,(0,1.328,-.006),(.138,.150,.140)),-geo.smin(geo.sd_ell(P,(0,1.278,.13),(.108,.118,.115)),geo.sd_box(P,(0,1.14,.02),(.3,.07,.3)),.02)),geo.sd_ell(P,(0,1.375,-.150),(.070,.062,.058)),.018)+.004*np.sin(P[...,0]*70+P[...,1]*30),(-.17,1.12,-.24),(.17,1.50,.17),.009),srgb(hair)),color(xf(geo.sphere(.018,14),T(0,1.292,.135)),srgb(skin)*.96)]
    for sx in (-1,1):
        hd.append(color(xf(geo.sphere(.0135,14,1.25),T(sx*.043,1.318,.121)),(.02,.015,.01)))
        if glasses: hd.append(color(xf(geo.torus(.031,.0042,24,8),T(sx*.043,1.317,.130)@Rx(np.pi/2)),srgb('#c89a4a')))
    if glasses: hd.append(color(xf(geo.box(.028,.005,.005),T(0,1.320,.134)),srgb('#c89a4a')))
    vm=sc.mat(CLAY,'#ffffff',scale=14,bump=.05,rough=.75,spec=.2,sss=.12,p=(.06,),flags=VCOL); I=[sc.inst(sc.mesh(B),mat=vm),sc.inst(sc.mesh(merge(*hd)),mat=vm),sc.inst(sc.mesh(A[0]),mat=vm),sc.inst(sc.mesh(A[1]),mat=vm)]; pn=T(0,1.10,0)
    class S_: pass
    s=S_(); s.I=I; s.hand=V3(-.10,.840,.505)
    def step(t,look=0.,nod=.32,write=0.,M=M):
        br=.004*np.sin(t*1.6); sc.set(I[0],M@T(0,br*.5,0)); sc.set(I[1],M@T(0,br,.012)@pn@Ry(look)@Rx(nod+.02*np.sin(t*.9))@np.linalg.inv(pn)); sc.set(I[2],M@T(0,br*.3,0)); w=write*np.array([.012*np.sin(t*13)+.02*np.sin(t*1.1),.002*np.sin(t*19),.006*np.cos(t*15)]); sc.set(I[3],M@T(*w)); s.w=(M@np.r_[s.hand+w,1])[:3]
    s.step=step; return s
def handwriting(lines,w=640,h=400,seed=0,col='#26324a'):
    """an index card written by hand"""
    q=np.random.default_rng(seed); im=Image.new('RGB',(w,h),'#f7efdc'); d=ImageDraw.Draw(im); d.line([(0,74),(w,74)],fill='#d88a7a',width=3); [d.line([(0,y),(w,y)],fill='#b8c8d8',width=2) for y in range(128,h,54)]; F=font('Caveat.ttf',64); F.set_variation_by_axes([600])
    for i,l in enumerate(lines): d.text((26+q.integers(-4,5),(4 if i==0 else 66+54*(i-1))+q.integers(-2,3)),l,font=F,fill=col)
    return im
CARDS=[['Murchison, N.Z.  1929','June 16   22 h 47 m','P′   19 m 07 s','?   18 m 44 s'],['Oaxaca, Mexico  1928','Feb 10   04 h 38 m','P   12 m 41 s','PP  16 m 02 s'],['Kamchatka  1923','Feb 3    16 h 01 m','P   11 m 10 s','S   20 m 25 s'],['Peru  1928','May 14   22 h 14 m','P   13 m 52 s','?   18 m 20 s'],['Fiji  1932','May 26   16 h 09 m','P′   19 m 01 s','?   18 m 31 s'],['Celebes  1931','P   13 m 08 s','SKS  23 m 10 s','i   18 m 36 s']]
def cardmesh(sc,seed=0,n=6):
    """picture cards: (mesh, materials)"""
    me=sc.mesh(quad(1.,.625)); bk=sc.mesh(xf(geo.box(1.,.625,.012,.002),T(0,0,-.0066))); mt=[sc.mat(IMAGE,'#ffffff',tex=imtex(sc,handwriting(CARDS[(i+seed)%len(CARDS)],seed=i)),scale=7,bump=.03,rough=.85,spec=.1,p=(.04,)) for i in range(n)]; pm=sc.mat(CLAY,'#f0e6d0',scale=7,bump=.04,rough=.9,p=(.05,)); return me,bk,mt,pm
def oatlabel(c1,c2,seed=0):
    im=Image.new('RGB',(480,640),'#f6ead0'); d=ImageDraw.Draw(im); d.rectangle([0,0,480,150],fill=c1); d.rectangle([0,560,480,640],fill=c1); d.rectangle([0,150,480,162],fill=c2); d.rectangle([0,548,480,560],fill=c2); F=font('OldStandardB.ttf',66); w=d.textlength('HAVREGRYN',font=F); F=font('OldStandardB.ttf',int(66*420/w)); w=d.textlength('HAVREGRYN',font=F); d.text(((480-w)/2,38),'HAVREGRYN',font=F,fill='#fbf2dc'); F2=font('OldStandard.ttf',40); s='OATMEAL · 1 kg'; w=d.textlength(s,font=F2); d.text(((480-w)/2,572),s,font=F2,fill='#fbf2dc'); d.ellipse([96,196,384,520],fill=c2,outline=c1,width=8); q=np.random.default_rng(seed)
    for j in range(-3,4):
        a=j*.17; x0,y0=240,508
        for i in range(60): u=i/60; x=x0+np.sin(a)*u*250*(1+.35*u); y=y0-np.cos(a)*u*268; d.ellipse([x-2.5,y-2.5,x+2.5,y+2.5],fill='#8a6420')
        for i in range(9):
            u=.52+.052*i; x=x0+np.sin(a)*u*250*(1+.35*u); y=y0-np.cos(a)*u*268
            for sg in (-1,1): b=a+sg*.55; dx,dy=np.sin(b),-np.cos(b); P=[(x+dx*18*t_+dy*6*np.sin(np.pi*t_)*sg2,y+dy*18*t_-dx*6*np.sin(np.pi*t_)*sg2) for sg2,tt in ((1,np.linspace(0,1,8)),(-1,np.linspace(1,0,8))) for t_ in tt]; d.polygon(P,fill='#c8962c' if (i+j)%2 else '#dcae48')
    return im
OATC=(('#b8321e','#f0c860'),('#1f5a8a','#f2d27a'),('#2f7048','#f0cc70'),('#c8781c','#fbe6a8'))
class Oats:
    """cardboard oatmeal boxes. size: w .19, h .255, d .09 (metres)"""
    def __init__(s,sc,n=4):
        w,h,d=.19,.255,.09; s.sc=sc; m=sc.mat; s.front=sc.mesh(xf(quad(w,h),T(0,h/2,d/2+.0008))); s.back=sc.mesh(xf(quad(w,h),T(0,h/2,-d/2-.0008)@Ry(np.pi))); s.closed=sc.mesh(xf(geo.box(w,h,d,.003),T(0,h/2,0))); th=.004; s.open=sc.mesh(merge(xf(geo.box(w,h,th),T(0,h/2,d/2-th/2)),xf(geo.box(w,h,th),T(0,h/2,-d/2+th/2)),xf(geo.box(th,h,d-2*th),T(w/2-th/2,h/2,0)),xf(geo.box(th,h,d-2*th),T(-w/2+th/2,h/2,0)),xf(geo.box(w-2*th,th,d-2*th),T(0,th/2,0)))); q=np.random.default_rng(4); s.files=sc.mesh(merge(*[color(xf(geo.box(.166,.13+q.uniform(-.012,.012),.0016),T(q.uniform(-.004,.004),h-.028+q.uniform(-.006,.010),z)@Rx(q.uniform(-.10,.10))),srgb('#f3e9d2')*q.uniform(.86,1.03)) for z in np.linspace(-d/2+.010,d/2-.010,17)])); s.flap=sc.mesh(xf(geo.box(w-.004,.0025,d-.006),T(0,0,(d-.006)/2))); s.lab=[m(IMAGE,'#ffffff',tex=imtex(sc,oatlabel(*OATC[i],i)),scale=16,bump=.02,rough=.6,spec=.25,p=(.03,)) for i in range(n)]; s.side=[m(CLAY,OATC[i][0],scale=16,bump=.04,rough=.7,spec=.2,p=(.06,)) for i in range(n)]; s.pap=m(CLAY,'#ffffff',scale=20,bump=.02,rough=.9,p=(.04,),flags=VCOL); s.kraft=m(CLAY,'#c8a878',scale=16,bump=.05,rough=.85,p=(.08,))
    def box(s,c=0,open=True):
        """instances of one box; place them with at()"""
        sc=s.sc; b=[sc.inst(s.open if open else s.closed,mat=s.side[c]),sc.inst(s.front,mat=s.lab[c]),sc.inst(s.back,mat=s.lab[c])]
        if open: b.append(sc.inst(s.files,mat=s.pap))
        return b
    def at(s,b,M): [s.sc.set(i,M) for i in b]
@shot('h4','h4',-.45)
def h4(k):
    """New Zealand shakes; the camera follows the wave to the other side of the world"""
    sc=k.scene(); studio(sc,'#070a14','#1c2a44',R=12.,floor=False,k=.6,y=-9); m=sc.mat; G=Globe(sc); NZ=(-41.8,172.3); CP=(55.7,12.5); hot=m(CLAY,'#ffb060',ecol='#ff7a28',emit=3.); w=rings(sc,m(CLAY,'#ffc890',scale=30,rough=.3,p=(.05,),ecol='#ff8a40',emit=1.6),4); M=onglobe(*NZ); dot=sc.inst(sc.mesh(geo.sphere(.016,20)),T(*ll(*NZ,1.016)),mat=hot); hs=sc.mesh(house(3,'#d86a4a','#3a4a5a')); H2=sc.mesh(house(1,'#f0d890','#a8402a')); vm=m(CLAY,'#ffffff',scale=9,bump=.03,rough=.6,p=(.06,),flags=VCOL); C1=[sc.inst((hs,H2)[j%2],mat=vm) for j in range(5)]; offs=[(0,0),(.055,.02),(-.05,.03),(.02,-.05),(-.035,-.045)]; MC=onglobe(*CP,.012); lbl,_=label(sc,'1929',.15,'#ffe6b8',emit=1.2,wght=700); lb2=card(sc,'COPENHAGEN',.052,w=.42,h=.088); cmt=sc.I['mat'][lb2[0]]; sc.mats[cmt]['ecol']=srgb('#fff0d0'); sc.mats[cmt]['emit']=.42; wn=sc.inst(sc.mesh(geo.sphere(.010,14)),mat=m(CLAY,'#fff0c0',ecol='#ffd070',emit=6.)); hit=k.line('h4')+1.5; c1=k.card('h4',1)-.95; d=Dust(160,4,5,5,a=.35,k=1.); a0=np.array(gcam(-26,150,2.35)); a1=np.array(gcam(-34,168,2.05)); b0=np.array(gcam(47,24,1.72))
    def slerp(p,q,u): P=p/np.linalg.norm(p); Q_=q/np.linalg.norm(q); o=np.arccos(np.clip(P@Q_,-1,1)); return (np.sin((1-u)*o)*P+np.sin(u*o)*Q_)/np.sin(o)
    via=np.array(gcam(18,95,1.))
    def f(t):
        x=max(0,t-hit); jt=.010*np.exp(-x*1.5)*(t>hit)*np.array([np.sin(t*70),np.sin(t*83),np.sin(t*61)]); G.place(T(*jt)); rings_at(sc,w,T(*jt)@M,t,hit,.42,.42,1.8); sc.I['emit'][dot]=1.+2*np.exp(-x*2)*(t>hit); sc.show(dot,t>hit-.4)
        u=ez5((t-c1+.75)/1.85); P=slerp(a0,a1,ez(t/2.6)) if u<=0 else (slerp(slerp(a1,via,u),slerp(via,b0,u),u)); r=lerp(lerp(2.45,2.10,ez(t/3.)),1.62,u)+.95*np.sin(np.pi*u); p=P*r+hand(t,.008)+jt*.6
        face(sc,lbl,ll(-26.,176.,1.07),p,max(1e-4,back((t-.3)/.4,1.4))); sc.show(lbl,t<c1+.4)
        for j,(i,(ox,oz)) in enumerate(zip(C1,offs)): sc.set(i,MC@T(ox,.0,oz)@Ry(j*1.3)@Sc(.055*max(1e-3,back((t-c1-.60-.08*j)/.35,1.5))))
        sc.set(wn,MC@T(0,.05,.02)); sc.show(wn,t>c1+1.0); K2=back((t-c1-.95)/.3,1.3); face(sc,lb2[0],ll(61.6,12.5,1.055),p,1.); QM=np.r_[sc.I['m'][lb2[0]].reshape(3,4),[[0,0,0,1]]]@Sc(max(1e-4,.92*K2)); sc.set(lb2[0],QM); sc.set(lb2[1],QM@T(0,-.052*.36,.016)); [sc.show(i,t>c1+.95) for i in lb2]; follow(sc,p,(0,0,0),44,36); sc.light(4,'point',pos=ll(*NZ,1.16),col='#ff8a40',power=2.4*np.exp(-x*1.1)*(t>hit),rad=.05,shadow=0); at_=lerp(ll(-36,166,.72),ll(56,14,.98),u); sc.look(p,at_,lerp(40,36,u),ap=3.4,foc=np.linalg.norm(p-lerp(ll(*NZ),ll(*CP),u))); sc.parts=d.parts(t)
    return sc,f
class Desk:
    """a lamp-lit desk at night with a long seismogram on it"""
    def __init__(s,sc,seis=True,lamp=(.56,1.02),shade=True):
        m=sc.mat; s.sc=sc; studio(sc,'#0b0c12','#1e2436',y=-1.0,R=9.,floor=False,k=.5); wd=m(WOOD,'#6a4024','#341c0e',scale=1.7,bump=.10,rough=.42,spec=.45); sc.inst(sc.mesh(geo.box(2.3,.05,1.15,.012)),T(0,.755,.72),mat=wd); pa=m(CLAY,'#f3ead2',scale=6,bump=.05,rough=.9,sss=.1,p=(.05,)); g=geo.surf(lambda u,v:((u-.5)*1.72,.7835+.012*np.maximum(0,np.abs(u-.5)*2-.75)**1.5*8+.002*np.sin(u*9),.40+(v)*.46),90,14); g['N']=np.where(g['N'][:,1:2]<0,-g['N'],g['N']); f_=geo.fn(g['V'],g['F']); g['F']=np.where((f_[:,1]<0)[:,None],g['F'][:,::-1],g['F']); ps_=sc.inst(sc.mesh(g),mat=pa); ink=m(CLAY,'#1b2440',rough=.6); q=np.random.default_rng(3); L=[]; xs=np.linspace(-.80,.80,1700)
        s.XM=.215; s.ZM=.600
        def amp(x,j):
            a=.0024*np.sin(x*140+j)*np.sin(x*37+j*2)+.0016*np.sin(x*260+j*3)
            if j==2: a=a+.030*np.exp(-np.maximum(x-.44,0)/.16)*(x>.44)*(1-np.exp(-(np.maximum(x-.44,0))/.02))*(np.sin(x*330)*.7+np.sin(x*219)*.5)+.0115*np.exp(-((x-s.XM)/.030)**2)*np.sin((x-s.XM)*300)
            if j in (0,4): a=a+.006*np.exp(-((x+.3-.1*j)/.12)**2)*np.sin(x*200)
            return a
        for j in range(5): z=.44+.080*j; L.append(geo.tube(np.c_[xs,0*xs+.7862,z+amp(xs,j)],.00125,5,False))
        tr_=sc.inst(sc.mesh(merge(*L)),mat=ink); [sc.show(i,seis) for i in (ps_,tr_)]; br=m(METAL,'#e8bc68','#a87430',metal=1,rough=.2,spec=1.2,scale=7,bump=.02,flags=REFL); gr=m(CLAY,'#1f6a4a',scale=9,bump=.02,rough=.15,spec=1.2,sss=.5,p=(.04,),ecol='#2fa870',emit=.42); s.LP=V3(lamp[0],.78,lamp[1]); s.lamp=[sc.inst(sc.mesh(merge(geo.lathe([(0,.05),(.05,.05),(.10,.025),(.115,.008),(.115,0),(0,0)],50,40),geo.tube(spline([(0,.03,0),(.01,.22,0),(-.01,.36,-.02),(-.05,.42,-.10)],24),.010,10))),T(*s.LP),mat=br),sc.inst(sc.mesh(xf(geo.surf(lambda u,v:((u-.5)*.34,.075*np.cos((v-.5)*np.pi*.94),.085*np.sin((v-.5)*np.pi*.94)),30,24),T(-.05,.385,-.10))),T(*s.LP),mat=gr)]; bu=sc.inst(sc.mesh(geo.capsule(.018,.12,14)),T(*(s.LP+V3(-.05,.405,-.10)))@Rz(np.pi/2),mat=m(CLAY,'#fff0d0',ecol='#ffd890',emit=8.)); s.bulb=s.LP+V3(-.05,.392,-.10); [sc.show(i,shade) for i in s.lamp+[bu]]; s.pen=sc.inst(sc.mesh(merge(color(geo.lathe([(0,.0),(.0016,.004),(.0042,.016)],10,30),srgb('#22242a')),color(xf(geo.lathe([(.0042,0),(.0042,.17),(0,.17)][::-1],6,20),T(0,.016,0)),srgb('#c8321e')),color(xf(geo.cyl(.0046,.016,12,.001),T(0,.194,0)),srgb('#d8b060')))),mat=m(CLAY,'#ffffff',rough=.4,spec=.5,flags=VCOL)); s.circ=Lines(sc,[np.c_[np.cos(np.linspace(0,1,60)),0*np.linspace(0,1,60),np.sin(np.linspace(0,1,60))]],.0016,m(CLAY,'#d8301c',ecol='#ff3a20',emit=.6),6)
        cu=[xf(geo.lathe([(.036,.075),(.039,.075),(.030,.006),(.026,0),(0,0),(0,.008),(.027,.010),(.036,.075)],36,40),np.eye(4)),geo.tube(spline([(.036,.058,0),(.062,.056,0),(.060,.024,0),(.031,.018,0)],16),.0045,8),xf(geo.lathe([(0,.004),(.045,.004),(.066,.012),(.068,.010),(.045,0),(0,0)],36,40),T(0,-.004,0))]; sc.inst(sc.mesh(merge(*cu)),T(-.50,.786,.98),mat=m(CLAY,'#f4f0e6',scale=8,bump=.01,rough=.2,spec=.9)); s.d=Dust(140,1.4,2.2,5,r=(.0008,.0024),a=.5,k=1.2)
    def light(s,k=1.): sc=s.sc; sc.light(0,'point',pos=s.bulb-V3(0,.02,0),col='#ffd08a',power=1.55*k,rad=.05); sc.light(1,'point',pos=(-1.7,2.3,-1.3),col='#5a82ff',power=9.,rad=.4); sc.light(2,'point',pos=(1.9,1.9,-.9),col='#ffb878',power=3.2,rad=.4,shadow=0); sc.amb('#4a4a5c',.13)
@shot('h4b','h4',5.85)
def h4b(k):
    """Inge Lehmann at her desk, from behind"""
    sc=k.scene(); D=Desk(sc,lamp=(-.50,1.04)); w=seated(sc,T(-.10,0,.0)); cam=curve((0,(-1.10,1.62,-1.10)),(k.dur*.6,(-.74,1.62,-.66)),(k.dur+.4,(-.52,1.60,-.30))); at=curve((0,(.12,1.02,.62)),(k.dur+.4,(.16,.90,.64)))
    def f(t): w.step(t,.10*np.sin(t*.7)-.12,.30,1.); sc.set(D.pen,T(*(w.w+V3(.004,-.052,.026)))@Rz(-.35)@Rx(-.55)); D.circ.step(D.circ.P,1e-6); D.light(2.6); sc.light(3,'point',pos=(-1.5,2.1,.3),col='#ffc890',power=3.2,rad=.2); p=cam(t)+hand(t,.008); sc.look(p,at(t),40,ap=2.6,foc=lerp(np.linalg.norm(p-V3(-.1,1.2,0)),np.linalg.norm(p-V3(.15,.8,.6)),ez((t-.6)/1.6))); sc.parts=D.d.parts(t,c=(0,1.3,.4))
    return sc,f
@shot('h4c','h4',7.55)
def h4c(k):
    """something that should not have been there"""
    sc=k.scene(); D=Desk(sc); w=seated(sc,T(-.10,0,.0)); C=V3(D.XM,.7872,.600); a=np.linspace(-.4,TAU+.25,60); R_=np.c_[C[0]+.050*np.cos(a)*(1+.02*np.sin(3*a)),0*a+C[1],C[2]+.027*np.sin(a)*(1+.03*np.cos(2*a))]; cam=curve((0,(-.16,.965,.86)),(1.6,(.06,.93,.84)),(k.dur+.4,(.17,.900,.775))); at=curve((0,(-.10,.79,.60)),(1.6,(.13,.79,.605)),(k.dur+.4,(.215,.787,.602))); t0=1.35
    def f(t):
        x=ez((t-t0)/1.05); i=x*59; j=int(min(i,58)); tip=R_[j]*(1-(i-j))+R_[j+1]*(i-j); rr=np.where(np.arange(60)<=i,.00115,1e-6); D.circ.step(R_[None],rr[None]*(t>t0)); y=lerp((.12,.045,.03),(0,0,0),ez((t-t0+.75)/.7))+lerp((0,0,0),(.05,.05,.03),ez((t-t0-1.2)/.8)); sc.set(D.pen,T(*(tip+y))@Rz(-.62)@Rx(.42)); w.step(t,.12,.34,0.,T(-.10,0,.0)); D.light(1.); p=cam(t)+hand(t,.0016); g=np.exp(-((t-t0-1.15)/.5)**2) if t<t0+1.15 else .55+.45*np.exp(-(t-t0-1.15)*2); sc.light(3,'point',pos=C+V3(0,.05,0),col='#ffc060',power=.010*ez((t-t0-.6)/.6)*g,rad=.01,shadow=0); sc.look(p,at(t),34,ap=7,foc=np.linalg.norm(p-lerp(V3(0,.787,.6),C,ez(t/1.2)))); sc.parts=D.d.parts(t,c=(0,1.3,.4))
    return sc,f
def laptop(sc):
    m=sc.mat; al=m(METAL,'#d0d4da','#9aa0a8',metal=1,rough=.32,spec=1.,scale=8,bump=.01,flags=REFL); dk=m(CLAY,'#1c2026',scale=9,rough=.5,spec=.4,p=(.05,)); im=Image.new('RGB',(640,400),'#0c1c3a'); d=ImageDraw.Draw(im); d.rectangle([0,0,640,30],fill='#24406e'); F=font('Jost.ttf',30); q=np.random.default_rng(2)
    for i in range(9): d.rectangle([30,60+i*34,30+q.integers(120,330),72+i*34],fill=('#58b0ff','#8affc0','#ffd070')[i%3])
    pts=[(360+i*6,230+int(60*np.exp(-((i-18)/7)**2)*np.sin(i*1.9))) for i in range(42)]; d.line(pts,fill='#ffb050',width=5); sm=m(IMAGE,'#ffffff',tex=imtex(sc,im),rough=.2,spec=.5,emit=1.4); keys_=merge(*[xf(geo.box(.0165,.003,.0165,.001),T((c-6.5)*.0205,.0115,-.055+r*.0205)) for r in range(4) for c in range(14)]); base=merge(withmat(geo.box(.33,.016,.225,.005),al),withmat(keys_,dk),withmat(xf(geo.box(.10,.002,.062,.0005),T(0,.0085,.070)),al)); lid=merge(withmat(xf(geo.box(.33,.212,.007,.002),T(0,.106,0)),al),withmat(xf(quad(.312,.194),T(0,.106,.0042)),sm)); return sc.inst(sc.mesh(base)),sc.inst(sc.mesh(lid))
@shot('h6','h6',-.45)
def h6(k):
    """no computer: cards, and oatmeal boxes to keep them in"""
    sc=k.scene(); D=Desk(sc,False,shade=False); D.circ.step(D.circ.P,1e-6); sc.show(D.pen,False); lb,ll_=laptop(sc); me,bk,mt,pm=cardmesh(sc,0,6); O=Oats(sc); q=np.random.default_rng(8); N=12; t0=k.line('h6')+.75; c1=k.card('h6',1)-.25; c2=k.card('h6',2)-.02; Y=.7805; cards=[(sc.inst(me,mat=mt[i%6]),sc.inst(bk,mat=pm)) for i in range(N)]; px=np.array([(-.24+.48*((i*.7549+.5)%1),.66+.28*((i*.5698+.3)%1)) for i in range(N)]); px[0]=(-.02,.86); ya=q.uniform(-.5,.5,N); ya[0]=.05; bxs=[(O.box(0),V3(.0,Y,.50),.10,c2),(O.box(1),V3(-.27,Y,.46),.34,c2+2.0),(O.box(3),V3(.25,Y,.44),-.22,c2+2.35),(O.box(2),V3(-.10,Y,.33),.05,c2+2.7),(O.box(0),V3(.14,Y,.31),-.05,c2+2.95)]
    S0=np.c_[q.uniform(-1.2,-.5,N),q.uniform(1.5,2.0,N),q.uniform(1.0,1.9,N)]; rx=q.uniform(-5,5,N); rz=q.uniform(-4,4,N); cam=curve((0,(-.42,1.10,1.62)),(c1,(-.20,1.12,1.42)),(c1+2.0,(.02,1.02,1.20)),(c2,(.16,1.04,1.40)),(k.dur+.4,(.24,1.02,1.22))); at=curve((0,(.0,.86,.62)),(c1,(.0,.82,.70)),(c1+2.0,(.0,.78,.82)),(c2,(.0,.88,.56)),(k.dur+.4,(.0,.895,.46)))
    def cpose(i,t):
        ta=c1+.10+.26*i; u=eout((t-ta+.55)/.55,3); X=V3(px[i,0],Y+.0016*i+.001,px[i,1]); A=lerp(S0[i],X,u); w=1-u; M=T(*A)@Ry(ya[i]+w*rx[i]*.4)@Rx(-np.pi/2+w*rx[i])@Rz(w*rz[i]); tb=c2+.55+.105*i; v=clamp((t-tb)/.62)
        if v>0: E=V3(0,Y+.170,.50+(i-N/2)*.0055); mid=(X+E)/2+V3(0,.30,.02); P=(1-v)**2*X+2*v*(1-v)*mid+v*v*(E+V3(0,.10*(1-ez((v-.7)/.3)),0)); e_=ez(v/.75); M=T(*P)@Ry(lerp(ya[i],.10,e_))@Rx(-np.pi/2*(1-e_))
        return M@Sc(.150),t>ta-.55
    def f(t):
        x=ez((t-t0)/.38); y=ein((t-t0-.36)/.45,2); B=T(.0+1.5*y,Y+.009+.02*np.sin(np.pi*min(1,y*3)),.74)@Ry(.08-.5*y); sc.set(lb,B); sc.set(ll_,B@T(0,.008,-.108)@Rx(lerp(-.30,np.pi/2-.02,x)))
        for i,(a,b) in enumerate(cards): M,on=cpose(i,t); sc.set(a,M@T(0,0,.0004)); sc.set(b,M); sc.show(a,on); sc.show(b,on)
        for j,(b,P,a_,tb) in enumerate(bxs): z=t-tb; h=1.2*max(0,1-ein((z+.32)/.32,2)) if z<0 else .020*abs(np.sin(z*16))*np.exp(-z*7); sq=1-.06*np.exp(-max(z,0)*10)*(z>0); O.at(b,T(*(P+V3(0,h,0)))@Ry(a_)@Sc(1/np.sqrt(sq),sq,1/np.sqrt(sq))); [sc.show(i,z>-.32) for i in b]
        D.light(1.35); sc.light(3,'point',pos=(-.9,1.9,1.9),col='#ffdcb0',power=4.6,rad=.15); lg=1-y; sc.light(4,'point',pos=(0,.93,.76),col='#6ab0ff',power=.10*lg*(1-x),rad=.05,shadow=0); p=cam(t)+hand(t,.005)+shake(t,c2,.014,.45)+sum(shake(t,b[3],.006,.35) for b in bxs[1:]); sc.look(p,at(t),40,ap=3.4,foc=np.linalg.norm(p-lerp(V3(0,.79,.80),V3(0,.92,.52),ez((t-c2+.2)/.5)))); sc.parts=D.d.parts(t,c=(0,1.3,.6))
    return sc,f
# ---------- the garden ----------
def blades(n,seed,x0,x1,z0,z1,h=(.05,.12),keep=None):
    """grass: thin bent leaves, darker at the root"""
    q=np.random.default_rng(seed); x=q.uniform(x0,x1,n); z=q.uniform(z0,z1,n)
    if keep is not None: ok=keep(x,z); x,z=x[ok],z[ok]; n=len(x)
    a=q.uniform(0,TAU,n); H=q.uniform(*h,n); w=.0042+.004*q.random(n); b=q.uniform(.1,.6,n)*H; d=np.c_[np.cos(a),0*a,np.sin(a)]; s_=np.c_[-np.sin(a),0*a,np.cos(a)]*w[:,None]; B=np.c_[x,0*x,z]; P=[B-s_,B+s_,B+d*(b*.3)[:,None]-s_*.8+np.c_[0*x,H*.55,0*x],B+d*(b*.3)[:,None]+s_*.8+np.c_[0*x,H*.55,0*x],B+d*b[:,None]+np.c_[0*x,H,0*x]]; V=np.stack(P,1).reshape(-1,3); i=np.arange(n)*5; F=np.concatenate([np.c_[i,i+1,i+2],np.c_[i+1,i+3,i+2],np.c_[i+2,i+3,i+4]]); N=np.repeat(np.c_[d[:,0]*.35,np.ones(n),d[:,2]*.35],5,0); N/=np.linalg.norm(N,axis=1,keepdims=True); hue=q.random(n)[:,None]; c=srgb('#3f8a2c')*(1-hue)+srgb('#8cbc3c')*hue; C=np.stack([c*.35,c*.35,c*.8,c*.8,c*1.15],1).reshape(-1,3); return dict(V=V,F=F,N=N,C=C)
def foliage(seed,r=1.,n=16,col='#4a8a34'):
    q=np.random.default_rng(seed); g=[]
    for i in range(n): d=q.normal(size=3); d/=np.linalg.norm(d); d[1]=abs(d[1])*.9-.25; s_=q.uniform(.34,.58)*r; g.append(color(xf(smooth(geo.rock(s_,seed*50+i,26,.42)),T(*(d*r*q.uniform(.45,.75)))),srgb(col)*q.uniform(.75,1.3)*np.array([1.+.15*q.normal(),1,1])))
    return merge(*g)
def bigtree(seed,h=4.,r=1.5,col='#4a8a34'): return merge(color(geo.tube(spline([(0,0,0),(.06*h*.3,h*.35,0),(-.02*h,h*.72,.02*h)],16),np.linspace(.055*h,.028*h,16),12),srgb('#7a5a3c')),xf(foliage(seed,r,18,col),T(0,h*.86,0)))
class Garden:
    """a lawn in summer with a long table full of oatmeal boxes"""
    def __init__(s,sc,lady=True,nbox=23):
        m=sc.mat; s.sc=sc; q=np.random.default_rng(5); s.vm=vm=m(CLAY,'#ffffff',scale=5,bump=.10,rough=.85,spec=.12,sss=.18,p=(.10,),flags=VCOL); gv=m(CLAY,'#ffffff',rough=.75,spec=.12,sss=.35,flags=VCOL); g=geo.surf(lambda u,v:((u-.5)*70,.10*geo.fbm(np.stack([(u-.5)*20,0*u,(v-.5)*20],-1),3,2)*np.clip(np.hypot((u-.5)*70,(v-.5)*70)/9-.6,0,1),(v-.5)*70),120,120); g['N']=np.where(g['N'][:,1:2]<0,-g['N'],g['N']); f_=geo.fn(g['V'],g['F']); g['F']=np.where((f_[:,1]<0)[:,None],g['F'][:,::-1],g['F']); n_=geo.fbm(g['V']*.35,3,7); g['C']=srgb('#4f8f34')*(.75+.55*n_[:,None])+np.array([.05,.03,0])*n_[:,None]; sc.inst(sc.mesh(g),mat=vm); sc.inst(sc.mesh(merge(blades(42000,3,-3.6,3.6,.6,6.2,(.05,.115)),blades(26000,4,-8,8,-6.5,.8,(.05,.13)))),mat=gv)
        fl=[]; 
        for i in range(120):
            x,z=q.uniform(-3.6,3.6),q.uniform(1.4,5.8); h=q.uniform(.10,.19); c=('#fff8ec','#ffd84a','#f4a0b8','#fff8ec')[i%4]; fl+=[color(geo.tube([(x,0,z),(x+.01,h,z)],.0022,5),srgb('#4a8030')),color(xf(geo.sphere(.007,8),T(x+.01,h,z)),srgb('#f0b020'))]+[color(xf(geo.sphere(.0095,8,.5),T(x+.01+.013*np.cos(a),h,z+.013*np.sin(a))),srgb(c)) for a in np.arange(6)*TAU/6]
        sc.inst(sc.mesh(merge(*fl)),mat=gv)
        for i,(x,z,h,r,c) in enumerate(((-4.6,-4.2,4.6,1.8,'#4f8e36'),(4.8,-5.4,5.4,2.2,'#3f7c34'),(1.6,-9.,6.,2.5,'#5a9a3e'),(-8.8,-9.5,6.4,2.7,'#447f36'),(9.5,-11,7.,3.,'#4c8a3a'),(-2.4,-13,6.5,2.8,'#3f7a36'))): sc.inst(sc.mesh(bigtree(i+2,h,r,c)),T(x,0,z)@Ry(i),mat=vm)
        s.over=sc.inst(sc.mesh(foliage(31,1.9,22,'#5a9a3c')),T(-2.6,4.7,1.2),mat=vm); sc.inst(sc.mesh(color(geo.tube(spline([(-3.6,0,.4),(-3.5,2.,.5),(-3.0,3.6,.8)],16),np.linspace(.22,.11,16),14),srgb('#7a5a3c'))),mat=vm); sc.inst(sc.mesh(merge(*[xf(smooth(geo.rock(1.,70+i,24,.34)),T(-15+2.05*i,.62,-7.2+.25*np.sin(i*2.1))@Sc(1.35,.95,.75)) for i in range(16)])),mat=m(CLAY,'#3f7a34',scale=4,bump=.35,rough=.9,sss=.2,p=(.35,))); sc.inst(sc.mesh(house(4,'#f2d27c','#b04a30',5.6,2.7,4.2)),T(-7.6,0,-13.)@Ry(.35),mat=vm)
        s.tb=V3(0,0,0); W_,D_=1.20,.60
        def cloth(u,v):
            a=u*TAU; cs,sn=np.cos(a),np.sin(a); e=1/((np.abs(cs/W_)**14+np.abs(sn/D_)**14)**(1/14)); w=np.minimum(v/.72,1.); o=np.clip((v-.72)/.28,0,1); y=.781-.30*o*(1+.12*np.sin(4*a)); k_=1+(.012+.022*np.sin(26*a+1)+.014*np.sin(43*a))*ez(o*1.6); return cs*e*w*k_,y+.002*np.sin(a*3+v*9),sn*e*w*k_+.62
        cg=geo.surf(cloth,240,34,True); cg['N']=np.where(((cg['N']*np.c_[cg['V'][:,0]/W_,np.full(len(cg['V']),.5),(cg['V'][:,2]-.62)/D_]).sum(1)<0)[:,None],-cg['N'],cg['N']); sc.inst(sc.mesh(cg),mat=m(CLAY,'#fbf6ea',scale=9,bump=.03,rough=.85,spec=.1,sss=.25,p=(.03,))); lg=m(WOOD,'#a87848','#6a4422',scale=4,bump=.08,rough=.6); sc.inst(sc.mesh(merge(*[xf(geo.box(.06,.76,.06,.005),T(x,.38,.62+z)) for x in (-1.05,1.05) for z in (-.45,.45)])),mat=lg); wh=m(CLAY,'#f4f1e6',scale=7,bump=.05,rough=.6,spec=.3,p=(.08,)); s.chair=sc.inst(sc.mesh(merge(xf(geo.box(.46,.035,.44,.008),T(0,.455,0)),*[xf(geo.box(.035,.455,.035,.004),T(x,.228,z)) for x in (-.2,.2) for z in (-.19,.19)],*[xf(geo.box(.032,.52,.028,.004),T(x,.73,-.21)@Rx(-.12)) for x in np.linspace(-.2,.2,5)],xf(geo.box(.46,.06,.03,.006),T(0,1.0,-.243)@Rx(-.12)))),T(0,0,-.02),mat=wh)
        s.O=O=Oats(sc); spots=[]; tries=0
        while len(spots)<nbox and tries<4000:
            tries+=1; x=q.uniform(-1.05,1.05); z=q.uniform(.16,1.10)
            if (abs(x)<.30 and z<.86) or any((x-a)**2/.225**2+(z-b)**2/.165**2<1 for a,b in spots): continue
            spots.append((x,z))
        s.boxes=[]
        for i,(x,z) in enumerate(spots): b=O.box(int(q.integers(0,4)),bool(i%3)); O.at(b,T(x,.782,z)@Ry(q.normal()*.30)); s.boxes.append(b)
        for i,(x,z,c) in enumerate(((.62,.55,1),(-.70,.40,0),(-.42,.96,3))):
            b=O.box(c,False); near=min(range(len(spots)),key=lambda j:(spots[j][0]-x)**2+(spots[j][1]-z)**2); X=spots[near]; O.at(b,T(X[0]+.012,.782+.258 if near%3==0 else -9,X[1])@Ry(.5*q.normal())); s.boxes.append(b)
        me,bk,mt,pm=cardmesh(sc,1,6); s.cards=[]
        for i in range(16): x,z=q.uniform(-.27,.27),q.uniform(.34,.84); M_=T(x,.7835+.0013*i,z)@Ry(np.pi*(z<.62)+q.normal()*.35)@Rx(-np.pi/2)@Sc(.13); s.cards.append((sc.inst(me,M_@T(0,0,.0004),mat=mt[i%6]),sc.inst(bk,M_,mat=pm)))
        s.lady=seated(sc,T(0,0,0)) if lady else None
        if lady: st=m(CLAY,'#f0d694',scale=26,bump=.18,rough=.9,spec=.1,sss=.2,p=(.2,)); s.hat=sc.inst(sc.mesh(merge(geo.lathe([(0,.115),(.06,.113),(.105,.095),(.128,.05),(.134,.012),(.19,.0),(.262,-.022),(.262,-.030),(.19,-.008),(.13,.0),(0,.0)],70,40))),mat=st); s.band=sc.inst(sc.mesh(geo.lathe([(.131,.045),(.1385,.044),(.1405,.012),(.133,.012)],60,30)),mat=m(CLAY,'#b8321e',rough=.7))
        s.cl=[(sc.inst(sc.mesh(cloud(j,20,46)),mat=m(CLAY,'#ffffff',scale=.05,bump=.4,rough=1.,sss=.5,p=(.1,),emit=.22)),x,y,z) for j,(x,y,z) in enumerate(((-90,62,-190),(60,78,-230),(170,54,-200)))]; s.d=Dust(320,3.2,3.4,6,r=(.0015,.005),col='#fff2c8',a=.7,k=1.6)
    def step(s,t,day=1.,sun=None,k=1.,look=0.,nod=.34,drift=1.5):
        sc=s.sc; su=V3(-.52,.70,.34) if sun is None else np.asarray(sun,float); su=su/np.linalg.norm(su); warm=clamp(1.35-su[1]*1.6); [sc.set(i,T(x+t*drift,y,z)) for i,x,y,z in s.cl]; sc.env(mix('#0a1230','#2f74c4',day),mix(mix('#243058','#ffb070',warm*day),mix('#243058','#cfe6f2',day),1-warm*.8),mix('#0a1408','#4a6a30',day),power=.8,sun=su,haze=.25*day,disc=1.*day,k=.95*k); sc.light(0,'sun',dir=su,col=mix('#fff0d0','#ff9a50',warm),power=5.2*day*k*clamp(su[1]*5),rad=.012); sc.light(1,'sun',dir=(.6,.5,-.6),col='#6a90d8',power=.45*k,rad=.2,shadow=0); sc.amb(mix('#26305c','#9ab0a8',day),.30*k); sc.fog(mix('#16204a','#bcd8e8',day),.006,mx=.5,k=.9*k)
        if s.lady: s.lady.step(t,look,nod,1.); H=sc.I['m'][s.lady.I[1]].reshape(3,4); M=np.r_[H,[[0,0,0,1]]]@T(0,1.402,-.012)@Rx(-.10); sc.set(s.hat,M); sc.set(s.band,M)
def butterfly(sc,col='#ffb030'):
    u=np.linspace(0,1,24); c=np.r_[[(0,-.2)],np.c_[1.0*np.sin(u*np.pi)**.8*(1.1-.35*u),-.75+1.9*u-.25*np.sin(u*TAU)][1:-1],[(0,.35)]]; m=sc.mat(CLAY,col,scale=9,rough=.7,sss=.5,p=(.2,)); c=c if geo.area2(c)>0 else c[::-1]; w=sc.mesh(geo.extrude([c],.012,0.)); return sc.inst(w,mat=m),sc.inst(w,mat=m)
def butterfly_at(sc,B,t,P,h,s_=.035,f=9.): a=.2+1.15*abs(np.sin(t*f)); M=T(*P)@Ry(h)@Rx(-np.pi/2+.25); sc.set(B[0],M@Ry(-a)@Sc(s_)); sc.set(B[1],M@Rz(0)@Ry(a)@Sc(-s_,s_,s_))
@shot('h7','h7',-.45)
def h7(k):
    """one summer Sunday, on the lawn"""
    sc=k.scene(); G=Garden(sc); c1=k.card('h7',1); boy=sc.inst(sc.mesh(peg_geo('#3f8a84','#e6b48c','#7a5230')),mat=G.vm); bf=[butterfly(sc,c) for c in ('#ff9a30','#fff0d0')]; cam=curve((0,(1.15,.34,5.3)),(c1-.2,(.62,1.02,3.85)),(c1+1.7,(-.35,1.62,2.65)),(k.dur+.4,(-1.05,1.60,2.02))); at=curve((0,(.35,.62,1.5)),(c1-.2,(.12,.92,.9)),(c1+1.7,(.0,.95,.45)),(k.dur+.4,(.05,.92,.42)))
    def f(t):
        G.step(t,look=.10*np.sin(t*.6)+.20*ez((t-c1-1.4)/1.),nod=.34); w=min(t,c1+.4)*.55; sc.set(boy,T(1.02+.02*w,.018*abs(np.sin(w*8.)),3.35-.42*w)@Ry(np.pi+.35)@Rz(.03*np.sin(w*8.))@Sc(1.12)); [butterfly_at(sc,b,t+j*3,(.4-.9*j+.35*np.sin(t*1.1+j*2),1.02+.14*np.sin(t*2.3+j)+.1*j,1.75+.25*np.cos(t*.9+j)),t*1.1+j*2) for j,b in enumerate(bf)]; p=cam(t)+hand(t,.014); sc.look(p,at(t),44,ap=2.6,foc=lerp(3.2,np.linalg.norm(p-V3(0,1.,.35)),ez(t/1.8))); sc.parts=G.d.parts(t,c=(0,1.3,1.8))
    return sc,f
@shot('h8','h8',-.45)
def h8(k):
    """out of the box comes the middle of the Earth"""
    sc=k.scene(); D=Desk(sc,False,shade=False); D.circ.step(D.circ.P,1e-6); sc.show(D.pen,False); O=Oats(sc); Y=.7805; hero=O.box(0); H=T(0,Y,.58)@Ry(.12); O.at(hero,H); fp=sc.inst(O.flap,mat=O.kraft); q=np.random.default_rng(3)
    for i,(x,z,c,a) in enumerate(((-.30,.44,1,.4),(.29,.42,3,-.3),(-.13,.30,2,.1),(.12,.28,0,-.1),(-.50,.62,3,.5),(.47,.66,1,-.5))): b=O.box(c,i%2==0); O.at(b,T(x,Y,z)@Ry(a))
    m=sc.mat; G=GlassGlobe(sc,emit=.10); hb=geo.surf(lambda u,v:(.546*np.sin(v*np.pi*.5)*np.cos(u*TAU),.546*np.sin(v*np.pi*.5)*np.sin(u*TAU),-.546*np.cos(v*np.pi*.5)),90,40,True); hb['N']=-hb['V']/.546; sh=sc.inst(sc.mesh(merge(hb)),mat=moltenm(sc,.50,3.6,.85,.7,.25)); rm_=sc.inst(sc.mesh(xf(geo.torus(.549,.0075,120,10),Rx(np.pi/2))),mat=m(CLAY,'#ffd090',ecol='#ffb050',emit=2.2)); inn=sc.inst(sc.mesh(geo.sphere(.1916*1.12,80)),mat=m(CRYSTAL,'#fff6e2','#ffe2b0',scale=13,rough=.3,spec=.8,p=(.4,.2),ecol='#fff2d8',emit=3.2)); q2=np.random.default_rng(5); bl=[(sc.inst(sc.mesh(geo.sphere(1.,24)),mat=moltenm(sc,.66,7.,1.1,.9,.1)),q2.normal(size=3),q2.uniform(.27,.46),q2.uniform(.028,.062),q2.uniform(0,TAU)) for _ in range(26)]
    pi_=waves.ICB/waves.vp(waves.ICB+1e-3); RF=Rays(sc,pi_*np.array([.90,.955,.985]),True,True,col='#ffd060',e=4.,r=.0065,z=.0); t0=k.line('h8')+.05; c1=k.card('h8',1); tb=c1+1.75; K=.135; cam=curve((0,(-.34,1.17,1.42)),(t0+1.6,(-.16,1.22,1.36)),(c1,(.02,1.262,1.28)),(tb+.4,(.02,1.262,1.10)),(k.dur+.5,(.05,1.255,1.00))); at=keys((0,(0,.93,.58)),(t0+.3,(0,.95,.58)),(t0+2.4,(0,1.238,.58)),(k.dur+.5,(0,1.232,.58)))
    def f(t):
        o=ez((t-t0)/.6); sc.set(fp,H@T(0,.2555,-.042)@Rx(-2.2*o)); g=ez((t-t0-.1)/.7); u=ez5((t-t0-.35)/1.9); y=lerp(Y+.10,1.245,u); s_=K*lerp(.30,1.,u); M=T(0,y,.58)@Rx(.16)@Ry(1.30+.13*(t-c1-2.))@Sc(s_); G.place(M); on=t>t0+.2; [sc.show(i,on) for i in G.i]; sc.show(G.glass,on,1); 
        F=np.eye(4); F[:3,2]=(cam(t)-V3(0,y,.58))/np.linalg.norm(cam(t)-V3(0,y,.58)); F[:3,0]=np.cross((0,1,0),F[:3,2]); F[:3,0]/=np.linalg.norm(F[:3,0]); F[:3,1]=np.cross(F[:3,2],F[:3,0]); sc.set(sh,T(0,y,.58)@F@Sc(s_)); sc.set(rm_,T(0,y,.58)@F@Sc(s_)); sc.show(sh,on); sc.show(rm_,on)
        for i,d,r,b,ph in bl: a=t*.9+ph; dd=np.array([d[0]*np.cos(a)+d[2]*np.sin(a),d[1]*.8,-d[0]*np.sin(a)+d[2]*np.cos(a)]); dd/=np.linalg.norm(dd); sc.set(i,M@T(*(dd*(r+.05*ez((t-tb)/.5))))@Sc(b*(1-.45*ez((t-tb)/.5)))); sc.show(i,on)
        ib=back((t-tb)/.45,1.8) if t>tb else 0; sc.set(inn,M@Sc(max(1e-4,ib))); sc.show(inn,ib>0); RF.step(T(0,y,.58)@F@Sc(s_),(t-tb-.9)*1150/1.5,keep=1.); RF.L.step(RF.P@(F[:3,:3]*s_).T+V3(0,y,.58),np.maximum(1e-6,.00055*clamp(((t-tb-.9)*1150/1.4-RF.u[None]*RF.T[:,None])/20.)))
        D.light(lerp(1.,.45,u)); sc.light(3,'point',pos=(0,lerp(Y+.27,y,u),.58),col='#ffb050',power=(.16*g*(1-u)+.055*u)*(1+.05*np.sin(t*13)),rad=.03,shadow=0); sc.light(4,'point',pos=(-.75,1.75,1.55),col='#ffe6c8',power=1.7,rad=.12); p=cam(t)+hand(t,.003); q_=np.random.default_rng(9).uniform(0,1,(70,4)); x=((t*.55+q_[:,0])%1.)*g; an=q_[:,1]*TAU; P_=np.c_[.07*np.cos(an)*(q_[:,2]+x),Y+.24+.40*x,.58+.035*np.sin(an)*(q_[:,2]+x*2)]; sp=particles(P_,None,.0016*(1-x),srgb('#ffd070')*7.*g,1.,True); sc.look(p,at(t),lerp(36,34,u),ap=6,foc=np.linalg.norm(p-V3(0,max(y,.95),.60))); sc.parts=allparts(D.d.parts(t,c=(0,1.3,.6)),sp)
    return sc,f
@shot('h9','h9',-.45)
def h9(k):
    """the shortest title in science"""
    sc=k.scene(); D=Desk(sc,False,shade=False); D.circ.step(D.circ.P,1e-6); sc.show(D.pen,False); m=sc.mat; Y=.7805; pw,ph=.30,.40; C=V3(0,Y+.0025,.70); pa=m(CLAY,'#f6eed8',scale=16,bump=.05,rough=.92,sss=.1,p=(.05,)); q=np.random.default_rng(3); [sc.inst(sc.mesh(geo.box(pw,.0008,ph,0.)),T(q.normal()*.002,Y+.0004+.0005*i,.70+q.normal()*.002)@Ry(q.normal()*.012),mat=pa) for i in range(4)]; sc.inst(sc.mesh(geo.box(pw,.0008,ph,0.)),T(0,Y+.0021,.70),mat=pa); ink=m(CLAY,'#141210',scale=60,bump=.06,rough=.35,spec=.9,p=(.05,)); lay=lambda s_,sz,z,x=0.,fn='OldStandard.ttf',al='c':xf(geo.text(s_,sz,.0004,0.,font=fn,wght=400,align=al),T(x,Y+.0027,.70+z)@Rx(-np.pi/2)); sc.inst(sc.mesh(merge(lay('I. LEHMANN',.020,.085),lay('1936',.030,-.137))),mat=ink); sc.inst(sc.mesh(merge(xf(geo.box(.09,.0003,.0008),T(0,Y+.0026,.70-.124)))),mat=ink); ti=sc.inst(sc.mesh(lay('P′',.135,.018)),mat=ink)
    lead=m(METAL,'#a8acb4','#6a6e78',metal=.9,rough=.38,spec=.9,scale=24,bump=.06); br=m(METAL,'#e8bc68','#a87430',metal=1,rough=.22,spec=1.1,scale=12,bump=.02,flags=REFL); wo=m(WOOD,'#9a6436','#5a341a',scale=6,bump=.06,rough=.45,spec=.5); t_=geo.text('P′',.135,.010,.0,font='OldStandard.ttf',wght=400); fc=xf(t_,T(0,-.018,.018)@Rx(-np.pi/2)); blk=sc.inst(sc.mesh(merge(withmat(fc,ink),withmat(xf(geo.box(.150,.026,.140,.002),T(0,.0,-.030)),lead),withmat(xf(geo.box(.170,.030,.010,.001),T(0,.0,.046)),br),withmat(xf(geo.box(.170,.030,.010,.001),T(0,.0,-.106)),br),withmat(xf(geo.box(.010,.030,.160,.001),T(-.082,.0,-.030)),br),withmat(xf(geo.box(.010,.030,.160,.001),T(.082,.0,-.030)),br),withmat(xf(geo.lathe([(0,.16),(.018,.155),(.024,.135),(.017,.10),(.013,.06),(.024,.03),(.030,.013),(0,.013)],30,40),T(0,0,-.030)),wo))))
    bk=[]; jn=[]; r_=np.random.default_rng(6)
    for i,(x,z,a) in enumerate(((-.42,.60,.22),(.43,.55,-.16),(-.44,1.02,-.10),(.45,1.0,.15))):
        L=[]; y=-.12
        for ln in range(26):
            if ln in (6,7): y+=.012; continue
            x0=-.105; 
            while x0<.10: w=r_.uniform(.008,.032)*(1.5 if ln<6 else 1); w=min(w,.105-x0); L.append(xf(geo.box(w,.0003,.0062 if ln<6 else .0026),T(x0+w/2,Y+.0024,y))); x0+=w+.004
            y+=.0125 if ln<6 else .0072
        M_=T(x,0,z)@Ry(a); sc.inst(sc.mesh(xf(geo.box(.25,.002,.34,0.),T(0,Y+.0012,0))),M_,mat=pa); sc.inst(sc.mesh(merge(*L)),M_,mat=ink)
    c1=k.card('h9',1); c2=k.card('h9',2); hit=c1-.55; up=c1+.55; cam=curve((0,(-.50,1.22,1.38)),(c1-.6,(-.28,1.00,1.22)),(up+.6,(-.17,.955,1.06)),(c2-.3,(-.06,.945,.99)),(k.dur+.4,(.05,.900,.900))); at=curve((0,(-.05,.80,.72)),(c1-.6,(.0,.81,.71)),(up+.6,(.0,.785,.705)),(c2-.3,(.005,.785,.716)),(k.dur+.4,(.012,.783,.710)))
    def f(t):
        h=.34*(1-ein((t-hit+.55)/.55,2)) if t<hit else 0. if t<up else .44*ein((t-up)/.9,2); wig=.0015*np.sin(t*40)*(hit<t<up); sc.set(blk,T(0+wig,Y+.0255+h,.70)@Rz(.05*ez(h*6)-.0)@Rx(-.10*ez(h*6)*(t>up))); sc.show(ti,t>hit); D.light(1.05); sw=ez((t-c2+.9)/2.2); sc.light(3,'point',pos=(lerp(-.62,.38,sw),1.00,.52),col='#fff0d8',power=.38,rad=.03); sc.light(4,'point',pos=(-.5,1.5,1.5),col='#ffdcb8',power=1.2,rad=.12,shadow=0); p=cam(t)+hand(t,.0022)+shake(t,hit,.006,.4); sc.look(p,at(t),36,ap=5,foc=np.linalg.norm(p-lerp(V3(0,Y,.78),V3(0,Y,.70),ez((t-c1)/1.)))); sc.parts=D.d.parts(t,c=(0,1.3,.6))
    return sc,f
@shot('h10','h10',-.45)
def h10(k):
    """a hundred and four years of summers"""
    sc=k.scene(); G=Garden(sc,False,9); c1=k.card('h10',1)-.35; ST=stars(700,4,R=400.,ymin=.02,k=1.); cam=curve((0,(-1.0,1.42,2.7)),(k.dur+.4,(-.35,1.70,3.7)))
    def f(t): a=t/2.45*TAU*2.0+.55; su=V3(-.75*np.cos(a),np.sin(a),.40); d=ez(su[1]*2.6+.45); G.step(t*9,d,su if su[1]>.02 else V3(su[0],.02,su[2]),lerp(.55,1.,d),drift=2.); p=cam(t)+hand(t,.008); sc.light(4,'point',pos=(.0,1.05,.70),col='#ffc070',power=1.5*(1-d),rad=.05); sc.look(p,(.0,.90,.35),42,ap=2.2,foc=np.linalg.norm(p-V3(0,.9,.4))); sc.parts=allparts(G.d.parts(t,c=(0,1.3,1.8)),starparts((ST[0],ST[1],ST[2]*(1-d)**2),p))
    return sc,f
@shot('h10b','h10',2.05)
def h10b(k):
    """it is right below you"""
    sc=k.scene(); I=Iron(sc,16,n=9,rmin=34.,rmax=120.,dust=900,floor=0.); e=I.e; m=sc.mat; R=150.; ball=sc.inst(sc.mesh(geo.sphere(R,220)),mat=m(CRYSTAL,'#fff6e6','#ffdca8',scale=.13,rough=.4,spec=.5,p=(.35,.35),ecol='#ffe6bc',emit=.9)); cam=curve((0,(.9,2.9,1.7)),(k.dur+.4,(-.3,4.2,1.9))); at=curve((0,(0,.2,.0)),(k.dur+.4,(0,-3.,-.6)))
    def f(t): I.step(t,20*t); D_=lerp(86.,40.,ez(t/(k.dur+.6))); sc.set(ball,T(0,-R-D_,0)@Ry(.02*t)); e.pose(Rx(1.22)@Rz(.22*np.sin(t*.7)),{**floaty(t,7),'head':Rx(.18)@Ry(.2*np.sin(t*.8))},t,wind=.9); p=cam(t)+hand(t,.035); I.air(p,1.,.8,.8); sc.light(1,'point',pos=(0,-D_*.72,0),col='#fff0d0',power=5200.,rad=6.); sc.look(p,at(t),60,ap=1.6,foc=np.linalg.norm(p)); sc.parts=I.parts(t,lambda z:20*z)
    return sc,f
