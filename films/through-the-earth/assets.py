"""Models: the paper globe, the cut-open Earth, and everything that stands on tables, beaches and ice."""
import json,os
from looks import *
SCRATCH=os.environ.get('FILM_SCRATCH','/tmp/claude-0/s/442179176133/scratchpad'); CACHE=SCRATCH+'/cache'; os.makedirs(CACHE,exist_ok=True)
def ll(lat,lon,r=1.): a,b=np.radians(lat),np.radians(lon); return np.stack([r*np.cos(a)*np.cos(b),r*np.sin(a)*np.ones_like(b),-r*np.cos(a)*np.sin(b)],-1)
def cached(name,fn):
    p=f'{CACHE}/{name}.npz'
    if not os.path.exists(p): g=fn(); q=p+f'.{os.getpid()}.npz'; np.savez(q,**{k:v for k,v in g.items() if v is not None}); os.replace(q,p)
    z=np.load(p); return {k:z[k] for k in z.files}
# ---------- land from Natural Earth ----------
@functools.lru_cache(None)
def landpolys(minarea=.08):
    from shapely.geometry import shape,Polygon,box as sbox
    out=[]
    for f in json.load(open(SCRATCH+'/data/land50.geojson'))['features']:
        g=shape(f['geometry'])
        for p in (g.geoms if hasattr(g,'geoms') else [g]):
            p=p.simplify(.10).buffer(0)
            for q in (p.geoms if hasattr(p,'geoms') else [p]):
                if q.area>minarea: out.append(q)
    return out
def subdiv(P2,F,mx=3.2):
    """split triangles (lon,lat) until no edge is longer than mx degrees on the sphere; edges are judged alone, so no cracks"""
    P2=np.asarray(P2,float); F=np.asarray(F); lim=np.cos(np.radians(mx))
    for _ in range(12):
        V=ll(P2[:,1],P2[:,0]); E=np.stack([F,np.roll(F,-1,1)],2); lg=(V[E[...,0]]*V[E[...,1]]).sum(-1)<lim
        if not lg.any(): break
        ue,inv=np.unique(np.sort(E[lg],1),axis=0,return_inverse=True); M=np.full(F.shape,-1); M[lg]=len(P2)+inv.ravel(); P2=np.r_[P2,P2[ue].mean(1)]; n=lg.sum(1); out=[F[n==0]]
        for r in range(3): # rotate so that the pattern starts at edge 0
            g=np.roll(F,-r,1); m=np.roll(M,-r,1); l=np.roll(lg,-r,1); a,b,c=g.T; x,y,z=m.T
            q=(n==1)&l[:,0]; out+=[np.c_[a,x,c][q],np.c_[x,b,c][q]]; q=(n==2)&l[:,0]&l[:,1]; out+=[np.c_[x,b,y][q],np.c_[a,x,y][q],np.c_[a,y,c][q]]
            if r==0: q=n==3; out+=[np.c_[a,x,z][q],np.c_[x,b,y][q],np.c_[z,y,c][q],np.c_[x,y,z][q]]
        F=np.concatenate(out)
    return P2,F
def paper(polys,h=.014,seed=2,mx=3.2,floor=.997,tones=.05):
    """raised cut-outs on the unit globe from polygons in lon/lat"""
    parts=[]; r=np.random.default_rng(seed)
    for p in polys:
        rings=[np.array(q.coords)[:-1] for q in [p.exterior]+list(p.interiors)]; rings=[(q if (geo.area2(q)>0)==(i==0) else q[::-1]) for i,q in enumerate(rings)]; dens=[]
        for q in rings:
            o=[]
            for a,b in zip(q,np.roll(q,-1,0)): n=max(1,int(np.ceil(np.hypot(*(b-a))/2.5))); o+=[a+(b-a)*k/n for k in range(n)]
            dens.append(np.array(o))
        P,F=geo.tri2(dens); a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; s=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]); F=np.where((s<0)[:,None],F[:,::-1],F); P2,F=subdiv(P,F,mx); V=ll(P2[:,1],P2[:,0]); tone=1+r.normal()*tones
        parts.append(G(V*(1+h),F,N=V,UV=P2/360.,C=np.full((len(V),3),tone)))
        for q in dens:
            o=ll(q[:,1],q[:,0]); n=len(o); t=np.roll(o,-1,0)-np.roll(o,1,0); nn=np.cross(t,o); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; V2=np.r_[o*(1+h),o*floor]; f=geo.grid(n,2,True); parts.append(G(V2,f[:,::-1],N=np.r_[nn,nn],UV=np.tile(q/360.,(2,1)),C=np.full((2*n,3),.80*tone)))
    return merge(*parts)
def isice(p): return p.centroid.y<-62 or (p.centroid.y>72 and -75<p.centroid.x<-10) or (p.area>500 and -60<p.centroid.x<-25 and p.centroid.y>60)
def land_geo(h=.014,pick=None,**k): return paper([p for p in landpolys() if pick is None or isice(p)==(pick=='ice')],h,**k)
@functools.lru_cache(None)
def antipolys():
    """land that has land exactly behind it"""
    from shapely.ops import unary_union; from shapely.affinity import translate,scale; from shapely.geometry import box as sbox
    U=unary_union([p.buffer(0) for p in landpolys(.02)]); w=U.intersection(sbox(-180,-90,0,90)); e=U.intersection(sbox(0,-90,180,90)); A=scale(unary_union([translate(w,180),translate(e,-180)]),1,-1,origin=(0,0)); I=U.intersection(A.buffer(0)); return [q for q in I.geoms if q.geom_type=='Polygon' and q.area>.25]
def antishare():
    m=landmask(); w=np.cos(np.radians(90-(np.arange(m.shape[0])+.5)/m.shape[0]*180))[:,None]; a=np.roll(m[::-1],m.shape[1]//2,1); return (m*a*w).sum()/(m*w).sum(),(m*w).sum()/(w.sum()*m.shape[1])
@functools.lru_cache(None)
def landmask(w=2048,h=1024):
    from PIL import Image,ImageDraw
    im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im)
    for p in landpolys(.0): 
        d.polygon([((x+180)/360*w,(90-y)/180*h) for x,y in p.exterior.coords],fill=255)
        for q in p.interiors: d.polygon([((x+180)/360*w,(90-y)/180*h) for x,y in q.coords],fill=0)
    return np.asarray(im)>127
class Globe:
    """paper Earth of radius 1; place() moves everything on it together"""
    def __init__(s,sc,sea='#1d5f8f',land='#ecdcb4',ice='#f6fbff',h=.014,mask=7):
        m=sc.mat; s.sc=sc; s.sea=m(CLAY,sea,scale=7,bump=.05,rough=.55,spec=.35,p=(.22,)); s.land=m(CLAY,land,scale=9,bump=.10,rough=.9,spec=.05,p=(.16,),flags=VCOL); s.ice=m(CLAY,ice,scale=9,bump=.08,rough=.7,spec=.1,sss=.2,p=(.08,),flags=VCOL)
        s.i=[sc.inst(sc.mesh(geo.sphere(1.,160)),mat=s.sea,mask=mask),sc.inst(sc.mesh(cached(f'land{h}',lambda:land_geo(h,'land'))),mat=s.land,mask=mask),sc.inst(sc.mesh(cached(f'ice{h}',lambda:land_geo(h,'ice'))),mat=s.ice,mask=mask)]; s.kids=[]
    def add(s,i,m): s.kids.append([i,m]); return len(s.kids)-1
    def pin(s,i,lat,lon,h=0.,m=None,k=1.):
        """stand instance i on the surface, its +y pointing up"""
        n=ll(lat,lon); e=ll(0,lon+90); M=np.eye(4); M[:3,1]=n; M[:3,0]=e; M[:3,2]=np.cross(e,n); M[:3,3]=n*(1+h); M=M@Sc(k)@(np.eye(4) if m is None else m); return s.add(i,M)
    def place(s,M):
        s.M=M
        for i in s.i: s.sc.set(i,M)
        for i,m in s.kids: s.sc.set(i,M@m)
# ---------- the Earth cut open ----------
RAD=dict(crust=1.,oliv=.9937,ring=.9356,brid=.8964,outer=.5462,inner=.1916)
def halfring(r0,r1,az,off,sgn,nt=150,nr=18):
    """cut face in the half plane at azimuth az: a half annulus from pole to pole, moved off outwards"""
    n=np.array([-np.sin(az),0,np.cos(az)])*sgn; d=np.array([np.cos(az),0,np.sin(az)]); f=lambda u,v:tuple(np.moveaxis((np.sin(u*np.pi)*(r0+(r1-r0)*v))[...,None]*d+(np.cos(u*np.pi)*(r0+(r1-r0)*v))[...,None]*np.array([0,1.,0])+off*n,-1,0)); g=geo.surf(f,nt,nr,sm=False); g['N']=np.tile(n,(len(g['V']),1)); 
    if (geo.fn(g['V'],g['F'])@n).mean()<0: g['F']=g['F'][:,::-1]
    return g
def halfband(r,az,o0,o1,sgn,nt=150):
    n=np.array([-np.sin(az),0,np.cos(az)])*sgn; d=np.array([np.cos(az),0,np.sin(az)]); f=lambda u,v:tuple(np.moveaxis((np.sin(u*np.pi)*r)[...,None]*d+(np.cos(u*np.pi)*r)[...,None]*np.array([0,1.,0])+(o0+(o1-o0)*v)[...,None]*n,-1,0)); return geo.surf(f,nt,2)
class CutEarth:
    """three quarters of a planet: a wedge of 90 degrees (towards +x and +z) is taken out down to the axis. South can be on top"""
    def __init__(s,sc,south=True,step=.010,tunnel=.014,outside=True,looks=None):
        m=sc.mat; s.sc=sc; s.G=[]; c=dict(crust=m(CLAY,'#8a5f3c',scale=30,bump=.05,p=(.3,)),oliv=m(GRAIN,'#7fbf38','#3c8a26','#d6f27a',scale=42,bump=.02,rough=.35,spec=.5,p=(.5,.0),emit=.10),ring=m(GRAIN,'#2f72f0','#123fb4','#8cc6ff',scale=46,bump=.02,rough=.3,spec=.6,p=(.5,.0),emit=.16),brid=m(GRAIN,'#9a5628','#6a3218','#c88440',scale=24,bump=.03,rough=.45,spec=.4,p=(.45,.25),ecol='#ff6a1a',emit=.06),outer=m(MOLTEN,scale=5.5,bump=.05,rough=.4,spec=.3,p=(.74,.35),emit=.40),inner=m(CRYSTAL,'#fff0d2','#ffd9a0',scale=16,rough=.3,spec=.6,p=(.4,.6),ecol='#ffd9a0',emit=.9)); s.c=c; c.update(looks or {}); K=list(RAD); s.mesh={}
        parts=[]
        for j,k in enumerate(K):
            r1=RAD[k]; r0=RAD[K[j+1]] if j+1<len(K) else 0.; o=step*j; q=[halfring(max(r0-.004,tunnel*.0),r1,0.,o,1),halfring(max(r0-.004,0),r1,np.pi/2,o,-1)]
            if j: q+=[halfband(r1,0.,o-step,o,1),halfband(r1,np.pi/2,o-step,o,-1)]
            s.mesh[k]=sc.mesh(merge(*q)); s.G.append(sc.inst(s.mesh[k],mat=c[k]))
        s.lid=[]
        if outside:
            sea=m(CLAY,'#1d5f8f',scale=7,bump=.05,rough=.55,spec=.35,p=(.22,)); land=m(CLAY,'#ecdcb4',scale=9,bump=.10,rough=.9,p=(.16,),flags=VCOL); ice=m(CLAY,'#f6fbff',scale=9,bump=.08,rough=.7,sss=.2,p=(.08,),flags=VCOL); lon=0.
            sph=geo.lathe(np.c_[np.sin(np.linspace(1e-4,np.pi-1e-4,90)),np.cos(np.linspace(1e-4,np.pi-1e-4,90))],120,80,np.pi/2,2*np.pi); s.G.append(sc.inst(sc.mesh(sph),mat=sea))
            def cutland(kind,rot):
                g=cached(f'land0.014' if kind=='land' else 'ice0.014',lambda:land_geo(.014,kind)); R_=(Rx(np.pi) if south else np.eye(4))@Ry(rot); g=xf(dict(V=g['V'],F=g['F'],N=g['N'],UV=g['UV'],C=g['C']),R_); V=g['V']; ok=~((V[:,0]>0)&(V[:,2]>0)); f=g['F'][ok[g['F']].all(1)]; return dict(g,F=f)
            s.G+=[sc.inst(sc.mesh(cutland('land',2.2)),mat=land),sc.inst(sc.mesh(cutland('ice',2.2)),mat=ice)]
        s.kids=[]; s.M=np.eye(4); s.south=south
    def add(s,i,m): s.kids.append([i,m]); return len(s.kids)-1
    def place(s,M):
        s.M=M
        for i in s.G: s.sc.set(i,M)
        for i,m in s.kids: s.sc.set(i,M@m)
    def pt(s,p): return (s.M@np.r_[np.asarray(p,float),1])[:3]
    FRONT=np.array([1,0,1])/np.sqrt(2)
def studio(sc,col='#10202c',glow='#23485c',R=9.,y=-1.35,bump=.04,floor=True,k=.55):
    """a dark seamless room: the floor curves up into the wall"""
    m=sc.mat(CLAY,col,scale=1.4,bump=bump,rough=.9,p=(.10,)); a=np.linspace(0,np.pi/2,14); p=np.r_[[[R,y+R*1.8]],np.c_[R*.6+R*.4*np.cos(a),y+R*.4-R*.4*np.sin(a)],[[R*.3,y],[.001,y]]]
    if floor: g=geo.lathe(p,72,80); g['F']=g['F'][:,::-1]; g['N']=-g['N']; sc.inst(sc.mesh(g),mat=m)
    sc.env(col,glow,col,k=k); return m
def follow(sc,p,at,key=40.,rim=26.,kc='#ffe2b8',rc='#6ea8ff',side=1.,up=(0,1,0),kr=.25,fill=1.):
    """studio light that travels with the camera: warm key beside it, cool rim from behind the subject"""
    p=np.asarray(p,float); at=np.asarray(at,float); f=at-p; d=np.linalg.norm(f); f/=d; r=np.cross(f,up); r/=np.linalg.norm(r)+1e-9; u=np.cross(r,f); k=(d/3.)**2
    sc.light(0,'point',pos=at-f*d*.62+(-r*side*.62+u*.72)*d*.75,col=kc,power=key*k,rad=kr*d/3); sc.light(1,'point',pos=at+f*d*.75+(r*side*.8+u*.45)*d*.7,col=rc,power=rim*k,rad=.3*d/3); sc.light(2,'point',pos=at-f*d*.55+(r*side*.95-u*.25)*d*.8,col=rc,power=key*.16*k*fill,rad=.4*d/3,shadow=0,vol=0)
def gcam(lat,lon,d): return ll(lat,lon,d)
def anti(p): return (-p[0],p[1]+180 if p[1]<0 else p[1]-180)
class GlassGlobe:
    """a see-through Earth: glass sea, paper land"""
    def __init__(s,sc,land='#ecdcb4',ice='#f6fbff',tint='#d8f0ff',h=.010,emit=.0,ecol='#ffe0a0'):
        m=sc.mat; s.sc=sc; s.land=m(CLAY,land,scale=9,bump=.10,rough=.9,spec=.05,p=(.16,),flags=VCOL,sss=.3,emit=emit,ecol=ecol); s.ice=m(CLAY,ice,scale=9,bump=.08,rough=.7,spec=.1,sss=.3,p=(.08,),flags=VCOL,emit=emit,ecol=ecol); g=m(CLAY,tint,flags=GLASS)
        s.i=[sc.inst(sc.mesh(cached(f'land{h}',lambda:land_geo(h,'land'))),mat=s.land),sc.inst(sc.mesh(cached(f'ice{h}',lambda:land_geo(h,'ice'))),mat=s.ice)]; s.glass=sc.inst(sc.mesh(geo.sphere(.996,120)),mat=g,mask=1); s.kids=[]
    def add(s,i,m): s.kids.append([i,m]); return len(s.kids)-1
    pin=None
    def place(s,M):
        s.M=M
        for i in s.i+[s.glass]: s.sc.set(i,M)
        for i,m in s.kids: s.sc.set(i,M@m)
GlassGlobe.pin=Globe.pin
def onglobe(lat,lon,h=0.,k=1.,spin=0.):
    n=ll(lat,lon); e=ll(0,lon+90); M=np.eye(4); M[:3,1]=n; M[:3,0]=e; M[:3,2]=np.cross(e,n); M[:3,3]=n*(1+h); return M@Ry(spin)@Sc(k)
def needle(sc,L=2.72,r=.011,head='#d8321f'):
    """a long brass pin, tip at the origin, head at +y"""
    br=sc.mat(METAL,'#e8b860','#b07c34',metal=1,rough=.2,spec=1,scale=20,bump=.01); hd=sc.mat(CLAY,head,scale=16,bump=.02,rough=.25,spec=.9,p=(.05,)); return sc.inst(sc.mesh(merge(withmat(geo.lathe([(0,L),(r,L),(r,.12),(0,0)],20,30),br),withmat(xf(geo.sphere(.052,28),T(0,L,0)),hd))))
def needle_at(p,tip): n=ll(*p); return T(*(n*tip))@frame_to(n)
def droplets(t,t0,n,at,nrm,seed=0,v=.9,sp=.35,g=2.2,r=(.004,.012),col='#bfe8ff',dt=1/24,life=1.,k=1.3):
    """a splash (or a spray of sparks) thrown up along nrm"""
    x=t-t0
    if x<0 or x>life: return None
    q=np.random.default_rng(seed); nrm=np.asarray(nrm,float); d=q.normal(size=(n,3)); d-=nrm*(d@nrm)[:,None]; vel=nrm*v*q.uniform(.3,1,(n,1))+d*sp*q.uniform(.2,1,(n,1)); f=lambda y:np.asarray(at)+vel*y-nrm*g*y*y*.5; ok=((f(x)-np.asarray(at))@nrm)>-.004
    return particles(f(x)[ok],f(max(0,x-dt))[ok],q.uniform(*r,n)[ok]*(1-.6*x/life),srgb(col)*k*q.uniform(.6,1.2,(n,1))[ok],.95) if ok.any() else None
def rings(sc,mat,n=3):
    m=sc.mesh(geo.torus(1.,.028,64,8)); return [sc.inst(m,T(0,-99,0),mat=mat) for _ in range(n)]
def rings_at(sc,I,M,t,t0,size=.16,per=.55,life=1.7):
    """ripples running outwards from a point"""
    for j,i in enumerate(I): x=((t-t0-j*per)%(per*len(I)))/life if t>t0+j*per else -1; sc.set(i,M@T(0,-.012*max(0,x-.6)/.4 if x>=0 else -99,0)@Sc(size*(.1+.9*max(x,0)),size*(1-max(0,x)**2)+.001,size*(.1+.9*max(x,0))))
def bread_geo(d=.17):
    c=spline(np.array([(-.42,-.485,0),(0,-.5,0),(.42,-.485,0),(.475,-.40,0),(.45,0,0),(.46,.18,0),(.545,.31,0),(.47,.46,0),(.25,.525,0),(0,.505,0),(-.25,.525,0),(-.47,.46,0),(-.545,.31,0),(-.46,.18,0),(-.45,0,0),(-.475,-.40,0)]),90)[:,:2]; q=geo.inset(c,.052); cr=geo.extrude([q],d*.95,.012); V=cr['V']; f=np.abs(cr['N'][:,2])>.8; cr['V'][:,2]+=np.sign(V[:,2])*f*.012*(geo.fbm(V*9,3,2)); return cr,geo.extrude([c,q[::-1]],d,.014)
def bread(sc):
    cr,cs=bread_geo(); a=sc.mat(CLAY,'#fff3d6',scale=9,bump=.45,rough=.95,sss=.3,p=(.10,)); b=sc.mat(CLAY,'#9a5520',scale=6,bump=.12,rough=.7,spec=.2,p=(.25,)); return sc.mesh(merge(withmat(cr,a),withmat(cs,b)))
def peg_geo(coat='#c8452f',skin='#e9b98c',hat='#26303a'):
    """a small wooden person, feet at the origin, facing +z, height 1"""
    return merge(color(geo.lathe([(0,.66),(.09,.655),(.15,.60),(.18,.50),(.24,.06),(.24,.02),(.21,0),(0,0)],36,40),srgb(coat)),color(xf(geo.sphere(.135,30),T(0,.79,0)),srgb(skin)),color(xf(geo.lathe([(0,.16),(.10,.15),(.13,.10),(.145,.02),(.21,.01),(.21,-.01),(0,-.01)],32,40),T(0,.855,-.01)@Rx(-.12)),srgb(hat)),*[color(xf(geo.capsule(.045,.22,16),T(.19*q,.46,.10)@Rx(-.75)@Rz(.18*q)),srgb(coat)*.85) for q in (-1,1)],*[color(xf(geo.sphere(.016,10),T(.045*q,.80,.128)),(.02,.015,.01)) for q in (-1,1)])
def label(sc,s,size,col='#f4ecd8',depth=.03,font='Jost.ttf',wght=600,track=.02,emit=.0,mat=None,align='c'):
    """raised lettering; returns (instance, width)"""
    g=geo.text(s,size,size*depth*4,.012,font,wght,track,align); m=mat if mat is not None else sc.mat(CLAY,col,scale=6/size*.2,bump=.02,rough=.5,spec=.3,p=(.05,),ecol=col,emit=emit); return sc.inst(sc.mesh(g),mat=m),g['w']
def rope(P,r=.01,n=60): return geo.tube(spline(P,n),r,8)
def tree(seed=0,h=1.):
    r=np.random.default_rng(seed); g=[color(xf(cyl_(.05*h,.3*h),T(0,.15*h,0)),srgb('#7a5030'))]
    for i in range(3): g.append(color(xf(geo.lathe([(0,.5*h),(.30*h*(1-.22*i),0),(0,.02)],14,20),T(0,(.22+.22*i)*h,0)@Ry(r.uniform(0,6))),srgb('#3f7a3a')*r.uniform(.8,1.2)))
    return merge(*g)
def cyl_(r,h,n=20,b=None): return geo.cyl(r,h,n,b)
def house(seed=0,wall='#f0e2c4',roof='#c8452f',w=.7,h=.55,d=.6):
    g=[color(xf(geo.box(w,h,d),T(0,h/2,0)),srgb(wall)),color(xf(geo.extrude([np.array([(-w*.62,0),(w*.62,0),(0,h*.75)])],d*1.16,.0),T(0,h,0)),srgb(roof)),color(xf(geo.box(w*.22,h*.5,.02),T(-w*.18,h*.25,d/2)),srgb('#6b4226')),color(xf(geo.box(w*.22,h*.28,.02),T(w*.2,h*.58,d/2)),srgb('#ffe9a8')),color(xf(geo.box(w*.12,h*.5,w*.12),T(w*.26,h*1.42,0)),srgb('#9a4a34'))]; return merge(*g)
def boat(s=1.):
    """folded paper boat"""
    P=np.array([(-1,.42,0),(1,.42,0),(-.5,0,.0),(.5,0,.0),(-.55,.30,.34),(.55,.30,.34),(-.55,.30,-.34),(.55,.30,-.34),(0,.95,0),(-.42,.25,0),(.42,.25,0)],float)*s; F=[(0,2,4),(2,3,5),(2,5,4),(3,1,5),(0,6,2),(2,7,3),(2,6,7),(3,7,1),(9,10,8),(10,9,8)]; return crease(G(P,F),10)
def stars(n,seed=0,ymin=-1.,R=900.,r=(.5,1.5),k=1.):
    q=np.random.default_rng(seed); d=q.normal(size=(int(n*2.2),3)); d/=np.linalg.norm(d,axis=1,keepdims=True); d=d[d[:,1]>ymin][:n]; b=q.pareto(2.2,len(d))*.45+.18; hue=q.random(len(d))[:,None]; c=(np.array([1.,.86,.72])*(1-hue)+np.array([.75,.86,1.])*hue)*np.minimum(b,3.5)[:,None]*k; return d*R,-(q.uniform(*r,len(d))*np.minimum(1.25,.65+.25*b)),c
def starparts(st,cam,rot=None,k=1.,cam0=None):
    d,r,c=st; d=d if rot is None else d@rot[:3,:3].T; return particles(d+np.asarray(cam,float),d+np.asarray(cam if cam0 is None else cam0,float),r,c*k,1.,True)
# ---------- the beach (1 unit = 10 cm) ----------
def cloud(seed,n=16,w=30):
    r=np.random.default_rng(seed); g=[]; 
    for i in range(n): x=r.normal()*.42; q=np.exp(-(x*1.6)**2); g.append(xf(geo.sphere(1.,18),T(x*w,q*w*.10*r.uniform(.2,1),r.normal()*w*.12)@Sc(w*(.09+.13*q)*r.uniform(.7,1.2),w*(.06+.10*q)*r.uniform(.7,1.1),w*.10)))
    return merge(*g)
def spade_geo():
    """toy spade, blade tip at the origin, handle up"""
    u,v=np.meshgrid(np.linspace(-1,1,17),np.linspace(0,1,21)); w=.86*np.minimum(1,np.sqrt(clamp(v*3.2+.02))); x=u*w; y=v*2.1; z=.22*(u*u)-.10*np.sin(v*np.pi); P=np.stack([x,y,z],-1).reshape(-1,3); f=geo.grid(17,21); N=smooth(G(P,f))['N']; bl=crease(G(np.r_[P+N*.045,P-N*.045],np.r_[f,f[:,::-1]+len(P)]),50); rim=[(-.86,2.1,.22)]
    return merge(bl,xf(geo.box(1.72,.10,.34,.04),T(0,2.1,.06)),xf(geo.tube([(0,1.5,-.02),(0,3.2,0),(0,5.3,0)],[.13,.14,.13],14),np.eye(4)),geo.tube(spline([(0,5.2,0),(-.42,5.42,0),(-.62,5.95,0),(-.30,6.32,0),(.30,6.32,0),(.62,5.95,0),(.42,5.42,0),(0,5.2,0)],40),.13,12))
def star2(r0,r1,n=5): a=np.pi/2+np.arange(2*n)*np.pi/n; r=np.where(np.arange(2*n)%2==0,r0,r1); return np.c_[r*np.cos(a),r*np.sin(a)]
class Beach:
    def __init__(s,sc,R0=1.15,sun=(-.42,.36,-.80)):
        m=sc.mat; s.sc=sc; s.R0=R0; s.sun=sun; s.msand=m(SAND,'#e6c48c','#cfa066','#7d5530',scale=11,bump=.55,rough=.95,spec=.05,p=(-1.9,-.35)); q=np.random.default_rng(4)
        s.rad=np.r_[np.linspace(.0,.8,8),np.linspace(.9,1.5,14),np.linspace(1.6,4.5,26),np.geomspace(4.9,170,58)]*R0/1.15; s.na=220; a=np.arange(s.na)*TAU/s.na; Rr,A=np.meshgrid(s.rad,a,indexing='ij'); s.X=Rr*np.cos(A); s.Z=Rr*np.sin(A); s.Rr=Rr; s.A=A; P=np.stack([s.X,0*s.X,s.Z],-1)
        s.base=.10*geo.fbm(P*.35,3,1)*2+.05*geo.fbm(P*1.4,2,5)*2+.035*np.sin(s.Z*2.1+3*geo.noise(P*.3,8))*clamp((Rr-4)/8)-.055*np.maximum(0,-s.Z-9)+.02*np.maximum(0,s.Z-6); s.wob=geo.noise(np.stack([np.cos(A)*1.5,np.sin(A)*1.5,0*A],-1),3)-.5; s.gr=geo.fbm(P*2.6,2,11); s.prints=[]; s.F=geo.grid(s.na,len(s.rad),True)
        s.g=sc.inst(sc.mesh(smooth(G(np.stack([s.X,s.base,s.Z],-1),s.F)),dyn=True),mat=s.msand)
        s.sea=m(WATER,'#12606f','#48b0b0',scale=.30,bump=.10,rough=.06,spec=1.2,flags=REFL); sc.inst(sc.mesh(geo.surf(lambda u,v:((u-.5)*900,-1.05+0*u,-14-v*700),2,2)),mat=s.sea)
        s.mf=m(CLAY,'#fffaf0',scale=2,bump=.3,rough=.9,p=(.2,)); u=np.linspace(0,1,240); s.fx=(u-.5)*170; s.foam=sc.mesh(dict(V=np.random.rand(480,3),F=geo.grid(240,2)[:,::-1],N=np.tile([0,1.,0],(480,1))),dyn=True); sc.inst(s.foam,mat=s.mf); s.fn1=geo.fbm(np.c_[s.fx*.12,0*u,0*u],4,3); s.fn2=geo.noise(np.c_[s.fx*.9,0*u,0*u+4],6)
        cl=m(CLAY,'#fff0dc',scale=.05,bump=.1,rough=1,sss=.6,ecol='#ffe0c0',emit=.18); [sc.inst(sc.mesh(cloud(i)),T(x,y,z)@Sc(k),mat=cl) for i,(x,y,z,k) in enumerate([(-130,34,-330,2.2),(60,52,-360,2.6),(190,30,-340,2.0),(-260,60,-350,2.4),(10,22,-420,1.6)])]
        st=m(CLAY,'#a8968a',scale=3,bump=.2,rough=.7,spec=.2,p=(.4,)); sh=m(CLAY,'#f3d9c6',scale=8,bump=.1,rough=.4,spec=.5,p=(.2,)); peb=[sc.mesh(geo.rock(1.,i,20,.25,(1,.55,1))) for i in range(4)]
        for i in range(70): r=q.uniform(4,34); a=q.uniform(0,TAU); x,z=r*np.cos(a),r*np.sin(a); sc.inst(peb[i%4],T(x,s.h(x,z),z)@Ry(a)@Sc(q.uniform(.06,.26)),mat=st if q.random()<.7 else sh)
        s.pile=0.; s.water=sc.inst(sc.mesh(geo.surf(lambda u,v:(1.6*R0*v*np.cos(TAU*u),0*u,1.6*R0*v*np.sin(TAU*u)),48,4)),mat=m(WATER,'#3a5a55','#6a8f86',scale=1.1,bump=.05,rough=.05,spec=1.,flags=REFL)); s.pr=[]; s.dig(0.); s.sky()
    def h(s,x,z): i=np.argmin((s.X-x)**2+(s.Z-z)**2); return s.base.flat[i]
    def sky(s,dusk=0.,k=1.):
        sc=s.sc; c=lambda a,b:mix(a,b,dusk); sc.env(c('#2f78c4','#1c2c5c'),c('#ffd29a','#e8805a'),c('#d8b888','#4a3840'),power=.42,sun=c('#ffc070','#ff7a40')*1.5,haze=.9,disc=60*(1-dusk),k=1.12*(1-.55*dusk)*k)
        sc.light(0,'sun',dir=s.sun if dusk==0 else (s.sun[0],s.sun[1]*(1-.4*dusk),s.sun[2]),col=c('#ffcf94','#ff8a50'),power=3.7*(1-.55*dusk)*k,rad=.02); sc.light(1,'sun',dir=(.5,.6,.6),col=c('#a8c8ff','#6a80d0'),power=.35*k,rad=.3); sc.amb(c('#c8b498','#4a4664'),.30*k); sc.fog(c('#ffd0a0','#a86a6a'),.0007,k=.9*k,sky=70)
    def dig(s,D,water=None,pile=1.,R=None):
        """D: depth of the hole; water: level; pile: how much sand lies beside it"""
        R=s.R0 if R is None else R; r=s.Rr/(1+.10*s.wob); wall=1-ez((r-R*.80)/(R*.26)); y=s.base*(1-wall)-D*wall+.14*s.gr*wall*min(D,1.); k=min(1.,D/3.5)*pile; y+=k*(.42*np.exp(-((r-R*1.62)/(R*.36))**2)*(1+.6*s.wob+.5*s.gr)*(r>R*.95)); d=np.hypot(s.X-3.3,s.Z+1.2); y+=k*1.35*np.exp(-(d/1.15)**2)*(1+.3*s.gr)
        V=np.stack([s.X,y,s.Z],-1).reshape(-1,3); s.sc.update(int(s.sc.I['mesh'][s.g]),V,smooth(G(V,s.F))['N']); s.Y=y; s.sc.set(s.water,T(0,-50 if water is None else water,0))
    def steps(s,L):
        """footprints: (x,z,heading) list; walk(n) shows the first n"""
        m=s.sc.mat(SAND,'#b98a54','#9a6f40','#7d5530',scale=11,bump=.4,rough=.95,p=(-90,-80)); g=merge(xf(geo.sphere(1.,20),T(.20,0,0)@Sc(.42,.03,.24)),xf(geo.sphere(1.,20),T(-.40,0,.02)@Sc(.24,.03,.17)),*[xf(geo.sphere(1.,10),T(.66-.03*abs(q),0,.10*q-.02)@Sc(.075,.03,.055)) for q in (-2,-1,0,1,2)]); me=s.sc.mesh(g); s.pr=[(s.sc.inst(me),T(x,s.h(x,z)+.035,z)@Ry(-a)@Sc(1,1,1 if i%2 else -1)) for i,(x,z,a) in enumerate(L)]; [s.sc.I['mat'].__setitem__(i,m) for i,_ in s.pr]
    def walk(s,n): [s.sc.set(i,M if q<n else T(0,-60,0)) for q,(i,M) in enumerate(s.pr)]
    def waves(s,t):
        z0=-26.5+1.6*np.sin(t*.55)+s.fn1*7+.5*np.sin(s.fx*.2+t*.7); w=(.35+.9*s.fn2)*(1.0+.4*np.sin(t*.55+1.2)); y=-1.05+.06; V=np.r_[np.c_[s.fx,0*s.fx+y,z0-w],np.c_[s.fx,0*s.fx+y+.0,z0+w*.4]]; s.sc.update(s.foam,V)
def bucket_geo(r0=.86,r1=1.12,h=2.1): return merge(geo.lathe([(r1-.09,h),(r1+.10,h),(r1+.10,h-.14),(r1,h-.16),(r0,.05),(r0-.06,0),(0,0),(0,.06),(r0-.10,.06),(r1-.09,h)],48,30))
