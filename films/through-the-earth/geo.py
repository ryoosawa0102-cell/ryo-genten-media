"""Geometry built from code: lathes, tubes, bevelled paper cut-outs, lettering, rocks, SDF bodies."""
import numpy as np, os, functools
import mapbox_earcut as earcut
FONTS=os.environ.get('FILM_FONTS','/tmp/claude-0/s/442179176133/scratchpad/fonts')
def G(V,F,**k): d=dict(V=np.asarray(V,'f8').reshape(-1,3),F=np.asarray(F,'i8').reshape(-1,3)); d.update(k); return d
def fn(V,F): a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; n=np.cross(b-a,c-a); return n
def crease(g,ang=40):
    """split-vertex normals: smooth across edges flatter than ang degrees"""
    V,F=g['V'],g['F']; n=fn(V,F); l=np.linalg.norm(n,axis=1); ok=l>1e-14; F=F[ok]; n=n[ok]; l=l[ok]; M=g.get('M'); M=None if M is None else np.asarray(M)[ok]; u=n/l[:,None]; span=np.ptp(V,axis=0).max()+1e-9
    _,inv=np.unique(np.round(V/span*2e5).astype('i8'),axis=0,return_inverse=True); inv=inv.ravel(); cor=inv[F].ravel(); fi=np.repeat(np.arange(len(F)),3); o=np.argsort(cor,kind='stable'); cs=cor[o]; fs=fi[o]; st=np.flatnonzero(np.r_[True,cs[1:]!=cs[:-1]]); cnt=np.diff(np.r_[st,len(cs)]); N=np.zeros((len(cs),3)); ct=np.cos(np.radians(ang)); area=n
    for k in np.unique(cnt):
        for q in np.array_split(st[cnt==k],max(1,int((cnt==k).sum()*k*k/4e6))):
            ix=q[:,None]+np.arange(k); f=fs[ix]; un=u[f]; d=np.einsum('aik,ajk->aij',un,un)>ct; N[ix]=np.einsum('aij,ajk->aik',d,area[f])
    out=np.empty_like(N); out[o]=N; out/=np.linalg.norm(out,axis=1,keepdims=True)+1e-20
    r=dict(V=V[F.ravel()],F=np.arange(3*len(F)).reshape(-1,3),N=out); 
    for k in ('UV','C'):
        if g.get(k) is not None: r[k]=np.asarray(g[k])[F.ravel()]
    if M is not None: r['M']=M
    key=np.concatenate([np.round(r['V']/span*2e5),np.round(r['N']*500)]+([np.round(r['UV']*1e5)] if 'UV' in r else [])+([np.round(r['C']*1e3)] if 'C' in r else []),axis=1).astype('i8')
    _,a,b=np.unique(key,axis=0,return_index=True,return_inverse=True); b=b.ravel()
    for k in ('V','N','UV','C'):
        if k in r: r[k]=r[k][a]
    r['F']=b[r['F']]; return r
def smooth(g):
    V,F=g['V'],g['F']; n=fn(V,F); N=np.zeros_like(V); [np.add.at(N,F[:,i],n) for i in range(3)]; g=dict(g); g['N']=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-20); return g
def xf(g,m):
    g=dict(g); g['V']=g['V']@m[:3,:3].T+m[:3,3]
    if g.get('N') is not None: n=g['N']@np.linalg.inv(m[:3,:3]); g['N']=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-20)
    if np.linalg.det(m[:3,:3])<0: g['F']=g['F'][:,::-1]
    return g
def withmat(g,m): g=dict(g); g['M']=np.full(len(g['F']),m); return g
def color(g,c): g=dict(g); g['C']=np.broadcast_to(np.asarray(c,float),(len(g['V']),3)).copy(); return g
def merge(*gs):
    gs=[g for x in gs for g in (x if isinstance(x,(list,tuple)) else [x])]; o=0; F=[]; keys=[k for k in ('N','UV','C') if any(g.get(k) is not None for g in gs)]; r={k:[] for k in keys}; V=[]; M=[]
    for g in gs:
        V.append(g['V']); F.append(g['F']+o); o+=len(g['V']); M.append(np.asarray(g.get('M',np.zeros(len(g['F']),int))))
        for k in keys:
            a=g.get(k)
            if a is None: a={'N':lambda:smooth(g)['N'],'UV':lambda:np.zeros((len(g['V']),2)),'C':lambda:np.ones((len(g['V']),3))}[k]()
            r[k].append(a)
    d=dict(V=np.concatenate(V),F=np.concatenate(F),M=np.concatenate(M)); d.update({k:np.concatenate(v) for k,v in r.items()}); return d
def grid(nu,nv,wrapu=False):
    i=np.arange(nu if wrapu else nu-1); j=np.arange(nv-1); I,J=np.meshgrid(i,j); I=I.ravel(); J=J.ravel(); K=(I+1)%nu; a=J*nu+I; b=J*nu+K; c=(J+1)*nu+K; d=(J+1)*nu+I; return np.concatenate([np.c_[a,b,c],np.c_[a,c,d]])
def surf(fn_,nu,nv,wrapu=False,sm=True):
    u=np.arange(nu)/(nu if wrapu else nu-1); v=np.linspace(0,1,nv); U,Vv=np.meshgrid(u,v); P=np.stack(fn_(U,Vv),-1).reshape(-1,3); g=G(P,grid(nu,nv,wrapu),UV=np.c_[U.ravel(),Vv.ravel()]); return smooth(g) if sm else g
def lathe(prof,n=64,ang=35,a0=0,a1=2*np.pi,cap=False):
    """prof: (r,y) points from top to bottom; outward faces"""
    p=np.asarray(prof,float); full=abs(a1-a0-2*np.pi)<1e-6; m=n if full else n+1; t=a0+(a1-a0)*np.arange(m)/n; V=np.stack([p[:,None,0]*np.cos(t),np.broadcast_to(p[:,None,1],(len(p),m)),p[:,None,0]*np.sin(t)],-1).reshape(-1,3); u=np.tile(np.arange(m)/n,len(p)); vv=np.repeat(np.linspace(0,1,len(p)),m); return crease(G(V,grid(m,len(p),full)[:,::-1],UV=np.c_[u,vv]),ang)
def sphere(r=1,n=48,sy=1): t=np.linspace(0,np.pi,n//2+1); return lathe(np.c_[r*np.sin(t),r*sy*np.cos(t)],n,80)
def cyl(r,h,n=48,bev=None,r2=None):
    r2=r if r2 is None else r2; b=min(r,r2,h)*0.08 if bev is None else bev; q=np.linspace(0,np.pi/2,5); top=np.c_[r2-b+b*np.sin(q),h/2-b+b*np.cos(q)]; bot=np.c_[r-b+b*np.cos(q),-h/2+b-b*np.sin(q)]; return lathe(np.r_[[[0,h/2]],top,bot,[[0,-h/2]]],n,50)
def capsule(r,h,n=32,r2=None): r2=r if r2 is None else r2; q=np.linspace(0,np.pi/2,10); return lathe(np.r_[np.c_[r2*np.sin(q),h/2+r2*np.cos(q)],np.c_[r*np.cos(q),-h/2-r*np.sin(q)]],n,80)
def torus(R,r,n=64,m=20): return surf(lambda u,v:((R+r*np.cos(2*np.pi*v))*np.cos(2*np.pi*u),r*np.sin(2*np.pi*v),(R+r*np.cos(2*np.pi*v))*np.sin(2*np.pi*u)),n,m+1,True)
def box(x,y,z,b=0.):
    if b<=0:
        V=np.array([[i,j,k] for i in (-.5,.5) for j in (-.5,.5) for k in (-.5,.5)])*(x,y,z); F=[[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]; return crease(G(V,F),20)
    # rounded: cube-sphere offset
    n=4; s=np.linspace(-1,1,2*n); q=np.where(s<0,-1,1)*np.tan(np.abs(np.where(s<0,s+1/n/2*0,s))*np.pi/4); A=[];Fs=[];o=0; a=np.r_[np.linspace(-1,0,n),np.linspace(0,1,n)]; w=np.r_[-np.ones(n),np.ones(n)]
    for ax in range(3):
        for sg in (-1,1):
            U,W=np.meshgrid(np.arange(2*n),np.arange(2*n)); d=np.zeros((4*n*n,3)); c=np.zeros((4*n*n,3)); u,v=(ax+1)%3,(ax+2)%3; off=np.r_[np.linspace(-1,0,n),np.linspace(0,1,n)]; d[:,ax]=sg; d[:,u]=np.tan(off*np.pi/4)[U.ravel()]; d[:,v]=np.tan(off*np.pi/4)[W.ravel()]; d/=np.linalg.norm(d,axis=1,keepdims=True); c[:,ax]=sg; c[:,u]=w[U.ravel()]; c[:,v]=w[W.ravel()]; P=c*(np.array([x,y,z])/2-b)+d*b; f=grid(2*n,2*n); A.append(P); Fs.append((f if sg>0 else f[:,::-1])+o); o+=len(P)
    return crease(G(np.concatenate(A),np.concatenate(Fs)),50)
def area2(c): x,y=c[:,0],c[:,1]; return 0.5*np.sum(x*np.roll(y,-1)-np.roll(x,-1)*y)
def tri2(contours):
    P=np.concatenate(contours).astype('f8'); r=np.cumsum([len(c) for c in contours]).astype('u4'); return P,earcut.triangulate_float64(P,r).reshape(-1,3).astype('i8')
def inset(c,b):
    e=np.roll(c,-1,0)-c; e/=np.linalg.norm(e,axis=1,keepdims=True)+1e-12; n=np.c_[-e[:,1],e[:,0]]; p=np.roll(n,1,0); m=p+n; m/=np.maximum((m*n).sum(1,keepdims=True),0.35); return c+m*b
def extrude(contours,depth,bev=0.,ang=32,back=True):
    """contours: outer CCW, holes CW, in xy; thickness along z, centred"""
    cs=[]
    for i,c in enumerate(contours):
        c=np.asarray(c,float); k=np.linalg.norm(c-np.roll(c,1,0),axis=1)>1e-7; c=c[k]; cs.append(c)
    # nesting: first contour outer
    fr=[inset(c,bev) for c in cs] if bev>0 else cs; P,T_=tri2(fr); h=depth/2; a=P[T_[:,0]];b=P[T_[:,1]];c=P[T_[:,2]]; s=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]); T_=np.where((s<0)[:,None],T_[:,::-1],T_); V=[np.c_[P,np.full(len(P),h)]]; F=[T_]; o=len(P)
    if back: V.append(np.c_[P,np.full(len(P),-h)]); F.append(T_[:,::-1]+o); o+=len(P)
    for c,f in zip(cs,fr):
        n=len(c); rings=[np.c_[f,np.full(n,h)]]; 
        if bev>0:
            for q in (.35,.7,1.): t=q*np.pi/2; rings.append(np.c_[f+(c-f)*np.sin(t),np.full(n,h-bev+bev*np.cos(t))])
            for q in (1.,.7,.35): t=q*np.pi/2; rings.append(np.c_[f+(c-f)*np.sin(t),np.full(n,-h+bev-bev*np.cos(t))])
        rings.append(np.c_[f,np.full(n,-h)]); V+=rings; F.append(grid(n,len(rings),True)[:,::-1]+o); o+=n*len(rings)
    return crease(G(np.concatenate(V),np.concatenate(F)),ang)
def group(contours):
    """split a contour soup into [outer,holes...] sets"""
    cs=[c if area2(c)>0 else c[::-1] for c in contours]; from_=[]; 
    def inside(p,c): x,y=p; a=c; b=np.roll(c,-1,0); k=(a[:,1]>y)!=(b[:,1]>y); xs=(b[:,0]-a[:,0])*(y-a[:,1])/np.where(b[:,1]==a[:,1],1e-12,b[:,1]-a[:,1])+a[:,0]; return (k&(x<xs)).sum()%2==1
    dep=[sum(inside(c[0],d) for j,d in enumerate(cs) if j!=i) for i,c in enumerate(cs)]; out=[]
    for i,c in enumerate(cs):
        if dep[i]%2==0: out.append([c]+[d[::-1] for j,d in enumerate(cs) if dep[j]==dep[i]+1 and inside(d[0],c)])
    return out
@functools.lru_cache(None)
def _font(path,wght):
    from fontTools.ttLib import TTFont
    f=TTFont(path)
    if wght and 'fvar' in f:
        from fontTools.varLib.instancer import instantiateVariableFont; f=instantiateVariableFont(f,{'wght':wght})
    return f,f.getGlyphSet(),f.getBestCmap(),f['head'].unitsPerEm
@functools.lru_cache(None)
def glyph(path,wght,ch,seg=10):
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    f,gs,cm,u=_font(path,wght); nm=cm.get(ord(ch)); 
    if nm is None: return [],0.3
    p=DecomposingRecordingPen(gs); gs[nm].draw(p); out=[];cur=[]
    for op,a in p.value:
        if op=='moveTo': cur=[np.array(a[0],float)]
        elif op=='lineTo': cur.append(np.array(a[0],float))
        elif op=='qCurveTo':
            pts=[np.array(q,float) for q in a]; 
            for i in range(len(pts)-1):
                e=pts[i+1] if i==len(pts)-2 else (pts[i]+pts[i+1])/2; s0=cur[-1]; t=np.linspace(0,1,seg+1)[1:,None]; cur+=list((1-t)**2*s0+2*t*(1-t)*pts[i]+t*t*e)
        elif op=='curveTo': s0=cur[-1]; b,c,e=[np.array(q,float) for q in a]; t=np.linspace(0,1,seg+1)[1:,None]; cur+=list((1-t)**3*s0+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*e)
        elif op in('closePath','endPath'):
            c=np.array(cur); 
            if len(c)>2 and np.allclose(c[0],c[-1]): c=c[:-1]
            if len(c)>2: out.append(c/u)
    from shapely.geometry import Polygon; from shapely.ops import unary_union
    # variable fonts draw glyphs from overlapping strokes: rebuild by nonzero winding
    pos=[Polygon(c).buffer(0) for c in out if area2(c)<0]; neg=[Polygon(c).buffer(0) for c in out if area2(c)>0]
    if sum(q.area for q in pos)<sum(q.area for q in neg): pos,neg=neg,pos
    sh=unary_union(pos); sh=sh.difference(unary_union(neg)) if neg else sh; sh=sh.simplify(.0004); sets=[]
    for q in (sh.geoms if hasattr(sh,'geoms') else [sh]):
        if q.area<1e-6: continue
        o=np.array(q.exterior.coords)[:-1]; o=o if area2(o)>0 else o[::-1]; hs=[np.array(h.coords)[:-1] for h in q.interiors]; sets.append([o]+[h if area2(h)<0 else h[::-1] for h in hs])
    return sets,gs[nm].width/u
def text(s,size=1.,depth=.2,bev=.012,font='Jost.ttf',wght=700,track=0.,align='c'):
    """extruded lettering; baseline at y=0, facing +z"""
    path=os.path.join(FONTS,font); x=0; parts=[]
    for ch in s:
        gl,w=glyph(path,wght,ch); parts+=[extrude([c*size+(x,0) for c in g],depth,bev*size) for g in gl]; x+=(w+track)*size
    x-=track*size; g=merge(*parts); g['V'][:,0]-={'c':x/2,'l':0,'r':x}[align]; g['w']=x; return g
def tube(P,r,n=12,cap=True):
    P=np.asarray(P,float); m=len(P); r=np.broadcast_to(r,m); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-12; u=np.array([0,0,1.]) if abs(t[0,2])<.9 else np.array([1.,0,0]); U=[]
    for k in range(m): u=u-t[k]*np.dot(u,t[k]); u/=np.linalg.norm(u)+1e-12; U.append(u.copy())
    U=np.array(U); W=np.cross(t,U); a=2*np.pi*np.arange(n)/n; V=(P[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*U[:,None]+np.sin(a)[None,:,None]*W[:,None])).reshape(-1,3); F=grid(n,m,True); 
    if cap: o=len(V); V=np.r_[V,P[:1],P[-1:]]; i=np.arange(n); F=np.r_[F,np.c_[np.full(n,o),(i+1)%n,i],np.c_[np.full(n,o+1),(m-1)*n+i,(m-1)*n+(i+1)%n]]
    return crease(G(V,F),60)
# ---------- noise for shaping ----------
def _h(i,j,k,s): x=(i*73856093)^(j*19349663)^(k*83492791)^(s*2654435761); x&=0xffffffff; x^=x>>15; x=(x*0x2c1b3c6d)&0xffffffff; x^=x>>12; x=(x*0x297a2d39)&0xffffffff; x^=x>>15; return x/4294967296.
def noise(P,seed=0):
    P=np.asarray(P,float); f=np.floor(P); i=f.astype('i8'); u=P-f; u=u*u*u*(u*(u*6-15)+10); r=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): r=r+_h(i[...,0]+a,i[...,1]+b,i[...,2]+c,seed)*np.where(a,u[...,0],1-u[...,0])*np.where(b,u[...,1],1-u[...,1])*np.where(c,u[...,2],1-u[...,2])
    return r
def fbm(P,o=4,seed=0):
    s=0;a=.5;P=np.asarray(P,float)
    for i in range(o): s=s+a*(noise(P,seed+i)-.5); a*=.5; P=P*2.03+9.1
    return s
def rock(r=1.,seed=0,n=40,rough=.35,sq=(1,1,1)):
    g=sphere(1.,n); d=g['V']/np.linalg.norm(g['V'],axis=1,keepdims=True); h=1+rough*fbm(d*1.3+seed*3.1,3,seed)*1.6; rs=np.random.default_rng(seed)
    for _ in range(9): c=rs.normal(size=3); c/=np.linalg.norm(c); k=rs.uniform(.72,.95); h=np.minimum(h,k/np.maximum(d@c,1e-3))
    g=dict(V=d*h[:,None]*r*np.array(sq),F=g['F']); return crease(g,28)
# ---------- signed distance bodies ----------
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def sd_cap(P,a,b,r0,r1=None):
    a=np.asarray(a,float);b=np.asarray(b,float); r1=r0 if r1 is None else r1; ba=b-a; t=np.clip(((P-a)@ba)/(ba@ba+1e-12),0,1); return np.linalg.norm(P-a-t[...,None]*ba,axis=-1)-(r0+(r1-r0)*t)
def sd_ell(P,c,r): r=np.asarray(r,float); q=(P-np.asarray(c,float)); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-9)
def sd_box(P,c,h,r=0.): q=np.abs(P-np.asarray(c,float))-np.asarray(h,float)+r; return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def march(f,lo,hi,res):
    from skimage.measure import marching_cubes
    lo=np.asarray(lo,float);hi=np.asarray(hi,float); n=np.ceil((hi-lo)/res).astype(int)+1; ax=[lo[i]+res*np.arange(n[i]) for i in range(3)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1); d=np.empty(P.shape[:3],'f4')
    for i in range(0,n[0],16): d[i:i+16]=f(P[i:i+16])
    v,fc,_,_=marching_cubes(d,0.,spacing=(res,)*3); v=v+lo; e=res*.7; N=np.stack([f(v+np.eye(3)[i]*e)-f(v-np.eye(3)[i]*e) for i in range(3)],-1); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; g=G(v,fc,N=N)
    if (np.einsum('ij,ij->i',fn(v,fc),N[fc[:,0]])).mean()<0: g['F']=g['F'][:,::-1]
    return g
