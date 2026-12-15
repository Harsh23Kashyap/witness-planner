"""Independent LTL evaluation on a concrete ultimately-periodic word.

Spot is used only for syntax parsing here, not satisfiability or policy code.
Temporal semantics are reconstructed by least/greatest fixed points.
"""
import spot

def holds(formula,witness):
 prefix=witness['prefix'];cycle=witness['cycle'];assert cycle
 states=prefix+cycle;size=len(states);nexts=list(range(1,size))+[len(prefix)];cache={}
 def value(f):
  key=str(f)
  if key in cache:return cache[key]
  kind=f.kindstr();kids=list(f);args=[value(c) for c in kids]
  if kind=='ap':out=[bool(s[str(f)]) for s in states]
  elif kind=='tt':out=[True]*size
  elif kind=='ff':out=[False]*size
  elif kind=='Not':out=[not x for x in args[0]]
  elif kind=='And':out=[all(a[i] for a in args) for i in range(size)]
  elif kind=='Or':out=[any(a[i] for a in args) for i in range(size)]
  elif kind=='Implies':out=[not args[0][i] or args[1][i] for i in range(size)]
  elif kind=='Equiv':out=[args[0][i]==args[1][i] for i in range(size)]
  elif kind=='X':out=[args[0][j] for j in nexts]
  elif kind in ['F','G','U']:
   out=[kind=='G']*size
   while True:
    if kind=='F':new=[args[0][i] or out[nexts[i]] for i in range(size)]
    elif kind=='G':new=[args[0][i] and out[nexts[i]] for i in range(size)]
    else:new=[args[1][i] or (args[0][i] and out[nexts[i]]) for i in range(size)]
    if new==out:break
    out=new
  else:raise ValueError('Unsupported syntax '+kind)
  cache[key]=out;return out
 return value(spot.formula(formula))[0]

if __name__=='__main__':
 word={'prefix':[{'a':False,'b':True}],'cycle':[{'a':True,'b':False}]}
 assert holds('F a',word) and not holds('G a',word) and holds('X G a',word)
 assert holds('b U a',word) and not holds('a U b',{'prefix':[],'cycle':[{'a':True,'b':False}]})
 print('Unused fixed-point LTL fixtures passed')
