"""Where do you dig?"""
from assets import *
from film import shot
def warm_room(sc,key=(2.6,3.2,2.4),kp=46,rim=30): 
    studio(sc,'#17120f','#4a3222',y=-1.32); sc.light(0,'point',pos=key,col='#ffdcae',power=kp,rad=.45); sc.light(1,'point',pos=(-3.6,1.8,-2.6),col='#6ea8ff',power=rim,rad=.6); sc.amb('#4a3a30',.22); sc.vol(.010,(1,1,1),steps=8,mx=14)
def stand(sc,g):
    br=sc.mat(METAL,'#d9a850','#a87830',metal=1,rough=.25,spec=1,scale=9,bump=.02); ax=23.4*np.pi/180; a=np.linspace(-np.pi/2,np.pi/2,48); arc=np.c_[-1.13*np.cos(a),1.13*np.sin(a),0*a]; sc.inst(sc.mesh(merge(xf(geo.tube(arc,.022,12),Rz(-ax)),xf(geo.cyl(.035,.12,24),Rz(-ax)@T(0,1.13,0)),xf(geo.cyl(.035,.12,24),Rz(-ax)@T(0,-1.13,0)),xf(geo.cyl(.05,.26,28),T(-.02,-1.22,0)),xf(geo.lathe([(0,.06),(.10,.05),(.16,.02),(.42,0),(.45,-.03),(.45,-.05),(0,-.05)],56,30),T(-.02,-1.27,0)))),mat=br); return ax
@shot('b1','@b')
def b1(k):
    sc=k.scene(); warm_room(sc); g=Globe(sc); ax=stand(sc,g); d=Dust(160,3.,5,3,r=(.002,.006),a=.5,k=1.2); c=curve((0,(4.6,.2,3.6)),(k.dur*.5,(3.0,.75,2.9)),(k.dur+1,(2.0,.95,2.3)))
    def f(t): g.place(Rz(-ax)@Ry(1.1+t*.55)); p=c(t)+hand(t,.02); sc.look(p,(0,.02,0),32,ap=7,foc=np.linalg.norm(p)-.95); sc.parts=d.parts(t)
    return sc,f
