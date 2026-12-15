"""Run pinned, unchanged search definitions with an explicit Spot facade.

The upstream source has no published license and is kept outside public bundles.
This is not the complete ARTEMIS pipeline or its original nuXmv backend.
"""
from pathlib import Path
from types import SimpleNamespace
from collections.abc import Iterable
import ast,hashlib,importlib.util,itertools,json,re,time
import numpy as np
import spot,buddy

R=Path(__file__).resolve().parent

class ReleasedSearch:
 def __init__(self):
  pin=json.loads((R/'SOURCE_PIN.json').read_text());self.calls=[];self.universe=[]
  source=R/'upstream-source/dist_trace.py';assert hashlib.sha256(source.read_bytes()).hexdigest()==pin['files']['dist_trace.py']
  helper=R/'upstream-source/spot_utils.py';assert hashlib.sha256(helper.read_bytes()).hexdigest()==pin['files']['spot_utils.py']
  spec=importlib.util.spec_from_file_location('pinned_spot_utils',helper);self.helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(self.helper)
  original=ast.parse(source.read_text());defs=[node for node in original.body if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.end_lineno<=710]
  module=ast.Module(body=defs,type_ignores=[])
  self.namespace={'Iterable':Iterable,'itertools':itertools,'np':np,'time':time,'spot':spot,'spot_utils':self.helper,'min_group_size':10,'tqdm':lambda items,**kwargs:items,'dispatch_batch_MC':self.dispatch,'nusmv_utils':SimpleNamespace(get_nusmv_ltl_satisfiable=self.satisfiable)}
  exec(compile(module,str(source),'exec'),self.namespace)
  self.selected_definitions=[node.name for node in defs]
 def normalize(self,formula):
  return re.sub(r'\bTRUE\b','1',re.sub(r'\bFALSE\b','0',formula))
 def aut(self,formula):return spot.translate(self.normalize(formula))
 def dispatch(self,jobs,**kwargs):
  answers=[]
  for kind,(left,right) in jobs:
   a,b=self.aut(left),self.aut(right)
   if kind=='subset':answer=b.contains(a)
   elif kind=='overlap':answer=spot.product(a,b).accepting_run() is not None
   else:raise ValueError(kind)
   self.calls.append({'kind':kind,'left':left,'right':right,'answer':bool(answer)});answers.append(bool(answer))
  return answers
 def full_word(self,aut):
  word=aut.accepting_word()
  if word is None:return None
  aps=sorted(set(self.universe)|{str(p) for p in spot.atomic_prop_collect(spot.formula(self.helper.trace_to_formula(word.as_automaton(),debug=False)))})
  var_ids=[aut.register_ap(ap) for ap in aps]
  def complete(letter):
   for assignment in range(1<<len(aps)):
    cube=buddy.bddtrue;state=[]
    for i,(ap,var) in enumerate(zip(aps,var_ids)):
     positive=bool(assignment&(1<<i));lit=buddy.bdd_ithvar(var) if positive else buddy.bdd_nithvar(var);cube &= lit;state.append(ap if positive else '!'+ap)
    if (letter&cube)!=buddy.bddfalse:return '('+' & '.join(state)+')'
   raise AssertionError('Unsatisfiable letter')
  prefix=[complete(x) for x in word.prefix];cycle=[complete(x) for x in word.cycle];assert cycle
  pieces=['X '*i+state for i,state in enumerate(prefix+cycle)]
  for ap in aps:pieces.append('X '*len(prefix)+'G('+ap+' <-> '+'X '*len(cycle)+ap+')')
  formula=' & '.join('('+x+')' for x in pieces)
  exact=self.aut(formula)
  assert aut.contains(exact)
  return exact
 def satisfiable(self,var_dict,formula_str,bmc_k=None,**kwargs):
  assert bmc_k is None,'This facade does not implement the original bounded nuXmv mode'
  aut=self.aut(formula_str);word=self.full_word(aut)
  self.calls.append({'kind':'satisfiable','formula':formula_str,'answer':word is not None})
  return word
 def word_payload(self,aut):
  word=aut.accepting_word();assert word is not None
  aps=sorted(self.universe);ids=[aut.register_ap(ap) for ap in aps]
  def state(letter):
   for assignment in range(1<<len(aps)):
    cube=buddy.bddtrue;values={}
    for i,(ap,var) in enumerate(zip(aps,ids)):
     positive=bool(assignment&(1<<i));cube &= buddy.bdd_ithvar(var) if positive else buddy.bdd_nithvar(var);values[ap]=positive
    if (letter&cube)!=buddy.bddfalse:return values
   raise AssertionError('Unsatisfiable letter')
  return {'prefix':[state(x) for x in word.prefix],'cycle':[state(x) for x in word.cycle]}
 def choose(self,formulas,universe=None):
  self.universe=sorted(set(universe or [])|{str(p) for f in formulas for p in spot.atomic_prop_collect(spot.formula(f))})
  mask,trace=self.namespace['get_maxmin_elim_mask_po']([[f] for f in formulas],mc_mode='nusmv',bmc_k=None,min_group_size=10)
  if trace is None:return {'mask':mask,'trace_formula':None,'word':None}
  formula=self.helper.trace_to_formula(trace,debug=False)
  for f,value in zip(formulas,mask):
   positive=spot.product(self.aut(formula),self.aut(f)).accepting_run() is not None
   negative=spot.product(self.aut(formula),self.aut('!('+f+')')).accepting_run() is not None
   assert positive!=negative and value==positive
  return {'mask':[bool(x) for x in mask],'trace_formula':formula,'word':str(trace.accepting_word()),'witness':self.word_payload(trace)}

if __name__=='__main__':
 run=ReleasedSearch();result=run.choose(['a','F b','G c']);assert result['mask'] is not None and 0<sum(result['mask'])<3
 (R/'qa/released-unused-fixture.json').write_text(json.dumps({'passed':True,'formulas':['a','F b','G c'],'result':result,'callback_calls':len(run.calls),'selected_source_definitions':run.selected_definitions,'scope':'Unused fixture only; Spot facade, unchanged source function bodies; no cohort outcomes.'},indent=2)+'\n')
 print(json.dumps({'passed':True,'mask':result['mask'],'word':result['word'],'callback_calls':len(run.calls)},indent=2))
