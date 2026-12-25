"""The picture for the film: a fall through every layer of the Earth at once.  thumb.py OUT.png [W=2560] [frames=24] [text=1]"""
import sys,os,time
from kit import *
from looks import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
def picture(w,n):
    sc=Scene(w,w*9//16); L=Look(sc); sh=L.shaft('icedeep',('rock',8.),('oliv',12.),('ring',16.),('bridhot',22.),('iron',36.),R=5.,seg_h=2.,nseg=12,rep=5,below=.9,seed=5); e=Explorer(sc,res=.011); d=Dust(260,3.6,26,4,a=.8,k=1.5,r=(.004,.013)); lens(sc,shutter=.0,bloom=.09,dofN=64); sh.step(0.)
    cp=V3(-1.15,1.2,.55); sc.look(cp,(-5.9,-12,-.5),70,up=(0,0,-1),ap=1.3,foc=2.5); r=floaty(1.3,2.,.6)
    q=sc.f; at=lambda X,Y,D: cp+D*(np.array(q.cf[:])+np.array(q.cr[:])*q.tx*X+np.array(q.cu[:])*q.ty*Y) # place by position in the picture
    r['shL']=Ry(.80)@Rx(-1.62)@Rz(.10); r['shR']=Ry(-.62)@Rx(-1.32); r['elL']=Rx(-.25); r['elR']=Rx(-.55); r['haL']=Rx(-.35); r['haR']=Rx(-.2); r['thL']=Ry(.38)@Rx(-1.02); r['thR']=Ry(-.30)@Rx(-.55); r['knL']=Rx(.75); r['knR']=Rx(1.0); r['foL']=Rx(.3); r['head']=Rx(-.10)@Ry(-.10); r['chest']=Rx(.10); r['hip']=np.eye(4)
    P=at(.50,.13,2.85); root=T(*P)@Ry(-.62)@Rx(-1.30)@Ry(-.12); e.pose(root,r,3.4,.35,drift=(-.25,.75,-.45))
    sc.fog('#06122a',.004,1.); sc.amb('#3a62a0',.10); sc.env('#8fd0ff','#8fd0ff','#ffb060',power=.25)
    sc.light(0,'point',pos=at(-.10,1.0,1.1),col='#fff0dc',power=17,rad=.25,range=7.,vol=0); sc.light(1,'point',pos=(0,-46,0),col='#fff0d0',power=9000,rad=2.5,range=27,vol=1); sc.inst(sc.mesh(geo.sphere(5.2,40)),T(0,-58,0),mat=sc.mat(CLAY,'#ffffff',ecol='#ffe9c0',emit=26.)); sc.light(2,'point',pos=(-1.,3.5,0),col='#bfe6ff',power=46,rad=.6,range=14,shadow=0,vol=0); sc.light(3,'point',pos=(0,-9.5,0),col='#ffcf98',power=62,rad=.6,range=8,shadow=0,vol=0); sc.light(4,'point',pos=(0,-13.6,0),col='#f0ffc0',power=74,rad=.6,range=8,shadow=0,vol=0); sc.light(5,'point',pos=(0,-19,0),col='#a8d0ff',power=170,rad=.6,range=10,shadow=0,vol=0); sc.light(6,'point',pos=(0,-29,0),col='#ff8230',power=420,rad=.6,range=16,shadow=0,vol=0); sc.light(7,'point',pos=at(.30,-.25,4.6),col='#ffb860',power=34,rad=.3,range=5,vol=0)
    sc.vol(.0006,(1,1,1),steps=12,mx=60); sc.parts=d.parts(3.); sc.grade(vig=.55,grain=.004,sat=1.32,con=1.24)
    for i in range(n): a=sc.render(3.)
    return a
def lettering(a):
    im=Image.fromarray(a).convert('RGB'); W,H=im.size; k=W/2560; F='/fonts/Jost.ttf'; import film
    def f(s,w): x=ImageFont.truetype(film.S+F,int(s*k)); x.set_variation_by_axes([w]); return x
    lay=Image.new('L',(W,H),0); d=ImageDraw.Draw(lay)
    for t,x,y,s,w in (('38',110,190,660,800),('MINUTES',128,905,246,800)): d.text((x*k,y*k),t,font=f(s,w),fill=255,anchor='ls' if False else 'la')
    sh=lay.filter(ImageFilter.GaussianBlur(26*k)); sh2=lay.filter(ImageFilter.GaussianBlur(7*k)); o=np.asarray(im,float)/255; s=np.clip(np.asarray(sh,float)/255*.75+np.asarray(sh2,float)/255*.45,0,.88)[...,None]; o=o*(1-s)+np.array([.01,.03,.07])*s; m=np.asarray(lay,float)[...,None]/255; o=o*(1-m)+np.array([.965,.925,.82])*m; return Image.fromarray((o*255+.5).clip(0,255).astype('u1'))
if __name__=='__main__':
    w=int(sys.argv[2]) if len(sys.argv)>2 else 2560; n=int(sys.argv[3]) if len(sys.argv)>3 else 24; t0=time.time(); a=picture(w,n); im=lettering(a) if len(sys.argv)<5 or sys.argv[4]=='1' else Image.fromarray(a); im.save(sys.argv[1]); print(im.size,round(time.time()-t0,1),'s')
