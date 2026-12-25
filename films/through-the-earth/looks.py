"""Named looks: wall materials, light and air for every layer of the Earth, so that all scenes agree with each other."""
from kit import *
def palette(cols,n=512,seed=0,thin=(2,22),j=.16):
    r=np.random.default_rng(seed); c=np.array([srgb(x) for x in cols]); a=np.zeros((n,1,3)); y=0; last=-1
    while y<n:
        h=int(r.integers(*thin)); i=r.integers(len(c)); i=(i+1)%len(c) if i==last else i; last=i; a[y:y+h]=c[i]*r.uniform(1-j,1+j); y+=h
    return a
ROCKC=['#8a6a4c','#a8855c','#6b5344','#c2a074','#57483f','#8f7f6a','#74563f','#b98d5e','#4b3d38']
class Look:
    """wall, props, lights(sc,head) and air for one layer"""
    def __init__(s,sc):
        m=sc.mat; s.sc=sc; s.tx=sc.tex(palette(ROCKC,512,3))
        s.ice=m(ICE,'#e6f6fb','#4aa0cc','#ffffff',scale=.55,bump=.07,rough=.22,spec=.55,sss=.55,p=(1.5,),ecol='#c8f0ff',emit=.10)
        s.icedeep=m(ICE,'#7cc4e4','#0f4d7c','#d8f4ff',scale=.55,bump=.07,rough=.18,spec=.7,sss=.5,p=(1.5,),ecol='#5ac0ff',emit=.06)
        s.rock=m(STRATA,'#ffffff',scale=.8,bump=.42,rough=.85,spec=.12,p=(.030,.10),tex=s.tx); s.rockp=m(CLAY,'#7d6450',scale=1.6,bump=.5,rough=.85,spec=.12,p=(.7,))
        s.oliv=m(CLAY,'#0a2206',scale=1.2,bump=.3,rough=.6,spec=.3,p=(.5,),ecol='#3c8a10',emit=.02); s.olivp=m(GEM,'#66b81c','#063010','#e4ff7a',scale=1.,bump=.012,rough=.07,spec=2.4,p=(0,.10,.6,2.2),ecol='#ffd040',emit=.05,sss=.0)
        s.ring=m(CLAY,'#04103c',scale=1.2,bump=.3,rough=.6,spec=.3,p=(.5,),ecol='#1a50d0',emit=.03); s.ringp=m(GEM,'#2a74ff','#061c78','#7ac8ff',scale=1.,bump=.012,rough=.07,spec=2.4,p=(0,.12,.6,1.9),ecol='#7ab0ff',emit=.06,sss=.0)
        s.brid=m(CLAY,'#1c0a04',scale=1.2,bump=.3,rough=.6,spec=.3,p=(.5,),ecol='#ff5a10',emit=.04); s.bridp=m(GEM,'#aa5c2a','#3a1608','#ffc070',scale=.9,bump=.012,rough=.08,spec=2.2,p=(0,.45,.6,2.2),ecol='#ff6a1a',emit=.05)
        s.bridhot=m(CLAY,'#2c0c04',scale=1.2,bump=.3,rough=.6,spec=.3,p=(.5,),ecol='#ff4a0c',emit=.42); s.bridhotp=m(GEM,'#9a4a24','#4c1606','#ffb060',scale=.9,bump=.012,rough=.09,spec=2.,p=(0,2.4,.6,2.6),ecol='#ff5a10',emit=.09)
        s.iron=m(CLAY,'#0c0a0c',scale=1.2,bump=.3,rough=.55,spec=.4,p=(.5,),ecol='#ff7a28',emit=.15); s.ironp=m(GEM,'#7484a4','#0e0c14','#ffffff',scale=.8,bump=.012,rough=.08,spec=2.4,metal=.5,p=(0,2.2,.9,3.8),ecol='#ff7a20',emit=.045)
        s.molten=m(MOLTEN,'#ffffff',scale=.10,bump=.12,rough=.35,spec=.5,p=(1.,.8),emit=1.)
    def layer(s,n,d,tint=None):
        k,w,p={'ice':('ice',s.ice,None),'icedeep':('ice',s.icedeep,None),'rock':('rock',s.rock,s.rockp),'oliv':('gem',s.oliv,s.olivp),'ring':('gem',s.ring,s.ringp),'brid':('block',s.brid,s.bridp),'bridhot':('block',s.bridhot,s.bridhotp),'iron':('iron',s.iron,s.ironp)}[n]; return (d,k,w,p,tint)
    def shaft(s,*names,**k):
        """names: 'ice', or ('rock',700.) = starts at that travelled depth, or ('rock',700.,tint)"""
        return Shaft(s.sc,[s.layer(n,-1e9 if i==0 else 0) if isinstance(n,str) else s.layer(n[0],n[1],n[2] if len(n)>2 else None) for i,n in enumerate(names)],**k)
AIR={ # below: glow from the deep; above: light from the entrance side; key: soft light travelling beside the camera; fog; ambience
 'ice':dict(below=('#3c9ad8',0),above=('#e8f7ff',5200),key=('#fff2dc',30),fog=('#0e4a78',.011,1.),amb=('#4a9ac8',.20)),
 'icedeep':dict(below=('#2a80c8',420),above=('#9cd8ff',900),key=('#ffeccc',34),fog=('#03203a',.016,1.),amb=('#1c5a88',.16)),
 'rock':dict(below=('#ff8a3c',500),above=('#a8c8e8',500),key=('#ffe6c0',80),fog=('#0c0806',.015,1.),amb=('#5a4c40',.14)),
 'oliv':dict(below=('#dcff70',5200),above=('#58b8ff',600),key=('#fff4dc',38),kr=5.6,fog=('#04180c',.007,1.),amb=('#1c6a40',.035),vol=.0035),
 'ring':dict(below=('#8ad8ff',5600),above=('#5a90ff',900),key=('#fff0e0',38),kr=5.6,fog=('#030c38',.007,1.),amb=('#1c48b8',.05),vol=.0035),
 'brid':dict(below=('#ffb050',4600),above=('#6a9aff',700),key=('#ffe8c8',44),kr=5.6,fog=('#1a0803',.007,1.),amb=('#70441f',.045),vol=.0035),
 'bridhot':dict(below=('#ff8a34',7000),above=('#ff5a50',900),key=('#ffe0b8',44),kr=5.6,fog=('#280a02',.008,1.),amb=('#7a3a12',.06),vol=.0040),
 'iron':dict(below=('#ffffff',14000),above=('#ff9a40',1200),key=('#dfe8ff',19),kr=5.4,fog=('#0a0a10',.007,1.),amb=('#5a6a98',.03),vol=.0035)}
def air(sc,a,b=None,t=0.,cam=(0,3,0),head=(0,0,0),k=1.,key=1.,below=1.,vol=.012,side=1.,fogk=1.):
    """set lights and fog for look a, blended towards b by t. lights: 0 key beside the camera, 1 deep glow, 2 from above, 3 headlamp"""
    A=AIR[a]; B=AIR[b or a]; c=lambda n:(mix(A[n][0],B[n][0],t),lerp(A[n][1],B[n][1],t)); K,kp=c('key'); D,dp=c('below'); U,up=c('above'); cam=np.asarray(cam,float); d=-cam/(np.linalg.norm(cam)+1e-6); sd=np.cross(d,(0,1,.01)); sd/=np.linalg.norm(sd)+1e-6; kpos=cam*.42+sd*2.7*side+V3(0,1.5,0); rr=np.hypot(kpos[0],kpos[2]); kpos=kpos*V3(min(1,3.6/max(rr,.1)),1,min(1,3.6/max(rr,.1)))
    sc.light(0,'point',pos=kpos,col=K,power=kp*k*key,rad=.4,vol=0,range=lerp(A.get('kr',0) or 60,B.get('kr',0) or 60,t)); sc.light(1,'point',pos=(0,-34,0),col=D,power=dp*k*below,rad=2.5); sc.light(2,'point',pos=(0,44,0),col=U,power=up*k,rad=2.5,shadow=0); sc.light(3,'point',pos=head,col='#fff0d8',power=.030,rad=.06,range=.9,shadow=0,vol=0)
    F0,F1=A['fog'],B['fog']; sc.fog(mix(F0[0],F1[0],t),lerp(F0[1],F1[1],t)*fogk,k=k); G0,G1=A['amb'],B['amb']; sc.amb(mix(G0[0],G1[0],t),lerp(G0[1],G1[1],t)*k)
    vol and sc.vol(vol*lerp(A.get('vol',.012),B.get('vol',.012),t)/.012,(1,1,1),steps=8,mx=60)
def lens(sc,**k): [setattr(sc.f,a,v) for a,v in k.items()]
