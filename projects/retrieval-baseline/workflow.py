"""Fixed read-only pipeline; rule router and extractive response, no LLM."""
import json
from pathlib import Path
from search import DOCS, search, tokens

def route(query):
    words=tokens(query)
    if not words: return 'clarify'
    if words & {'export','csv','password','records'}: return 'knowledge'
    return 'clarify'

def run(query, retriever=search):
    stages=[]
    r=route(query);stages.append({'stage':'route','route':r})
    result={'route':r,'status':None,'response':None,'citations':[],'stages':stages}
    if r=='clarify':
        result.update(status='clarify',response='Please specify a supported documentation question.')
        return result
    try: candidates=retriever(query)
    except Exception:
        stages.append({'stage':'retrieve','status':'error'})
        result.update(status='retrieval_error',response='Documentation lookup is unavailable.')
        return result
    stages.append({'stage':'retrieve','candidate_ids':[c['id'] for c in candidates]})
    if not candidates:
        result.update(status='insufficient_evidence',response='No matching evidence was retrieved.')
        return result
    # Resolve only known public/published current fixture IDs; never use arbitrary returned text.
    evidence=[]
    for c in candidates:
        d=next((d for d in DOCS if d['id']==c['id'] and d['version']=='2' and
                d['scope']=='public' and d['status']=='published'),None)
        if d is None:
            result.update(status='invalid_evidence',response='Evidence did not pass fixture validation.')
            return result
        evidence.append(d)
    result.update(status='extractive_response',response='\n'.join(d['text'] for d in evidence),
                  citations=[d['source'] for d in evidence])
    stages.append({'stage':'respond','mode':'extractive'})
    return result

def demo():
    cases=[('export records','knowledge'),('reset password','knowledge'),
           ('','clarify'),('billing refund','clarify'),('download my activity','knowledge')]
    return {'scope':'synthetic English fixtures; no model, actions or production authorization',
            'rows':[{'message_id':'m'+str(i),'request_id':'r'+str(i),'query':q,
                     'expected_route':expected,'route_matches':route(q)==expected,'result':run(q)}
                    for i,(q,expected) in enumerate(cases)]}
if __name__=='__main__':
    out=Path(__file__).parent/'results/workflow.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(demo(),indent=2)+'\n');print(out)
