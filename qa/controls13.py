"""Compare exported roofs with a frozen, manually read image ledger."""
import json
import numpy as np
from geo11 import ROOT, read_model, check

def run():
    ledger=json.loads((ROOT/'data/controls13.json').read_text('utf8'))
    model=read_model(ROOT/'model/campus.glb')
    report=[]
    for uid,name,target in ledger['controls']:
        verts=model(uid)
        roof=verts[verts[:,2]>4,:2]
        check(len(roof)>12 and np.isfinite(roof).all(),name)
        bounds=np.r_[roof.min(0),roof.max(0)]
        delta=bounds-np.array(target)
        # Regression tolerances for roof projections, not survey accuracy.
        budget=2.0 if uid.endswith('wing13') else 7.0
        check(np.max(np.abs(delta))<=budget,f'{name} inspect image extent {delta}')
        centre=float(np.linalg.norm((delta[:2]+delta[2:])/2))
        report.append(dict(uid=uid,label=name,target=target,actual=bounds.round(2).tolist(),
                           delta=delta.round(2).tolist(),centre=round(centre,2)))
    check(len(set(q['uid'] for q in report))==len(report)==14,'Incomplete controls')
    dest=ROOT/'WalkV2/qa/real13/controls.json'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
    print('PASS',len(report),'projected roof envelopes, not a land survey')
    print('Largest image-envelope centre gap',max(report,key=lambda v:v['centre']))
    return report

if __name__=='__main__': run()
