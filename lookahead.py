"""Exact minimax decision-tree depth over saved feasible trace masks.

This standard dynamic program is an offline small-set extension, not a new
algorithm invention or a replacement for natural-language translation.
"""
from functools import lru_cache

def plan(n,queries):
 full=(1<<n)-1;queries=sorted(set(q for q in queries if 0<q<full));choices={}
 @lru_cache(None)
 def depth(state):
  if state.bit_count()<=1:return 0
  options=[]
  for q in queries:
   yes=state&q;no=state^yes
   if yes and no:options.append((1+max(depth(yes),depth(no)),q))
  if not options:raise ValueError('Candidates not distinguishable by saved query universe')
  value,q=min(options);choices[state]=q;return value
 value=depth(full)
 return {'depth':value,'states':{str(s):{'depth':depth(s),'query':choices.get(s)} for s in range(1,full+1)},'root':full}

def greedy(n,queries):
 full=(1<<n)-1;queries=sorted(set(queries));nodes={}
 def visit(state):
  if state.bit_count()<=1:nodes[str(state)]={'depth':0,'query':None};return 0
  options=[]
  for q in queries:
   yes=state&q;no=state^yes
   if yes and no:options.append((-min(yes.bit_count(),no.bit_count()),q))
  if not options:raise ValueError('No distinguishing query')
  q=min(options)[1];value=1+max(visit(state&q),visit(state^(state&q)));nodes[str(state)]={'depth':value,'query':q};return value
 return {'depth':visit(full),'states':nodes,'root':full}

if __name__=='__main__':
 assert plan(3,[1,2,4])['depth']==2
 assert plan(4,list(range(1,15)))['depth']==2
 assert greedy(4,list(range(1,15)))['depth']==2
 print('Unused exact-planning fixtures passed')
