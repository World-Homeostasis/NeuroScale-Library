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
# count item requires unit and maximum
c=deepcopy(d);c['items']=[c['items'][0]];c['items'][0].update(type='count',unit='天',maximum=10);validate(c)
for change in [{'maximum':0},{'maximum':10001},{'unit':''}]:
    x=deepcopy(c);x['items'][0].update(change)
    try: validate(x)
    except Exception: continue
    raise AssertionError(change)
x=deepcopy(c);x['items'][0].pop('maximum')
try: validate(x)
except ValueError: pass
else: raise AssertionError('count without maximum')
# grade requires one single item with all option scores zero
g=deepcopy(d);g['items']=[g['items'][0]];g['scoring_rules']='grade'
g['response_options']=[{'id':o['id'],'label':o['label'],'score':0} for o in g['response_options']]
validate(g)
x=deepcopy(g);x['response_options'][0]['score']=1
try: validate(x)
except ValueError: pass
else: raise AssertionError('grade with nonzero score')
print('12 invalid cases rejected; count and grade accepted')
