"""When everything happens: line starts and ends, subtitle cards, chapter starts. Built from the spoken takes."""
import os,json,re,numpy as np,soundfile as sf
import script
S=os.environ.get('FILM_SCRATCH','/tmp/claude-0/s/442179176133/scratchpad'); FPS=24; OUT=S+'/timeline.json'
def gapx(g): return g*1.32 if g<2 else g
def cards(a,sr,parts):
    """card changes: the pause nearest to where the text says the change should be"""
    n=len(a); w=lambda s:len(re.sub(r"[^A-Za-z']",'',s))+3*len(re.findall(r'[,.:;?]',s)); W=np.array([w(p) for p in parts],float); exp=np.cumsum(W)[:-1]/W.sum()*n/sr
    h=int(.01*sr); e=np.array([np.sqrt(np.mean(a[i:i+h]**2)) for i in range(0,n-h,h)]); q=e<max(.004,.045*np.percentile(e,95)); runs=[]; i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            if (j-i)*.01>=.07 and i>5 and j<len(q)-5: runs.append((i*.01,j*.01))
            i=j
        else: i+=1
    out=[]; last=0
    for x in exp:
        c=[(abs((r0+r1)/2-x)-1.4*min(r1-r0,.5),r1) for r0,r1 in runs if r1>last+.4]; b=min(c) if c else (9,x); t=b[1]-.05 if b[0]<max(.9,.16*n/sr) else x; out.append(float(t)); last=t
    return out
MOVE={'h4':{2:8.30},'l11':{1:2.85,2:5.95}} # card changes set by hand (no pause in the voice, or a picture cut to match): seconds into the take
def build():
    t=0.; T=dict(chapters=[],lines={})
    for c in script.CH:
        T['chapters'].append(dict(id=c['id'],name=c['name'],start=t)); t+=c['lead'] if c['id']!='n' else 0
        for l in c['lines']:
            a,sr=sf.read(f"{S}/vo/{l['id']}.wav"); d=len(a)/sr; parts=l['en'].split('|'); ct=[0.]+cards(a,sr,parts); ct=[MOVE.get(l['id'],{}).get(i,x) for i,x in enumerate(ct)]; T['lines'][l['id']]=dict(start=t,end=t+d,cards=[(t+x,j) for x,j in zip(ct,l['ja'])],gap=gapx(l['gap'])); t+=d+gapx(l['gap'])
        if c['id']=='n': t+=c['lead']
    T['end']=t
    for i,c in enumerate(T['chapters']): c['end']=T['chapters'][i+1]['start'] if i+1<len(T['chapters']) else t
    return T
if __name__=='__main__':
    T=build(); json.dump(T,open(OUT,'w'),ensure_ascii=False,indent=0); m=lambda x:f'{int(x//60)}:{x%60:04.1f}'
    for c in T['chapters']: print(c['id'],c['name'],m(c['start']),round(c['end']-c['start'],1))
    print('total',m(T['end']),int(T['end']*FPS),'frames')
def load(): return json.load(open(OUT))
