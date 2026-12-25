"""The two subtitle files that go with the film: $S/out/subtitles-ja.srt, subtitles-en.srt (same card times as the ones in the picture)"""
import os,textwrap,timeline,script
def stamp(t): m=int(round(t*1000)); return f'{m//3600000:02d}:{m//60000%60:02d}:{m//1000%60:02d},{m%1000:03d}'
def main():
    T=timeline.load(); EN={l['id']:l['en'].split('|') for c in script.CH for l in c['lines']}; R=[]
    for k,l in T['lines'].items():
        assert len(EN[k])==len(l['cards']),k
        for i,(t,ja) in enumerate(l['cards']): R.append([t,l['cards'][i+1][0] if i+1<len(l['cards']) else l['end']+.75,ja,EN[k][i].strip()])
    R.append([T['lines']['a11']['end']+1.05,T['lines']['a11']['end']+5.55,'地球の裏側まで 落ちて38分','38 Minutes to the Other Side of the World']); R.sort(key=lambda r:r[0])
    for a,b in zip(R[:-1],R[1:]): a[1]=min(a[1],b[0]-.04)
    os.makedirs(timeline.S+'/out',exist_ok=True)
    for n,q in (('ja',lambda r:r[2]),('en',lambda r:'\n'.join(textwrap.wrap(r[3],44)))): open(f'{timeline.S}/out/subtitles-{n}.srt','w',encoding='utf-8').write('\n'.join(f'{i+1}\n{stamp(r[0])} --> {stamp(r[1])}\n{q(r)}\n' for i,r in enumerate(R)))
    print(len(R),'cards, shortest',round(min(r[1]-r[0] for r in R),2),'s, longest English card',max(len(textwrap.wrap(r[3],44)) for r in R),'lines')
if __name__=='__main__': main()
