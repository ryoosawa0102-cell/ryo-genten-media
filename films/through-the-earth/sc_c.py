"""The South Pole, the step off the edge, the ice, and the glass eyes in it."""
from assets import *
from film import shot
import physics
class Pole:
    """the plain at the South Pole, with a round hole 10 m wide; y=0 is the snow"""
    def __init__(s,sc,shaft=True,below=1.,sun=(-.50,.42,-.76),hole=True):
        m=sc.mat; s.sc=sc; s.sun=np.array(sun)/np.linalg.norm(sun); rad=np.r_[[4.94,4.97,5.05,5.2,5.5] if hole else np.linspace(.001,5.5,40),np.linspace(5.8,14,22),np.geomspace(14.6,1500,64)]; na=260; a=np.arange(na)*TAU/na; R,A=np.meshgrid(rad,a,indexing='ij'); X,Z=R*np.cos(A),R*np.sin(A); U=X*.8+Z*.6; W=-X*.6+Z*.8; P=np.stack([U*.055,0*U,W*.30],-1); r1=geo.fbm(P,4,3); r2=geo.fbm(np.stack([U*.16,0*U,W*.9],-1),3,8); sas=np.maximum(0,r1+.12)*1.1+np.maximum(0,r2+.05)*.45; y=sas*(np.clip((R-5.6)/5,0,1) if hole else 1.)*np.clip(1.3-R/900,.2,1)+.5*geo.fbm(np.stack([X*.008,0*X,Z*.008],-1),3,5)*np.clip((R-10)/30,0,4)*2; y=np.where(R<5.06,-.55*(5.06-R)/.12,y+.10*np.exp(-((R-5.45)/.35)**2)) if hole else y; s.X,s.Z,s.Y=X,Z,y
        s.snow=m(SNOW,'#dfeaf3',scale=1.1,bump=.55,rough=.85,spec=.1,sss=.15,p=(.8,)); s.gi=sc.inst(sc.mesh(smooth(G(np.stack([X,y,Z],-1),geo.grid(na,len(rad),True)))),mat=s.snow); s.poles=[]
        if shaft: s.L=Look(sc); s.sh=s.L.shaft('ice',below=below,top=0.); s.sh.step(0.)
        s.pm=m(CLAY,'#ffffff',scale=6,bump=.02,rough=.35,spec=.7,p=(.05,),flags=VCOL); s.ch=m(METAL,'#eef2f6','#c8d0d8',metal=1,rough=.05,spec=1,scale=3,flags=REFL); q=np.random.default_rng(2)
        w=[]; 
        for j in range(9): w.append(color(xf(geo.cyl(.10,.16,24,0.),T(0,.08+.16*j,0)),srgb('#c8281a' if j%2 else '#f6f2e8')))
        s.at=V3(8.8,0,-4.6); s.at[1]=s.h(s.at[0],s.at[2]); s.mk=sc.inst(sc.mesh(merge(*[withmat(g,s.pm) for g in w],withmat(xf(geo.sphere(.21,40),T(0,1.62,0)),s.ch))),T(*s.at)); s.fl=[]; cl=['#c8281a','#2f6fb0','#f2b61e','#f6f2e8','#3a8a4a','#d86a2a']
        for i in range(12): b=-1.25+2.5*i/11; x,z=s.at[0]+3.6*np.cos(b-.6),s.at[2]+3.6*np.sin(b-.6); g=geo.surf(lambda u,v:(u*1.05,3.0-v*.72,0*u),16,8); me=sc.mesh(merge(G(g['V'],np.r_[g['F'],g['F'][:,::-1]])),dyn=True); s.fl.append((sc.inst(me,mat=m(CLOTH,cl[i%6],scale=8,bump=.03,rough=.8,sss=.4,p=(0,0,90,90))),me,g['V'].copy(),np.r_[g['F'],g['F'][:,::-1]],T(x,s.h(x,z),z)@Ry(-.9),i)); s.poles.append(sc.inst(sc.mesh(geo.cyl(.028,3.1,10)),T(x,s.h(x,z)+1.5,z),mat=s.pm)); s.poles.append(s.fl[-1][0])
        s.light()
    def h(s,x,z): i=np.argmin((s.X-x)**2+(s.Z-z)**2); return s.Y.flat[i]
    def flags(s,t):
        for i,me,V,F,M,j in s.fl: u=V[:,0]/1.05; W=V.copy(); W[:,2]+=(.16*np.sin(u*7-t*9+j*1.3)+.06*np.sin(u*13-t*14+j))*u; W[:,1]+=.03*np.sin(u*5-t*7+j)*u-.05*u; s.sc.update(me,W,smooth(G(W,F[:len(F)//2]))['N']); s.sc.set(i,M)
    def light(s,sun=None,k=1.):
        sc=s.sc; d=s.sun if sun is None else np.asarray(sun,float)/np.linalg.norm(sun); sc.light(0,'sun',dir=d,col='#ffe6c4',power=2.9*k,rad=.012); sc.light(1,'sun',dir=(.4,.8,.5),col='#8ab8ff',power=.34*k,rad=.4); sc.env('#0f4c9c','#bcdcf4','#e8f0f6',power=.46,sun=srgb('#fff0d8')*.9,haze=.62,disc=160,k=.95*k); sc.amb('#8ab0dc',.24*k); sc.fog('#d4e6f2',.0011,k=.95*k,sky=55); s.d=d
    def halo(s,cam,k=1.):
        """the ring of light that ice crystals make 22 degrees from the sun, with a bright spot on either side"""
        d=s.d; r=np.cross(d,(0,1,0)); r/=np.linalg.norm(r); u=np.cross(r,d); a=np.arange(150)*TAU/150; c,n=np.cos(np.radians(22)),np.sin(np.radians(22)); D=d*c+(r*np.cos(a)[:,None]+u*np.sin(a)[:,None])*n; P=np.r_[D,(D*0+d*np.cos(np.radians(23))+r*np.where(np.arange(150)%2==0,1,-1)[:,None]*np.sin(np.radians(23)))[:8]]*900+np.asarray(cam); C=np.tile(srgb('#ffe8d0')*.16*k,(len(P),1)); C[150:]=srgb('#ffd8a8')*.30*k; ok=P[:,1]>-20; return particles(P[ok],None,np.r_[np.full(150,20.),np.full(8,26.)][ok],C[ok],.35,True)
    def snowdrift(s,t,cam,n=420): 
        q=np.random.default_rng(9); p=q.uniform(-1,1,(n,3))*(26,1.,26); p[:,1]=.02+np.abs(p[:,1])**3*2.2; v=np.array([5.5,0,2.4]); f=lambda t:(p+v*t*q0[:,None]-np.asarray(cam)*(1,0,1)+26)%52-26+np.asarray(cam)*(1,0,1); q0=q.uniform(.6,1.3,n); a=f(t); b=f(t-1/24); j=np.abs(a-b).max(1)>5; b[j]=a[j]; a[:,1]=p[:,1]; b[:,1]=p[:,1]; return particles(a,b,q.uniform(.004,.012,n),srgb('#ffffff')*1.1,.5,True)
@shot('c1','@c',-.0)
def c1(k):
    sc=k.scene(); P=Pole(sc); e=Explorer(sc); cam=curve((0,(60,3.6,72)),(k.dur*.45,(25,1.6,35)),(k.dur*.8,(8.6,2.3,17.5)),(k.dur+.6,(5.2,3.2,13.4))); at=curve((0,(-16,17,-26)),(k.dur*.45,(-9,9,-18)),(k.dur*.8,(-3,3.6,-9)),(k.dur+.6,(-1.2,1.9,-2.)))
    def f(t): P.flags(t); e.pose(T(0,1.05+.06,5.75)@Ry(np.pi),standing(t,.1),t,wind=.8,hang=1.); p=cam(t)+hand(t,.05,.3); sc.look(p,at(t),lerp(58,48,ez(t/k.dur)),ap=2.2,foc=max(9,np.linalg.norm(p-V3(0,1,5.7)))); sc.parts=allparts(P.halo(p),P.snowdrift(t,p)); sc.grade(fade=1-ez(t/.6),fadecol=(.93,.97,1.),expo=.92)
    return sc,f
@shot('c1b','c1',2.55)
def c1b(k):
    sc=k.scene(); P=Pole(sc,shaft=False); s0=np.arctan2(P.sun[2],P.sun[0]); q=P.at
    def f(t):
        P.flags(t*1.0); a=s0-.75+TAU*.98*ez(t/(k.dur+.2)); P.light((np.cos(a)*.918,.397,np.sin(a)*.918)); p=q+V3(-1.9+.15*t,.42+.02*t,3.0-.1*t)+hand(t,.01); sc.look(p,q+V3(.1,1.45,0),62,ap=2.,foc=3.4); sc.parts=allparts(P.halo(p)); sc.grade(expo=.92)
    return sc,f
def dial_tex(sc):
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('RGB',(400,1100),'#f6f1e4'); d=ImageDraw.Draw(im); F=ImageFont.truetype(geo.FONTS+'/Jost.ttf',50); F.set_variation_by_axes([600]); F2=ImageFont.truetype(geo.FONTS+'/Jost.ttf',64); F2.set_variation_by_axes([600]); d.text((158,18),'°C',font=F2,fill='#26303a')
    for c in range(-60,31,2):
        y=1010-(c+60)*9.6; L=36 if c%10==0 else 20; d.rectangle([228,y-2,228+L,y+2],fill='#26303a')
        if c%10==0: d.text((272,y-37),str(abs(c)) if c>=0 else '−'+str(-c),font=F,fill='#26303a' if c else '#c8281a')
    return sc.tex(srgb(np.asarray(im)/255.))
@shot('c1c','c1',6.35)
def c1c(k):
    sc=k.scene(); P=Pole(sc,shaft=False); q=P.at+V3(-.55,0,.30); B=T(*(q+V3(0,.98,0)))@Ry(-.35); im=sc.mat(IMAGE,'#ffffff',tex=dial_tex(sc),scale=9,bump=.02,rough=.5,spec=.3,p=(.04,)); wo=sc.mat(WOOD,'#c98a4e','#8a5428',scale=6,bump=.12,rough=.6,spec=.3); gl=sc.mat(CLAY,'#e8f2f8',flags=GLASS); red=sc.mat(CLAY,'#d82a1a',scale=20,rough=.2,spec=.9,p=(.02,),ecol='#d82a1a',emit=.25); g=geo.surf(lambda u,v:((u-.5)*.20,(.5-v)*.55,0*u+.013),2,2); g['F']=g['F'][:,::-1] if g['N'][0,2]<0 else g['F']; g['N']=np.tile([0,0,1.],(4,1)); sc.inst(sc.mesh(merge(withmat(g,im),withmat(xf(geo.box(.235,.60,.024,.008),np.eye(4)),wo),withmat(xf(geo.cyl(.022,1.3,14),T(0,-.7,-.02)),wo))),B); sc.inst(sc.mesh(geo.capsule(.0075,.46,14)),B@T(-.024,-.0,.024),mat=gl,mask=1); sc.inst(sc.mesh(geo.sphere(.014,20)),B@T(-.024,-.243,.024),mat=red); col=sc.inst(sc.mesh(geo.cyl(.0042,1.,12,0.)),mat=red); fr=sc.mat(SNOW,'#ffffff',scale=30,bump=.4,rough=.6,p=(1.,)); sc.inst(sc.mesh(merge(*[xf(geo.rock(.02,i,14,.3,(1.2,.5,.7)),T((i-4)*.029,.302,.004)) for i in range(9)])),B,mat=fr)
    y=lambda c:-.275+ (1100-(1010-(c+60)*9.6))/1100*.55
    def f(t):
        P.flags(t); c=lerp(4,-28,ez((t-.1)/1.9)); y0,y1=-.235,y(c); sc.set(col,B@T(-.024,(y0+y1)/2,.024)@Sc(1,y1-y0,1)); p=q+V3(-.02-.05*t,1.02,1.12-.13*t)+hand(t,.006); sc.look(p,q+V3(.03,.97,0),34,ap=5,foc=np.linalg.norm(p-q-V3(0,.98,0))); sc.parts=allparts(P.halo(p),P.snowdrift(t,p)); sc.grade(expo=.92)
    return sc,f
@shot('c2','c2',-.35)
def c2(k):
    sc=k.scene(); P=Pole(sc); e=Explorer(sc); cam=curve((0,(-4.8,3.0,12.2)),(k.dur*.45,(-2.6,4.2,8.4)),(k.dur+.35,(-.5,5.2,1.6))); at=curve((0,(.6,.5,2.0)),(k.dur*.45,(.2,-2.5,1.2)),(k.dur+.35,(0,-16,0)))
    def f(t): P.flags(t); e.pose(T(0,1.05+.06,5.75)@Ry(np.pi),{**standing(t,.1),'head':Rx(.05+.35*ez((t-.5)/1.2))},t,wind=.8,hang=1.); p=cam(t)+hand(t,.03); sc.light(2,'point',pos=(0,-30,0),col='#3c9ad8',power=1500,rad=3,shadow=0); sc.look(p,at(t),lerp(46,66,ez(t/k.dur)),ap=2.,foc=np.linalg.norm(p-V3(0,1,5.7))+3*t,up=lerp((0,1,0),(-.1,.2,-1),ez((t-k.dur*.4)/(k.dur*.6)))); sc.parts=allparts(P.halo(p),P.snowdrift(t,p)); sc.grade(expo=.92)
    return sc,f
def feather(sc):
    n=46; u=np.linspace(0,1,n); w=.075*np.sin(np.pi*np.minimum(1,u*1.02)**.62)**.8*(u<.985)+.002; ax=np.c_[.10*np.sin(u*2.2),u*.62-.31,.05*np.sin(u*3)]; a=[]; 
    for s_ in (-1,1): e=ax+np.c_[s_*w*(1+.10*np.sin(u*70)*(u>.3)),.055*(1-u)*0+.05*w/.075,.02*np.sin(u*9)*s_]; V=np.r_[ax,e]; f=geo.grid(n,2); a+=[smooth(G(V,f)),smooth(G(V,f[:,::-1]))]
    return sc.inst(sc.mesh(merge(*[withmat(g,sc.mat(CLOTH,'#fbf8f0',scale=30,bump=.05,rough=.9,sss=.6,p=(0,0,40,700))) for g in a],withmat(geo.tube(np.r_[[(0-.02,-.42,0)],ax[::3]],.0045,8),sc.mat(CLAY,'#e8d8b8',rough=.5,spec=.4)))))
def hammer(sc): st=sc.mat(METAL,'#8a949c','#5a6268',metal=1,rough=.28,spec=1,scale=12,bump=.04); wo=sc.mat(WOOD,'#d09a58','#8a5428',scale=9,bump=.1,rough=.5,spec=.4); return sc.inst(sc.mesh(merge(withmat(xf(geo.lathe([(0,.17),(.018,.16),(.022,0),(.026,-.17),(.022,-.20),(0,-.20)],22,40),np.eye(4)),wo),withmat(xf(geo.box(.20,.052,.052,.010),T(0,.17,0)),st),withmat(xf(geo.cyl(.036,.05,26),T(.115,.17,0)@Rz(np.pi/2)),st),withmat(xf(geo.box(.07,.040,.012,.004),T(-.125,.165,0)@Rz(.25)),st))))
@shot('c2b','c2',2.95)
def c2b(k):
    sc=k.scene(); P=Pole(sc); fe,ha=feather(sc),hammer(sc); t0=.55; d=Dust(120,3,14,2,a=.5,k=1.2)
    def f(t):
        P.flags(t); x=max(0,t-t0); y=1.55-.5*9.8*x*x*.62; P.sh.step(0.); sc.set(fe,T(-.40,y,1.9)@Ry(.4+.3*t)@Rz(.35)@Sc(1.6)); sc.set(ha,T(.42,y,1.9)@Ry(-.5+.2*t)@Rz(-.2)@Sc(1.5)); yc=lerp(2.1,y+1.25,ez((x-.05)/.7)); p=V3(.35-.10*t,yc,4.5-.10*t)+hand(t,.015); sc.look(p,(0,lerp(1.45,y-.45,ez((x-.05)/.6)),1.6),46,ap=4,foc=2.7); sc.light(2,'point',pos=(0,-34,0),col='#3c9ad8',power=1500,rad=3,shadow=0); sc.light(3,'point',pos=p+V3(1.2,.5,.6),col='#fff0d8',power=5*ez(x/.6),rad=.3,vol=0); sc.fog('#d4e6f2',.0011*(1-ez(x)),k=.95,sky=55); sc.parts=allparts(P.halo(p),d.parts(t)); sc.grade(expo=.92)
    return sc,f
@shot('c2c','c2',6.45)
def c2c(k):
    sc=k.scene(); P=Pole(sc); e=Explorer(sc)
    def f(t): P.flags(t); e.pose(T(0,1.11,5.75)@Ry(np.pi+.0),{**standing(t,.35*np.sin(t*1.1)),'shR':Rz(.30)@Rx(-.35*ez(t/1.)),'elR':Rx(-.9*ez(t/1.))},t,wind=.8,hang=1.); a=lerp(1.05,-1.35,ez(t/(k.dur+.3))); r=lerp(1.9,1.45,ez(t/k.dur)); p=V3(0,1.55,5.75)+V3(r*np.sin(a),lerp(-.25,.25,ez(t/k.dur)),-r*np.cos(a))+hand(t,.01); sc.look(p,(0,1.50,5.75),34,ap=5,foc=r-.15); sc.parts=allparts(P.halo(p),P.snowdrift(t,p)); sc.grade(expo=.92)
    return sc,f
STEP=2.05 # seconds after line c3 begins: the foot leaves the edge
@shot('c3','c3',-.35)
def c3(k):
    sc=k.scene(); P=Pole(sc); e=Explorer(sc); t0=.35+STEP
    def f(t):
        P.flags(t); x=t-t0; r=standing(t,0.); r['head']=Rx(.55); w=ez((x+.55)/.45); r['thR']=Rx(-.85*w*(1-.4*ez(x/.4))); r['knR']=Rx(.75*w); lean=.0+.30*ez((x+.2)/.4)+.35*max(0,x); arms=ez((x+.1)/.35); r['shL']=Rz(-.42+1.3*arms)@Rx(.05); r['shR']=Rz(.42-1.3*arms)@Rx(.05); y=1.11-(.5*9.8*max(0,x)**2); z=5.46-.55*ez((x+.4)/.7)-.5*max(0,x); e.pose(T(0,y,z)@Ry(np.pi)@Rx(lean),r,t,wind=.8,hang=1-ez((x-.05)/.4)); p=V3(.62,2.75,6.55)+V3(-.25*ez(t/3),-.15*ez(t/3),-.35*ez(t/3.))+hand(t,.012); sc.look(p,(.05,lerp(.2,-1.6,ez((x+.3)/.8)),4.6),56,ap=2.5,foc=np.linalg.norm(p-V3(0,.4,5.4)),up=(0,1,-.4)); sc.light(2,'point',pos=(0,-34,0),col='#3c9ad8',power=1500,rad=3,shadow=0); sc.parts=allparts(P.snowdrift(t,p)); sc.grade(expo=.92)
    return sc,f
def fallen(t): return .5*9.81*max(0,t)**2
@shot('c3b','c3',STEP+.70)
def c3b(k):
    """real time, real physics: six seconds of free fall, seen from just below the explorer"""
    sc=k.scene(); P=Pole(sc,below=.22); [sc.show(i,False) for i in P.poles]; e=Explorer(sc); d=Dust(420,4.7,30,1,a=.8,k=1.5,r=(.005,.014),rmin=2.8); lens(sc,shutter=.42,gimax=40); t1=.70
    def f(t):
        h=fallen(t+t1); y0=-h+1.1; e.pose(T(.0,0,.6-.6*ez(t/3))@Ry(np.pi+.9*ez(t/5))@Rx(.55+.45*ez(t/4)),floaty(t,1,1.),t,wind=1.); ground=T(0,h-1.1,0); sc.set(P.gi,ground); P.sh.step(h-1.1); sc.set(P.mk,ground@T(*P.at)); 
        cp=curve((0,(1.4,-2.0,1.8)),(2.2,(1.1,-2.9,1.4)),(k.dur+.5,(-.9,-3.0,1.3)))(t)+hand(t,.04)+.012*min(1,t/3)*np.array([wob(t,7,1),wob(t,8,2),wob(t,7.5,3)]); kk=ez((h-4)/60); d_=P.d; sc.light(0,'sun',dir=d_,col='#ffe9cc',power=3.0*(1-kk),rad=.012); sc.light(1,'point',pos=(0,h+4,0),col='#dff0ff',power=lerp(900,5200,kk),rad=3.); sc.light(2,'point',pos=(0,-34,0),col='#3c9ad8',power=900,rad=3,shadow=0); sc.light(3,'point',pos=cp*.6+V3(1.,.6,0),col='#fff0d8',power=9*kk,rad=.3,vol=0); sc.fog('#0e4a78',.010*kk,k=1.); sc.amb('#6aa8d0',.26); sc.look(cp,(0,1.2,.1),lerp(70,62,ez(t/4)),ap=1.6,foc=np.linalg.norm(cp)); sc.parts=d.parts(t,off=lambda q:fallen(q+t1)*1.); sc.grade(expo=.92)
    return sc,f
class Chips:
    """bits of ice and snow falling beside the explorer: at rest next to them"""
    def __init__(s,sc,n=46,seed=4,R=(1.1,4.2),H=6.):
        q=np.random.default_rng(seed); m=sc.mat(ICE,'#e8f8ff','#7ac8ea','#ffffff',scale=2.,bump=.05,rough=.12,spec=1.,sss=.6,p=(.5,),ecol='#d8f4ff',emit=.16); G_=[sc.mesh(geo.rock(1.,20+i,16,.5,(1,.7,.8))) for i in range(6)]; s.sc=sc; s.it=[]
        for i in range(n): a=q.uniform(0,TAU); r=q.uniform(*R); s.it.append((sc.inst(G_[i%6],mat=m),V3(r*np.cos(a),q.uniform(-H/2,H/2),r*np.sin(a)),q.normal(size=3),q.uniform(.2,1.1),min(.20,.02+q.pareto(2.)*.035),q.uniform(0,6)))
        s.fl=Dust(260,4.,7,seed+1,r=(.004,.010),a=.9,k=1.5,add=True,drift=.25)
    def step(s,t):
        for i,p,ax,w,k,ph in s.it: s.sc.set(i,T(*(p+.12*np.sin(t*.35*w+ph+np.arange(3))))@axang(ax,t*w+ph)@Sc(k))
        return s.fl.parts(t)
def fallscene(k,looks,v=16.,seed=1,dust=260,res=.014,**kw):
    sc=k.scene(); L=Look(sc); sh=L.shaft(*looks,seed=seed,**kw); e=Explorer(sc,res=res); d=Dust(dust,4.7,24,seed,a=.6,k=1.3,rmin=2.5); lens(sc,gimax=30,nsh=1,ngi=1,shutter=.34); return sc,L,sh,e,d
@shot('c4','c4',-.55)
def c4(k):
    sc,L,sh,e,d=fallscene(k,['ice'],seed=2); C=Chips(sc); v=24.; q=k.card('c4',1); cam=curve((0,(2.6,1.1,2.7)),(k.dur*.33,(-.4,.9,3.3)),(k.dur*.66,(-3.0,.3,1.4)),(k.dur+.6,(-2.5,-.7,-1.7)))
    def f(t): sh.step(v*t); e.pose(T(0,.05*np.sin(t*.8),0)@Ry(.4+.10*t)@Rx(1.05+.08*np.sin(t*.5))@Rz(.15*np.sin(t*.4)),floaty(t*.75,1,1.05),t*.7,wind=.55); p=cam(t)+hand(t,.03); air(sc,'ice',cam=p,head=e.lamp()); sc.light(2,'point',pos=(0,60,0),col='#d0ecff',power=2600,rad=3.,shadow=0); sc.light(1,'point',pos=(0,-34,0),col='#1c78c0',power=900,rad=2.5); sc.amb('#3a88bc',.16); sc.look(p,(0,0,0),50,ap=2.6,foc=np.linalg.norm(p)-.2); sc.parts=allparts(C.step(t),d.parts(t,off=lambda q:v*q))
    return sc,f
class Marks:
    """thin rings of light round the shaft, with a word standing on them; they pass at the stated depths"""
    def __init__(s,sc,items,R=4.55,col='#ffe9b8',size=.95,emit=2.2):
        m=sc.mat(CLAY,col,scale=9,rough=.4,p=(.03,),ecol=col,emit=emit); s.sc=sc; s.it=[]; ri=sc.mesh(geo.torus(R,.022,140,8))
        for tx,dep in items:
            g=geo.text(tx,size,.10,.010,wght=700,track=.03); V=g['V']; r=R-.25-size*.8+V[:,1]; a=V[:,0]/(R-.2-size*.4); parts=[crease(G(np.c_[r*np.sin(a+q*TAU/3),V[:,2],-r*np.cos(a+q*TAU/3)],g['F']),30) for q in range(3)] # lying flat, read from above
            s.it.append((sc.inst(ri,mat=m),sc.inst(sc.mesh(merge(*parts)),mat=m),dep))
    def step(s,fallen,rot=0.):
        for a,b,d in s.it: M=T(0,fallen-d,0)@Ry(rot); s.sc.set(a,M); s.sc.set(b,M)
@shot('c5','c5',-.45)
def c5(k):
    sc,L,sh,e,d=fallscene(k,['ice'],seed=3); v=20.; t0=1.15; M=Marks(sc,[('10 s',38.),('350 km/h',72.)],size=1.15,R=4.5); cam=curve((0,(1.1,3.6,1.3)),(k.dur+.5,(-1.2,3.3,1.0)))
    def f(t): sh.step(v*t); M.step(v*t,.5); e.pose(Rx(1.2)@Rz(.35+.05*t),floaty(t,1),t,wind=.9); p=cam(t)+hand(t,.04); air(sc,'ice',cam=p,head=e.lamp()); sc.look(p,(0,-1.4,0),66,ap=1.5,foc=np.linalg.norm(p)); sc.parts=d.parts(t,off=lambda q:v*q)
    return sc,f
@shot('c6','c6',-.45)
def c6(k):
    """every winter lays one more page on the pile"""
    sc=k.scene(); studio(sc,'#0c1c28','#2a5a78',y=-2.2,R=12); sc.amb('#4a6a80',.34); sc.vol(.006,steps=8,mx=16); q=np.random.default_rng(5); N=46; H=.085; W=2.6; ma=[sc.mat(ICE,c,'#5aa8cc','#ffffff',scale=1.6,bump=.08,rough=.4,spec=.35,sss=.5,p=(.3,),ecol='#c8f0ff',emit=.07) for c in ('#eef8fd','#cfe8f4','#e2f2fa','#b8dcee')]; me=[]
    for i in range(7): c=np.array([(-W/2,-W/2),(W/2,-W/2),(W/2,W/2),(-W/2,W/2)]); P=[]; [P.extend([a+(b-a)*x+q.normal(size=2)*.018 for x in np.linspace(0,1,16)[:-1]]) for a,b in zip(c,np.roll(c,-1,0))]; me.append(sc.mesh(xf(geo.extrude([np.array(P)],H*.90,.016),Rx(-np.pi/2))))
    S_=[sc.inst(me[i%7],mat=ma[q.integers(4)]) for i in range(N)]; rot=q.normal(size=N)*.02; fl=q.uniform(-1,1,(520,3))*(1.9,1.,1.9); vy=q.uniform(.55,.95,520); per=.52; tp=1.15; c2=k.card('c6',1)
    def f(t):
        g=t/per; n=int(g); x=g-n
        for j in range(N):
            a=(j-n)%N; a=a if a>0 or True else a # a=0 newest page, settling from above
            y=tp-H*(a+ez(x/.6))-H*.5; drop=0.
            if a==N-1: y=tp-H*.5+.55*(1-ein(x/.6,2))*(x<.6); sc.show(S_[j],x>.02)
            else: sc.show(S_[j],True)
            sc.set(S_[j],T(0,y,0)@Ry(rot[j]),a==N-1 and x<.1)
        yy=(fl[:,1]*1.7+1.7-vy*t)%3.4; P=np.c_[fl[:,0]+.12*np.sin(t*.9+fl[:,1]*9),tp+yy,fl[:,2]+.12*np.cos(t*.8+fl[:,0]*9)]; Q=P+np.c_[0*vy,vy/24,0*vy]; p=curve((0,(3.4,2.9,3.8)),(c2,(3.0,2.0,3.6)),(k.dur+.5,(1.5,.15,3.1)))(t)+hand(t,.015); at=curve((0,(0,1.0,0)),(c2,(0,.6,0)),(k.dur+.5,(.1,-.35,0)))(t); follow(sc,p,at,40,40,kc='#fff0dc'); sc.look(p,at,38,ap=4,foc=np.linalg.norm(p-V3(.6,at[1],1.3))); sc.parts=particles(P,Q,fl[:,0]*.004+.012,srgb('#ffffff')*1.0,.9)
    return sc,f
@shot('c6b','c6',8.95)
def c6b(k):
    """close to the wall: years carved in the ice"""
    sc,L,sh,e,d=fallscene(k,['icedeep'],seed=4); Y=[('1492',6.),('1066',12.5),('AD 1',19.),('1000 BC',25.5),('2560 BC',33.)]; m=sc.mat(CLAY,'#e8f8ff',scale=9,rough=.4,p=(.03,),ecol='#d8f4ff',emit=1.0); it=[]
    for s_,dep in Y: g=geo.text(s_,.80,.05,.010,wght=600,track=.05); V=g['V']; a=V[:,0]/4.7; r=4.72-V[:,2]; it.append((sc.inst(sc.mesh(crease(G(np.c_[r*np.sin(a),V[:,1],-r*np.cos(a)],g['F']),30)),mat=m),dep))
    py=[geo.lathe([(0,h),(w,0)],4,30) for w,h in ((1.05,.95),(.80,.72),(.50,.42))]; pg=merge(*[xf(g,T(x,0,0)@Ry(np.pi/4)@Sc(1,1,.25)) for g,x in zip(py,(-.9,.75,1.95))]); pi=sc.inst(sc.mesh(pg),mat=sc.mat(CLAY,'#ffd890',scale=6,rough=.6,p=(.1,),ecol='#ffc860',emit=.7)); te=k.end('c6')-1.55; yy=keys((0,0.),(te*.45,17.),(te,31.8),(te+1.8,34.2),(k.dur+.4,40.))
    def f(t):
        h=float(yy(t)); sh.step(h); [sc.set(i,T(0,h-dep,0)) for i,dep in it]; sc.set(pi,T(0,h-34.7,-4.35)@Sc(.62)); e.pose(T(1.9,1.6,-1.2)@Ry(-.5)@Rx(1.15),floaty(t,1),t,wind=.8); p=V3(-.9+.12*t,.35,.6)+hand(t,.03); air(sc,'icedeep',cam=p,head=e.lamp(),key=.0); sc.light(0,'point',pos=(1.6,1.6,-1.4),col='#fff0dc',power=26,rad=.4,vol=0); sc.look(p,(.10,-.35,-4.6),52,ap=2.6,foc=5.1); sc.parts=d.parts(t,off=lambda q:float(yy(q)))
    return sc,f
class Strings:
    """IceCube: strings of glass eyes hanging in clear ice"""
    def __init__(s,sc,n=54,H=60.,gap=3.4,seed=3,rmin=7.,rmax=44.,r=.24):
        q=np.random.default_rng(seed); s.sc=sc; s.H=H; s.gap=gap; pts=[]
        for i in range(-6,7):
            for j in range(-6,7): x=8.2*(i+.5*j)+q.normal()*.6; z=8.2*.866*j+q.normal()*.6; rr=np.hypot(x,z); (rmin<rr<rmax) and pts.append((x,z,q.uniform(0,gap)))
        gl=sc.mat(CLAY,'#eaf8ff',rough=.08,spec=1.3,flags=REFL,ecol='#9fe0ff',emit=.55); go=sc.mat(METAL,'#ffd98a','#c89038',metal=1,rough=.2,spec=1,scale=6,ecol='#ffcf80',emit=.5); st=sc.mat(CLAY,'#c8d8e0',rough=.4,spec=.8,ecol='#8ad0ff',emit=.35); k=int(round(H/gap)); s.H=k*gap; one=merge(withmat(geo.sphere(r,20),gl),withmat(xf(geo.torus(r*1.02,r*.10,24,8),np.eye(4)),st),withmat(xf(geo.sphere(r*.86,16),T(0,-r*.16,0)),go)); me=sc.mesh(merge(*[xf(one,T(0,j*gap,0)) for j in range(k)],withmat(geo.cyl(.014,s.H,6,0.),st) if False else withmat(xf(geo.cyl(.016,s.H,6,0.),T(0,s.H/2,0)),st))); s.it=[(sc.inst(me),sc.inst(me),x,z,o) for x,z,o in pts]; s.pts=pts; s.y=0.
    def step(s,y):
        for a,b,x,z,o in s.it: u=(y+o)%s.gap; s.sc.set(a,T(x,u-s.gap,z),u<.5*s.gap*.9 and s.y>u); s.sc.set(b,T(x,u-s.gap-s.H,z),u<.5*s.gap*.9 and s.y>u)
        s.y=(y+0)%s.gap
@shot('c7','c7',-.55)
def c7(k):
    sc,L,sh,e,d=fallscene(k,['icedeep'],seed=5); v=17.; q=np.random.default_rng(4); n=150; a=q.uniform(0,TAU,n); r=q.uniform(5.3,26,n); pts=np.c_[r*np.cos(a),q.uniform(-26,0,n),r*np.sin(a)]; me=sc.mesh(geo.sphere(.42,14)); m=sc.mat(CLAY,'#ffffff',ecol='#a8e6ff',emit=16.); I=[sc.inst(me,mat=m,mask=1) for _ in range(n)]
    def f(t):
        sh.step(v*t); x=ez((t-.5)/2.2); e.pose(Rx(1.2)@Rz(.25),{**floaty(t,1),'head':Rx(-.25)},t,wind=.8); p=V3(.9,3.3,1.2)+hand(t,.03); air(sc,'icedeep',cam=p,head=e.lamp(),key=lerp(.9,.35,x),below=lerp(.5,1.6,x)); [sc.set(i,T(*(P*(.62,1,.62)+V3(0,-52+v*t*.55,0)))@Sc(1.5*x*(.5+.5*np.sin(t*3+j)**2)+1e-3)) for j,(i,P) in enumerate(zip(I,pts))]; sc.look(p,(0,-3.2,0),60,ap=1.5,foc=np.linalg.norm(p)); sc.parts=d.parts(t,off=lambda q:v*q)
    return sc,f
def cube_air(sc,cam,e,k=1.): sc.env('#01060f','#02182c','#04263e',k=1.); sc.amb('#1c5a88',.30); sc.fog('#021626',.022,k=1.); sc.light(0,'point',pos=np.asarray(cam)*.55+V3(1.4,1.6,.8),col='#fff0dc',power=30*k,rad=.4,vol=0); sc.light(1,'point',pos=(0,-26,0),col='#2a90d8',power=900*k,rad=3); sc.light(2,'point',pos=(0,30,0),col='#4ab0e8',power=500*k,rad=3,shadow=0); sc.vol(.010,steps=8,mx=50)
def tubewall(sc,R=5.,H=60.):
    """the shaft in clear ice: only glints"""
    g=geo.surf(lambda u,v:(R*np.cos(u*TAU),(v-.5)*H,R*np.sin(u*TAU)),90,2,True); g['N']=-np.abs(g['N'])*0+np.c_[-g['V'][:,0]/R,0*g['V'][:,0],-g['V'][:,2]/R]; return sc.inst(sc.mesh(g),mat=sc.mat(CLAY,'#bfe8ff',flags=GLASS),mask=1)
@shot('c8','c8',-.45)
def c8(k):
    sc=k.scene(); S=Strings(sc); e=Explorer(sc); d=Dust(420,16,40,1,a=.6,k=.9,r=(.008,.02),rmin=5.2); d2=Dust(160,4.6,24,2,a=.5,k=1.1); lens(sc,gimax=30,nsh=1,ngi=1,shutter=.34); v=9.; cam=curve((0,(2.2,3.2,2.4)),(k.dur*.5,(3.4,.9,.6)),(k.dur+.5,(2.7,-.6,-2.4)))
    def f(t): S.step(v*t); e.pose(Ry(.2*t)@Rx(.95),{**floaty(t,2),'head':Rx(-.1)@Ry(.7*np.sin(t*.7))},t,wind=.7); p=cam(t)+hand(t,.03); cube_air(sc,p,e); sc.look(p,(0,lerp(-1.4,.4,ez(t/k.dur)),0),62,ap=1.8,foc=np.linalg.norm(p)); sc.parts=allparts(d.parts(t,off=lambda q:v*q),d2.parts(t,off=lambda q:v*q))
    return sc,f
@shot('c8b','c8',4.05)
def c8b(k):
    """one glass eye, close"""
    sc=k.scene(); S=Strings(sc,rmin=9.5); e=Explorer(sc,.8); m=sc.mat; r=1.; gl=m(CLAY,'#dff4ff',flags=GLASS); go=m(METAL,'#ffd98a','#c89038',metal=1,rough=.12,spec=1,scale=3,flags=REFL,ecol='#ffb84a',emit=.25); st=m(METAL,'#d0d8de','#98a4ac',metal=1,rough=.3,spec=1,scale=5,bump=.03); dk=m(CLAY,'#12202a',scale=5,rough=.6,p=(.1,)); lite=m(CLAY,'#ffffff',ecol='#8ae0ff',emit=7.); th=np.linspace(np.pi/2+.10,np.pi-.001,24); pmt=geo.lathe(np.c_[.80*np.sin(th),.80*np.cos(th)*.92-.06],48,60); board=[withmat(xf(geo.cyl(.62-.12*i,.035,40),T(0,.14+.16*i,0)),dk) for i in range(3)]; le=[withmat(xf(geo.sphere(.028,10),T(.50*np.cos(a),.19,.50*np.sin(a))),lite) for a in np.arange(12)*TAU/12]
    D=sc.inst(sc.mesh(merge(withmat(pmt,go),withmat(xf(geo.torus(.80,.035,60,10),T(0,-.08,0)),dk),*board,*le,withmat(geo.torus(1.035,.055,72,12),st),*[withmat(geo.tube([(1.05*np.cos(a),0,1.05*np.sin(a)),(.55*np.cos(a),1.35,.55*np.sin(a)),(0,2.3,0)],.018,8),st) for a in np.arange(3)*TAU/3],withmat(xf(geo.cyl(.045,18,14,0.),T(.0,11.3,0)),dk),*[withmat(geo.tube([(1.05*np.cos(a),0,1.05*np.sin(a)),(.55*np.cos(a),-1.35,.55*np.sin(a)),(0,-2.3,0)],.018,8),st) for a in np.arange(3)*TAU/3],withmat(xf(geo.cyl(.045,18,14,0.),T(.0,-11.3,0)),dk)))); G1=sc.inst(sc.mesh(geo.sphere(1.,72)),mat=gl,mask=1); d=Dust(260,6,14,1,a=.6,k=1.,r=(.004,.012)); cam=curve((0,(2.9,1.1,3.7)),(k.dur+.4,(1.5,-.35,2.9)))
    def f(t): S.step(2.*t); y=.10*np.sin(t*.7); sc.set(D,T(0,y,0)@Ry(.3+.12*t)); sc.set(G1,T(0,y,0)); e.pose(T(-4.9,7.6-3.6*t,-.9)@Ry(.8)@Rx(1.1),floaty(t,1),t,wind=.9); p=cam(t)+hand(t,.015); cube_air(sc,p,e); sc.light(0,'point',pos=(3.0,2.6,3.6),col='#fff0dc',power=50,rad=.3,vol=0); sc.light(3,'point',pos=(0,y+.3,0),col='#7ad8ff',power=2.2,rad=.1,shadow=0); sc.look(p,(-.35,0,0),46,ap=4,foc=np.linalg.norm(p)-.9); sc.parts=d.parts(t)
    return sc,f
def array_pts():
    P=[]
    for j in range(-5,6):
        n=11-abs(j)
        for i in range(n): x=i-(n-1)/2; P.append((x,j*.866)) if abs(x)+abs(j)*.5<5.2 else None
    return np.array(P)
def lab_geo(): return merge(color(xf(geo.box(.62,.20,.34,.02),T(0,.28,0)),srgb('#2f6fa8')),*[color(xf(geo.cyl(.075,.52,24),T(x,.26,0)),srgb('#d8e2ea')) for x in (-.38,.38)],*[color(xf(geo.cyl(.012,.2,8),T(x,.10,z)),srgb('#5a666e')) for x in (-.22,.22) for z in (-.12,.12)])
@shot('c8c','c8',8.15)
def c8c(k):
    """the whole telescope: a cubic kilometre of ice, with a small house on top"""
    sc=k.scene(); P=array_pts()*.42; q=np.random.default_rng(3); W=5.2; H0,H1=-3.0,-6.0; ic=sc.mat(CLAY,'#cfeeff',flags=GLASS); top=geo.surf(lambda u,v:((u-.5)*60,.05*geo.fbm(np.stack([(u-.5)*30,0*u,(v-.5)*30],-1),3,3),(v-.5)*60),80,80); top['F']=top['F'][:,::-1] if top['N'][:,1].mean()<0 else top['F']; top['N']=np.where(top['N'][:,1:2]<0,-top['N'],top['N']); r2=(top['V'][:,0]**2+top['V'][:,2]**2); cut=(np.abs(top['V'])[:,[0,2]].max(1)<0); sn=sc.mat(SNOW,'#f2f8fd',scale=2,bump=.2,rough=.85,p=(.5,)); F=top['F'][~((top['V'][top['F']][:,:,2]>2.4).any(1))]; sc.inst(sc.mesh(dict(top,F=F)),mat=sn); sc.inst(sc.mesh(lab_geo()),T(.2,.02,.3)@Sc(1.05),mat=sc.mat(CLAY,'#ffffff',scale=9,bump=.02,rough=.45,spec=.4,p=(.06,),flags=VCOL)); m=sc.mat(CLAY,'#ffffff',ecol='#8ae0ff',emit=3.2); w=sc.mat(CLAY,'#9ac8e0',ecol='#6ac0f0',emit=.35); me=sc.mesh(merge(*[xf(geo.sphere(.040,8),T(0,H0+(H1-H0)*i/17,0)) for i in range(18)])); wi=sc.mesh(xf(geo.cyl(.006,-H1,5,0.),T(0,H1/2,0))); I=[(sc.inst(me,mat=m),sc.inst(wi,T(x,0,z),mat=w),x,z) for x,z in P]; hole=sc.inst(sc.mesh(xf(geo.cyl(.055,9,20,0.),T(0,-4.5,0))),mat=sc.mat(CLAY,'#ffe0a0',ecol='#ffc860',emit=1.6)); st=Dust(300,9,16,2,a=.6,k=.8,r=(.006,.016))
    def f(t):
        for j,(a,b,x,z) in enumerate(I): sc.set(a,T(x,0,z)); sc.I['emit'][a]=.25+1.0*ez((t-.1-np.hypot(x,z)*.35)/.6)
        p=curve((0,(4.6,-2.6,9.5)),(k.dur+.5,(3.0,1.3,11.5)))(t)+hand(t,.02); sc.env('#01060f','#04243c','#021019',k=1.); sc.amb('#2a6a98',.36); sc.fog('#021828',.030,k=1.); sc.light(0,'point',pos=(4,6,7),col='#fff0dc',power=150,rad=.5,vol=0); sc.light(1,'point',pos=(0,-4.5,1.),col='#3aa8f0',power=60,rad=1.5); sc.look(p,(0,-2.6,0),44,ap=2.5,foc=10); sc.parts=st.parts(t)
    return sc,f
def streaks(t,n,seed=1,R=1.9,v=5.,L=.55,col='#7ad8ff',k=2.2,r=.0035,box=6.):
    """neutrinos: straight lines crossing everything in every direction"""
    q=np.random.default_rng(seed); D=q.normal(size=(n,3)); D/=np.linalg.norm(D,axis=1,keepdims=True); O=q.normal(size=(n,3)); O-=D*(O*D).sum(1,keepdims=True); O=O/np.linalg.norm(O,axis=1,keepdims=True)*np.sqrt(q.random(n))[:,None]*R; s=(q.uniform(0,box,n)+v*q.uniform(.7,1.3,n)*t)%box-box/2; m=9; u=np.linspace(0,1,m); P=(O[:,None]+D[:,None]*(s[:,None]-L*u)[...,None]).reshape(-1,3); Q=(O[:,None]+D[:,None]*(s[:,None]-L*(u+2.1/(m-1)))[...,None]).reshape(-1,3); return particles(P,Q,r,np.repeat(np.tile((1-u)[:,None],(n,1)),3,1)*srgb(col)*k,.8,True)
@shot('c9','c9',-.40)
def c9(k):
    sc=k.scene(); g=GlassGlobe(sc,emit=.02); st=stars(1300,6,-1,300,(.35,.95),1.2); c=k.card('c9',1); P=array_pts()*.0085; m=sc.mat(CLAY,'#ffffff',ecol='#8ae0ff',emit=6.); one=sc.mesh(merge(*[xf(geo.sphere(.0034,8),T(x,-.03-.012*i,z)) for x,z in P for i in range(6)])); ar=sc.inst(one,mat=m); g.add(ar,T(0,-1.0,0)@Rx(np.pi)); hot=sc.mat(CLAY,'#ffffff',ecol='#8ae4ff',emit=16.); tr=sc.inst(sc.mesh(geo.cyl(.0055,1.,12)),mat=hot); T1=[c+.25,c+1.75,c+3.1]; at=curve((0,(0,0,0)),(c+.6,(0,-.1,0)),(k.dur+.4,(0,.52,0)))
    def f(t):
        g.place(Rx(np.pi)@Ry(.4+.10*t)); sc.set(tr,T(0,-99,0)); fl=0.
        for x0 in T1:
            x=t-x0
            if 0<x<.95: h=lerp(-2.4,3.4,x/.95); y0=max(-2.6,h-1.5); sc.set(tr,T(0,(h+y0)/2,0)@Sc(1,h-y0,1)); fl=np.exp(-((h-.95)/.6)**2)
            elif x>=.95: fl=max(fl,np.exp(-(x-.95)*3)*.5)
        sc.I['emit'][ar]=.35+3.5*fl; p=curve((0,(3.2,.7,3.0)),(c,(1.2,.4,3.9)),(k.dur+.4,(-.5,1.25,2.35)))(t)+hand(t,.012); follow(sc,p,(0,0,0),46,46); sc.env('#02050e','#0c1c38','#03060e',k=.8); sc.amb('#405878',.34); sc.light(3,'point',pos=(0,1.05,0),col='#7ad8ff',power=.5*fl,rad=.05,shadow=0); sc.look(p,at(t),lerp(40,36,ez(t/k.dur)),ap=2.5,foc=np.linalg.norm(p-at(t))-.5*(1-ez((t-c)/2))); sc.parts=allparts(starparts(st,p),streaks(t,130,k=5.*(1-.6*ez((t-c)/1.)),r=.0050,L=.8))
    return sc,f
@shot('c10','c10',-.40)
def c10(k):
    """two travellers, one line"""
    sc=k.scene(); c=CutEarth(sc); st=stars(1300,5,R=500,k=1.3); be=sc.inst(sc.mesh(geo.sphere(.024,24)),mat=sc.mat(CLAY,'#ffd040',ecol='#ffc030',emit=6.)); hot=sc.mat(CLAY,'#ffffff',ecol='#8ae4ff',emit=16.); tr=sc.inst(sc.mesh(geo.cyl(.006,1.,12)),mat=hot); ax=.034; sc.inst(sc.mesh(geo.cyl(.003,2.02,12)),T(ax,0,ax),mat=sc.mat(CLAY,'#ffffff',ecol='#ffe8b0',emit=.9)); q=k.card('c10',1); T1=[.75,q+.35,q+1.7]
    def f(t):
        c.place(np.eye(4)); y=1.0-.030*t-.004*t*t; sc.set(be,T(ax,y,ax)); sc.set(tr,T(0,-99,0)); g=0.
        for x0 in T1:
            x=t-x0
            if 0<x<.42: h=lerp(-1.6,2.2,x/.42); y0=max(-1.8,h-1.3); sc.set(tr,T(ax,(h+y0)/2,ax)@Sc(1,h-y0,1)); g=1.
            elif x>=.42: g=max(g,np.exp(-(x-.42)*5))
        az=np.pi/4+lerp(.35,-.25,ez(t/k.dur)); d=lerp(3.5,2.6,ez(t/k.dur)); p=V3(d*np.cos(az),.55,d*np.sin(az))+hand(t,.01); sc.env('#02040c','#0a1630','#03050c',k=.5); sc.amb('#5a5a70',.22); sc.light(0,'point',pos=p+V3(-1.6,1.5,.4),col='#fff0dc',power=22,rad=.25); sc.light(1,'point',pos=(.22,0,.22),col='#7ad8ff',power=1.6*g,rad=.06); sc.light(2,'sun',dir=(-.6,.3,-.7),col='#4a8aff',power=1.6); sc.look(p,(0,.16,0),40,ap=2.6,foc=np.linalg.norm(p-V3(0,.6,0))); sc.parts=starparts(st,p)
    return sc,f
STILLS=['a1','a7','b6b','b10','c1','c3b','c4','c8']
@shot('c10b','c10',5.55)
def c10b(k):
    """a strip of film; one frame of it lights up"""
    from PIL import Image
    sc=k.scene(); studio(sc,'#0c0e14','#28323f',y=-2.2,R=12); sc.amb('#404850',.30); m=sc.mat; bk=m(CLAY,'#15120f',scale=6,bump=.02,rough=.25,spec=.9,p=(.05,)); W,Hh,pit=1.6,.9,1.86; N=13; path=lambda x:(x,.16*np.sin(x*.55),-.55*np.sin(x*.42+.6)); fr=[]
    def tex(i):
        f=f'{SCRATCH}/stills/{STILLS[i%len(STILLS)]}.png'
        if os.path.exists(f): a=np.asarray(Image.open(f).convert('RGB').resize((640,360)))/255.
        else: a=np.tile(np.linspace(.2,.8,640)[None,:,None],(360,1,3))
        return sc.tex(srgb(a))
    tx=[tex(i) for i in range(len(STILLS))]
    for i in range(N):
        o=[np.array([(-pit/2,-.72),(pit/2,-.72),(pit/2,.72),(-pit/2,.72)])]+[np.array([(x-.055,y-.045),(x-.055,y+.045),(x+.055,y+.045),(x+.055,y-.045)]) for y in (-.60,.60) for x in np.linspace(-pit/2,pit/2,9)[:-1]+pit/16]+[np.array([(-W/2,-Hh/2),(-W/2,Hh/2),(W/2,Hh/2),(W/2,-Hh/2)])]; body=withmat(geo.extrude(o,.02,.004),bk); g=geo.surf(lambda u,v:((u-.5)*W*1.01,(.5-v)*Hh*1.01,0*u),20,2); g['N']=np.tile([0,0,1.],(len(g['V']),1)); g['F']=g['F'][:,::-1] if geo.fn(g['V'],g['F'])[:,2].mean()<0 else g['F']; im=m(IMAGE,'#ffffff',tex=tx[i%len(tx)],scale=9,rough=.3,spec=.5,p=(.0,),ecol='#ffffff',emit=0.); fr.append((sc.mesh(merge(body)),sc.mesh(g),im))
    I=[(sc.inst(a,mat=-1),sc.inst(b,mat=im)) for a,b,im in fr]; hold=1.25; pick=6
    def f(t):
        x=2.4*min(t,hold)-1.2*np.clip(t-0,0,hold)**2/hold; s0=-pick*pit+1.0-(2.4*hold-1.2*hold)+x
        for i,(a,b) in enumerate(I): u=s0+i*pit; P=np.array(path(u)); Q=np.array(path(u+.05)); d=(Q-P)/np.linalg.norm(Q-P); M=np.eye(4); z=np.cross(d,(0,1,0)); z/=np.linalg.norm(z); M[:3,0]=d; M[:3,2]=z; M[:3,1]=np.cross(z,d); M[:3,3]=P; pop=ez((t-hold-.1)/.5)*(i==pick); M=M@T(0,0,.5*pop)@Sc(1+.08*pop); sc.set(a,M); sc.set(b,M); on=i==pick; sc.I['tint'][b]=(1.9*(1 if not on else 1+.9*pop))*(1-.72*ez((t-hold)/.6)*(not on)); 
        c=np.array(path(1.0)); p=curve((0,(-1.6,.5,4.6)),(hold,(.0,.25,4.2)),(k.dur+.5,(.95,.12,3.0)))(t)+hand(t,.012); follow(sc,p,c,40,34); sc.light(3,'point',pos=c+V3(0,0,-1.),col='#cfe8ff',power=3*ez((t-hold)/.5),rad=.2,shadow=0); sc.look(p,c+V3(-.25*(1-ez(t/hold)),0,.2),34,ap=4,foc=np.linalg.norm(p-c)-.4)
    return sc,f
@shot('c11','c11',-1.45)
def c11(k):
    """one frame of blue light"""
    sc,L,sh,e,d=fallscene(k,['icedeep'],seed=6); v=18.; n0=int(round(1.12*24)); beam=sc.inst(sc.mesh(geo.cyl(.05,120,16,0.)),T(.9,0,-.9),mat=sc.mat(CLAY,'#ffffff',ecol='#8adcff',emit=26.),mask=1); c=k.line('c12'); cam=curve((0,(1.0,3.4,1.5)),(c,(.3,3.7,1.3)),(k.dur+.5,(-.8,3.2,1.6)))
    def f(t):
        on=int(round(t*24))==n0; sh.step(v*t); x=t-n0/24; r=floaty(t,3); up=ez((x-.25)/.45)*(1-ez((x-2.6)/.8)); r['head']=Rx(-.12-.55*up)@Ry(.5*up); e.pose(Rx(1.15-.25*up)@Rz(.3),r,t,wind=.8); p=cam(t)+hand(t,.03); air(sc,'icedeep',cam=p,head=e.lamp()); sc.show(beam,on,1); sc.light(4,'point',pos=(.9,0,-.9),col='#7ad8ff',power=130 if on else 0,rad=.2,shadow=0); sc.light(5,'point',pos=(.9,-12,-.9),col='#7ad8ff',power=900 if on else 0,rad=.2,shadow=0); sc.look(p,(0,-1.6,0),62,ap=1.6,foc=np.linalg.norm(p)); sc.parts=d.parts(t,off=lambda q:v*q)
    return sc,f
