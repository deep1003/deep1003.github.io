"""v0.7 added provisions vs freshly downloaded official texts: letter by letter, numbering, completeness, links from cards."""
import json,re,html,subprocess,time,sys,collections
W=sys.argv[1];F=json.load(open(W+'/map.json'))
b=json.load(open('site_release/files/data/evidence.json'))['law'];a=json.load(open('citation_master_v0_6/release_v0_6_1_r2/data/evidence.json'))['law']
n={k:v for k,v in b.items() if k not in a}
Z=lambda s:re.sub(r'[\s\u00a0\u200b\u00ad]+','',re.sub(r'\bAMENDED\b|\bNEW\b|[►▼◄]\s*[BMC]?\d*','',s)).replace('’',"'").replace('‘',"'").replace('‑','-').replace('–','-')
T={}
for u,f in F.items():
    if open(f,'rb').read(4)==b'%PDF': s=subprocess.run(['pdftotext',f,'-'],capture_output=True,text=True).stdout
    else:
        for i in range(4):
            s=open(f,errors='ignore').read()
            if '429' not in s[:3000] and len(s)>60000: break
            time.sleep(5); subprocess.run(['curl','-sL','-m','20','-A','Mozilla/5.0','-o',f,u])
        s=html.unescape(re.sub(r'<[^>]+>','',re.sub(r'<(script|style)\b.*?</\1>','',s,flags=re.S)))
    T[u]=Z(s)
EL=next(T[u] for u in T if 'eur-lex' in u)
D={}
for k,v in n.items(): D.setdefault(k.rsplit(':',1)[0],[v,0]); D[k.rsplit(':',1)[0]][1]+=1; assert D[k.rsplit(':',1)[0]][0]==v
out=[]
for k,(v,c) in sorted(D.items()):
    t=T[v['u']]; r=[]
    code='newsroom' in v['u']
    for num,q in v['p']:
        i=t.find(Z(q)); e=EL.find(Z(q)); num=num.lstrip('+')
        r.append(dict(num=num,linked=i>=0,eurlex=None if code else e>=0,before=(t[max(0,i-14):i] if i>=0 else ''),before_eurlex=EL[max(0,e-12):e] if e>=0 else '',after=t[i+len(Z(q)):][:14] if i>=0 else ''))
    out.append(dict(label=k,entries=c,url=v['u'],parts=r))
    bad=[x for x in r if not x['linked'] or x['eurlex'] is False]
    print('BAD' if bad else 'ok ',k,c,[(x['num'],x['before'][-9:],x['before_eurlex'][-7:],'>',x['after'][:9]) for x in r])
    for x in bad: print('    ',x)
json.dump(out,open('citation_master_v0_7_check/law_v0_7_result.json','w'),ensure_ascii=False,indent=1)
print(sum(c for _,c in D.values()))
