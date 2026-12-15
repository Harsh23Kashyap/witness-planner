"""Reconstruct lasso truth, tree depths and every Bellman cell independently."""
from pathlib import Path
import json,hashlib
from lasso_check import holds
R=Path(__file__).resolve().parent

def verify(raw):
 case=raw['case'];n=case['candidate_count'];full=(1<<n)-1;patterns=raw['patterns']
 assert [p['mask'] for p in patterns]==list(range(1<<n))
 queries=[];witnesses=0
 for p in patterns:
  if p['satisfiable']:
   actual=sum(1<<i for i,f in enumerate(case['formulas']) if holds(f,p['witness']));assert actual==p['mask'];witnesses+=1
   if 0<p['mask']<full:queries.append(p['mask'])
 table={1<<i:0 for i in range(n)}
 for size in range(2,n+1):
  for state in range(1,full+1):
   if state.bit_count()!=size:continue
   scores=[]
   for q in queries:
    yes=state&q;no=state^yes
    if yes and no:scores.append((1+max(table[yes],table[no]),q))
   assert scores;best,q=min(scores);table[state]=best
   saved=raw['lookahead']['states'][str(state)];assert saved['depth']==best and saved['query']==q
 assert raw['lookahead']['depth']==table[full]
 shortfalls=[]
 def tree(policy):
  nodes=raw[policy]['states'];visited=set()
  def walk(state):
   visited.add(str(state));node=nodes[str(state)]
   if state.bit_count()<=1:assert node['depth']==0 and node['query'] is None;return 0
   q=node['query'];assert q in queries;yes=state&q;no=state^yes;assert yes and no
   if policy=='source_guided':
    actual=sum(1<<i for i,f in enumerate(case['formulas']) if holds(f,node['witness']));assert actual==q
    best=max(min((state&t).bit_count(),(state^(state&t)).bit_count()) for t in queries)
    actual_score=min(yes.bit_count(),no.bit_count());assert node['immediate_eliminations']==actual_score and node['best_feasible_immediate_eliminations']==best
    if best!=actual_score:shortfalls.append({'state':state,'actual':actual_score,'best':best})
   else:
    expected=min((-min((state&t).bit_count(),(state^(state&t)).bit_count()),t) for t in queries if state&t and state^(state&t))[1];assert q==expected
   depth=1+max(walk(yes),walk(no));assert depth==node['depth'];return depth
  depth=walk(full);assert visited==set(nodes) and depth==raw[policy]['depth'];return depth
 source_depth=tree('source_guided');greedy_depth=tree('exact_one_step_greedy')
 assert source_depth>=table[full] and greedy_depth>=table[full]
 return {'case':case['id'],'sat_witnesses_checked':witnesses,'bellman_cells_checked':len(table),'source_immediate_objective_shortfalls':shortfalls,'source_depth':source_depth,'greedy_depth':greedy_depth,'optimal_depth':table[full]}

if __name__=='__main__':
 terminal=json.loads((R/'results/TERMINAL.json').read_text());assert terminal['complete'] and terminal['attempts']==16
 reports=[]
 for c in json.loads((R/'cohort.json').read_text())['cases']:
  reports.append(verify(json.loads((R/'results'/c['id']/'raw.json').read_text())));print('Validated',c['id'],flush=True)
 (R/'results/independent-validation.json').write_text(json.dumps({'passed':True,'cases':reports,'scope':'Lasso semantics fixed points and all Bellman/tree accounting independently reconstructed. Spot parser shared; UNSAT statuses trusted to Spot, not independently certified.'},indent=2)+'\n')
