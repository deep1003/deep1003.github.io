"""Project a full frozen arithmetic result onto the final published analysis scope.

No weights, estimates, uncertainty or p values are recomputed here. The original
14-category direct-attention multiplicity family is retained.
"""
import argparse,csv
from pathlib import Path

def project(source,target):
 with Path(source).open() as f:
  reader=csv.DictReader(f);fields=reader.fieldnames;rows=[r for r in reader if r['metric']=='functional_composition' or (r['metric']=='whole_corpus_attention' and r['category'].startswith('K'))]
 with Path(target).open('w') as f:
  writer=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');writer.writeheader();writer.writerows(rows)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--output',required=True);a=p.parse_args();project(a.input,a.output)
