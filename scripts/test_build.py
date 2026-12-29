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

paper=load('examples/paper.json')
validate(paper)
for n,change in [(0,{'on_group_change':'keep'}),(0,{'option_groups':[]}),
                 (1,{'precision':1}),(2,{'maximum':0}),(3,{'integer_only':True}),
                 (3,{'minimum':21}),(3,{'allowed_omissions':[]}),(3,{'script':'exec'})]:
    x=deepcopy(paper)
    x['items'][n].update(change)
    try: validate(x)
    except (ValueError,jsonschema.ValidationError): continue
    raise AssertionError(change)
for change in [{'type':'other'},{'items':['red','red']},{'items':['pattern','red']}]:
    x=deepcopy(paper)
    x['constraints'][0].update(change)
    try: validate(x)
    except (ValueError,jsonschema.ValidationError): continue
    raise AssertionError(change)
print('v2 accepted; 11 invalid cases rejected')

form=load('scales/mds_updrs_p3/2.json')
validate(form)
for key,bad in [('item_count',1),('scores',[0,1]),('scores',[0,0]),('script','run')]:
    x=deepcopy(form)
    x['scale_id']='synthetic'
    x['rating_form'][key]=bad
    try: validate(x)
    except (ValueError,jsonschema.ValidationError): continue
    raise AssertionError(key)
print('rating_form accepted; 4 invalid cases rejected')
