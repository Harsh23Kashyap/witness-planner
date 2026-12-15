from pathlib import Path
import contextlib,json,time,sys
import spot
from adapter import ReleasedSearch
from lasso_check import holds
from lookahead import plan,greedy

def run(case):
 start=time.monotonic();formulas=case['formulas'];n=len(formulas);full=(1<<n)-1
 source=ReleasedSearch();aps=sorted({str(p) for f in formulas for p in spot.atomic_prop_collect(spot.formula(f))});source.universe=aps
 # Enumerate ALL candidate truth patterns over unbounded LTL semantics. Each
 # satisfiable pattern retains a complete ultimately-periodic witness.
 patterns=[]
 for mask in range(1<<n):
  query=' & '.join('('+f+')' if mask&(1<<i) else '!('+f+')' for i,f in enumerate(formulas))
  aut=source.aut(query);trace=source.full_word(aut)
  if trace is None:patterns.append({'mask':mask,'satisfiable':False})
  else:
   witness=source.word_payload(trace);assert sum((1<<i) for i,f in enumerate(formulas) if holds(f,witness))==mask
   patterns.append({'mask':mask,'satisfiable':True,'witness':witness,'word':str(trace.accepting_word())})
 queries=[p['mask'] for p in patterns if p['satisfiable'] and 0<p['mask']<full]
 for i in range(n):
  for j in range(i):assert any(bool(q&(1<<i))!=bool(q&(1<<j)) for q in queries),'Equivalent candidate inputs'
 nodes={}
 def baseline(state):
  if state.bit_count()<=1:nodes[str(state)]={'depth':0,'query':None};return 0
  ids=[i for i in range(n) if state&(1<<i)];before=len(source.calls);chosen=source.choose([formulas[i] for i in ids],universe=aps);assert chosen['witness'] is not None
  query=sum(1<<i for i,f in enumerate(formulas) if holds(f,chosen['witness']));assert query in queries
  yes=state&query;no=state^yes;assert yes and no
  assert chosen['mask']==[bool(query&(1<<i)) for i in ids]
  immediate=min(yes.bit_count(),no.bit_count());best=max(min((state&q).bit_count(),(state^(state&q)).bit_count()) for q in queries)
  own_calls=len(source.calls)-before;depth=1+max(baseline(yes),baseline(no));nodes[str(state)]={'depth':depth,'query':query,'witness':chosen['witness'],'word':chosen['word'],'immediate_eliminations':immediate,'best_feasible_immediate_eliminations':best,'callback_count_for_node':own_calls};return depth
 baseline_depth=baseline(full)
 optimal=plan(n,queries);ordinary=greedy(n,queries)
 return {'case':case,'atomic_propositions':aps,'patterns':patterns,'source_guided':{'depth':baseline_depth,'root':full,'states':nodes,'oracle_backend':'Spot facade; unmodified guided-search function bodies; d10,bmcNone'},'exact_one_step_greedy':ordinary,'lookahead':optimal,'source_callback_calls':source.calls,'elapsed_seconds':time.monotonic()-start,'scope':'Offline small-set exact query planning, not LLM translation accuracy or a human-user study; satisfiability trusted to Spot2.16.'}
if __name__=='__main__':
 case=json.loads(Path(sys.argv[1]).read_text());result=run(case);Path(sys.argv[2]).write_text(json.dumps(result,indent=2)+'\n')
