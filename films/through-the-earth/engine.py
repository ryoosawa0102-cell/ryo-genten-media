"""Python face of the renderer: scene description, camera, lights, materials."""
import ctypes as C, numpy as np, os
SCR=os.environ.get('FILM_BUILD','/tmp/claude-0/s/442179176133/scratchpad/build')
f3=C.c_float*3
def st(name,fields): return type(name,(C.Structure,),{'_fields_':fields})
F,I=C.c_float,C.c_int
Light=st('Light',[('type',I),('pos',f3),('dir',f3),('col',f3),('rad',F),('cin',F),('cout',F),('range',F),('shadow',I),('pad',I)])
Env=st('Env',[('zen',f3),('hor',f3),('gnd',f3),('suncol',f3),('power',F),('sundisc',F),('aurora',F),('aurorat',F),('haze',F),('pad',f3)])
Grade=st('Grade',[('expo',F),('sat',F),('con',F),('vig',F),('lift',f3),('gain',f3),('grain',F),('fade',F),('fadecol',f3),('ca',F),('pad',C.c_float*2)])
FrameIn=st('FrameIn',[('cp',f3),('cr',f3),('cu',f3),('cf',f3),('tx',F),('ty',F),('cut',I),('frame',I),('time',F),('nl',I),('lights',Light*8),('env',Env),('amb',f3),
 ('fogcol',f3),('fogden',F),('fogh0',F),('fogfall',F),('fogmax',F),('fogglow',f3),('glowy',F),('glowr',F),('nsh',I),('ngi',I),('gimax',F),('giclamp',F),('scroll',F),('heat',F),
 ('volden',F),('volfall',F),('volh0',F),('volg',F),('volnoise',F),('volsteps',I),('volmax',F),('volcol',f3),
 ('shutter',F),('foc',F),('ap',F),('cocmax',F),('bloom',F),('aa',I),('prewarm',I),('dofN',I),('mbN',I),('grade',Grade)])
inst_t=np.dtype([('m','f4',(12,)),('mesh','i4'),('mat','i4'),('tint','f4',(3,)),('emit','f4'),('off','f4'),('mask','i4')])
mat_t=np.dtype([('type','i4'),('flags','i4'),('tex','i4'),('scale','f4'),('col','f4',(3,)),('rough','f4'),('col2','f4',(3,)),('spec','f4'),('col3','f4',(3,)),('metal','f4'),('ecol','f4',(3,)),('emit','f4'),('bump','f4'),('sss','f4'),('p','f4',(6,)),('pad','f4',(4,))])
part_t=np.dtype([('p','f4',(3,)),('q','f4',(3,)),('r','f4'),('col','f4',(3,)),('a','f4'),('type','i4')])
REFL,GLASS,WORLD,FLAT,SCROLL,REFR,VCOL=1,2,4,8,16,32,64
CLAY,STRATA,ICE,GRAIN,MOLTEN,SAND,SNOW,WOOD,IMAGE,WATER,METAL,CLOTH,CRYSTAL,GEM=range(14)
_L=None
def lib():
    global _L
    if _L is None:
        _L=C.CDLL(SCR+'/librt.so'); s=(I*8)(); _L.rt_sizes(s); mine=[C.sizeof(FrameIn),inst_t.itemsize,mat_t.itemsize,part_t.itemsize,C.sizeof(Light),C.sizeof(Env),C.sizeof(Grade)]
        assert list(s)[:7]==mine,(list(s),mine)
    return _L
def _p(a): return None if a is None else a.ctypes.data_as(C.c_void_p)
def srgb(h):
    if isinstance(h,str): h=h.lstrip('#'); c=np.array([int(h[i:i+2],16) for i in (0,2,4)])/255.
    else: c=np.asarray(h,float)
    return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4).astype('f4')
def bluenoise(n=64,seed=3):
    r=np.random.default_rng(seed); a=r.random((n,n)); fx=np.fft.fftfreq(n); f=np.hypot(*np.meshgrid(fx,fx)); hp=1-np.exp(-(f/0.28)**4)
    for _ in range(60):
        b=np.fft.ifft2(np.fft.fft2(a-0.5)*hp).real; o=np.empty(n*n); o[np.argsort(b.ravel(),kind='stable')]=(np.arange(n*n)+0.5)/(n*n); a=o.reshape(n,n)
    return a.astype('f4')
_size=None
def init(w,h):
    global _size
    if _size is None: bn=np.ascontiguousarray(bluenoise()); lib().rt_init(w,h,_p(bn)); _size=(w,h)
    assert _size==(w,h)
# ---------- transforms ----------
def T(x,y=0,z=0):
    if np.ndim(x): x,y,z=x
    m=np.eye(4); m[:3,3]=(x,y,z); return m
def Sc(x,y=None,z=None): y=x if y is None else y; z=x if z is None else z; return np.diag([x,y,z,1.])
def Rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0,0],[0,c,-s,0],[0,s,c,0],[0,0,0,1.]])
def Ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s,0],[0,1,0,0],[-s,0,c,0],[0,0,0,1.]])
def Rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0,0],[s,c,0,0],[0,0,1,0],[0,0,0,1.]])
def axang(ax,a):
    ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); m=np.eye(4); m[:3,:3]=np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K; return m
def frame_to(d,up=(0,1,0)): # rotation taking +y to d
    d=np.asarray(d,float); d=d/np.linalg.norm(d); u=np.asarray(up,float); x=np.cross(d,u) if abs(np.dot(d,u))<0.999 else np.array([1.,0,0]); x/=np.linalg.norm(x); z=np.cross(x,d); m=np.eye(4); m[:3,0]=x; m[:3,1]=d; m[:3,2]=z; return m
class Scene:
    def __init__(s,w=1920,h=1080):
        init(w,h); s.w,s.h=w,h; lib().rt_reset(); s.mats=[]; s.n=0; s.I=np.zeros(0,inst_t); s.f=FrameIn(); s.meshv={}; s.frame=0; s.first=True; f=s.f
        s.look((0,1,5),(0,0,0),40); f.nl=0; f.amb=f3(.05,.05,.05); f.env.power=.6; f.nsh=2; f.ngi=2; f.gimax=1e4; f.giclamp=6; f.fogmax=1; f.volsteps=10; f.volmax=60; f.volcol=f3(1,1,1); f.shutter=.5; f.bloom=.07; f.aa=3; f.prewarm=6; f.dofN=40; f.mbN=12; f.cocmax=14
        g=f.grade; g.expo=1; g.sat=1.18; g.con=1.12; g.vig=.55; g.gain=f3(1,1,1); g.grain=.018; g.ca=.0012; s.parts=None
    def mat(s,type=CLAY,col='#ffffff',col2=None,col3=None,rough=.8,spec=0.,metal=0.,ecol=(1,1,1),emit=0.,scale=1.,bump=0.,sss=0.,p=(),flags=0,tex=0,linear=False):
        m=np.zeros(1,mat_t)[0]; c=lambda x:(np.asarray(x,'f4') if not isinstance(x,str) else srgb(x)); m['type']=type; m['col']=c(col); m['col2']=c(col if col2 is None else col2); m['col3']=c(col if col3 is None else col3); m['ecol']=c(ecol)
        for k,v in dict(rough=rough,spec=spec,metal=metal,emit=emit,scale=scale,bump=bump,sss=sss,flags=flags,tex=tex).items(): m[k]=v
        if type==IMAGE and len(p)<6: p=tuple(p)+(0.1,0,1,0,1,0)[len(p):]
        for i,v in enumerate(p): m['p'][i]=v
        s.mats.append(m); s._md=True; return len(s.mats)-1
    def tex(s,a):
        a=np.asarray(a,'f4'); a=np.dstack([a,np.ones(a.shape[:2],'f4')]) if a.shape[2]==3 else a; a=np.ascontiguousarray(a); return lib().rt_tex(a.shape[1],a.shape[0],_p(a))
    def mesh(s,g,dyn=False):
        V=np.ascontiguousarray(g['V'],'f4'); Fc=np.ascontiguousarray(g['F'],'u4'); q=lambda k,t='f4':None if g.get(k) is None else np.ascontiguousarray(g[k],t); N,UV,Cc,FM=q('N'),q('UV'),q('C'),q('M','u2'); i=lib().rt_mesh(len(V),_p(V),_p(N),_p(UV),_p(Cc),len(Fc),_p(Fc),_p(FM),int(dyn)); s.meshv[i]=V.min(0),V.max(0); return i
    def update(s,i,V,N=None): V=np.ascontiguousarray(V,'f4'); N=None if N is None else np.ascontiguousarray(N,'f4'); lib().rt_mesh_update(i,_p(V),_p(N),int(s.first))
    def inst(s,mesh,m=None,mat=-1,tint=(1,1,1),emit=1.,off=0.,mask=7):
        if s.n>=len(s.I): s.I=np.concatenate([s.I,np.zeros(max(64,len(s.I)),inst_t)])
        r=s.I[s.n]; r['m']=(np.eye(4) if m is None else m)[:3].ravel(); r['mesh']=mesh; r['mat']=mat; r['tint']=tint; r['emit']=emit; r['off']=off; r['mask']=mask; s.n+=1; return s.n-1
    def set(s,i,m,jump=False):
        s.I['m'][i]=m[:3].ravel(); s.I['mask'][i]=(s.I['mask'][i]&255)|(256 if jump else 0)
    def cut(s): s.first=True
    def show(s,i,on,mask=7): s.I['mask'][i]=mask if on else 0
    def light(s,i,type='sun',pos=(0,0,0),dir=(0,1,0),col=(1,1,1),power=1.,rad=.02,cone=(20,30),range=0,shadow=1,vol=1):
        L=s.f.lights[i]; L.type={'sun':0,'point':1,'spot':2}[type]; L.pos=f3(*pos); d=np.asarray(dir,float); d=d/np.linalg.norm(d); L.dir=f3(*d); c=(srgb(col) if isinstance(col,str) else np.asarray(col,float))*(power if abs(power)>1e-9 else 0.); L.col=f3(*c); L.rad=rad; L.cin=np.cos(np.radians(cone[0])); L.cout=np.cos(np.radians(cone[1])); L.range=range; L.shadow=shadow; L.pad=0 if vol else 1; s.f.nl=max(s.f.nl,i+1)
    def env(s,zen,hor=None,gnd=None,power=.6,sun=(0,0,0),haze=0.,disc=0.,k=1.,aurora=0.,at=0.):
        c=lambda x:f3(*((srgb(x) if isinstance(x,str) else np.asarray(x,float))*k)); e=s.f.env; e.zen=c(zen); hor=zen if hor is None else hor; e.hor=c(hor); e.gnd=c(hor if gnd is None else gnd); e.power=power; e.suncol=f3(*(srgb(sun) if isinstance(sun,str) else sun)); e.haze=haze; e.sundisc=disc; e.aurora=aurora; e.aurorat=at
    def look(s,pos,at,fov=40,roll=0.,foc=None,ap=0.,up=(0,1,0)):
        """fov: vertical, degrees. ap: blur strength in half-res pixels at infinity"""
        p=np.asarray(pos,float); a=np.asarray(at,float); f=a-p; d=np.linalg.norm(f); f/=d; u=np.asarray(up,float); r=np.cross(f,u)
        if np.linalg.norm(r)<1e-4: r=np.cross(f,(0,0,-1.))
        r/=np.linalg.norm(r); u=np.cross(r,f); c,sn=np.cos(roll),np.sin(roll); r,u=r*c+u*sn,u*c-r*sn; q=s.f; q.cp=f3(*p); q.cr=f3(*r); q.cu=f3(*u); q.cf=f3(*f); q.ty=np.tan(np.radians(fov)/2); q.tx=q.ty*s.w/s.h; q.foc=d if foc is None else foc; q.ap=ap*s.h/1080; s.campos=p
    def fog(s,col,den,h0=0,fall=0.,mx=1.,glow=(0,0,0),gy=0,gr=0.,k=1.,sky=0.):
        """sky: thickness of the haze layer in metres, so that open sky stays clear above the horizon (0: fog fills everything)"""
        c=(srgb(col) if isinstance(col,str) else np.asarray(col,float))*k; q=s.f; q.fogcol=f3(*c); q.fogden=den; q.fogh0=h0; q.fogfall=fall; q.fogmax=mx; q.fogglow=f3(*(srgb(glow) if isinstance(glow,str) else glow)); q.glowy=gy; q.glowr=gr; q.heat=sky
    def vol(s,den,col=(1,1,1),fall=0.,h0=0.,g=.4,noise=0.,steps=10,mx=60): q=s.f; q.volden=den; q.volcol=f3(*(srgb(col) if isinstance(col,str) else col)); q.volfall=fall; q.volh0=h0; q.volg=g; q.volnoise=noise; q.volsteps=steps; q.volmax=mx
    def amb(s,c,k=1.): c=(srgb(c) if isinstance(c,str) else np.asarray(c,float))*k; s.f.amb=f3(*c)
    def grade(s,**k):
        for a,v in k.items(): setattr(s.f.grade,a,f3(*v) if np.ndim(v) else v)
    def push(s,cut=False):
        L=lib()
        if getattr(s,'_md',False): a=np.array(s.mats,mat_t); L.rt_mats(len(a),_p(a)); s._md=False
        a=s.I[:s.n]; a=np.ascontiguousarray(a); L.rt_insts(len(a),_p(a),int(cut))
    def render(s,t,cut=False):
        s.push(cut or s.first); q=s.f; q.time=t; q.frame=s.frame; q.cut=int(cut or s.first); out=np.empty((s.h,s.w,3),'u1'); P=s.parts; lib().rt_render(C.byref(q),0 if P is None else len(P),None if P is None else _p(P),_p(out)); s.frame+=1; s.first=False; return out
def times():
    a=np.zeros(12); lib().rt_times(_p(a)); return dict(zip(['half','full','aa','vol','mblur','dof','bloom','finish','edges'],a.round(3)))
def particles(p,q=None,r=.01,col=(1,1,1),a=1.,add=False):
    n=len(p); o=np.zeros(n,part_t); o['p']=p; o['q']=p if q is None else q; o['r']=r; o['col']=col; o['a']=a; o['type']=int(add); return o # add: 0 solid, 1 light, 2 a large soft glow
