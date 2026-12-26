from build import *
from copy import deepcopy
d=load('examples/demo.json')
validate(d)
for field,value in [('scoring_rules','exec'),('script','run'),('asset','missing.png'),('version',0)]:
    try: validate(dict(d,**{field:value}))
    except Exception: continue
    raise AssertionError(field)
for change in [{'id':'q0'},{'when':{'id':'q1','in':['yes']}},{'when':{'id':'q0','in':['bad']}}]:
    x=deepcopy(d);x['items'][1].update(change)
    try: validate(x)
    except ValueError: continue
    raise AssertionError(change)
print('7 invalid cases rejected')

