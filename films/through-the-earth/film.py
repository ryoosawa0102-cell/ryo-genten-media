"""Shot list and runner. film.py sheet OUT W shot[:t,t..]... | film.py shots | film.py run K/N"""
import sys,os,time,json,importlib,subprocess,numpy as np
import timeline
S=timeline.S; FPS=24; SHOTS=[]; T=None
def shot(name,at,off=0.):
    """register a scene: it starts at the given line (or '@chapter') plus off seconds and ends where the next one begins"""
    def d(fn): SHOTS.append(dict(name=name,at=at,off=off,fn=fn)); return fn
    return d
def times():
    global T
    if T is None: T=timeline.load()
    return T
def anchor(a):
    t=times()
    if a[0]=='@': return next(c['start'] for c in t['chapters'] if c['id']==a[1:])
    return t['lines'][a]['start']
class K:
    """what a scene knows about its place in the film"""
    def __init__(s,sh,w,h): s.w,s.h=w,h; s.t0=sh['f0']/FPS; s.dur=(sh['f1']-sh['f0'])/FPS; s.name=sh['name']; s.first=True
    def line(s,i): return times()['lines'][i]['start']-s.t0
    def end(s,i): return times()['lines'][i]['end']-s.t0
    def card(s,i,k): return times()['lines'][i]['cards'][k][0]-s.t0
    def scene(s): from engine import Scene; return Scene(s.w,s.h)
def load():
    if not SHOTS:
        for m in ('a','b','c','d','e','f','g','h','i','j','k','l','m','n'):
            if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),f'sc_{m}.py')): importlib.import_module('sc_'+m)
        for s in SHOTS: s['f0']=int(round((anchor(s['at'])+s['off'])*FPS))
        SHOTS.sort(key=lambda s:s['f0']); end=int(times()['end']*FPS)
        for i,s in enumerate(SHOTS): s['f1']=SHOTS[i+1]['f0'] if i+1<len(SHOTS) else end
    return SHOTS
def frames(sh,w,h,which=None,warm=0):
    """yield (frame index, image). which: list of local frame numbers"""
    k=K(sh,w,h); sc,fr=sh['fn'](k); n=sh['f1']-sh['f0']; last=None
    for i in (range(n) if which is None else which):
        if last is None or i!=last+1:
            if last is not None: sc.cut()
            for q in range(max(0,i-warm),i): fr(q/FPS); sc.render(sh['f0']/FPS+q/FPS)
        fr(i/FPS); last=i; yield i,sc.render(sh['f0']/FPS+i/FPS)
def main():
    c=sys.argv[1]; load()
    if c=='shots':
        for s in SHOTS: print(s['name'],s['at'],round(s['f0']/FPS,1),'+',round((s['f1']-s['f0'])/FPS,1))
    if c=='one': # OUT W shot t,t,t
        from PIL import Image
        out,w=sys.argv[2],int(sys.argv[3]); sh=next(s for s in SHOTS if s['name']==sys.argv[4]); n=sh['f1']-sh['f0']; ts=[float(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 else [.12,.5,.88]; which=[min(n-2,max(0,int(x*n) if x<=1 else int(x*FPS))) for x in ts]; which=sorted({y for x in which for y in (x,x+1)}); t0=time.time(); im=[]; tt=[]
        for i,a in frames(sh,w,w*9//16,which): tt.append(time.time()-t0); t0=time.time(); im.append(a)
        Image.fromarray(np.hstack(im[1::2])).save(f"{out}/{sh['name']}.png"); print(sh['name'],round(n/FPS,1),'s  frame',np.round(np.mean(tt[1::2]),2),flush=True)
    if c=='run': # run K/N [names or chapter letters]: render whole shots at 1600x900, one process per K
        k,n=map(int,sys.argv[2].split('/')); want=sys.argv[3:]; out=S+'/shots'; os.makedirs(out,exist_ok=True); W,H=map(int,os.environ.get('FILM_SIZE','1600x900').split('x'))
        for sh in [x for x in SHOTS if not want or x['name'] in want or x['name'][0] in want]:
            f=f"{out}/{sh['name']}.mp4"; lock=f+'.lock'
            if os.path.exists(f): continue
            try: os.mkdir(lock)
            except FileExistsError: continue
            t0=time.time(); tmp=f[:-4]+'.part.mp4'; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-threads','1','-crf','11','-pix_fmt','yuv444p',tmp],stdin=subprocess.PIPE); m=0
            try:
                for i,a in frames(sh,W,H): p.stdin.write(a.tobytes()); m+=1
                p.stdin.close(); p.wait(); os.replace(tmp,f); print(sh['name'],m,'frames',round((time.time()-t0)/m,2),'s each',flush=True)
            except Exception as e: import traceback; traceback.print_exc(); print('FAILED',sh['name'],flush=True)
            os.rmdir(lock)
    if c=='sheet': # OUT W shot[:t,t] ...
        from PIL import Image,ImageDraw
        out,w=sys.argv[2],sys.argv[3]; d=out+'_d'; os.makedirs(d,exist_ok=True); jobs=[a.split(':') for a in sys.argv[4:]]; ps=[]; q=list(jobs)
        while q or ps:
            while q and len(ps)<4: a=q.pop(0); ps.append(subprocess.Popen([sys.executable,__file__,'one',d,w]+a))
            ps=[p for p in ps if p.poll() is None]; time.sleep(.05)
        rows=[(a[0],Image.open(f'{d}/{a[0]}.png')) for a in jobs if os.path.exists(f'{d}/{a[0]}.png')]; W=max(r.size[0] for _,r in rows); o=Image.new('RGB',(W,sum(r.size[1] for _,r in rows))); y=0
        for n,r in rows: o.paste(r,(0,y)); ImageDraw.Draw(o).text((6,y+4),n,fill=(255,255,0)); y+=r.size[1]
        o.save(out+'.png'); [os.remove(f'{d}/{a[0]}.png') for a in jobs if os.path.exists(f'{d}/{a[0]}.png')]

if __name__=='__main__': import film; film.main()
