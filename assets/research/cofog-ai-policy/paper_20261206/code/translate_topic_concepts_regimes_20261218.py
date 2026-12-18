"""Translate extracted regime concepts to Korean labels with the curated glossary; concepts without an entry are dropped.
Concepts that share a Korean label are pooled (share and document counts summed)."""
import pandas as pd,sys
s=pd.read_csv(sys.argv[1]); g=dict(l.rstrip('\n').split('\t') for l in open(sys.argv[2],encoding='utf-8') if '\t' in l)
s['ko']=s.term.map(g); s=s.dropna(subset=['ko'])
o=s.groupby(['category','period','ko']).agg(score=('score','sum'),docs=('docs','sum'),n_docs_period=('n_docs_period','first')).reset_index().rename(columns={'ko':'term'})
o['n_words']=o.term.str.count(' ')+1
o.to_csv(sys.argv[3],index=False); print(o.groupby(['category','period']).size())
