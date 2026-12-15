"""Check the complete saved-data projection and sealed public evidence."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parent
for name,digest in json.loads((R/'SCIENCE_SEAL.json').read_text())['files'].items():
 assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest,name
x=json.loads((R/'site/study.json').read_text());report=json.loads((R/'results/first-analysis.json').read_text())
assert len(x['cases'])==16
for c in x['cases']:
 raw=json.loads((R/f"results/{c['case']['id']}/raw.json").read_text())
 for key in ['case','atomic_propositions','exact_one_step_greedy','lookahead']:assert c[key]==raw[key],(c['case']['id'],key)
 assert c['source_guided']=={k:v for k,v in raw['source_guided'].items() if k!='oracle_backend'}
 assert c['patterns']==[p for p in raw['patterns'] if p['satisfiable']]
assert x['primary']=={k:v for k,v in report.items() if k!='rows'}
assert x['upstream_commit']==json.loads((R/'SOURCE_PIN.json').read_text())['commit']
assert x['primary']['directions']=={'lower':0,'tie':15,'higher':0}
print('47 public scientific hashes and all 16 application projections match')
