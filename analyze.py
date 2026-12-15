from pathlib import Path
import json,statistics
R=Path(__file__).resolve().parent
t=json.loads((R/'results/TERMINAL.json').read_text());assert t['complete'] and t['attempts']==16
rows=[]
for c in json.loads((R/'cohort.json').read_text())['cases']:
 raw=json.loads((R/'results'/c['id']/'raw.json').read_text());rows.append({'id':c['id'],'primary':c['primary'],'candidates':c['candidate_count'],'source_depth':raw['source_guided']['depth'],'greedy_depth':raw['exact_one_step_greedy']['depth'],'lookahead_depth':raw['lookahead']['depth'],'source_queries_saved':raw['source_guided']['depth']-raw['lookahead']['depth'],'greedy_queries_saved':raw['exact_one_step_greedy']['depth']-raw['lookahead']['depth'],'universe_oracle_calls':len(raw['patterns']),'feasible_patterns':sum(p['satisfiable'] for p in raw['patterns']),'source_callback_calls':len(raw['source_callback_calls']),'elapsed_seconds':raw['elapsed_seconds']})
primary=[r for r in rows if r['primary']];report={'primary_cases':len(primary),'mean_worst_queries_saved_vs_source':statistics.mean(r['source_queries_saved'] for r in primary),'directions':{'lower':sum(r['source_queries_saved']>0 for r in primary),'tie':sum(r['source_queries_saved']==0 for r in primary),'higher':sum(r['source_queries_saved']<0 for r in primary)},'diagnostic_excluded_from_primary':[r for r in rows if not r['primary']],'scope':'Authored dependent small LTL sets; offline complete feasible-pattern acquisition; conditional on Spot oracle. No translation accuracy or measured human-effort claim.','rows':rows}
(R/'results/first-analysis.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2))
