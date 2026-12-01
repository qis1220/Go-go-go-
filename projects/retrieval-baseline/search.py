"""Deterministic lexical retrieval on synthetic, public fixtures. No model calls."""
import json
import re
from pathlib import Path

DOCS = [
 {'id':'export','version':'2','scope':'public','status':'published','title':'Export records','text':'Export records as CSV from History settings.','source':'synthetic:manual#export'},
 {'id':'login','version':'2','scope':'public','status':'published','title':'Reset password','text':'Reset password from the sign-in page.','source':'synthetic:manual#login'},
 {'id':'export-old','version':'1','scope':'public','status':'published','title':'Export records','text':'Export records from the legacy menu.','source':'synthetic:manual-v1#export'},
 {'id':'private','version':'2','scope':'private','status':'published','title':'Export records','text':'Private administrator export records instructions.','source':'synthetic:private'},
 {'id':'draft','version':'2','scope':'public','status':'draft','title':'Export records','text':'Draft export records bulk download.','source':'synthetic:draft'},
]
CASES = [
 {'id':'exact','query':'export records','expected':['export']},
 {'id':'identifier','query':'CSV','expected':['export']},
 {'id':'paraphrase','query':'download my activity','expected':['export']},
 {'id':'password','query':'reset password','expected':['login']},
 {'id':'unknown','query':'billing refund','expected':[]},
]
def tokens(text): return set(re.findall(r'[a-z0-9]+',text.lower()))
def search(query, docs=DOCS, version='2', k=2):
    if type(k) is not int or k < 1: raise ValueError('k must be a positive integer')
    words=tokens(query)
    ranked=[]
    for d in docs:
        # Fixed public-demo scope, not production authentication/authorization.
        if d['scope']!='public' or d['status']!='published' or d['version']!=version: continue
        score=len(words & tokens(d['title']+' '+d['text']))
        if score: ranked.append({'id':d['id'],'score':score,'source':d['source'],'version':d['version']})
    return sorted(ranked,key=lambda d:(-d['score'],d['id']))[:k]
def evaluate(cases=CASES):
    rows=[]
    for c in cases:
        candidates=search(c['query'])
        ids={d['id'] for d in candidates}
        expected=set(c['expected'])
        rows.append({'request_id':'request-'+c['id'],'message_id':'message-'+c['id'],
                     'query':c['query'],'expected':c['expected'],'candidates':candidates,
                     'hit':bool(ids & expected) if expected else None,
                     'empty_for_unanswerable':not candidates if not expected else None})
    answerable=[r for r in rows if r['hit'] is not None]
    unknown=[r for r in rows if r['hit'] is None]
    return {'dataset_version':'synthetic-v1','retriever':'token-overlap-v1','k':2,
            'scope':'synthetic English fixtures; no vector model or answer generation',
            'answerable_count':len(answerable),'hit_at_2':sum(r['hit'] for r in answerable)/len(answerable) if answerable else None,
            'unanswerable_count':len(unknown),'empty_rate_unanswerable':sum(r['empty_for_unanswerable'] for r in unknown)/len(unknown) if unknown else None,
            'rows':rows}
if __name__=='__main__':
    output=Path(__file__).parent/'results/baseline.json'
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(evaluate(),indent=2)+'\n')
    print(output)
