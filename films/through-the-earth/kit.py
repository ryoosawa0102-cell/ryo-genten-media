"""Shared pieces for the scenes: easing, camera paths, the shaft with its moving walls, dust, light presets."""
import numpy as np, functools
from engine import *
import geo
from geo import G,merge,xf,withmat,color,crease,smooth
from actors import Explorer,floaty,standing,spline
from scipy.interpolate import PchipInterpolator,CubicSpline
TAU=2*np.pi; V3=lambda *a:np.array(a,float)
def clamp(x,a=0.,b=1.): return np.clip(x,a,b)
def ez(x): x=clamp(x); return x*x*(3-2*x)
def ez5(x): x=clamp(x); return x*x*x*(x*(x*6-15)+10)
def eout(x,p=3): return 1-(1-clamp(x))**p
def ein(x,p=3): return clamp(x)**p
def lerp(a,b,t): return np.asarray(a,float)+(np.asarray(b,float)-np.asarray(a,float))*t
def seg(t,a,b): return ez((t-a)/(b-a))
def bump(t,a,b,c,d): return seg(t,a,b)*(1-seg(t,c,d))
def back(x,k=1.7): x=clamp(x)-1; return 1+(k+1)*x**3+k*x*x
def spring(x,f=2.2,d=5.): x=np.maximum(x,0); return 1-np.exp(-d*x)*np.cos(TAU*f*x)
def keys(*kv):
    """keys((t,value),...): smooth motion through every key, no overshoot; values are numbers or vectors"""
    T_=np.array([k for k,_ in kv],float); Y=np.array([np.asarray(v,float) for _,v in kv]); p=PchipInterpolator(T_,Y,axis=0); return lambda t:p(clamp(t,T_[0],T_[-1]))
def curve(*kv):
    """like keys, but a flowing spline: the camera never stops at a key"""
    T_=np.array([k for k,_ in kv],float); Y=np.array([np.asarray(v,float) for _,v in kv]); p=CubicSpline(T_,Y,axis=0,bc_type='natural'); return lambda t:p(clamp(t,T_[0],T_[-1]))
def wob(t,f,seed): return np.sin(t*f*TAU+seed*1.7)*.5+np.sin(t*f*TAU*1.73+seed*3.1)*.3+np.sin(t*f*TAU*2.91+seed*5.3)*.2
def hand(t,a=.02,f=.23,seed=0): return a*np.array([wob(t,f,seed),wob(t,f*1.1,seed+2),wob(t,f*.9,seed+4)])
def shake(t,t0,a,d=.8,f=11): x=t-t0; k=a*np.exp(-x*4/d) if x>=0 else 0; return k*np.array([np.sin(x*f*TAU*.93),np.sin(x*f*TAU*1.13+1),np.sin(x*f*TAU*.71+2)])
def polar(r,a,y=0.): return V3(r*np.cos(a),y,r*np.sin(a))
def rmat(m): r=np.eye(4); r[:3,:3]=m[:3,:3]; return r
def mix(a,b,t): return lerp(srgb(a) if isinstance(a,str) else a,srgb(b) if isinstance(b,str) else b,t)
# ---------- the shaft ----------
def pnoise(P,per,o=3,seed=0,axis=1):
    """fractal noise that repeats every per along one axis"""
    P=np.asarray(P,float); y=P[...,axis]%per; w=y/per; A=P.copy(); A[...,axis]=y; B=P.copy(); B[...,axis]=y-per; return geo.fbm(A,o,seed)*(1-w)+geo.fbm(B,o,seed)*w
def gemprism(r,h,n=6,tip=.35,seed=0,col=(1,1,1),blunt=.12):
    """six-sided crystal standing on y=0; uv.y = height"""
    rs=np.random.default_rng(seed); a=TAU*(np.arange(n)+rs.uniform(-.12,.12,n))/n; R=r*rs.uniform(.8,1.1,n); base=np.c_[R*np.cos(a),R*np.sin(a)]; t=h*(1-tip); sl=np.sum(base*rs.normal(size=2)*.25*tip*h/r,1); ap=np.array([rs.normal()*r*.25,h,rs.normal()*r*.25]); m=n
    top=np.c_[base[:,0]*.96,np.full(n,t)+sl,base[:,1]*.96]; q=ap+(top-ap)*blunt; V=np.r_[np.c_[base[:,0],np.full(n,-.3*h),base[:,1]],top,q,[q.mean(0)]]; F=[]
    for i in range(n): j=(i+1)%n; F+=[[i,n+j,j],[i,n+i,n+j],[n+i,2*n+j,n+j],[n+i,2*n+i,2*n+j],[2*n+i,3*n,2*n+j]]
    uv=np.c_[0*V[:,1],clamp(V[:,1]/h)]; return crease(G(V,F,UV=uv,C=np.tile(np.asarray(col,float),(len(V),1))),12)
def cube(x,y,z,col=(1,1,1)):
    """block standing on y=0, slightly bevelled, uv.y = height"""
    g=geo.box(x,y,z,min(x,y,z)*.05) if False else geo.box(x,y,z); V=g['V']+(0,y*.5-.3*y,0); return dict(g,V=V,UV=np.c_[0*V[:,1],clamp(V[:,1]/(y*.7))],C=np.tile(np.asarray(col,float),(len(V),1)))
def boulder(seed,r=1.): return geo.rock(r,seed,22,.45)
GEMS=dict(h=2.6,tip=(.5,.75),blunt=.0,n=1300,s=.23,sv=.42,depth=.35,tilt=.45,st=(.9,1.5),big=11,sd=.26,odd=.010)
IRNS=dict(n=1150,s=.21,sv=.46,mx=.55,depth=.35,tilt=.42,st=(.8,1.6),sd=.20,big=9)
BLKS=dict(n=760,s=.38,sv=.45,depth=.35,tilt=1.0,st=(.9,1.7),sd=.24,odd=0.)
@functools.lru_cache(None)
def _lib(kind):
    """a few unit shapes per kind (radius about 1)"""
    if kind=='gem': return [gemprism(1.,GEMS['h'],6,GEMS['tip'][0]+(GEMS['tip'][1]-GEMS['tip'][0])*(i%6)/5,i,blunt=GEMS['blunt']) for i in range(18)]
    if kind=='iron': return [gemprism(1.,3.6,6,.22+.05*(i%5),40+i,blunt=.0) for i in range(16)]
    if kind=='block': r=np.random.default_rng(5); return [cube(1.,1.,r.uniform(.75,1.25)) for i in range(6)]
    if kind=='rock': return [dict(boulder(i,1.),UV=np.zeros((len(boulder(i,1.)['V']),2))) for i in range(10)]
    return []
@functools.lru_cache(None)
def shaft_geo(kind,R,seg_h,nseg,seed,lod=0,nu=112,nv=26):
    """one repeating wall, cut into nseg pieces. returns [(wall,props)] per piece"""
    per=seg_h*nseg; out=[]; rs=np.random.default_rng(seed)
    def rad(th,y):
        P=np.stack([np.cos(th)*R,y,np.sin(th)*R],-1)
        if kind=='ice': return R+.16*pnoise(P*(.5,.12,.5)*1.,per*.12,3,seed)+.05*pnoise(P*(1.3,2.2,1.3),per*2.2,2,seed+5)
        if kind=='bore': return R+.03*pnoise(P*(1.,.6,1.),per*.6,2,seed)
        if kind=='rock':
            a=pnoise(P*(.42,.5,.42),per*.5,4,seed); led=pnoise(P*(.10,.9,.10),per*.9,2,seed+9); return R+1.15*a+.5*np.round(led*7)/7
        if kind=='gem': a=pnoise(P*(.35,.35,.35),per*.35,3,seed); return R+.25+1.0*a
        if kind=='block': a=pnoise(P*(.30,.30,.30),per*.30,3,seed); return R+.35+.5*np.round(a*6)/6+.35*a
        if kind=='iron': return R+.45+.5*pnoise(P*(.3,.15,.3),per*.15,3,seed)
        return R+0*y
    def rough_at(th,y): return rad(np.atleast_1d(th),np.atleast_1d(y))[0]
    for k in range(nseg):
        th=np.linspace(0,TAU,nu+1)[:-1]; y=np.linspace(k*seg_h,(k+1)*seg_h,nv+1); TH,Y=np.meshgrid(th,y); r=rad(TH,Y); V=np.stack([r*np.cos(TH),Y-k*seg_h,r*np.sin(TH)],-1).reshape(-1,3); F=geo.grid(nu,nv+1,True); g=G(V,F)
        # shading normals from the full periodic surface so that pieces join invisibly
        e=.05; f=lambda t,yy:np.stack([rad(t,yy)*np.cos(t),yy,rad(t,yy)*np.sin(t)],-1); du=f(TH+e/R,Y)-f(TH-e/R,Y); dv=f(TH,Y+e)-f(TH,Y-e); N=np.cross(dv,du).reshape(-1,3); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; N=np.where((N*np.c_[V[:,0],0*V[:,0],V[:,2]]).sum(1,keepdims=True)>0,-N,N); g['N']=N; g['UV']=np.c_[TH.ravel()/TAU,Y.ravel()/per]
        P=[]
        def field(lib,n,size,depth,tilt,sd,sq=None,odd=0.):
            """scatter n copies of the library shapes over this piece of wall, all at once"""
            t=rs.uniform(0,TAU,n); yy=(k+rs.random(n))*seg_h; rr=np.array([rough_at(a_,b_) for a_,b_ in zip(t,yy)]) if n<60 else rad(t,yy); s_=size(n); rr=rr+depth*s_; D=-np.c_[np.cos(t),0*t,np.sin(t)]+tilt*rs.normal(size=(n,3)); D/=np.linalg.norm(D,axis=1,keepdims=True); X=np.cross(D,rs.normal(size=(n,3))); X/=np.linalg.norm(X,axis=1,keepdims=True); Z=np.cross(X,D); O=np.c_[rr*np.cos(t),yy-k*seg_h,rr*np.sin(t)]; w=rs.integers(0,len(lib),n); w[s_<lim]=-1; C=np.clip(rs.normal(1.,sd,(n,1)),.42,1.6)*np.clip(1+rs.normal(size=(n,3))*(.07,.07,.07) if not odd else np.exp(rs.normal(size=(n,3))*(.38,.10,.30)),.5,2.); C[rs.random(n)<odd]=(3.0,.05,.9); # odd: garnets among the olivine
            st=np.ones(n) if sq is None else sq(n)
            for q,g_ in enumerate(lib):
                j=np.flatnonzero(w==q)
                if not len(j): continue
                v=g_['V']; m=len(v); A=np.stack([X[j]*s_[j,None],D[j]*(s_*st)[j,None],Z[j]*s_[j,None]],2); Ni=np.stack([X[j],D[j]/st[j,None],Z[j]],2); V_=np.einsum('aij,kj->aki',A,v)+O[j,None]; N_=np.einsum('aij,kj->aki',Ni,g_['N']); N_/=np.linalg.norm(N_,axis=2,keepdims=True); F_=(g_['F'][None]+m*np.arange(len(j))[:,None,None]).reshape(-1,3); P.append(G(V_,F_,N=N_.reshape(-1,3),UV=np.tile(g_['UV'],(len(j),1)),C=np.repeat(C[j],m,0)))
        L_=_lib(kind); lim=0 if lod==0 else {'gem':.24,'block':.55,'iron':.22,'rock':0}.get(kind,0)
        if kind=='gem': q_=GEMS; field(L_,q_['n'],lambda n:np.clip(q_['s']*np.exp(rs.normal(size=n)*q_['sv']),.10,.60),q_['depth'],q_['tilt'],q_['sd'],lambda n:rs.uniform(*q_['st'],n),q_['odd']); q_['big'] and field(L_,q_['big'],lambda n:rs.uniform(.50,.85,n),.35,.75,.12,lambda n:rs.uniform(1.2,1.9,n))
        if kind=='rock': field(L_,26,lambda n:rs.uniform(.2,.8,n),.1,.5,.15)
        if kind=='block': q_=BLKS; field(L_,q_['n'],lambda n:np.clip(q_['s']*np.exp(rs.normal(size=n)*q_['sv']),.10,1.5),q_['depth'],q_['tilt'],q_['sd'],lambda n:rs.uniform(*q_['st'],n),q_['odd'])
        if kind=='iron': q_=IRNS; field(L_,q_['n'],lambda n:np.minimum(q_['mx'],q_['s']*np.exp(rs.normal(size=n)*q_['sv'])),q_['depth'],q_['tilt'],q_['sd'],lambda n:rs.uniform(*q_['st'],n)); field(L_,q_['big'],lambda n:rs.uniform(.45,.75,n),.25,.7,.12,lambda n:rs.uniform(1.0,1.5,n))
        out.append((g,merge(*P) if P else None))
    return out
class Shaft:
    """walls that stream past. layers: [(from_depth, kind, wall_mat, prop_mat, tint)]; depths and step(fallen) in the same metres"""
    def __init__(s,sc,layers,R=5.,seg_h=8.,nseg=6,rep=5,below=.72,seed=1,flip=1,x=0.,z=0.,top=None):
        s.sc=sc; s.top=top; s.h=seg_h; s.n=nseg*rep; s.H=s.n*seg_h; s.lo=-s.H*below; s.flip=flip; s.at=T(x,0,z); s.layers=[]; made={}
        for d,kd,mw,mp,tint in layers:
            if (kd,mw,mp) not in made: made[(kd,mw,mp)]=[sc.mesh(withmat(a,mw) if b is None else merge(withmat(a,mw),withmat(b,mp))) for q in ((0,1) if kd in ('gem','block','iron') else (0,)) for a,b in shaft_geo(kd,R,seg_h,nseg,seed,q)]
            s.layers.append((d,made[(kd,mw,mp)],tint))
        s.near=20.; s.far=[False]*s.n; s.nseg=nseg; s.i=[sc.inst(s.layers[0][1][j%nseg]) for j in range(s.n)]; s.k=[None]*s.n; s.on=True; s.special={}; s.bottom=None
    def step(s,fallen):
        sc=s.sc; f=fallen*s.flip
        for j in range(s.n):
            k=j+s.n*int(np.floor((s.lo+s.H-f-j*s.h)/s.H)); y=k*s.h+f; dep=-(k+.5)*s.h*s.flip; jump=s.k[j]!=k; s.k[j]=k; l=s.layers[0]
            for q in s.layers:
                if dep>=q[0]: l=q
            tint=l[2](dep) if callable(l[2]) else (l[2] if l[2] is not None else (1,1,1)); a=s.i[j]; sc.show(a,s.on and (s.top is None or dep*s.flip>=s.top) and (s.bottom is None or dep<=s.bottom)); ms=l[1]; far=len(ms)>s.nseg and (y>s.near+4 or y<-s.near-s.h-4 or (s.far[j] and (y>s.near or y<-s.near-s.h))); s.far[j]=far; sc.I['mesh'][a]=s.special[k] if k in s.special else ms[j%s.nseg+(s.nseg if far else 0)]; sc.I['tint'][a]=tint; sc.set(a,s.at@T(0,y,0),jump)
class Pass:
    """things fixed to the wall at given depths: they rise past the camera"""
    def __init__(s,sc): s.sc=sc; s.it=[]
    def add(s,i,m,depth): s.it.append((i,m,depth)); return i
    def step(s,fallen,flip=1):
        for i,m,d in s.it: s.sc.set(i,T(0,(fallen-d)*flip,0)@m)
class Dust:
    def __init__(s,n,R=4.,H=16.,seed=0,r=(.004,.012),col='#ffffff',a=.5,k=1.,add=True,drift=.05,rmin=0.):
        q=np.random.default_rng(seed); th=q.uniform(0,TAU,n); rr=np.sqrt(q.uniform((rmin/R)**2,1,n))*R; s.p=np.c_[rr*np.cos(th),q.uniform(-H/2,H/2,n),rr*np.sin(th)]; s.H=H; s.r=q.uniform(*r,n); s.col=srgb(col)*k if isinstance(col,str) else np.asarray(col)*k; s.a=a; s.add=add; s.ph=q.uniform(0,TAU,(n,3)); s.d=drift; s.tw=q.uniform(.5,2.5,n)
    def at(s,t,off=0.,c=(0,0,0)):
        p=s.p+s.d*np.sin(s.ph+t*np.array([.31,.23,.27])*TAU*.5); p[:,1]=(p[:,1]+off+s.H/2)%s.H-s.H/2; return p+np.asarray(c,float)
    def parts(s,t,dt=1/24,off=lambda t:0.,c=(0,0,0),k=1.,c0=None):
        p=s.at(t,off(t),c); q=s.at(t-dt,off(t-dt),c if c0 is None else c0); j=np.abs(p[:,1]-q[:,1])>s.H*.5; q[j]=p[j]; return particles(p,q,s.r,s.col*k*(.55+.45*np.sin(s.ph[:,:1]+t*s.tw[:,None]*2)),s.a,s.add)
def allparts(*a): return np.concatenate([x for x in a if x is not None and len(x)])
def face(sc,i,pos,cam,k=1.,up=(0,1,0),roll=0.):
    """turn lettering towards the camera"""
    z=np.asarray(cam,float)-np.asarray(pos,float); z/=np.linalg.norm(z); x=np.cross(up,z); x/=np.linalg.norm(x)+1e-9; y=np.cross(z,x); M=np.eye(4); M[:3,0]=x; M[:3,1]=y; M[:3,2]=z; M[:3,3]=pos; sc.set(i,M@Rz(roll)@Sc(max(k,1e-3)))
