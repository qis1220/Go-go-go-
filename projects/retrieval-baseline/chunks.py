"""Small synthetic comparison: line vs paragraph chunks, exact source offsets."""
import json
import re
from pathlib import Path
from search import tokens
TEXT = 'Version 2 only.\nExport records as CSV.\n\nReset password from sign-in.'
DOC = {'id':'manual','version':'2','scope':'public','status':'published','source':'synthetic:manual'}
def split(text, strategy):
    if strategy not in ('line','paragraph'): raise ValueError('unknown strategy')
    pattern = r'[^\n]+' if strategy=='line' else r'[^\n]+(?:\n(?!\n)[^\n]+)*'
    return [{**DOC,'id':strategy+'-'+str(i),'start':m.start(),'end':m.end(),'text':m.group()}
            for i,m in enumerate(re.finditer(pattern,text))]
def eligible(c, version='2'):
    return c['version']==version and c['scope']=='public' and c['status']=='published'
def valid_quote(c, text=TEXT):
    start,end=c['start'],c['end']
    return (type(start) is int and type(end) is int and 0 <= start < end <= len(text)
            and text[start:end]==c['text'])
def run():
    rows=[]
    for strategy in ('line','paragraph'):
        chunks=split(TEXT,strategy)
        ranked=sorted([c for c in chunks if eligible(c)],
                      key=lambda c:(-len(tokens('export records') & tokens(c['text'])),c['start']))
        top=ranked[0]
        rows.append({'strategy':strategy,'query':'export records','k':1,'candidate':top,
                     'exact_quote':valid_quote(top),
                     'contains_action': 'Export records as CSV.' in top['text'],
                     'contains_condition':'Version 2 only.' in top['text'],
                     'character_count':len(top['text'])})
    return {'scope':'one synthetic document; no model; no general quality estimate',
            'offset_unit':'Python Unicode code points, half-open [start,end)',
            'document':TEXT,'document_metadata':DOC,'rows':rows}
if __name__=='__main__':
    out=Path(__file__).parent/'results/chunks.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(run(),indent=2)+'\n')
    print(out)
