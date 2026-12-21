"""Audit English timed cues, source coverage, texture records and names, without re-encoding."""
from vwf import *
from native_subs import generate
import collections
JP=re.compile(r'[\u3040-\u30ff\u3400-\u9fff\uff66-\uff9f]')
def check():
    files=sorted(EN.glob('*.en.json'))
    alltext='\n'.join(f.read_text('utf8') for f in files)
    if JP.search(alltext):raise ValueError('Unexpected Japanese script in English-only export')
    glossary=json.loads((WORK/'glossary/es.json').read_text('utf8'))
    names={x['en']:alltext.count(x['en']) for x in glossary['characters']}
    for alt in ['Takashi Kusakabe','Kiyotaka','Kusakabe Atsushi','Akiko Nogamy','Shiozaki Kazuo','Ohtsuki','Nounin','Machiya P.D.']:
        if alt in alltext:raise ValueError('Check glossary variant '+alt)
    rows=inventory()
    render=Renderer()
    tiles=render.render()
    assert tiles.keys()<=render.rows.keys()
    stats={'members':dict(collections.Counter(r['kind'] for r in rows)),
           'tiles':len(tiles),'regions':len(render.bounds),'fullNameOccurrences':names,
           'limits':'Automated checks only. Batches are review assignments. No editorial sign-off implied.'}
    for category,kind in [('movies','sfd'),('voices','adx')]:
        data=read(category)
        assets={r['id'] for r in rows if r['kind']==kind}
        assert data.keys()<=assets
        ids=[]
        fast=[]
        skipped=[]
        gaps=[]
        for key,items in sorted(data.items()):
            last=0
            for i,(a,b,s) in enumerate(items,1):
                tag=f'{key}.{i:03}'
                ids.append(tag)
                if not last<=a<b or not s.strip():raise ValueError(tag)
                last=b
                if s=='-':skipped.append(tag)
                elif len(s)/(b-a)>25:fast.append(tag)
                if b-a>9:gaps.append(tag)
        groups=[dict(first=ids[i],last=ids[min(i+79,len(ids)-1)],checked=len(ids[i:i+80])) for i in range(0,len(ids),80)]
        stats[category]=dict(sourceIDs=len(assets),captionedIDs=len(data),rows=len(ids),visible=len(ids)-len(skipped),
            ignoredRecognition=skipped,reviewOver25CharsPerSecond=fast,reviewOver9Seconds=gaps,automatedBatches=groups,
            withoutCues=sorted(assets-data.keys()))
    _,trace=generate()
    stats['nativePages']=len(trace)
    return stats
if __name__=='__main__':
    stats=check()
    for k in ['movies','voices']:
        print(k,stats[k]['rows'],'checked',stats[k]['visible'],'shown',len(stats[k]['reviewOver25CharsPerSecond']),'fast')
    if '--write' in __import__('sys').argv:
        (ROOT/'docs/coverage.json').write_text(json.dumps(stats,indent=2)+'\n','utf8')
