"""The hole in the sand, the question, the title."""
from assets import *
from film import shot,times,SHOTS
import physics
class Toys:
    def __init__(s,sc):
        m=sc.mat; s.sc=sc; s.red=m(CLAY,'#c42814',scale=6,bump=.03,rough=.30,spec=.8,p=(.06,)); s.blue=m(CLAY,'#2f7fc4',scale=6,bump=.03,rough=.30,spec=.8,p=(.06,)); s.white=m(CLAY,'#f6efdf',scale=6,bump=.02,rough=.4,spec=.6,p=(.05,)); s.yel=m(CLAY,'#f2b61e',scale=6,bump=.02,rough=.35,spec=.7,p=(.05,))
        s.sp=sc.inst(sc.mesh(spade_geo()),mat=s.red); s.bk=sc.inst(sc.mesh(bucket_geo()),mat=s.blue); st=geo.extrude([star2(.44,.19)],.10,.02); a=np.arctan2(.26,2.1); s.kid=[(sc.inst(sc.mesh(st),mat=s.yel),Ry(-.5)@T(0,1.15,1.04)@Rx(-a)),(sc.inst(sc.mesh(geo.tube(spline([(-1.12,2.0,0),(-1.05,2.7,.35),(0,3.3,.6),(1.05,2.7,.35),(1.12,2.0,0)],40),.05,10)),mat=s.white),np.eye(4))]; s.bucket(T(5.2,.1,-3.4)@Ry(.3)@Rz(-.05))
    def bucket(s,M): s.sc.set(s.bk,M); [s.sc.set(i,M@m) for i,m in s.kid]
    def spade(s,M): s.sc.set(s.sp,M)
def grains(t,t0,n,at,seed,vy=7.,sp=2.2,dt=1/24):
    """sand thrown up by the spade"""
    r=np.random.default_rng(seed); a=r.uniform(0,TAU,n); v=np.c_[np.cos(a)*sp*r.uniform(.2,1,n),vy*r.uniform(.35,1,n),np.sin(a)*sp*r.uniform(.2,1,n)]; q=lambda x:np.asarray(at)+v*x+np.array([0,-14.,0])*x*x*.5; x=t-t0
    if x<0 or x>1.6: return None
    p=q(x); ok=p[:,1]>-.3; return particles(p[ok],q(max(0,x-dt))[ok],r.uniform(.007,.020,n)[ok],srgb('#d8a868')*r.uniform(.5,1.1,(n,1))[ok],1.)
STEPS=[(-.2+.16*i+(.40 if i%2 else -.40),3.2+1.55*i,np.pi/2-.10) for i in range(17)]
STAND=T(1.75,.25,.35)@Ry(.5)@Rx(-.22)@Rz(-.20)
def plunge(t,t0,down=.13,up=.5):
    """0 above the sand, 1 stuck in it"""
    return ein((t-t0+down)/down,2) if t<t0 else 1-ez((t-t0-.18)/up)
@shot('a1','@a')
def a1(k):
    sc=k.scene(); b=Beach(sc,sun=(-.42,.215,-.88)); y=Toys(sc); y.bucket(T(3.9,.1,-3.6)@Ry(-.5)@Rz(-.05)); lens(sc,shutter=.45); cam=curve((0,(2.0,.55,7.2)),(2.6,(1.75,.62,6.5)),(k.dur+1,(.7,1.45,5.9)))
    def f(t):
        b.waves(t); x=plunge(t,1.15,.20,9.); D=.9*ez((t-1.15)/.10)*.35; b.dig(D,None,0,R=.55); y.spade(T(.1,.0,.2)@Ry(-.55)@Rx(-.13+.02*np.exp(-max(0,t-1.15)*7)*np.sin(max(0,t-1.15)*46))@T(0,lerp(7.5,-1.25,x) if t<1.15 else -1.25,0))
        p=cam(t)+hand(t,.05,.2)+shake(t,1.15,.07,.5); sc.look(p,(.15,lerp(1.5,2.0,ez(t/6)),-1.5),lerp(38,43,ez(t/k.dur)),ap=8,foc=np.linalg.norm(p-V3(.1,1.2,.2))); sc.parts=grains(t,1.15,900,(.1,0,.2),1)
    return sc,f
@shot('a2','a2',-.35)
def a2(k):
    sc=k.scene(); b=Beach(sc); y=Toys(sc); lens(sc,shutter=.45); H=[.55,1.35,2.15,2.95,3.6,4.2]; cam=curve((0,(-1.6,5.2,5.6)),(2.4,(1.2,6.0,3.6)),(k.dur+.5,(1.0,4.2,1.7)))
    def f(t):
        b.waves(t+7); D=.32; [None for _ in ()]
        for h in H: D+=.62*ez((t-h)/.16)
        b.dig(D,None,1.); h=min(H,key=lambda q:abs(t-q-.1)); i=H.index(h); a=i*2.1; x=ein((t-h+.22)/.22,2) if t<h else 1-ez((t-h-.10)/.32); P=lerp((.9*np.cos(a),2.8,.9*np.sin(a)),(.30*np.cos(a),-D+.5,.30*np.sin(a)),x); out=ez((t-h-.10)/.32)*(1-ez((t-h-.42)/.2)); P=P+V3(1.3,1.0,-.4)*out; y.spade(T(*P)@Ry(-a+1.6)@Rx(-.30+.75*out))
        p=cam(t)+hand(t,.05,.25)+shake(t,h,.05,.3); sc.look(p,(.15,lerp(.0,-2.5,ez(t/k.dur)),0),46,ap=2.6,up=(0,1,-.6)); g=[grains(t,h+.12,420,(.4*np.cos(a)+.4,.3,.3),20+j,8.,3.4) for j,h in enumerate(H)]; g=[q for q in g if q is not None]; sc.parts=np.concatenate(g) if g else None
    return sc,f
def ruler_tex(sc):
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('RGB',(200,1640),'#e9c98f'); d=ImageDraw.Draw(im); F=ImageFont.truetype(geo.FONTS+'/Jost.ttf',62); F.set_variation_by_axes([600]); q=np.random.default_rng(1)
    for i in range(260): x=q.integers(0,200); d.line([(x,0),(x+q.integers(-14,14),1640)],fill=tuple(int(c) for c in np.array([222,184,122])+q.integers(-14,14)),width=int(q.integers(1,3)))
    for c in range(0,41): y=20+c*40; L=92 if c%10==0 else 62 if c%5==0 else 36; d.rectangle([0,y-2,L,y+2],fill='#3a2414')
    for c in range(0,41,10): y=20+c*40; d.text((112,min(max(y-44,2),1550)),str(c),font=F,fill='#8a2418')
    return sc.tex(srgb(np.asarray(im)/255.))
@shot('a3','a3',-.35)
def a3(k):
    sc=k.scene(); b=Beach(sc); y=Toys(sc); y.spade(STAND@T(0,-.6,0)); mr=sc.mat(IMAGE,'#ffffff',tex=ruler_tex(sc),scale=8,bump=.02,rough=.5,spec=.4,p=(.06,)); g=geo.surf(lambda u,v:((u-.5)*.56,-(v)*4.1,0*u),2,2); r=sc.inst(sc.mesh(merge(xf(g,T(0,0,.045)),color(xf(geo.box(.56,4.1,.08),T(0,-2.05,0)),(1,1,1)))),T(-.30,.12,-.98)@Rx(-.03),mat=mr); cam=curve((0,(.22,-3.45,.55)),(k.dur*.30,(.20,-2.4,.55)),(k.dur*.62,(.22,-.5,.62)),(k.dur+.3,(.40,2.1,1.9)))
    def f(t): b.waves(t+12); b.dig(4.05,None,1.); p=cam(t)+hand(t,.02); sc.look(p,(-.12,p[1]-lerp(.35,1.9,ez((t-k.dur*.45)/(k.dur*.5))),-.9),58,ap=2.5); sc.light(2,'point',pos=(.5,.4,1.0),col='#ffe2b8',power=2.6,rad=.4,shadow=0)
    return sc,f
@shot('a4','a4',-.4)
def a4(k):
    sc=k.scene(); b=Beach(sc); y=Toys(sc); y.spade(STAND); sc.I['tint'][y.sp]=(.55,.42,.42); b.steps(STEPS); cam=curve((0,(-3.6,4.4,-4.6)),(k.dur*.5,(-3.1,3.7,-5.4)),(k.dur+.5,(-1.8,3.0,-6.4)))
    def f(t):
        b.waves(t+15); w=-4.0+3.15*ez5((t-.1)/2.4); b.walk(max(0,int((t-1.75)/.15)+1)); b.dig(4.05,w+.06*np.sin(t*5)*np.exp(-t),1.); p=cam(t)+hand(t,.05); sc.look(p,lerp((.2,-.3,.2),(1.5,.0,6.5),ez((t-1.6)/2.2)),44,ap=5,foc=lerp(6.,13.,ez((t-1.6)/2.)))
    return sc,f
@shot('a5','a5',-.75)
def a5(k):
    sc=k.scene(); b=Beach(sc); y=Toys(sc); y.spade(STAND); b.steps(STEPS); b.walk(99); black=sc.inst(sc.mesh(geo.sphere(1.,40)),mat=sc.mat(CLAY,'#000000',rough=1),mask=1); cam=curve((0,(1.9,4.0,4.4)),(k.dur*.6,(.9,3.6,2.5)),(k.dur+.4,(.12,1.5,.45)))
    def f(t):
        d=ez((t-.2)/2.); b.waves(t+20); b.sky(d*.95); b.dig(lerp(4.05,14.,ein((t-.3)/2.0,2)),lerp(-.85,-14,ein((t-.15)/1.7,2)),1.); sc.set(black,T(0,-13.0,0)@Sc(1.7,2.6*ez((t-.6)/1.6)+.001,1.7)); p=cam(t)+hand(t,.03); sc.look(p,(0,lerp(-.9,-4,ez(t/k.dur)),0),lerp(48,62,ez(t/k.dur)),ap=3,up=(0,1,-.8)); sc.grade(expo=1-.35*ez((t-k.dur+.35)/.35))
    return sc,f
def dive(k,t,marks,total):
    """distance fallen for a dive through all the layers; marks: (time, depth)"""
@shot('a6','a6',-.12)
def a6(k):
    sc=k.scene(); L=Look(sc); c1=k.card('a6',1); c2=k.card('a6',2); t1=c1+.35; Z=[0,60,120,330,420,640,700]; v=lambda t:22*t+110*ein(t/t1,2)*t; tot=v(t1)
    q=lambda x:x*tot; sh=L.shaft('rock',('oliv',q(.16)),('ring',q(.42)),('brid',q(.50)),('bridhot',q(.66)),('iron',q(.80)),R=5.,seed=3); mf=sc.mat(MOLTEN,scale=.35,bump=.1,p=(1.2,1.),emit=1.2); names=['rock','oliv','ring','brid','bridhot','iron']; ed=[0,.16,.42,.50,.66,.80,1.01]; st=stars(1500,3,R=600,k=1.6); e=Globe(sc,mask=0); d=Dust(300,4.6,30,2,a=.8,k=2.,r=(.006,.016)); lens(sc,shutter=.40)
    def f(t):
        if t<t1:
            y=v(t); sh.on=True; sh.step(y); x=y/tot; i=max(j for j in range(6) if x>=ed[j]); nx=min(5,i+1); w=ez((x-ed[i]-(ed[i+1]-ed[i])*.45)/((ed[i+1]-ed[i])*.55)); cp=V3(1.2*np.cos(t*1.1),4,1.2*np.sin(t*1.1)); air(sc,names[i],names[nx],w,cam=cp,head=(0,-60,0),vol=.010); sc.look(cp+shake(t,0,.0),(0,-9,0),lerp(66,84,ein(t/t1,2)),roll=t*.35,ap=1.2); sc.parts=d.parts(t,off=lambda t:v(t)*1.); sc.grade(fade=max(1-ez(t/.35),ein((t-t1+.16)/.16)),fadecol=(0,0,0) if t<1 else (1,.93,.80)); [e.sc.show(i_,False) for i_ in e.i]
        else:
            x=t-t1; sh.on=False; sh.step(tot); [e.sc.show(i_,True) for i_ in e.i]; e.place(Rx(np.pi)@Ry(.4+x*.10)); sc.fog('#000000',0); sc.vol(0); sc.env('#01020a','#050a1c','#02030a',k=.6); sc.amb('#203050',.05); sc.light(0,'sun',dir=(.75,.35,.45),col='#fff1da',power=4.2,rad=.01); sc.light(1,'sun',dir=(-.7,-.2,-.5),col='#3a78ff',power=.9,rad=.1); [sc.light(j,'point',power=0) for j in (2,3)]
            dd=1.012+3.9*eout((x)/(k.dur-t1+.6),2.2); p=V3(.05+dd*.62,-dd*.80,dd*.62); sc.look(p,(0,-.25*ez(x/1.4),0),lerp(70,36,eout(x/2.4,2)),up=(.1,1,0),ap=0,roll=.5*(1-ez(x/2.4))); sc.parts=starparts(st,p); sc.grade(fade=1-ez(x/.35),fadecol=(1,.93,.80))
    return sc,f
@shot('a7','a7',-.55)
def a7(k):
    sc=k.scene(); b=Beach(sc); y=Toys(sc); y.spade(STAND@T(0,.2,0)); e=Explorer(sc,.62,res=.018); black=sc.inst(sc.mesh(geo.sphere(1.,40)),T(0,-13.5,0)@Sc(1.7,3.,1.7),mat=sc.mat(CLAY,'#000000',rough=1),mask=1); g=k.end('a7')-.35; tj=k.end('a7')+.25; cam=curve((0,(-1.9,1.75,3.0)),(k.dur+.4,(-.7,2.5,2.3))); b.dig(14.,None,1.); z0=-1.66; gy=min(float(b.Y.flat[np.argmin((b.X-x)**2+(b.Z-z)**2)]) for x in (-.24,-.16,-.08) for z in (z0-.06,z0,z0+.08))
    def f(t):
        b.waves(t+30); b.sky(.35); b.dig(14.,None,1.); x=max(0,t-tj); lean=ein((t-tj+.45)/.45,2)*.5; a=lerp(0,1.,ez(x/.5)); r={**standing(t,.25*np.sin(t*2))}
        if x>0: q=floaty(t,2,1.); r={j:q[j] for j in q}
        e.pose(T(-.16+.55*min(x*1.4,1.),gy+1.05*.62-.5*30*x*x*.35+.16*np.sin(min(x*7,np.pi)),z0+1.45*min(x*1.6,1))@Ry(.25)@Rx(lean+a*.9),r,t,wind=.25,hang=1-ez(x/.35)); p=cam(t)+hand(t,.02); sc.look(p,(-.05,lerp(.55,-.2,ez((t-tj)/.6)),-.8),36,ap=5,foc=np.linalg.norm(p-V3(-.1,.8,-1.1)))
    return sc,f
def fallpath():
    o=physics.fall(physics.R+2835.,1.); return o[:,0]/o[-1,0],o[:,1]/physics.R
@shot('a8','a8',-.45)
def a8(k):
    sc=k.scene(); c=CutEarth(sc); st=stars(1400,5,R=500,k=1.4); tt,rr=fallpath(); t0,t1=k.line('a8')+.9,k.card('a8',2)+1.55; be=sc.inst(sc.mesh(geo.sphere(.021,24)),mat=sc.mat(CLAY,'#ffd040',ecol='#ffc030',emit=9.)); hal=sc.inst(sc.mesh(geo.torus(.034,.0035,40,10)),mat=sc.mat(CLAY,'#ffffff',ecol='#fff0c0',emit=4.)); tube=sc.inst(sc.mesh(geo.cyl(.011,2.02,20)),mat=sc.mat(CLAY,'#ffffff',ecol='#ffe8b0',emit=.9)); 
    def pos(t): x=clamp((t-t0)/(t1-t0)); r=np.interp(x,tt,rr); far=1.; r=r if r>-1 else -1-(-1-r)*140; r=r if r<1 else 1+(r-1)*60; return r
    tr=[]
    def f(t):
        r=pos(t); c.place(Ry(-np.pi/4*0)); B=V3(.036,r,.036); sc.set(be,T(*B)); sc.set(hal,T(*B)@Rx(np.pi/2)@Ry(0)@Sc(1+.15*np.sin(t*7))); w=ez((t-.2)/2.2); az=np.pi/4+lerp(.42,-.30,ez(t/k.dur)); dist=lerp(1.35,2.5,ez(abs(r)**2*(1 if t>t0+4 else .15))) if t>t0 else 1.35; dist=lerp(dist,3.6,ez((t-k.card('a8',1)-1.2)/3.2)); ey=lerp(r,r*.62,ez((t-t0)/5)); p=V3(dist*np.cos(az),ey+.42*(1-ez((t-t0)/6)),dist*np.sin(az))+hand(t,.012); sc.look(p,(0,lerp(ey,r*.55,.3),0),44,ap=3.2,foc=np.linalg.norm(p-B)); sc.env('#02040c','#0a1630','#03050c',k=.5); sc.amb('#5a5a70',.20); sc.light(0,'point',pos=p+V3(-1.6,1.5,.4),col='#fff0dc',power=11,rad=.25); sc.light(1,'point',pos=B+V3(.10,0,.10),col='#ffc860',power=.16,rad=.03); sc.light(2,'sun',dir=(-.6,.3,-.7),col='#4a8aff',power=1.6); s=starparts(st,p); tr.append(B); tr[:]=tr[-22:]; q=np.array(tr); sc.parts=np.concatenate([s,particles(q,None,.012*np.linspace(.2,1,len(q)),srgb('#ffc040')*1.4,.5*np.linspace(0,1,len(q)),True)]) if t>t0 else s
    return sc,f
class Drum:
    """a mechanical counter: digits on turning drums. value digits given as floats roll"""
    def __init__(s,sc,n=4,size=1.,col='#f6ead0',ink='#1c1814',glow=0.,colon=2):
        m=sc.mat; s.sc=sc; s.k=size; body=m(CLAY,ink,scale=5,bump=.04,rough=.35,spec=.7,p=(.08,)); num=m(CLAY,col,scale=9,bump=.02,rough=.5,spec=.4,p=(.05,),ecol=col,emit=glow); s.num=num; R=1.02; w=.86; g=[withmat(geo.cyl(R,w,80,.03),body)]; g[0]=xf(g[0],Rz(np.pi/2))
        for d in range(10): q=geo.text(str(d),.82,.06,.010,wght=600); q=xf(q,T(0,-.29,0)); q['V'][:,2]+=0; a=d*TAU/10; V=q['V']; th=V[:,1]/R; V=np.c_[V[:,0],(R+V[:,2])*np.sin(th),(R+V[:,2])*np.cos(th)]; q=smooth(dict(q,V=V)) if False else dict(q,V=V); g.append(withmat(xf(q,Rx(a)),num))
        s.mesh=sc.mesh(merge(*g)); s.x=[]; x=0
        for i in range(n):
            if i==colon: x+=.42
            s.x.append(x); x+=.92
        s.x=np.array(s.x)-(x-.92)/2; s.i=[sc.inst(s.mesh) for _ in range(n)]; s.dot=[sc.inst(sc.mesh(geo.sphere(.085,20)),mat=num) for _ in range(2)] if colon else []; s.cx=(s.x[colon-1]+s.x[colon])/2 if colon else 0; fr=m(METAL,'#caa15a','#8f6a34',metal=1,rough=.3,spec=1,scale=6,bump=.02); W=x+.25; s.fr=sc.inst(sc.mesh(merge(xf(geo.box(W,.10,.30,.04),T(0,.62,.92)),xf(geo.box(W,.10,.30,.04),T(0,-.62,.92)),xf(geo.box(.12,1.34,.34,.04),T(-W/2,0,.92)),xf(geo.box(.12,1.34,.34,.04),T(W/2,0,.92)))),mat=fr)
    def place(s,M,vals):
        M=M@Sc(s.k); [s.sc.set(i,M@T(x,0,0)@Rx(-v*TAU/10)) for i,x,v in zip(s.i,s.x,vals)]; s.sc.set(s.fr,M); [s.sc.set(d,M@T(s.cx,y,1.04)) for d,y in zip(s.dot,(.20,-.20))]
def clockvals(sec,smooth_=.25):
    """mm:ss as rolling drum positions"""
    s=sec%60; m=sec//60; roll=lambda x:np.floor(x)+ez((x-np.floor(x)-(1-smooth_))/smooth_); u=roll(s%10); t=s/10; t=np.floor(t)+max(0,u-9 if u>9 else 0); mm=m%10+(max(0,(t-5)) if t>5 else 0); return [m//10+(max(0,mm-9) if mm>9 else 0),mm,t,u]
@shot('a9','a9',-.55)
def a9(k):
    sc=k.scene(); D=Drum(sc,glow=.15); sc.f.mbN=28; studio(sc,'#0d1118','#26405c',y=-1.5); hold=k.end('a9')-.55; cam=curve((0,(-3.6,.5,5.0)),(k.dur+.3,(.35,.15,7.0))); dd=Dust(120,3.5,5,3,r=(.003,.008),a=.5,k=1.5)
    def f(t): x=eout((t-.05)/(hold-.05),2.4); v=2291*x; v=v if x<1 else 2291; D.place(np.eye(4),clockvals(v) if v<2290.5 else [3,8,1,1]); p=cam(t)+hand(t,.02)+shake(t,hold,.03,.4); sc.look(p,(.1,0,0),32,ap=5,foc=np.linalg.norm(p-V3(0,0,1))); sc.light(0,'point',pos=(2.6,2.8,4.6),col='#ffe0b0',power=74,rad=.5); sc.light(1,'point',pos=(-3.6,1.2,-1.2),col='#5a9cff',power=46,rad=.5); sc.amb('#3a4a60',.20); sc.vol(.012,steps=8,mx=14); sc.parts=dd.parts(t)
    return sc,f
def alias(name,at,off,src,frac):
    """a glimpse of a later scene: the same scene code, started somewhere in the middle"""
    @shot(name,at,off)
    def fn(k):
        import film; s=next((x for x in SHOTS if x['name']==src),None)
        if s is None: return a9(k)
        k2=film.K(s,k.w,k.h); k2.scene=k.scene; sc,fr=s['fn'](k2); t0=frac*k2.dur if frac<=1 else frac; return sc,lambda t:fr(t+t0)
alias('a10a','a10',-.35,'c2',.05)
for i,(s,x) in enumerate([('c8',.5),('e5',.4),('f1',.75),('g2',.12),('i6',.4),('l6',.45)]): alias(f'a10{"bcdefg"[i]}','a10',2.05+i*.62,s,x)
@shot('a11','a11',-.45)
def a11(k):
    sc=k.scene(); L=Look(sc); sh=L.shaft('rock',('oliv',330.),R=5.,seed=5); t0=k.end('a11')+.25; lens(sc,shutter=.35); tm=sc.mat(CLAY,'#fff3d6',scale=4,bump=.02,rough=.35,spec=.6,p=(.04,),ecol='#ffe9be',emit=.55); rows=[('38 MINUTES',1.24,760,.03),('TO THE OTHER SIDE',.63,640,.05),('OF THE WORLD',.63,640,.05)]; I=[(sc.inst(sc.mesh(geo.text(s,z,.16,.012,wght=w,track=tr)),mat=tm),z) for s,z,w,tr in rows]; d=Dust(420,4.6,40,2,a=.8,k=1.6,r=(.005,.016)); hold=k.dur-1.35; rim=sc.inst(sc.mesh(geo.torus(5.6,1.0,90,24)),mat=sc.mat(SAND,'#e6c48c','#cfa066','#7d5530',scale=2,bump=.5,p=(-90,-80)))
    y=lambda t:lerp(0,0,0)+(0 if t<0 else 9*t+7.0*t*t if t<2 else 46+37*(t-2)); 
    def f(t):
        x=t-t0+.9; fy=float(y(x)); sh.step(fy); sc.set(rim,T(0,fy+1.0-3.2,0)); z=-lerp(26,3.5,eout((x-.6)/1.9,3)); z-=.10*x; leave=ein((t-hold)/1.2,3); cp=V3(.7*np.sin(x*.5),3.2-0*leave,.7*np.cos(x*.5)); air(sc,'rock','oliv',ez((fy-250)/120),cam=cp,head=(0,-99,0),vol=.010,below=1.2); c,s_=np.cos(.10*np.sin(x*.4)),0
        for j,(i,sz) in enumerate(I): zz=z+leave*9.; row=[-.62,.50,1.42][j]; sc.set(i,Ry(.06*np.sin(x*.5))@T(0,zz-j*.35-(1-ez((x-.7-j*.35)/.8))*9,row)@Rx(-np.pi/2)); sc.show(i,x>.55)
        sc.look(cp+hand(t,.03),(0,-12,0),lerp(74,58,ez(x/2.)),roll=0,up=(0,0,-1),ap=1.6,foc=9.5); sc.light(3,'point',pos=(0,z+4.2,2.2),col='#ffe8c8',power=30*ez((x-.5)/1.),rad=.5,vol=0,range=14); sc.parts=d.parts(t,off=lambda q:y(q-t0+.9)*1.); sc.grade(fade=max(1-ez(t/.5),ein((t-k.dur+.35)/.35)))
    return sc,f
