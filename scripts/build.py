import hashlib,json,shutil,sys
from pathlib import Path
import jsonschema
from datetime import datetime
from urllib.request import urlopen
R=Path(__file__).resolve().parents[1]
def check(ok,msg):
    if not ok: raise ValueError(msg)
def unique(pairs):
    check(len(dict(pairs))==len(pairs),'重复 JSON 字段')
    return dict(pairs)
def load(p):
    return json.loads((R/p).read_bytes(),object_pairs_hook=unique)
def capabilities(d):
    if 'rating_form' in d:
        import re
        form=d['rating_form']
        check(type(form['item_count']) is int and len(d['items'])==form['item_count'],'评分项数量不符')
        check(d['scoring_rules']=='sum' and d['missing_value_policy']=='require_visible','需完整求和')
        scores=form.get('scores')
        check(all(type(n) is int for n in scores or []),'分档必须是整数')
        for q in d['items']:
            check(q.get('type','single')=='single' and not q.get('reverse') and 'when' not in q,'需独立单选')
            options=q.get('options',d['response_options'])
            labels={o['label'].strip() for o in options}
            check(len(labels)==len(options) and all(re.search('[a-zA-Z一-鿿]',x) and not re.fullmatch(r'[0-9]+\s*分',x) for x in labels),'选项需不同文字说明')
            if scores is not None:
                check(sorted(scores)==sorted(o['score'] for o in options),'分档不符')
    numbers={q['id'] for q in d['items'] if q.get('type') in ('number','timer','count')}
    for rule in d.get('constraints',[]):
        ids=rule['items']
        check(len(ids)==len(set(ids)) and set(ids)<=numbers,'跨题约束的题号错误')
    for q in d['items']:
        kind=q.get('type','single')
        if kind in ('number','timer'):
            check(type(q.get('precision',0)) is int and not ('precision' in q and q.get('integer_only')),'整数与精度冲突')
            if q.get('scored',True):
                check(q.get('bands'),'缺少区间')
                first=q['bands'][0]['min']
                low=q.get('minimum',first)
                check(low>=first,'下限低于首档')
            else:
                check('minimum' in q and 'bands' not in q,'仅记录项需要下限且不能分档')
                low=q['minimum']
            check((kind!='timer' or low>=0) and low<=q.get('maximum',low),'上下限无效')
        else:
            check(not set(q).intersection(('minimum','integer_only','precision','scored','bands')),'该题型不支持数值分档')
            check(kind=='count' or 'maximum' not in q,'上限只适用于数值题')
        if 'allowed_omissions' in q:
            reasons=[x['reason'] for x in q['allowed_omissions']]
            check(d['missing_value_policy']=='allow_incomplete' and len(reasons)==len(set(reasons)),'缺失策略或原因错误')
        if 'option_groups' in q or 'on_group_change' in q:
            groups=q.get('option_groups',[])
            check(groups and kind=='single' and q.get('on_group_change')=='clear','互斥分支配置错误')
            members=[k for g in groups for k in g['options']]
            choices={o['id'] for o in q.get('options',d['response_options'])}
            check(len(groups)==len({g['id'] for g in groups}) and len(members)==len(choices) and set(members)==choices,'分支必须恰好覆盖选项')

def validate(d):
    extended=d.get('schema_version')==2
    jsonschema.validate(d,load('schemas/scale-v2.json' if extended else 'schemas/scale.json'))
    json.dumps(d,allow_nan=False)
    check(type(d['version']) is int and type(d['schema_version']) is int,'版本应为整数')
    if extended:
        capabilities(d)
    seen={}; variables=set()
    def opts(os):
        check(all(type(o['score']) is int for o in os),'选项分数应为整数')
        ids={o['id'] for o in os}
        check(len(ids)==len(os),'选项重复')
        return ids
    opts(d['response_options'])
    check(set(d['dimensions'])=={q['dimension'] for q in d['items']},'维度不匹配')
    for q in d['items']:
        k=q['id']; kind=q.get('type','single')
        check(k not in seen and q['variable'] not in variables,'题号或变量重复')
        variables.add(q['variable'])
        if 'when' in q:
            w=q['when'];check(set(w['in'])<=seen.get(w['id'],set()),'无效跳题条件')
        check(kind=='single' or not q.get('reverse'),'反向题错误')
        if kind=='count':
            check(q.get('unit') and isinstance(q.get('maximum'),int) and 1<=q['maximum']<=10000,'计数单位或上限错误')
        if kind in ('number','timer'):
            check(q.get('unit') and (kind!='timer' or q['unit']=='秒'),'单位错误')
            if q.get('scored',True):
                lows=[x['min'] for x in q.get('bands',[])]
                check(lows and sorted(set(lows))==lows and all(type(x['score']) is int for x in q['bands']),'区间错误')
        ids=opts(q.get('options',d['response_options']))
        seen[k]=ids if kind=='single' else set()
    if d['scoring_rules']=='grade':
        q=d['items'][0]
        check(len(d['items'])==1 and q.get('type','single')=='single' and not q.get('reverse') and all(o['score']==0 for o in q.get('options',d['response_options'])),'分级量表格式错误')
def build():
    r=load('registry.json');meta=r.pop('entries'); rows=[];prev={};keys=set()
    files=list((R/'scales').rglob('*.json'))
    for p in sorted(files,key=lambda f:(f.parent.name,int(f.stem))):
        raw=p.read_bytes();check(len(raw)<=524288,'文件过大')
        d=load(p);validate(d)
        i=d['scale_id'];v=d['version'];k=f'{i}@{v}';path=f'scales/{i}/{v}.json'
        check(not p.is_symlink() and p.relative_to(R).as_posix()==path and k not in keys,'路径或版本冲突')
        keys.add(k);m=meta[k]
        check(set(m)<=set('english_name description tags maintainer min_app published_at updated_at changelog withdrawn scoring_changed'.split()),'未知元数据')
        for date in [m['published_at'],m.get('updated_at',r['updated_at'])]: datetime.fromisoformat(date.replace('Z','+00:00'))
        logic=[d[x] for x in ('items','response_options','dimensions','scoring_rules','missing_value_policy')]+[d.get('constraints',[])]
        row={x:d[x] for x in 'scale_id version schema_version language license author disease_category references'.split()}
        row.update({x:y for x,y in d['metadata'].items() if x in ('name','source','duration','abbreviation')})
        row.update(dict(item_count=len(d['items']),maintainer=r['maintainer'],min_app='1.0.0' if d['schema_version']==2 else '0.6.0',withdrawn=False,updated_at=m['published_at']),**m)
        if 'rating_form' in d:
            check(tuple(map(int,row['min_app'].split('.')))>=(1,0,2),'rating_form 最低客户端为 1.0.2')
        if d['schema_version']==2:
            check(tuple(map(int,row['min_app'].split('.')))>=(1,0,0),'格式 2 最低客户端为 1.0.0')
        row.update(url=r['homepage']+path,size=len(raw),sha256=hashlib.sha256(raw).hexdigest(),scoring_changed=bool(m.get('scoring_changed') or i in prev and prev[i]!=logic))
        prev[i]=logic;rows.append(row)
    check(keys==set(meta),'缺失文件或元数据')
    r['scales']=rows;jsonschema.validate(r,load('schemas/registry.json'))
    data=(json.dumps(r,ensure_ascii=False,indent=2)+'\n').encode()
    check(len(data)<=4194304,'目录过大')
    (R/'index.json').write_bytes(data)
    for f in ['index.json','index.html','assets/qr.png']+[p.relative_to(R) for p in files]:
        dest=R/'_site'/f;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(R/f,dest)
    return r
def verify():
    r=load('index.json')
    for f in (R/'_site').rglob('*'):
        if f.is_file():
            with urlopen(r['homepage']+f.relative_to(R/'_site').as_posix()+'?v='+hashlib.sha256(f.read_bytes()).hexdigest()[:12],timeout=25) as res:
                check(res.read(f.stat().st_size+1)==f.read_bytes(),str(f))
if __name__=='__main__':
    build()
    if '--verify' in sys.argv: verify()

