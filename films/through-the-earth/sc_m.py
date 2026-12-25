"""Somewhere, on some beach."""
from assets import *
from film import shot
from actors import J,NAMES,P0,_w,march,smin,sd_ell,sd_cap,sd_box,spline
from sc_a import Toys,ruler_tex,grains
from sc_g import Lines
nrm=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9)
def turn(a,b):
    """the smallest rotation that takes direction a to direction b"""
    a,b=nrm(a),nrm(b); v=np.cross(a,b); c=a@b
    if c<-.9999: v=nrm(np.cross(a,(1,.1,.3))); return axang(v,np.pi)
    s=np.linalg.norm(v); return axang(v/s,np.arctan2(s,c)) if s>1e-9 else np.eye(4)
@functools.lru_cache(None)
def grip(r=.0226):
    """a hand closed round a stick: the stick runs along y through the origin, the wrist is at -z"""
    t=.0105; R=r+t*.92; S=[]
    for y,a1 in ((-.034,2.5),(-.012,2.75),(.010,2.75),(.032,2.5)):
        a=np.linspace(-np.pi/2-.55,-np.pi/2+a1+.9,8); P=np.c_[R*np.cos(a),0*a+y,R*np.sin(a)]; S+=[(P[i],P[i+1],t*(1-.02*i)) for i in range(7)]
    a=np.linspace(-np.pi/2+.3,-np.pi/2-2.3,6); P=np.c_[(R+.004)*np.cos(a),np.linspace(.030,.052,6),(R+.004)*np.sin(a)]; S+=[(P[i],P[i+1],t*1.1) for i in range(5)]
    def f(P_):
        d=sd_ell(P_,(0,0,-R-.012),(.030,.050,.021)); d=smin(d,sd_cap(P_,(0,-.004,-R-.018),(0,-.004,-R-.060),.027,.030),.02)
        for p,q,w in S: d=smin(d,sd_cap(P_,p,q,w,w),.004)
        return d
    return march(f,(-.075,-.085,-.125),(.075,.085,.065),.0042)
def _skin(P):
    d=sd_cap(P,(0,1.36,0),(0,1.52,0),.056,.056)
    for a in 'LR': d=np.minimum(d,smin(sd_cap(P,P0['sh'+a],P0['el'+a],.048,.043),sd_cap(P,P0['el'+a],P0['ha'+a]*.80+P0['el'+a]*.20,.043,.034),.02)); f=P0['fo'+a]; d=np.minimum(d,smin(smin(sd_cap(P,P0['th'+a],P0['kn'+a],.074,.058),sd_cap(P,P0['kn'+a],f+(0,-.02,0),.060,.042),.03),sd_ell(P,f+(0,-.082,.060),(.052,.036,.108)),.03))
    return d
def _shirt(P):
    d=smin(sd_ell(P,(0,1.20,0),(.190,.245,.140)),sd_ell(P,(0,1.03,0),(.186,.13,.144)),.06)
    for a in 'LR': d=smin(d,sd_cap(P,P0['sh'+a],P0['sh'+a]*.50+P0['el'+a]*.50,.068,.076),.05)
    return d-.004*np.sin(P[...,1]*60+3*np.sin(P[...,0]*14))
def _shorts(P):
    d=sd_ell(P,(0,.90,0),(.182,.135,.146))
    for a in 'LR': d=smin(d,sd_cap(P,P0['th'+a],P0['th'+a]*.42+P0['kn'+a]*.58,.098,.110),.05)
    return d
class Kid:
    """about six years old, in yellow and red, like someone we know. y=0 at the feet when root is at 1.05*k"""
    def __init__(s,sc,k=5.75,res=.0135):
        s.sc=sc; s.k=k; m=sc.mat; vm=m(CLAY,'#ffffff',scale=14,bump=.05,rough=.72,spec=.22,sss=.22,p=(.06,),flags=VCOL); sk,ye,na,rd,hr=[srgb(c) for c in ('#e9b98c','#f0a818','#26384e','#d23a24','#4a2c1c')]; parts=[]
        B=[('hip','hip','chest'),('chest','chest','neck'),('shL','shL','elL'),('elL','elL','haL'),('shR','shR','elR'),('elR','elR','haR'),('thL','thL','knL'),('knL','knL','foL'),('thR','thR','knR'),('knR','knR','foR')]
        g=march(lambda P:np.minimum(np.minimum(_skin(P),_shirt(P)),_shorts(P)),(-.70,-.02,-.24),(.70,1.62,.24),res); V=g['V']; D=np.stack([_skin(V),_shirt(V),_shorts(V)],1).argmin(1); g=dict(g,C=np.stack([sk,ye,na])[D]); w=_w(V,B); W=np.zeros((len(w),len(NAMES))); [W.__setitem__((slice(None),NAMES.index(b[0])),w[:,i]) for i,b in enumerate(B)]; parts.append((g,W))
        def rigid(g,j,c=None): W=np.zeros((len(g['V']),len(NAMES))); W[:,NAMES.index(j)]=1; parts.append((g if c is None else color(g,c),W))
        for a in 'LR': rigid(xf(grip(),T(*P0['ha'+a])),'ha'+a,sk)
        rigid(xf(geo.torus(.082,.034,40,12),T(0,1.425,.004)@Rx(.12)@Sc(1,1.1,1)),'neck',rd)
        for q in (-1,1): rigid(xf(geo.rock(.05,3+q,14,.12,(.62,1.35,.34)),T(q*.030,1.335,.150)@Rz(q*.34)@Rx(-.25)),'chest',rd)
        rigid(xf(geo.sphere(.030,14),T(0,1.392,.116)),'neck',rd); C=V3(0,1.665,.0); rigid(xf(geo.sphere(.170,48,.98),T(*C)),'head',sk)
        def hair(P): P=P-C; d=sd_ell(P,(0,.018,-.018),(.192,.196,.188))+.007*np.sin(P[...,0]*62+2*np.sin(P[...,1]*21))*np.cos(P[...,2]*30); fr=smin(sd_ell(P,(0,-.065,.150),(.150,.132,.140)),sd_box(P,(0,-.235,.03),(.4,.10,.4)),.03); d=np.maximum(d,-fr); return smin(d,sd_cap(P,(.02,.18,-.03),(.07,.235,-.05),.030,.010),.03)
        rigid(march(hair,C-(.24,.24,.24),C+(.24,.28,.24),.0105),'head',hr)
        for q in (-1,1): rigid(xf(geo.sphere(.0205,18,1.3),T(C[0]+q*.060,C[1]+.000,C[2]+.158)),'head',V3(.02,.014,.01)); rigid(xf(geo.sphere(.0060,10),T(C[0]+q*.060+.007,C[1]+.011,C[2]+.177)),'head',V3(1,1,1)); rigid(xf(geo.sphere(.034,16),T(C[0]+q*.167,C[1]-.020,.0)@Sc(.45,1.,.8)),'head',sk); rigid(xf(geo.sphere(.026,16),T(C[0]+q*.098,C[1]-.052,C[2]+.129)@Sc(1,.75,.35)),'head',srgb('#e88a6a'))
        rigid(xf(geo.sphere(.020,14),T(C[0],C[1]-.028,C[2]+.170)),'head',sk*.98); a=np.linspace(-.62,.62,12); rigid(geo.tube(np.c_[.062*np.sin(a)/np.sin(.62)*.75,C[1]-.070-.022*np.cos(a*1.6),C[2]+.162-.020*(a/.62)**2],.0052,8),'head',srgb('#7a2a1c'))
        g=merge(*[withmat(p[0],vm) for p in parts]); s.V=g['V']; s.N=g['N']; s.W=np.concatenate([p[1] for p in parts]); s.nb=[np.flatnonzero(s.W[:,i]>1e-4) for i in range(len(NAMES))]; s.mesh=sc.mesh(g,dyn=True); s.i=sc.inst(s.mesh)
    def pose(s,root,rot,grab={}):
        """grab: {'L': (point, direction, weight)}: where that hand holds the stick, in the world; weight 0..1 blends from the joint angles"""
        M={}; A=root@Sc(s.k)@T(0,-1.05,0)
        for k in NAMES:
            par=J[k][0]; R=rot.get(k,np.eye(4)); a=k[-1]
            if k[:2] in ('sh','el','ha') and a in grab:
                H,ax,wt=grab[a]; Mc=M['chest']; S_=P0['sh'+a]; u0=P0['el'+a]-S_; f0=P0['ha'+a]-P0['el'+a]
                if k[:2]=='sh':
                    I=np.linalg.inv(A@Mc); h=(I@np.r_[np.asarray(H,float),1])[:3]
                    if wt<1: q=S_+rot.get('sh'+a,np.eye(4))[:3,:3]@(u0+rot.get('el'+a,np.eye(4))[:3,:3]@f0); h=lerp(q,h,wt)
                    L1,L2=np.linalg.norm(u0),np.linalg.norm(f0); v=h-S_; d=min(np.linalg.norm(v),(L1+L2)*.998); v=nrm(v); sd=1 if a=='L' else -1; po=V3(sd*.7,-1.,-.35); po=nrm(po-v*(po@v)); c=np.clip((L1*L1+d*d-L2*L2)/(2*L1*d),-1,1); E=S_+v*L1*c+po*L1*np.sqrt(1-c*c); R=turn(u0,E-S_); s_h=S_+v*d; tmp=(R,s_h,E)
                elif k[:2]=='el': R0,s_h,E=tmp; R=turn(f0,R0[:3,:3].T@(s_h-S_)-u0)
                else:
                    Me=M['el'+a]; W_=(A@Me)[:3,:3]/s.k; hw=(A@Me@np.r_[P0['ha'+a],1])[:3]; ew=(A@Me@np.r_[P0['el'+a],1])[:3]; y=nrm(ax); z=hw-ew; z=nrm(z-y*(z@y)); Q=np.eye(4); Q[:3,0]=np.cross(y,z); Q[:3,1]=y; Q[:3,2]=z; R=np.eye(4); R[:3,:3]=W_.T@Q[:3,:3]
            L=T(*P0[k])@R@T(*(-P0[k])); M[k]=L if par is None else M[par]@L
        V=np.zeros_like(s.V); N=np.zeros_like(s.N)
        for i,k in enumerate(NAMES):
            ix=s.nb[i]
            if len(ix): w=s.W[ix,i,None]; V[ix]+=w*(s.V[ix]@M[k][:3,:3].T+M[k][:3,3]); N[ix]+=w*(s.N[ix]@M[k][:3,:3].T)
        N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; s.sc.update(s.mesh,V@A[:3,:3].T+A[:3,3],N@root[:3,:3].T); s.sc.set(s.i,np.eye(4)); s.A=A; s.M=M
    def at(s,j,p): return (s.A@s.M[j]@np.r_[np.asarray(p,float),1])[:3]
def pblend(A,B,w):
    from sc_l import blend
    return {j:blend(A.get(j,np.eye(4)),B.get(j,np.eye(4)),w) for j in set(A)|set(B)}
def shaftpt(M,y): return (M@np.r_[0,y,0,1])[:3],M[:3,1]/np.linalg.norm(M[:3,1])
def slerpM(A,B,w):
    from sc_l import blend
    M=blend(A,B,w); M[:3,3]=lerp(A[:3,3],B[:3,3],clamp(w)); return M
@shot('m1','@m',0.)
def m1(k):
    """somebody has just been handed a spade"""
    sc=k.scene(); m=sc.mat; b=Beach(sc,sun=(-.30,.20,-.90)); y=Toys(sc); y.bucket(T(-5.2,b.h(-5.2,-3.)-.05,-3.0)@Ry(.4)@Rz(.06)); kid=Kid(sc); b.dig(0.,None,0.); g0=b.h(0,0); skin=m(CLAY,'#d8a47a',scale=12,bump=.05,rough=.7,spec=.2,sss=.2,p=(.06,)); lin=m(CLOTH,'#e8eef4',scale=9,bump=.08,rough=.85,sss=.3,p=(0,0,40,40)); K=5.75*1.42; hd=sc.inst(sc.mesh(grip(.0226/1.42)),mat=skin); pt=np.linspace(0,1,24); arm=Lines(sc,[np.c_[8*pt,8+4*pt,0*pt]],.45,skin,14); slv=Lines(sc,[np.c_[8+4*pt,12+4*pt,0*pt]],.8,lin,14); lens(sc,shutter=.4)
    tg=3.12; tp=5.32; YU,YL=4.75,3.35; YA=5.05
    # the spade: hanging from the big hand, then upright in front of the chest, then up, then into the sand
    S0=T(8.6,5.2,1.0)@Rz(-.55)@Ry(1.2); S1=T(2.45,.95,.30)@Rz(-.16)@Ry(1.4); S2=T(1.75,1.35,.35)@Rz(.02)@Ry(1.4); S3=T(2.05,2.75,1.20)@Rz(-.06)@Rx(.05)@Ry(.5); S4=T(1.05,-1.15,1.85)@Rz(.05)@Rx(.12)@Ry(.4)
    def spade(t):
        if t<tg: return slerpM(S0,S1,ez((t-.55)/(tg-.75)))
        if t<4.15: return slerpM(S1,S2,ez((t-tg)/.75))
        if t<tp-.16: return slerpM(S2,S3,ez((t-4.15)/.85))
        return slerpM(S3,S4,ein((t-tp+.16)/.16,2))
    st={'chest':Rx(.02),'head':Rx(-.20),'shL':Rz(-.36)@Rx(.05),'shR':Rz(.36)@Rx(.05),'elL':Rx(-.25),'elR':Rx(-.25),'thL':Rz(-.01),'thR':Rz(.01)}; look={**st,'head':Rx(.10),'chest':Rx(-.02)}; up={**st,'head':Rx(-.12),'chest':Rx(-.10)}; push={'hip':Rx(.24),'chest':Rx(.42),'head':Rx(.18),'thL':Rx(-.52),'knL':Rx(.62),'thR':Rx(-.40),'knR':Rx(.70),'foL':Rx(-.30),'foR':Rx(-.42)}
    cam=curve((0,(-5.4,3.6,21.)),(2.6,(-1.6,5.0,17.4)),(k.dur+.4,(3.0,5.6,16.2))); at=curve((0,(1.6,5.7,-1)),(2.6,(1.5,6.0,0)),(k.dur+.4,(.9,5.5,.5)))
    def f(t):
        b.waves(t+3); b.sky(.42,1.12); M=spade(t); y.spade(M); yaw=np.pi/2-.95*ez((t-4.15)/.8); rr=ez((t-2.05)/.85); q=st; q=pblend(q,look,ez((t-tg)/.6)); q=pblend(q,up,ez((t-4.1)/.7)); pu=ein((t-tp+.16)/.16,2); q=pblend(q,push,pu); bob=.05*abs(np.sin(t*5.2))*(1-ez((t-2.4)/.4))
        Pu,ax=shaftpt(M,YU); Pl,_=shaftpt(M,YL); kid.pose(T(0,g0+1.05*5.75+bob-.62*pu,0)@Ry(yaw),q,{'L':(Pu,ax,rr),'R':(Pl,ax,rr)})
        rel=ez((t-tg-.22)/.8); Ph,ah=shaftpt(M if t<tg+.22 else spade(tg+.22),YA); Ph=Ph+V3(3.2,2.6,-.2)*rel; sh_=V3(13.5,15.5,-1.5); el_=lerp(Ph,sh_,.52)+V3(.9,-1.6,.4); z=nrm(Ph-el_); a_=nrm(lerp(ah,(.25,1,0),rel)); z=nrm(z-a_*(z@a_)); Q=np.eye(4); Q[:3,0]=np.cross(a_,z); Q[:3,1]=a_; Q[:3,2]=z; Q[:3,3]=Ph; sc.set(hd,Q@Sc(K)); w0=Ph-z*K*.075; pa=spline([w0,lerp(w0,el_,.5),el_,lerp(el_,sh_,.5),sh_],24); arm.step(pa[None],(np.interp(pt,[0,.12,.40,.55,1.],[.245,.25,.40,.42,.5]))[None]); pb=pa[9:]; pb=np.stack([np.interp(np.linspace(0,1,24),np.linspace(0,1,len(pb)),pb[:,i]) for i in range(3)],-1); slv.step(pb[None],(np.interp(pt,[0,.05,.3,1.],[.60,.62,.60,.85]))[None])
        p=cam(t)+hand(t,.05,.22)+shake(t,tp,.09,.4); sc.light(2,'point',pos=p*.55+V3(3.5,5.5,3.),col='#ffd8b0',power=120.,rad=1.2,shadow=0); sc.look(p,at(t),lerp(38,36,t/k.dur),ap=5,foc=np.linalg.norm(p-V3(.8,5.8,.3))); sc.parts=grains(t,tp,520,(1.05,.05,1.85),4,6.,2.0); sc.grade(expo=1.08)
    return sc,f
KNEEL={'hip':Rx(.10),'chest':Rx(.40),'head':Rx(.42),'thL':Rx(-.30)@Rz(.05),'thR':Rx(-.30)@Rz(-.05),'knL':Rx(1.68),'knR':Rx(1.68),'foL':Rx(.75),'foR':Rx(.75)}
@shot('m2','m2',-.45)
def m2(k):
    """forty centimetres down"""
    sc=k.scene(); b=Beach(sc,sun=(-.30,.20,-.90)); y=Toys(sc); y.bucket(T(-4.6,b.h(-4.6,-2.)-.05,-2.4)@Ry(.4)); kid=Kid(sc); e=Explorer(sc,.62,res=.018); mr=sc.mat(IMAGE,'#ffffff',tex=ruler_tex(sc),scale=8,bump=.02,rough=.5,spec=.4,p=(.06,)); g=geo.surf(lambda u,v:((u-.5)*.56,-(v)*4.1,0*u),2,2); sc.inst(sc.mesh(merge(xf(g,T(0,0,.045)),color(xf(geo.box(.56,4.1,.08),T(0,-2.05,0)),(1,1,1)))),T(-.12,.10,-.93)@Rx(-.05),mat=mr); b.dig(4.05,None,1.); gy=lambda x,z:float(b.Y.flat[np.argmin((b.X-x)**2+(b.Z-z)**2)]); ex,ez_=-1.62,.62; g1=max(gy(ex+a,ez_+c) for a in (-.1,.1) for c in (-.1,.1)); cam=keys((0,(3.4,4.6,12.6)),(k.dur*.44,(2.2,4.9,7.6)),(k.dur+.4,(.45,4.0,2.5))); at=keys((0,(-.05,3.5,-1.4)),(k.dur*.44,(-.10,2.0,-1.0)),(k.dur+.4,(-.22,-1.9,-.6))); SP=T(2.05,.55,-1.75)@Ry(.4)@Rx(-.10)@Rz(-.12)
    def f(t):
        b.waves(t+9); b.sky(.55,1.1); b.dig(4.05,None,1.); y.spade(SP); Pu,ax=shaftpt(SP,4.6); q=pblend(KNEEL,{**KNEEL,'head':Rx(.62)@Ry(.10)},ez((t-.6)/.9)); kid.pose(T(.15,gy(0,-2.55)+3.42,-2.75)@Ry(-.02+.02*np.sin(t)),{**q,'shR':Rz(.30)@Rx(-.55),'elR':Rx(-.55)},{'L':(Pu,ax,1.)}); e.pose(T(ex,g1+1.05*.62,ez_)@Ry(2.0),{**standing(t,.0),'head':Rx(.30)},t,wind=.35,hang=1.); p=cam(t)+hand(t,.03,.25); sc.light(2,'point',pos=(1.6,3.6,3.2),col='#ffd8b0',power=34.,rad=.8,shadow=0); sc.light(3,'point',pos=(.3,-.6,.7),col='#ffe2b8',power=2.4*ez((t-.5)/1.),rad=.3,shadow=0); sc.look(p,at(t),44,ap=4,foc=lerp(np.linalg.norm(p-V3(ex,1.2,ez_)),np.linalg.norm(p-V3(-.1,-3.6,-.9)),ez((t-1.1)/.8)),up=(0,1,-.45*ez((t-.9)/.9))); sc.grade(expo=1.05)
    return sc,f
HITS=(5.30-1.90+.02,4.18,4.94)
@shot('m2b','m2',1.90)
def m2b(k):
    """from the bottom of the hole: two faces, a sky, and the spade"""
    sc=k.scene(); b=Beach(sc,sun=(-.30,.20,-.90)); y=Toys(sc); y.bucket(T(0,-90,0)); kid=Kid(sc); e=Explorer(sc,.62,res=.018); st=stars(420,6,ymin=.25,R=2500.,r=(.7,1.5),k=1.1); b.dig(4.05,None,1.); gy=lambda x,z:float(b.Y.flat[np.argmin((b.X-x)**2+(b.Z-z)**2)]); q0=np.random.default_rng(3); n=420; U=q0.random((n,6)); H=[k.end('m2')+.42+.80*i for i in range(3)]; ea=2.50; ex,ez_=1.34*np.cos(ea),1.34*np.sin(ea)*.9; g1=gy(ex*1.12,ez_*1.12)
    UPS=T(.42,2.3,-.30)@Ry(.5)@Rx(-.10); DN=T(.10,-3.05,-.05)@Ry(.5)@Rx(.02); lens(sc,shutter=.4); lean={'hip':Rx(.35),'chest':Rx(.95),'head':Rx(.35),'thL':Rx(-.60)@Rz(.05),'thR':Rx(-.60)@Rz(-.05),'knL':Rx(1.9),'knR':Rx(1.9),'foL':Rx(.75),'foR':Rx(.75)}
    def spade(t):
        M=T(3.4,4.6,-1.4)@Rz(-.9)@Ry(.5); M=slerpM(M,UPS,ez((t-H[0]+1.15)/.75))
        for h in H:
            if t>h-.17: M=slerpM(UPS,DN,ein((t-h+.17)/.17,2)) if t<h else slerpM(DN,UPS,ez((t-h-.12)/.42))
        return M
    def f(t):
        d=.34*sum(ez((t-h)/.12) for h in H); b.waves(t+14); b.sky(lerp(.62,.86,ez(t/k.dur)),1.15); b.dig(4.05+d,None,1.); M=spade(t); y.spade(M); Pu,ax=shaftpt(M,4.75); Pl,_=shaftpt(M,3.3); w=ez((t-H[0]+1.6)/.8); hit=sum(np.exp(-((t-h)/.10)**2) for h in H); co=ez((t+.35)/1.5); kid.pose(T(.10,gy(0,-2.4)+3.15-.25*hit,lerp(-3.7,-2.75,co))@Ry(.03*np.sin(t*.8)),{**lean,'head':Rx(lerp(.05,.48,co))@Rz(.16*np.sin(t*.9+.4)*(1-w))},{'L':(lerp(V3(1.35,.45,-1.15),Pu,w),lerp(V3(.3,0,1),ax,w),1.),'R':(lerp(V3(-1.30,.40,-1.05),Pl,w),lerp(V3(-.3,0,1),ax,w),1.)}); e.pose(T(ex,g1+1.05*.62,ez_)@Ry(np.arctan2(-ex,-ez_))@Rx(.16),{**standing(t,.10*np.sin(t)),'head':Rx(.62)},t,wind=.3,hang=1.)
        p=V3(.10+.05*np.sin(t*.4),-3.72-d,.42)+hand(t,.012)+sum(shake(t,h,.10,.45) for h in H); sc.light(2,'point',pos=(.2,-1.2,.1),col='#ffd0a0',power=1.3,rad=.4,shadow=0); sc.light(3,'point',pos=(.3,1.0,1.0),col='#ffe0c0',power=5.5,rad=.4,shadow=0); sc.look(p,(.02,3.2,-.55),lerp(54,50,ez(t/3)),ap=2.2,foc=lerp(6.6,5.6,w),up=(.12*np.sin(t*.5),0,1)); P=[starparts(st,p,k=ez((t-1.)/3.))]
        for j,h in enumerate((.35,)+tuple(H)):
            x=t-h-U[:,0]*(.5 if j else 1.6)-.02
            if t>h: a=U[:,1]*TAU; r0=1.02+.12*U[:,2]; Q=np.c_[r0*np.cos(a),.35-7.*x*x-U[:,5]*.4,r0*np.sin(a)*.98]+np.c_[-np.cos(a)*U[:,3]*x*1.1,0*a,-np.sin(a)*U[:,3]*x*1.1]; Q0=Q+np.c_[0*a,14*x/24,0*a]; ok=(x>0)&(Q[:,1]>p[1]+.25)&(U[:,4]<(1. if j else .22)); P.append(particles(Q[ok],Q0[ok],(.008+.026*U[ok,4]**2),srgb('#d8a868')*(.5+.6*U[ok,2:3]),1.))
        sc.parts=allparts(*P); sc.grade(expo=1.05,fade=float(t>H[2]+.015))
    return sc,f
