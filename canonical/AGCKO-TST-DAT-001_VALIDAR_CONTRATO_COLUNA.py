#!/usr/bin/env python3
"""AGCKO-TST-DAT-001 v0.1.0 — validação E5 do DAT-002 v0.3.0.
Não executa DDL, não concede direitos e não homologa dados. Requer jsonschema.
Uso: python AGCKO-TST-DAT-001_VALIDAR_CONTRATO_COLUNA.py <DAT-002.json>
     --records <array.json> para verificar um conjunto completo de colunas.
"""
import argparse, copy, json
from collections import defaultdict
from pathlib import Path
from jsonschema import Draft202012Validator


def validate_records(records, schema, *, complete=False):
    """Erros estruturais e invariantes entre colunas; registro confiável de aprovação é externo."""
    errors=[]; validator=Draft202012Validator(schema)
    key_groups=defaultdict(list); fk_groups=defaultdict(list); col_index={}; element_ids=set()
    for n,r in enumerate(records):
        es=list(validator.iter_errors(r))
        if es:
            errors.extend(f'{n}:schema:{e.message}' for e in es);continue
        table=(r['schema_name'],r['table_name']); col=r['column_name']; path=(*table,col)
        if path in col_index:errors.append(f'{path}:duplicate column')
        if r['element_id'] in element_ids:errors.append(f'{path}:duplicate element_id')
        col_index[path]=r;element_ids.add(r['element_id'])
        if 'scale' in r and ('precision' not in r or r['scale']>r['precision']):errors.append(f'{path}:scale exceeds precision or precision absent')
        if r['status']=='approved':
            if r['reviewer_ref']==r['approver_ref']:errors.append(f'{path}:reviewer and approver not segregated')
            for k in ('approval_ref','reviewer_ref','approver_ref','concept_id','value_domain_id','source_id','steward_id','retention_rule_id'):
                if r[k].strip().lower() in ('pending','hold','unknown','null','n/a','na','todo','tbd','unassigned','none','pendente'):errors.append(f'{path}:unresolved {k}')
        members=r.get('key_memberships',[]); fks=r.get('foreign_keys',[])
        if complete and 'foreign_key' in r:errors.append(f'{path}:legacy FK requires migration for complete batch')
        if len({x['constraint_id'] for x in members})!=len(members):errors.append(f'{path}:duplicate key membership')
        if len({x['constraint_id'] for x in fks})!=len(fks):errors.append(f'{path}:duplicate FK membership')
        for x in members:
            if x['constraint_id'] not in r['constraint_ids']:errors.append(f'{path}:unregistered key constraint ID')
            if x['kind'] not in r['key_roles']:errors.append(f'{path}:key role mismatch')
            if x['position']>len(x['columns']) or x['columns'][x['position']-1]!=col:errors.append(f'{path}:key position mismatch')
            key_groups[(*table,x['constraint_id'])].append((r,x))
        if (r['status']=='approved' or complete) and not set(r['key_roles']).intersection({'primary','candidate'}).issubset({x['kind'] for x in members}):errors.append(f'{path}:missing key membership')
        for x in fks:
            if x['constraint_id'] not in r['constraint_ids']:errors.append(f'{path}:unregistered FK constraint ID')
            if len(x['local_columns'])!=len(x['referenced_columns']):errors.append(f'{path}:FK arity mismatch')
            if x['position']>len(x['local_columns']) or x['local_columns'][x['position']-1]!=col:errors.append(f'{path}:FK position mismatch')
            if not r['nullable'] and 'SET NULL' in (x['on_delete'],x['on_update']):errors.append(f'{path}:SET NULL conflicts with NOT NULL')
            if not r['nullable'] and r['default_kind']=='none' and 'SET DEFAULT' in (x['on_delete'],x['on_update']):errors.append(f'{path}:SET DEFAULT lacks nonnull default')
            fk_groups[(*table,x['constraint_id'])].append((r,x))
    unique_keys=set(); primary_groups=defaultdict(set)
    for group,entries in key_groups.items():
        v=entries[0][1]; cols=v['columns']; table=group[:2]
        if v['kind']=='primary':primary_groups[table].add(group[-1])
        if any(x['columns']!=cols or x['kind']!=v['kind'] for _,x in entries):errors.append(f'{group}:inconsistent key definition')
        positions={x['position'] for _,x in entries}
        if complete and positions!=set(range(1,len(cols)+1)):errors.append(f'{group}:incomplete key membership')
        if positions==set(range(1,len(cols)+1)):unique_keys.add((*table,tuple(cols)))
    for table,groups in primary_groups.items():
        if len(groups)>1:errors.append(f'{table}:multiple primary keys')
    for group,entries in fk_groups.items():
        v=entries[0][1]; cols=v['local_columns']; refcols=v['referenced_columns']; target=(v['referenced_schema'],v['referenced_table'])
        if any({k:y for k,y in x.items() if k!='position'}!={k:y for k,y in v.items() if k!='position'} for _,x in entries):errors.append(f'{group}:inconsistent FK definition')
        if complete:
            if {x['position'] for _,x in entries}!=set(range(1,len(cols)+1)):errors.append(f'{group}:incomplete FK membership')
            if (*target,tuple(refcols)) not in unique_keys:errors.append(f'{group}:target PK/UQ not declared in supplied records')
            for child,parent in zip(cols,refcols):
                a=col_index.get((*group[:2],child));b=col_index.get((*target,parent))
                if a is None or b is None:errors.append(f'{group}:referenced/local column absent')
                elif a['physical_type'].strip().lower()!=b['physical_type'].strip().lower():errors.append(f'{group}:type mismatch (conservative exact-type check)')
    return errors


def selftest(schema):
    def col(table='parent',name='tenant_id',eid='E-1'):
        return dict(element_id=eid,version='0.1.0',schema_name='test',table_name=table,column_name=name,concept_id='C-1',definition='Synthetic field',logical_type='uuid',physical_type='uuid',value_domain_id='DOM-1',nullable=False,cardinality='1..1',default_kind='none',key_roles=['none'],classification='internal',personal_data=False,derived=False,mutability='immutable',source_id='SRC-1',purpose='Synthetic test',retention_rule_id='RET-1',steward_id='S-1',requirement_ids=['REQ-1'],test_ids=['TST-1'],constraint_ids=[],status='draft')
    def member(r,id,kind,cols,pos):r['key_roles']=[kind];r['constraint_ids']=[id];r['key_memberships']=[dict(constraint_id=id,kind=kind,columns=cols,position=pos)];return r
    a=member(col(),'PK-P','primary',['tenant_id','id'],1);b=member(col(name='id',eid='E-2'),'PK-P','primary',['tenant_id','id'],2)
    c=col('child','tenant_id','E-3');d=col('child','parent_id','E-4')
    for r,pos in [(c,1),(d,2)]:r['key_roles']=['foreign'];r['constraint_ids']=['FK-C'];r['foreign_keys']=[dict(constraint_id='FK-C',position=pos,local_columns=['tenant_id','parent_id'],referenced_schema='test',referenced_table='parent',referenced_columns=['tenant_id','id'],on_delete='RESTRICT',on_update='NO ACTION')]
    full=[a,b,c,d]; cases=[]
    def case(name,rs,ok,complete=False):cases.append((name,rs,ok,complete))
    case('valid plain draft',[col()],True);case('valid composite PK/FK',full,True,True)
    x=col();x.update(logical_type='decimal',physical_type='numeric(10,2)',precision=10,scale=2);case('valid decimal',[x],True)
    y=col();y.update(nullable=True,cardinality='0..1',default_kind='null');case('valid nullable null default',[y],True)
    z=col();z.update(default_kind='expression',default_value='gen_random_uuid()');case('valid expression',[z],True)
    legacy=col();legacy.update(key_roles=['foreign'],foreign_key=dict(schema_name='test',table_name='parent',column_name='id',on_delete='RESTRICT',on_update='NO ACTION'));case('legacy draft FK',[legacy],True)
    approved=copy.deepcopy(a);approved.update(status='approved',approval_ref='AP-1',reviewer_ref='U-1',approver_ref='U-2');case('synthetic approval shape only',[approved],True)
    def mutate(name,rs,fn,complete=False):rs=copy.deepcopy(rs);fn(rs);case(name,rs,False,complete)
    mutate('blank definition',[col()],lambda r:r[0].update(definition=' '));mutate('invalid identifier',[col()],lambda r:r[0].update(column_name='Bad Name'));mutate('missing domain',[col()],lambda r:r[0].pop('value_domain_id'));mutate('wrong cardinality',[col()],lambda r:r[0].update(cardinality='0..1'));mutate('null default on required',[col()],lambda r:r[0].update(default_kind='null'));mutate('privacy evidence missing',[col()],lambda r:r[0].update(personal_data=True));mutate('lineage missing',[col()],lambda r:r[0].update(derived=True));mutate('decimal precision missing',[x],lambda r:r[0].pop('precision'));mutate('scale exceeds precision',[x],lambda r:r[0].update(scale=11));mutate('scale without precision',[col()],lambda r:r[0].update(scale=2));mutate('blank expression',[z],lambda r:r[0].update(default_value=' '));mutate('literal null',[col()],lambda r:r[0].update(default_kind='literal',default_value=None));mutate('none with other role',[col()],lambda r:r[0].update(key_roles=['none','primary']));mutate('nullable PK',[a],lambda r:r[0].update(nullable=True,cardinality='0..1'));mutate('FK missing',[c],lambda r:r[0].pop('foreign_keys'));mutate('foreign keys without role',[c],lambda r:r[0].update(key_roles=['none']));mutate('both FK forms',[c],lambda r:r[0].update(foreign_key=legacy['foreign_key']));mutate('wrong key position',full,lambda r:r[0]['key_memberships'][0].update(position=2),True);mutate('wrong FK position',full,lambda r:r[2]['foreign_keys'][0].update(position=3),True);mutate('FK arity',full,lambda r:r[2]['foreign_keys'][0].update(referenced_columns=['id']),True);mutate('unregistered key',[a],lambda r:r[0].update(constraint_ids=[]));mutate('unregistered FK',[c],lambda r:r[0].update(constraint_ids=[]));mutate('set null conflict',[c],lambda r:r[0]['foreign_keys'][0].update(on_delete='SET NULL'));mutate('set default conflict',[c],lambda r:r[0]['foreign_keys'][0].update(on_update='SET DEFAULT'));mutate('incomplete PK',full,lambda r:r.pop(1),True);mutate('missing FK component',full,lambda r:r.pop(3),True);mutate('missing target PK',full,lambda r:[(x.update(key_roles=['none']),x.pop('key_memberships')) for x in r[:2]],True);mutate('inconsistent FK action',full,lambda r:r[2]['foreign_keys'][0].update(on_delete='CASCADE'),True);mutate('FK type mismatch',full,lambda r:r[2].update(physical_type='text'),True);mutate('duplicate column',full,lambda r:r.append(copy.deepcopy(r[0])),True);mutate('duplicate element',full,lambda r:r[3].update(element_id=r[2]['element_id']),True);mutate('missing approval evidence',[approved],lambda r:r[0].pop('approval_ref'));mutate('reviewer equals approver',[approved],lambda r:r[0].update(approver_ref=r[0]['reviewer_ref']));mutate('unresolved steward',[approved],lambda r:r[0].update(steward_id='PENDING'));mutate('approved legacy FK',[legacy],lambda r:r[0].update(status='approved',approval_ref='AP-1',reviewer_ref='U-1',approver_ref='U-2'))
    case('legacy FK not valid for complete batch',[legacy],False,True)
    mutate('second primary key',full,lambda r:r[1]['key_memberships'][0].update(constraint_id='PK-OTHER'),True)
    passes=0
    for name,rs,ok,complete in cases:
        errors=validate_records(rs,schema,complete=complete);passed=(not errors)==ok;passes+=passed;print(('PASS' if passed else 'FAIL')+' '+name)
        if not passed:print(errors)
    print(f'{passes}/{len(cases)} PASS');return passes==len(cases)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('schema');ap.add_argument('--records');args=ap.parse_args();schema=json.loads(Path(args.schema).read_text());Draft202012Validator.check_schema(schema)
    if args.records:
        errors=validate_records(json.loads(Path(args.records).read_text()),schema,complete=True);print(json.dumps(errors,ensure_ascii=False));raise SystemExit(bool(errors))
    raise SystemExit(0 if selftest(schema) else 1)
