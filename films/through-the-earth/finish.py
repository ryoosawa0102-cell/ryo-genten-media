"""The last pass, at 1920x1080: finished shots + the little clock, the 42:00, the Japanese subtitles -> one encoded piece per shot (mux.py joins them).
finish.py still OUT t,t,...   |   finish.py run [shot ...]   (start it as often as there are cores: every process takes the next shot that nobody has)"""
import os,sys,json,time,subprocess,functools,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.interpolate import PchipInterpolator
import film,timeline,physics
S=film.S; W,H,FPS=1920,1080,24; T=timeline.load(); LN=T['lines']; FD=S+'/fonts/'
def ez(x): x=min(1.,max(0.,x)); return x*x*(3-2*x)
@functools.lru_cache(None)
def font(name,size,wght=None):
    f=ImageFont.truetype(FD+name,size)
    if wght: f.set_variation_by_axes([wght])
    return f
# ---------- subtitles ----------
def cards():
    """(start, end, text): a card stays up after the voice as long as there is room, so that it can be read"""
    C=[]
    for k,l in LN.items():
        for i,(t,x) in enumerate(l['cards']): C.append([t-.06 if i==0 else t,l['cards'][i+1][0] if i+1<len(l['cards']) else l['end'],x,i+1==len(l['cards'])])
    C.append([LN['a11']['end']+1.05,LN['a11']['end']+5.55,'地球の裏側まで 落ちて38分',False]); C.sort(key=lambda c:c[0])
    for i,c in enumerate(C):
        n=C[i+1][0] if i+1<len(C) else c[1]+3
        if c[3]: c[1]=min(c[1]+.75,max(c[1]+.10,n-.10))
    return [tuple(c[:3]) for c in C]
@functools.lru_cache(8)
def subtitle(text,size=59):
    """premultiplied RGBA strip and its top left corner"""
    f=font('BIZUDGothic-Bold.ttf',size); L=text.split('\n'); adv=lambda c:f.getlength(c)*(.42 if c=='′' else 1); w=[sum(map(adv,l)) if '′' in l else f.getlength(l) for l in L]; lh=int(size*1.30); m=26; w_=int(max(w))+2*m; h_=lh*len(L)+2*m; a=Image.new('L',(w_,h_),0); b=Image.new('L',(w_,h_),0); da,db=ImageDraw.Draw(a),ImageDraw.Draw(b)
    for i,l in enumerate(L):
        x=(w_-w[i])/2
        for c in (l if '′' in l else [l]): p=(x,m+i*lh); da.text(p,c,font=f,fill=255); db.text(p,c,font=f,fill=255,stroke_width=5,stroke_fill=255); x+=adv(c) if len(c)==1 else 0 # the prime sits at the left of a wide box
    sh=np.asarray(b.filter(ImageFilter.GaussianBlur(9)),'f4')/255*.62; b=np.asarray(b,'f4')/255*.93; a=np.asarray(a,'f4')/255; under=1-(1-sh)*(1-b); al=1-(1-under)*(1-a); rgb=a[...,None]*np.array([1.,1.,1.])+(under*(1-a))[...,None]*np.array([.030,.036,.055]); return np.dstack([rgb,al]).astype('f4'),((W-w_)//2,H-58-lh*len(L)-m)
# ---------- the trip: film seconds -> seconds since the jump ----------
FALL=physics.fall(physics.R+2835.,.05); R=physics.R
def far(d): i=np.argmax(FALL[:,0]>1200)+np.argmax(-FALL[np.argmax(FALL[:,0]>1200):,1]>R-d); return FALL[i,0]
def near(d): i=np.argmax(R+2835-FALL[:,1]>d); return FALL[i,0]
def key():
    """what the narrator says, when it is said; between those points the clock runs as fast as the film does"""
    c=lambda k,i=0:LN[k]['cards'][i][0]; b=next(x['start'] for x in T['chapters'] if x['id']=='l')+3.18; f=lambda n:AT[n]['f0']/FPS
    return [(LN['c3']['start']+2.05,0.),(c('c5')+.7,10.),(c('d1')+.8,23.9),(c('d2')+.6,near(4000.)),(c('d3')+.5,50.),(c('e1')+1.2,90.2),(c('e9')+1.,174.7),(f('f1')-.5,177.),(c('f1')+2.0,288.5),(c('f7')+1.6,365.8),(c('f10')+.5,near(1.25e6)),(c('f11')+.8,near(2.30e6)),(c('f12')+1.,near(2.72e6)),(c('g1')+1.4,763.5),(LN['g3']['end'],769.),(c('i1')+.6,1021.1),(c('i5')+.3,1145.),(c('i6'),1145.3),(f('i9')+.5,1145.4),(f('j1'),1271.),(f('j2'),1300.),(c('k1')+.6,1925.),(c('k1',1)+.4,2003.),(840.53,far(4200.)),(b,2267.2),(LN['l5']['start'],2291.2)]
SHOTS=film.load(); AT={s['name']:s for s in SHOTS}
KEY=key(); trip=PchipInterpolator([k[0] for k in KEY],[k[1] for k in KEY],extrapolate=False)
def trip_at(t): return float(trip(min(max(t,KEY[0][0]),KEY[-1][0])))
def state(t):
    """clock, signed radius, speed"""
    x=trip_at(t); return x,float(np.interp(x,FALL[:,0],FALL[:,1])),abs(float(np.interp(x,FALL[:,0],FALL[:,2])))
HUD=['c3b','c4','c5','c7','c11','d1','d2','d3','d7','e1','e5','e6','e9','e10b','f1','f6','f7','f10','f11','f12','g1','g2','g3','g5','g8','h1','h10b','i1','i4b','i5','i6','i9','j1','k1','k3b','l1','l1b','l2','l3b','l4','l5']
def runs():
    """neighbouring shots share one appearance"""
    o=[]
    for n in HUD:
        a,b=AT[n]['f0']/FPS,AT[n]['f1']/FPS
        if o and abs(o[-1][1]-a)<.02: o[-1][1]=b
        else: o.append([a,b])
    o[0][0]+=1.5; return o
RUN=runs()
D=140 # diameter of the little Earth
@functools.lru_cache(1)
def earth():
    q=4; n=(D+24)*q; im=Image.new('RGBA',(n,n),(0,0,0,0)); d=ImageDraw.Draw(im); c=n/2
    for k,col in ((1.045,'#0b1018'),(1.,'#c79a5e'),(.978,'#7fd04a'),(.915,'#3f74e0'),(.875,'#b5562c'),(.546,'#ffa63a'),(.20,'#f4ead8')): r=D/2*q*k; d.ellipse([c-r,c-r,c+r,c+r],fill=col)
    r=D/2*q; d.line([c,c-r*1.03,c,c+r*1.03],fill=(12,16,24,150),width=int(4.4*q)); d.line([c,c-r*1.03,c,c+r*1.03],fill=(255,255,255,235),width=int(2.*q)); return im
@functools.lru_cache(64)
def disc(deg):
    im=earth(); im=im.rotate(deg,Image.BICUBIC) if deg else im; im=im.resize((D+24,D+24),Image.LANCZOS); a=np.asarray(im,'f4')/255; a[...,:3]*=a[...,3:]; return a
def dot(c,x,y,r,col,k=1.):
    n=c.shape[0],c.shape[1]; yy,xx=np.mgrid[0:n[0],0:n[1]]; d=np.hypot(xx-x,yy-y); a=np.clip(r-d+.5,0,1)*k; g=np.exp(-(d/(r*1.9))**2)*.75*k; c[...,:3]=c[...,:3]*(1-a[...,None])+g[...,None]*np.array(col)*(1-a[...,None])*.8+a[...,None]*np.array(col); c[...,3]=1-(1-c[...,3])*(1-a)
def digits(d,x,y,s,f,cell,fill,**k):
    """fixed width figures"""
    for ch in s:
        w=cell if ch.isdigit() else (f.getlength(ch)+(3 if ch==':' else 1)); d.text((x+(w-f.getlength(ch))/2,y),ch,font=f,fill=fill,**k); x+=w
    return x
def text_layer(w,h,draw):
    a=Image.new('L',(w,h),0); b=Image.new('L',(w,h),0); draw(ImageDraw.Draw(a),0); draw(ImageDraw.Draw(b),2); sh=np.asarray(b.filter(ImageFilter.GaussianBlur(5)),'f4')/255*.80; b=np.asarray(b,'f4')/255*.55; a=np.asarray(a,'f4')/255; u=1-(1-sh)*(1-b); al=1-(1-u)*(1-a); return np.dstack([a[...,None]*np.array([1.,.985,.94])+(u*(1-a))[...,None]*np.array([.03,.036,.055]),al]).astype('f4')
def comma(v): return f'{int(v):,}'
def hud(t):
    x,r,v=state(t); burst=KEY[-2][0]; up=r<0; dep=(R+2835*max(0,r)/R-abs(r))/1e3; kmh=v*3.6
    ds=(f'{max(0,dep):.1f} km' if dep<100 else comma(round(dep))+' km') if t<burst else comma(max(0,-r-R))+' m'; lab='DEPTH' if t<burst else 'HEIGHT'
    ks=(comma(round(kmh/100)*100) if kmh>=2000 else comma(round(kmh/10)*10) if kmh>=100 else comma(round(kmh)))+' km/h'; mm=f'{int(x)//60:02d}:{int(x)%60:02d}'
    w,h=500,D+24; c=np.zeros((h,w,4),'f4'); turn=180*ez((t-737.2)/2.6); a=disc(round(turn/3)*3 if 0<turn<180 else int(turn)); n=a.shape[0]; c[:n,:n]=a; y=r/R; ang=np.radians(turn); px,py=np.sin(ang)*y*-1,-np.cos(ang)*y; m=n/2-.5; dot(c[:n,:n],m+px*D/2,m+py*D/2,6.2,(1.,.80,.16)); 
    def dr(d,sw):
        k=dict(stroke_width=sw,stroke_fill=255) if sw else {}; f1,f2,f3=font('Jost.ttf',66,600),font('Jost.ttf',32,600),font('Jost.ttf',20,600); x0=n+16; digits(d,x0-2,-7,mm,f1,38.5,255,**k); digits(d,x0+96,74,ds,f2,19,255,**k); digits(d,x0+96,113,ks,f2,19,255,**k); d.text((x0,85),lab,font=f3,fill=255,**k); d.text((x0,124),'SPEED',font=f3,fill=255,**k)
    l=text_layer(w,h,dr); c=l+c*(1-l[...,3:]); return c,(50,44)
def hud_alpha(t):
    for a,b in RUN:
        if a<=t<b: return ez((t-a)/.28)*(ez((b-t)/.12) if b<AT['l5']['f1']/FPS-.1 else ez((b-t)/.5))
    return 0.
# ---------- forty-two minutes ----------
def rides():
    c=lambda k,i:LN[k]['cards'][i][0]; e=lambda n:AT[n]['f1']/FPS; return [(758.82,c('j2',3),e('j2b')),(765.21,c('j3',1),e('j3')),(769.84,c('j4',1),e('j4')),(793.40,c('j7',2),e('j7b')),(812.81,c('j8',3),e('j8c'))]
RIDE=rides()
def clock42(t):
    for a,b,e in RIDE:
        if a-.45<=t<e:
            u=min(1,max(0,(t-a)/(b-a))); s=int(round(2520*u)); al=ez((t-a+.45)/.3)*ez((e-t)/.12); q=max(0,t-b); k=1+.20*np.exp(-q*9)*(t>=b); hot=(t>=b)*1.; f=font('Jost.ttf',int(round(118*k)),700); cell=int(68*k); w,h=430,200
            def dr(d,sw): kk=dict(stroke_width=sw,stroke_fill=255) if sw else {}; tx=f'{s//60:02d}:{s%60:02d}'; tw=4*cell+f.getlength(':')+3; digits(d,w-26-tw+(k-1)*30,(h-150*k)/2-8,tx,f,cell,255,**kk)
            l=text_layer(w,h,dr); warm=np.array([1.,.80,.24])*hot+np.array([1.,.985,.94])*(1-hot); l=l.copy(); white=np.clip((l[...,:3].min(2,keepdims=True)-.06)/.88,0,1); l[...,:3]=l[...,:3]*(1-white)+warm*l[...,3:]*white; return l*np.float32(al),(W-w-44,34)
    return None
# ---------- put together ----------
def over(f,l,p,k=1.):
    x,y=p; h,w=l.shape[:2]; r=f[y:y+h,x:x+w]; r[:]=(r*(1-l[...,3:]*k)+l[...,:3]*(255*k)+.5).clip(0,255)
CARDS=cards()
def dress(f,t):
    """f: float frame"""
    a=hud_alpha(t)
    if a>.004: l,p=hud(t); over(f,l,p,a*.96)
    c=clock42(t)
    if c is not None: over(f,*c)
    for a,b,x in CARDS:
        if a<=t<b: l,p=subtitle(x); over(f,l,p,min(1,(t-a)/.09+.12,(b-t)/.09))
def frames(sh,first=0,count=None):
    src=f"{S}/shots/{sh['name']}.mp4"; n=sh['f1']-sh['f0']; count=n if count is None else count
    p=subprocess.Popen(['ffmpeg','-loglevel','error','-threads','1','-ss',str(max(0,first/FPS-1e-3)),'-i',src,'-frames:v',str(count),'-vf',f'scale={W}:{H}:flags=lanczos+accurate_rnd+full_chroma_int','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,bufsize=W*H*3)
    for i in range(first,first+count):
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: raise RuntimeError(f"{sh['name']}: frame {i} of {n} is missing")
        yield i,np.frombuffer(b,'u1').reshape(H,W,3)
    p.stdout.close(); p.wait()
def finished(sh,first=0,count=None):
    for i,a in frames(sh,first,count): a=a.copy(); dress(a,(sh['f0']+i)/FPS); yield i,a
LIGHT=bool(os.environ.get('FILM_LIGHT')) # the same film in about 340 MB in place of 600: FILM_LIGHT=1 for finish.py and for mux.py
CRF,PRE=os.environ.get('CRF','26.5' if LIGHT else '22'),os.environ.get('PRE','slow'); DN=os.environ.get('DN',',hqdn3d=0.8:0.8:2.5:2.5'); OUT=S+('/f1080-light' if LIGHT else '/f1080'); X264=f'stitchable=1:aq-mode=3:aq-strength=0.9:deblock=-1,-1:psy-rd=1.0,0.10:keyint={72 if LIGHT else 48}:min-keyint=1:scenecut=0:open-gop=0:bframes=5:ref=4:vbv-maxrate=14000:vbv-bufsize=20000'
def encoder(out,threads=2,crf=CRF,keys=None): return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-vf','scale=in_color_matrix=bt709:out_color_matrix=bt709:in_range=pc:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p'+DN,'-c:v','libx264','-preset',PRE,'-profile:v','high','-level','4.1','-crf',str(crf),'-x264-params',X264,'-threads',str(threads),*(['-force_key_frames',keys] if keys else []),'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',out],stdin=subprocess.PIPE)
def encode(shots,out,threads=2,first=0,count=None):
    """one piece: a key frame at every cut"""
    a0=shots[0]['f0']; keys=','.join(f"{(x['f0']-a0)/FPS:.5f}" for x in shots); p=encoder(out+'.part.mp4',threads,keys=keys); n=0; t0=time.time()
    for sh in shots:
        for i,a in finished(sh,first,count): p.stdin.write(a.tobytes()); n+=1
    p.stdin.close(); assert p.wait()==0; os.replace(out+'.part.mp4',out); print(os.path.basename(out),n,'frames',round((time.time()-t0)/n*1e3),'ms each',round(os.path.getsize(out)/1e6,1),'MB',round(os.path.getsize(out)*8/(n/FPS)/1e6,2),'Mbps',flush=True)
def main():
    if sys.argv[1]=='test': # test OUTDIR shot:first:count ...
        for w in sys.argv[3:]: n,a,c=w.split(':'); encode([AT[n]],f'{sys.argv[2]}/{n}_{CRF}_{PRE}{os.environ.get('TAG','')}.mp4',int(os.environ.get('TH','2')),int(a),int(c))
    if sys.argv[1]=='run':
        os.makedirs(OUT,exist_ok=True); L=[AT[n] for n in sys.argv[2:]] or sorted(SHOTS,key=lambda s:s['f0']-s['f1'])
        for sh in L:
            o=f"{OUT}/{sh['name']}.mp4"
            if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(f"{S}/shots/{sh['name']}.mp4") and not sys.argv[2:]: continue
            try: os.close(os.open(o+'.lock',os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
            try: encode([sh],o,1)
            finally: os.remove(o+'.lock')
    if sys.argv[1]=='still':
        for t in map(float,sys.argv[3].split(',')):
            k=int(round(t*FPS)); sh=next(s for s in SHOTS if s['f0']<=k<s['f1'])
            for i,a in finished(sh,k-sh['f0'],1): Image.fromarray(a).save(f'{sys.argv[2]}_{t:.2f}.png')
if __name__=='__main__': main()
