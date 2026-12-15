"""Author fixed candidate sets without querying satisfiability or running policies."""
from pathlib import Path
import json
R=Path(__file__).resolve().parent
sets=[]
families={
 'temporal':['F p','G p','p','X p','p U q','q U p','G(p -> F q)','F(p & q)'],
 'response':['G(p -> q)','G(p -> X q)','G(p -> F q)','G(p -> (q | X q))','G((p & !X p) -> F q)','G((!p & X p) -> X q)','F(p & q)','G(p -> (X q & X X q))'],
 'windows':['p','X p','X X p','X X X p','p & q','p | q','(p & !q) | (!p & q)','X(p & q)']}
for n in [4,6,8]:
 nested=['('+' | '.join('X '*i+'p' for i in range(k))+')' for k in range(1,n)]+['F p']
 exclusive=['('+' & '.join(v if i&(1<<j) else '!'+v for j,v in enumerate(['p','q','r']))+')' for i in range(n)]
 for name,formulas in [('nested',nested),('exclusive',exclusive)]+[(name,formulas[:n]) for name,formulas in families.items()]:
  sets.append({'id':f'{name}-{n}','family':name,'candidate_count':n,'formulas':formulas,'primary':True,'authored':True})
# Analytic illustration fixed before any cohort oracle execution. It is excluded
# from the primary mean: a local-balance tie can hide a deeper tree cost.
query_masks=[15,178,212,232]
minterms=['(!p & !q)','(p & !q)','(!p & q)','(p & q)']
formulas=['('+' | '.join(minterms[j] for j,m in enumerate(query_masks) if m&(1<<i))+')' for i in range(8)]
sets.append({'id':'local-global-diagnostic-8','family':'analytic diagnostic','candidate_count':8,'formulas':formulas,'primary':False,'authored':True,'declared_query_masks':query_masks,'note':'Known constructed local/global decision-tree illustration, not an independently discovered natural-data gain.'})
(R/'cohort.json').write_text(json.dumps({'cases':sets,'scope':'15 authored structural primary cases plus one declared analytic diagnostic. Dependent/overlapping formula families, no population inference or original benchmark reproduction.'},indent=2)+'\n')
print('Prepared',len(sets),'authored candidate sets without policy/oracle execution')
