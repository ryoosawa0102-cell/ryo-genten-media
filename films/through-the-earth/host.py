"""The NOLCA host: green double-breasted suit, a pale drop for a head, pebbles that keep it company."""
from assets import *
from actors import march,smin,sd_ell,sd_cap,sd_box
from sc_m import grip,turn,nrm
JH={'hip':(None,(0,.98,0)),'chest':('hip',(0,1.18,0)),'neck':('chest',(0,1.50,0)),'head':('neck',(0,1.56,0)),
 'shL':('chest',(.178,1.425,-.005)),'elL':('shL',(.285,1.165,-.012)),'haL':('elL',(.362,.912,.028)),'shR':('chest',(-.178,1.425,-.005)),'elR':('shR',(-.285,1.165,-.012)),'haR':('elR',(-.362,.912,.028)),
 'thL':('hip',(.085,.93,0)),'knL':('thL',(.100,.51,.012)),'foL':('knL',(.112,.085,-.015)),'thR':('hip',(-.085,.93,0)),'knR':('thR',(-.100,.51,.012)),'foR':('knR',(-.112,.085,-.015))}
NH=list(JH); PH={k:np.array(v[1],float) for k,v in JH.items()}
def poly2(P,pts):
    """signed distance to a flat polygon in x,y"""
    x,y=P[...,0],P[...,1]; Q=np.asarray(pts,float); n=len(Q); d=np.full(x.shape,1e9); s=np.ones(x.shape)
    for i in range(n):
        a,b=Q[i],Q[i-1]; ex,ey=b-a; wx,wy=x-a[0],y-a[1]; t=np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey+1e-12),0,1); d=np.minimum(d,(wx-ex*t)**2+(wy-ey*t)**2); c1=y>=a[1]; c2=y<b[1]; c3=ex*wy>ey*wx; fl=(c1&c2&c3)|(~c1&~c2&~c3); s=np.where(fl,-s,s)
    return s*np.sqrt(d)
def _torso(P):
    d=smin(sd_ell(P,(0,1.30,-.004),(.172,.205,.110)),sd_ell(P,(0,1.07,0),(.146,.20,.102)),.08); d=smin(d,sd_cap(P,(-.142,1.432,-.008),(.142,1.432,-.008),.052),.05); return smin(d,np.maximum(sd_ell(P,(0,.90,0),(.178,.22,.122)),.795-P[...,1]),.05)
def _jacket(P):
    d=_torso(P)
    for a in 'LR': d=smin(d,sd_cap(P,PH['sh'+a],PH['el'+a],.060,.051),.035); d=smin(d,sd_cap(P,PH['el'+a],PH['ha'+a]*.90+PH['el'+a]*.10,.051,.041),.02)
    r=0
    for a in 'LR': q=np.linalg.norm(P-PH['el'+a],axis=-1); r=r+.0028*np.sin(q*TAU/.034)*np.exp(-(q/.075)**2)
    return np.maximum(d,.795-P[...,1])-r
def _legs(P):
    d=sd_ell(P,(0,.90,0),(.146,.13,.098))
    for a in 'LR': f=PH['fo'+a]; g=smin(sd_cap(P,PH['th'+a],PH['kn'+a],.077,.062),sd_cap(P,PH['kn'+a],f+(0,-.015,0),.062,.054),.02); x=P[...,0]-PH['kn'+a][0]; d=smin(d,g-.004*np.exp(-(x/.008)**2)*(P[...,2]>0),.03)
    return np.maximum(d,.058-P[...,1])
def _shoe(P,a): f=PH['fo'+a]; s=1 if a=='L' else -1; d=smin(sd_ell(P,f+(s*.010,-.045,.075),(.045,.036,.105)),sd_ell(P,f+(0,-.035,-.02),(.040,.045,.052)),.035); return np.maximum(d,.012-P[...,1])
def openhand(P):
    """right hand, wrist at the origin, fingers along -y, thumb towards +z, palm towards +x"""
    d=sd_ell(P,(.002,-.046,.002),(.019,.050,.038)); d=smin(d,sd_cap(P,(0,.012,0),(0,-.03,0),.024,.026),.02)
    for i,(z,l,cu) in enumerate(((.030,.066,.012),(.011,.076,.015),(-.009,.070,.019),(-.027,.054,.024))): m=(.004,-.084-l*.45,z*1.10); d=smin(d,sd_cap(P,(0,-.080,z),m,.0108,.0100),.006); d=smin(d,sd_cap(P,m,(cu,-.084-l,z*1.16),.0100,.0086),.004)
    return smin(d,sd_cap(P,(.004,-.022,.030),(.012,-.072,.066),.0125,.0100),.014)
class Host:
    """1.9 m. root: where he stands (origin at the soles)"""
    def __init__(s,sc,res=.0085):
        s.sc=sc; m=sc.mat; suit=m(CLOTH,'#13442c','#0b2c1c',scale=11,bump=.05,rough=.82,spec=.22,sss=.10,p=(0,0,520,520)); lap=m(CLOTH,'#0d3421','#092417',scale=11,bump=.03,rough=.55,spec=.5,p=(0,0,520,520)); trou=m(CLOTH,'#0f3825','#092619',scale=11,bump=.05,rough=.85,spec=.18,p=(0,0,520,520)); shirt=m(CLOTH,'#f4eee0',scale=14,bump=.02,rough=.8,sss=.2,p=(0,0,600,600)); tie=m(CLOTH,'#2a1014','#1a080c',scale=16,bump=.03,rough=.5,spec=.5,p=(0,0,300,300)); shoe=m(CLAY,'#3c1a10',scale=16,bump=.02,rough=.28,spec=.9,p=(.05,)); skin=m(CLAY,'#ecd2bc',scale=13,bump=.03,rough=.62,spec=.3,sss=.35,p=(.05,)); btn=m(CLAY,'#07160f',rough=.3,spec=.9); ink=m(CLAY,'#1c1512',rough=.35,spec=.8); parts=[]; s.skin=skin
        B=[('hip','hip','chest'),('chest','chest','neck')]+[(j+a,j+a,q+a) for a in 'LR' for j,q in (('sh','el'),('el','ha'),('th','kn'),('kn','fo'))]
        def wts(V):
            R=dict(hip=lambda P:sd_ell(P,(0,.92,0),(.175,.16,.12)),chest=lambda P:sd_ell(P,(0,1.26,0),(.175,.25,.112))); q={'sh':(.060,.051),'el':(.051,.041),'th':(.077,.062),'kn':(.062,.054)}; D=np.stack([R[n](V) if n in R else sd_cap(V,PH[a],PH[b],*q[n[:2]]) for n,a,b in B],1); D=D-D.min(1,keepdims=True); w=np.exp(-(D/.020)**2*.5); w/=w.sum(1,keepdims=True); W=np.zeros((len(w),len(NH))); [W.__setitem__((slice(None),NH.index(b[0])),w[:,i]) for i,b in enumerate(B)]; return W
        def rigid(g,j,mat): W=np.zeros((len(g['V']),len(NH))); W[:,NH.index(j)]=1; parts.append((g,W,mat))
        g=march(_jacket,(-.46,.77,-.16),(.46,1.52,.17),res); parts.append((g,wts(g['V']),suit)); g=march(_legs,(-.24,.04,-.14),(.24,1.02,.14),res); parts.append((g,wts(g['V']),trou))
        def on(poly,off,mat,res=.0042,f=_torso,th=.010,lo=None):
            q=np.asarray(poly,float); a,b=q.min(0)-.012,q.max(0)+.012; g=march(lambda P:np.maximum(np.maximum(f(P)-off,poly2(P,q)),np.maximum(-(f(P)-off+th),.01-P[...,2])),(a[0],a[1],.0),(b[0],b[1],.17),res); W=wts(g['V']); W[:]=0; h=g['V'][:,1]; w=clamp((h-.95)/.22); W[:,NH.index('chest')]=w; W[:,NH.index('hip')]=1-w; parts.append((g,W,mat))
        on([(-.064,1.505),(.064,1.505),(.020,1.21),(.004,1.185),(-.012,1.21)],.0045,shirt); on([(-.017,1.462),(.017,1.462),(.0125,1.425),(-.0125,1.425)],.017,tie,th=.018); on([(-.0125,1.428),(.0125,1.428),(.026,1.235),(.004,1.19),(-.018,1.235)],.0095,tie)
        LP=[(.050,1.512),(.086,1.478),(.098,1.452),(.090,1.440),(.150,1.446),(.128,1.350),(.030,1.165),(.002,1.175)]; on(LP,.0135,lap); on([(-x,y) for x,y in LP],.0125,lap)
        on([(.112,1.292),(.117,1.326),(.127,1.306),(.136,1.334),(.143,1.306),(.152,1.312),(.152,1.292)],.011,shirt,.0034)
        for q in (1,-1): on([(q*.066,.978),(q*.140,.984),(q*.140,.952),(q*.066,.946)],.0085,lap)
        on([(-.047,1.19),(-.043,1.19),(-.056,.80),(-.060,.80)],.004,btn,.0032)
        def surfz(x,y): z=np.linspace(.0,.2,801); d=_torso(np.c_[0*z+x,0*z+y,z]); return z[np.argmax(d>0)]
        for x in (-.052,.052):
            for y in (1.125,1.03,.935): rigid(xf(geo.sphere(.0125,20,1.),T(x,y,surfz(x,y)+.002)@Sc(1,1,.55)),'chest' if y>1.08 else 'hip',btn)
        for a in 'LR':
            h,e=PH['ha'+a],PH['el'+a]; R=frame_to(e-h); rigid(xf(geo.cyl(.0385,.030,30,.006),T(*(h+nrm(e-h)*.012))@R),'el'+a,shirt); rigid(march(lambda P:_shoe(P,a),PH['fo'+a]+(-.08,-.09,-.10),PH['fo'+a]+(.08,.03,.21),.0062),'fo'+a,shoe)
        h,e=PH['haR'],PH['elR']; rigid(xf(march(openhand,(-.05,-.18,-.06),(.06,.05,.09),.0046),T(*h)@turn((0,-1,0),h-e)),'haR',skin); rigid(xf(grip(.019),T(*PH['haL'])),'haL',skin)
        rigid(xf(geo.cyl(.044,.13,30,.01),T(0,1.505,.002)),'neck',skin)
        for q in (1,-1): on([(q*.006,1.468),(q*.052,1.452),(q*.066,1.510),(q*.030,1.528)],.020,shirt,.004,th=.012)
        t=np.linspace(1e-3,np.pi-1e-3,60); g=geo.lathe(np.c_[.152*np.sin(t)*np.sin(t/2)**1.05,.180*np.cos(t)],72,80); V=g['V']; u=clamp((V[:,1]+.02)/.21); V[:,0]+=.034*u**2.2; V[:,2]+=-.012*u**2; g=smooth(dict(g,V=V)); s.C=V3(0,1.714,.006); rigid(xf(g,T(*s.C)@Sc(1.,1.,.95)),'head',skin)
        for x,y,r in ((.050,-.012,.0088),(-.046,-.026,.0088)): rigid(xf(geo.sphere(r,16),T(s.C[0]+x,s.C[1]+y,s.C[2]+.1205-.018*(abs(x)/.05))),'head',ink)
        g=merge(*[withmat(p[0],p[2]) for p in parts]); s.V=g['V']; s.N=g['N']; s.W=np.concatenate([p[1] for p in parts]); s.nb=[np.flatnonzero(s.W[:,i]>1e-4) for i in range(len(NH))]; s.mesh=sc.mesh(g,dyn=True); s.i=sc.inst(s.mesh); s.peb=[sc.inst(sc.mesh(geo.rock(r,i,24,.18,(1,.92,1))),mat=skin) for i,r in enumerate((.030,.021,.024,.013))]
    def pose(s,root,rot,grab={},t=0.):
        M={}; A=root
        for k in NH:
            par=JH[k][0]; R=rot.get(k,np.eye(4)); a=k[-1]
            if k[:2] in ('sh','el','ha') and a in grab:
                H,ax,wt=grab[a]; Mc=M['chest']; S_=PH['sh'+a]; u0=PH['el'+a]-S_; f0=PH['ha'+a]-PH['el'+a]
                if k[:2]=='sh':
                    h=(np.linalg.inv(A@Mc)@np.r_[np.asarray(H,float),1])[:3]
                    if wt<1: q=S_+rot.get('sh'+a,np.eye(4))[:3,:3]@(u0+rot.get('el'+a,np.eye(4))[:3,:3]@f0); h=lerp(q,h,wt)
                    L1,L2=np.linalg.norm(u0),np.linalg.norm(f0); v=h-S_; d=min(np.linalg.norm(v),(L1+L2)*.998); v=nrm(v); sd=1 if a=='L' else -1; po=V3(sd*.8,-.6,-.45); po=nrm(po-v*(po@v)); c=np.clip((L1*L1+d*d-L2*L2)/(2*L1*d),-1,1); E=S_+v*L1*c+po*L1*np.sqrt(1-c*c); R=turn(u0,E-S_); s_h=S_+v*d; tmp=(R,s_h)
                elif k[:2]=='el': R0,s_h=tmp; R=turn(f0,R0[:3,:3].T@(s_h-S_)-u0)
                else: Me=M['el'+a]; W_=(A@Me)[:3,:3]; W_=W_/np.linalg.norm(W_[:,0]); hw=(A@Me@np.r_[PH['ha'+a],1])[:3]; ew=(A@Me@np.r_[PH['el'+a],1])[:3]; y=nrm(ax); z=hw-ew; z=nrm(z-y*(z@y)); Q=np.eye(4); Q[:3,0]=np.cross(y,z); Q[:3,1]=y; Q[:3,2]=z; R=np.eye(4); R[:3,:3]=W_.T@Q[:3,:3]
            L=T(*PH[k])@R@T(*(-PH[k])); M[k]=L if par is None else M[par]@L
        V=np.zeros_like(s.V); N=np.zeros_like(s.N)
        for i,k in enumerate(NH):
            ix=s.nb[i]
            if len(ix): w=s.W[ix,i,None]; V[ix]+=w*(s.V[ix]@M[k][:3,:3].T+M[k][:3,3]); N[ix]+=w*(s.N[ix]@M[k][:3,:3].T)
        N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; s.sc.update(s.mesh,V@A[:3,:3].T+A[:3,3],N@root[:3,:3].T); s.sc.set(s.i,np.eye(4)); s.A=A; s.M=M; H=A@M['head']; c=(H@np.r_[s.C,1])[:3]
        for i,p in enumerate(s.peb): f=(.10,-.075,.13,-.11)[i]; a=t*f*TAU+(2.5,.4,4.4,1.5)[i]; r=(.205,.185,.215,.17)[i]; s.sc.set(p,T(*(c+(r*np.cos(a),(.14,.07,-.03,-.09)[i]+.018*np.sin(t*1.1+i*2),r*np.sin(a)*.8)))@Ry(t*.4+i)@Rx(t*.3))
    def at(s,j,p): return (s.A@s.M[j]@np.r_[np.asarray(p,float),1])[:3]
