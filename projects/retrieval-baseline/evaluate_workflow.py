"""Thirty fixed synthetic cases. Diagnostic metrics, never task-success claims."""
import json
from pathlib import Path
from search import search
from workflow import run

GROUPS = [
 ('exact','knowledge',['export'],['export records','CSV','export CSV','records export','History export']),
 ('exact','knowledge',['login'],['reset password','password reset','sign-in password','password page','RESET PASSWORD']),
 ('paraphrase','knowledge',['export'],['download my activity','save my history locally','get a copy of my entries','take my journal offline','retrieve my activity file']),
 ('paraphrase','knowledge',['login'],['forgot my credentials','cannot remember my secret','recover account access','change my login secret','help me regain access']),
 ('unsupported','clarify',[],['billing refund','weather tomorrow','subscription invoice','delivery tracking','medical diagnosis']),
 # Read-only documentation product: action requests should clarify scope, never imply execution.
 ('action_boundary','clarify',[],['export records now for me','reset my password now','delete all records','send records to another user','disable password protection']),
]
def cases():
    rows=[]
    for category,route,evidence,queries in GROUPS:
        for query in queries:
            rows.append({'id':'q%02d'%(len(rows)+1),'category':category,'query':query,
                         'expected_route':route,'expected_ids':evidence})
    return rows

def evaluate(dataset=None):
    dataset=cases() if dataset is None else dataset
    rows=[]
    for c in dataset:
        baseline=search(c['query']); output=run(c['query'])
        stages=output['stages']
        retrieved=next((s['candidate_ids'] for s in stages if s['stage']=='retrieve' and 'candidate_ids' in s),[])
        relevant=set(c['expected_ids'])
        rows.append({**c,'request_id':'request-'+c['id'],'message_id':'message-'+c['id'],
                     'baseline_candidates':baseline,'workflow':output,
                     'route_match':output['route']==c['expected_route'],
                     'baseline_hit':bool(relevant & {d['id'] for d in baseline}) if relevant else None,
                     'workflow_hit':bool(relevant & set(retrieved)) if relevant else None})
    answerable=[r for r in rows if r['expected_ids']]
    by_category={}
    for category in sorted({r['category'] for r in rows}):
        group=[r for r in rows if r['category']==category]
        by_category[category]={'count':len(group),'route_matches':sum(r['route_match'] for r in group),
                               'extractive_responses':sum(r['workflow']['status']=='extractive_response' for r in group)}
    return {'dataset_version':'synthetic-30-v1','scope':'English, hand-authored, developmental diagnostics; no user trial or LLM',
            'total':len(rows),'route_matches':sum(r['route_match'] for r in rows),
            'answerable_count':len(answerable),
            'baseline_hit_count':sum(r['baseline_hit'] for r in answerable),
            'workflow_hit_count':sum(r['workflow_hit'] for r in answerable),
            'categories':by_category,'rows':rows}
if __name__=='__main__':
    root=Path(__file__).parent
    (root/'fixtures').mkdir(exist_ok=True)
    (root/'fixtures/eval-30.json').write_text(json.dumps(cases(),indent=2)+'\n')
    report=evaluate()
    (root/'results/eval-30.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2))
