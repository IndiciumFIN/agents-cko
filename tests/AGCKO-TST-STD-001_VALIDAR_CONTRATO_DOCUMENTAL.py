"""AGCKO-TST-STD-001 v0.7.0 — testes internos de envelope/perfil; não homologação.
Execução: python AGCKO-TST-STD-001_VALIDAR_CONTRATO_DOCUMENTAL.py <caminho do JSON Schema>
Dependência: jsonschema. Não usa dados reais nem serviços externos.
"""
import json, sys, copy
from datetime import datetime
from jsonschema import Draft202012Validator, FormatChecker

def validate_semantic(d, as_of):
    def dt(x): return datetime.fromisoformat(x.replace('Z','+00:00')) if x else None
    def fail(msg): errors.append(msg)
    errors=[]
    if dt(d['revised_at'])<dt(d['issued_at']): fail('revision before issue')
    if d['approved_at'] and dt(d['approved_at'])<dt(d['revised_at']): fail('approval before revision')
    if d['document_state'] in ('DRAFT','IN_REVIEW') and any(d[k] is not None for k in ('approved_at','published_at','effective_from','effective_to','approval_ref')): fail('draft has activation/approval data')
    if d['document_state'] in ('DRAFT','IN_REVIEW') and d['effectiveness_state'] not in ('NOT_EFFECTIVE','N_A'): fail('draft lifecycle mismatch')
    if d['approval_state']=='APPROVED' and dt(d['approved_at'])>as_of: fail('approval in future')
    if d['published_at'] and dt(d['published_at'])>as_of: fail('publication in future')
    if d['effective_to'] and not d['effective_from']: fail('end without start')
    if d['next_review_at'] and dt(d['next_review_at'])<dt(d['revised_at']): fail('review before revision')
    if d['compliance_state']=='PASS' and d['approval_state']!='APPROVED': fail('compliance pass without approval')
    if d['published_at'] and (not d['approved_at'] or dt(d['published_at'])<dt(d['approved_at'])): fail('publication before approval')
    if d['effective_from'] and d['effective_to'] and dt(d['effective_to'])<=dt(d['effective_from']): fail('invalid interval')
    if d['effective_from'] and d['published_at'] and dt(d['effective_from'])<dt(d['published_at']): fail('effective before publication')
    if d['effectiveness_state']=='EFFECTIVE' and (dt(d['effective_from'])>as_of or (d['effective_to'] and dt(d['effective_to'])<=as_of)): fail('not in force')
    if d['effectiveness_state']=='SCHEDULED' and dt(d['effective_from'])<=as_of: fail('not future')
    if d['approval_state']=='APPROVED' and (d['author_id']==d['approver_id'] or d['author_id']==d['reviewer_id'] or d['reviewer_id']==d['approver_id']): fail('segregation')
    if d['rights_state']=='PENDING' and d['effectiveness_state']=='EFFECTIVE': fail('rights pending')
    if d['profile']=='EXC' and dt(d['content']['valid_to'])<=dt(d['content']['valid_from']): fail('invalid exception interval')
    for k in ('owner_id','reviewer_id','approver_id','retention_rule_ref','access_rule_ref','preservation_rule_ref'):
        if d[k] is None and not d['pending_reasons'].get(k) and not d['not_applicable_reasons'].get(k): fail('missing reason: '+k)
    if d['approval_state']=='APPROVED' and d['document_state'] in ('DRAFT','IN_REVIEW'): fail('approval/state conflict')
    if d['effectiveness_state'] in ('EFFECTIVE','SCHEDULED') and d['rights_state'] not in ('AUTHORIZED','N_A'): fail('rights not authorized')
    if d['approval_state']=='APPROVED' and d['classification']=='PENDING': fail('classification pending')
    c=d['content']; profile=d['profile']
    def unique(rows,key):
        ids=[x[key] for x in rows]
        if len(ids)!=len(set(ids)):fail('duplicate '+key)
        return set(ids)
    def refcheck(refs, universe, name):
        if not set(refs)<=universe:fail('unresolved '+name)
    def origin(x):
        if x['obligation_class']=='NORM' and x['evidence_class'] in ('E2','E4','E5','E6'):fail('unverified normative claim')
    if profile=='POL':
        unique(c['rules'],'rule_id'); ids=unique(c['scope_targets'],'target_id')
        for r in c['rules']:
            refcheck(r['target_refs'],ids,'policy target')
            for src in r['source_refs']:origin(src)
        seen_targets=set(); used_targets={ref for rule in c['rules'] for ref in rule['target_refs']}
        for x in c['scope_targets']:
            key=(x['object_type'],x['object_ref'],x['field_ref'],x['operation'])
            if key in seen_targets:fail('duplicate semantic policy target')
            seen_targets.add(key)
            if x['target_id'] not in used_targets:fail('unused policy target')
            if bool(x['field_ref'])==bool(x['field_na_reason']):fail('field or reason required exclusively')
            if x['object_type']=='COLUMN' and not x['field_ref']:fail('column requires field')
            if x['mapping_state']=='VERIFIED' and not x['physical_ref']:fail('verified mapping requires ref')
    elif profile=='REQ':origin(c['origin'])
    elif profile=='TST':unique(c['negative_cases'],'case_id')
    elif profile=='META':
        ents=unique(c['entities'],'entity_id'); attrs=unique(c['attributes'],'attribute_id'); unique(c['relationships'],'relationship_id');unique(c['invariants'],'invariant_id')
        by_id={a['attribute_id']:a for a in c['attributes']}
        for a in c['attributes']:refcheck([a['entity_ref']],ents,'attribute owner')
        for e in c['entities']:
            for k in e['primary_key']:
                if k not in by_id or by_id[k]['entity_ref']!=e['entity_id'] or by_id[k]['nullable']:fail('invalid primary key')
        for r in c['relationships']:
            refcheck([r['source_entity_ref'],r['target_entity_ref']],ents,'relation entity')
            if len(r['source_attribute_refs'])!=len(r['target_attribute_refs']):fail('FK arity')
            for side in ('source','target'):
                for a in r[side+'_attribute_refs']:
                    if a not in by_id or by_id[a]['entity_ref']!=r[side+'_entity_ref']:fail('relationship attribute owner')
            if r['cardinality'] not in c['cardinalities']:fail('cardinality not declared')
        for i in c['invariants']:refcheck(i['target_refs'],ents|attrs,'invariant target')
    elif profile=='DICT':
        elements=unique(c['data_elements'],'element_id'); concepts=unique(c['concepts'],'concept_id'); domains=unique(c['value_domains'],'domain_id'); physical=set()
        for e in c['data_elements']:
            refcheck([e['concept_ref']],concepts,'concept');refcheck([e['domain_ref']],domains,'domain')
            if (e['precision'] is None)!=(e['scale'] is None) or (e['precision'] is not None and e['scale']>e['precision']):fail('invalid decimal precision/scale')
        for m in c['physical_mappings']:
            refcheck([m['element_ref']],elements,'mapping element');key=tuple(m[k] for k in ('schema_name','table_name','column_name'))
            if key in physical:fail('duplicate physical mapping')
            physical.add(key)
    # Preservar as invariantes dos cinco perfis e acrescentar as da versão candidata.
    keys={'NOR':('requirements','requirement_id'),'STD':('requirements','requirement_id'),'PRC':('steps','step_id'),'INS':('steps','step_id'),'PLN':('work_packages','package_id'),'SPC':('requirements','requirement_id'),'TPL':('field_definitions','field_id'),'RPT':('findings','finding_id'),'AUD':('findings','finding_id'),'ARC':('decisions','decision_id'),'CAT':('entries','entry_id'),'RCM':('control_entries','control_id'),'RSK':('risk_entries','risk_id'),'CMP':('mappings','mapping_id'),'ADR':('options','option_id'),'REL':('component_versions','component_id')}
    if profile in keys:
        arr,key=keys[profile]; unique(c[arr],key)
    if profile=='NOR':
        for r in c['requirements']:origin(r)
    if profile=='AUD':
        for f in c['findings']:refcheck(f['evidence_refs'],set(c['evidence_refs']),'audit evidence')
    if profile=='CMP':
        for m in c['mappings']:
            refcheck([m['source_ref']],set(c['source_refs']),'mapping source')
            refcheck([m['requirement_ref']],set(c['requirements']),'mapping requirement')
    if profile=='CAT': unique(c['entries'],'key')
    if profile=='META':
        for r in c['relationships']:
            for a,b in zip(r['source_attribute_refs'],r['target_attribute_refs']):
                if a in by_id and b in by_id and (by_id[a]['logical_type'],by_id[a]['domain_ref'])!=(by_id[b]['logical_type'],by_id[b]['domain_ref']): fail('relation type/domain mismatch')
    return errors

def run(schema):
    Draft202012Validator.check_schema(schema); v=Draft202012Validator(schema,format_checker=FormatChecker()); as_of=datetime.fromisoformat('2026-12-05T20:00:00+00:00'); t='2026-12-05T12:00:00Z'
    def ok(d): return v.is_valid(d) and not validate_semantic(d,as_of)
    def sample(p):
        x={};
        for k,s in schema['properties'].items():
            if k=='content':continue
            if 'enum' in s:x[k]=s['enum'][0]
            elif s.get('type')=='array':x[k]=[]
            elif s.get('type')=='object':x[k]={}
            elif 'anyOf' in s or s.get('type')==['string','null']:x[k]=None
            else:x[k]='synthetic-example'
        x.update(artifact_id='AGCKO-TEST-001',semantic_version='0.1.0',profile=p['if']['properties']['profile']['const'],language='pt-BR',issued_at=t,revised_at=t,classification='INTERNAL',format='MD',rights_state='PENDING',pending_reasons={k:'synthetic pending' for k in ('owner_id','reviewer_id','approver_id','retention_rule_ref','access_rule_ref','preservation_rule_ref')})
        fields=p['then']['properties']['content']['properties']
        def make(k,s):
            if 'enum' in s:return s['enum'][0]
            if 'anyOf' in s:return None
            if s.get('type')=='object':return {a:make(a,b) for a,b in s.get('properties',{}).items()}
            if s.get('type')=='array':return [make(k,s['items'])] if s.get('minItems',1) else []
            if s.get('type')=='boolean':return False
            if s.get('type')=='integer':return s.get('minimum',0)
            if s.get('format')=='date-time':return t
            if s.get('pattern','').startswith('^[a-z]'):return 'synthetic'
            if s.get('pattern','').startswith('^[A-Za-z]'):return 'synthetic'
            if s.get('pattern')=='^[0-9a-f]{64}$' or ('pattern' in s and k=='integrity_hash'):return '0'*64
            return 'synthetic:'+k
        x['content']={k:make(k,s) for k,s in fields.items()}
        c=x['content']
        if x['profile']=='POL':c['scope_targets'][0]['field_na_reason']='object-level';c['rules'][0]['source_refs'][0].update(obligation_class='PROP',evidence_class='E5')
        if x['profile']=='REQ':c['origin'].update(obligation_class='PROP',evidence_class='E5')
        if x['profile']=='META':c['relationships']=[];c['cardinalities']=[]
        if x['profile']=='DICT':c['physical_mappings']=[]
        if x['profile']=='CMP':c['mappings'][0].update(source_ref=c['source_refs'][0],requirement_ref=c['requirements'][0])

        if x['profile']=='NOR':c['requirements'][0].update(obligation_class='PROP',evidence_class='E5')
        if x['profile']=='EXC':x['content']['valid_to']='2026-12-06T12:00:00Z'
        return x
    cases=[]
    for p in schema['allOf']:
        if 'profile' not in p.get('if',{}).get('properties',{}):continue
        x=sample(p); code=x['profile'];cases.append((code+' valid draft',ok(x)));y=copy.deepcopy(x);del y['content'][next(iter(y['content']))];cases.append((code+' required slot missing',not ok(y)))
    x=sample(schema['allOf'][0]); y=copy.deepcopy(x);y['effectiveness_state']='EFFECTIVE';cases.append(('draft cannot be effective',not ok(y)))
    y=copy.deepcopy(x);y['compliance_state']='PASS';cases.append(('PASS needs implementation/evidence',not ok(y)))
    y=copy.deepcopy(x);y['revised_at']='2026-12-04T12:00:00Z';cases.append(('revision chronology',not ok(y)))
    y=copy.deepcopy(x);y['artifact_id']='bad';cases.append(('identity format',not ok(y)))
    y=copy.deepcopy(x);y['sha256']='123';cases.append(('invalid hash',not ok(y)))
    y=copy.deepcopy(x);y['pending_reasons']={};cases.append(('pending values require rationale',not ok(y)))
    z=copy.deepcopy(x);z.update(document_state='PUBLISHED',approval_state='APPROVED',effectiveness_state='EFFECTIVE',owner_id='owner',author_id='author',reviewer_id='reviewer',approver_id='approver',approval_ref='decision:synthetic',approved_at=t,published_at=t,effective_from=t,rights_state='AUTHORIZED');cases.append(('valid synthetic effective policy',ok(z)))
    y=copy.deepcopy(z);y['approver_id']='author';cases.append(('self approval rejected',not ok(y)))
    y=copy.deepcopy(z);y['effective_to']=t;cases.append(('invalid effectivity interval',not ok(y)))
    y=copy.deepcopy(z);y['rights_state']='PENDING';cases.append(('effective rights pending rejected',not ok(y)))
    y=copy.deepcopy(z);y['published_at']='2026-12-04T12:00:00Z';cases.append(('publication chronology',not ok(y)))
    y=copy.deepcopy(z);y['effective_from']='2026-12-06T12:00:00Z';cases.append(('future effective rejected',not ok(y)))
    def sample_profile(code):return sample(next(p for p in schema['allOf'] if p.get('if',{}).get('properties',{}).get('profile',{}).get('const')==code))
    def negative(code,label,mutate):
        y=sample_profile(code);mutate(y['content']);cases.append((label,not ok(y)))
    negative('POL','dangling policy target',lambda c:c['rules'][0].update(target_refs=['missing']))
    negative('POL','duplicated rule identifier',lambda c:c['rules'].append(dict(c['rules'][0],statement='different')))
    negative('POL','field absent without rationale',lambda c:c['scope_targets'][0].update(field_na_reason=None))
    negative('POL','column requires field',lambda c:c['scope_targets'][0].update(object_type='COLUMN'))
    negative('POL','verified mapping without reference',lambda c:c['scope_targets'][0].update(mapping_state='VERIFIED'))
    negative('POL','normative claim from metadata',lambda c:c['rules'][0]['source_refs'][0].update(obligation_class='NORM',evidence_class='E2'))
    negative('REQ','normative claim from E5',lambda c:c['origin'].update(obligation_class='NORM',evidence_class='E5'))
    negative('REQ','no test linkage',lambda c:c.update(test_refs=[]))
    negative('TST','duplicate negative case ID',lambda c:c['negative_cases'].append(dict(c['negative_cases'][0],expected_rejection='other')))
    negative('TST','no requirement linkage',lambda c:c.update(requirement_refs=[]))
    negative('META','orphan attribute',lambda c:c['attributes'][0].update(entity_ref='missing'))
    negative('META','nullable primary key',lambda c:c['attributes'][0].update(nullable=True))
    negative('META','unresolved primary key',lambda c:c['entities'][0].update(primary_key=['missing']))
    negative('META','orphan invariant',lambda c:c['invariants'][0].update(target_refs=['missing']))
    negative('DICT','unknown concept',lambda c:c['data_elements'][0].update(concept_ref='missing'))
    negative('DICT','unknown domain',lambda c:c['data_elements'][0].update(domain_ref='missing'))
    negative('DICT','scale larger than precision',lambda c:c['data_elements'][0].update(precision=2,scale=3))
    negative('DICT','missing decimal pair',lambda c:c['data_elements'][0].update(precision=2))
    y=copy.deepcopy(z);y['rights_state']='RESTRICTED';cases.append(('restricted rights cannot activate',not ok(y)))
    y=copy.deepcopy(z);y['classification']='PENDING';cases.append(('approval requires classification',not ok(y)))
    y=copy.deepcopy(z);y['document_state']='DRAFT';y['effectiveness_state']='NOT_EFFECTIVE';cases.append(('approval inconsistent with draft',not ok(y)))
    negative('NOR','NOR normative claim from metadata',lambda c:c['requirements'][0].update(obligation_class='NORM',evidence_class='E2'))
    negative('NOR','NOR no test linkage',lambda c:c['requirements'][0].update(test_refs=[]))
    negative('PRC','PRC incomplete step',lambda c:c['steps'][0].update(executor=''))
    negative('AUD','AUD finding without evidence',lambda c:c['findings'][0].update(evidence_refs=[]))
    negative('AUD','AUD orphan evidence',lambda c:c['findings'][0].update(evidence_refs=['missing']))
    negative('PLN','duplicate work package',lambda c:c['work_packages'].append(copy.deepcopy(c['work_packages'][0])))
    negative('RSK','duplicate risk',lambda c:c['risk_entries'].append(copy.deepcopy(c['risk_entries'][0])))
    negative('REL','duplicate release component',lambda c:c['component_versions'].append(copy.deepcopy(c['component_versions'][0])))
    negative('TPL','duplicate field definition',lambda c:c['field_definitions'].append(copy.deepcopy(c['field_definitions'][0])))
    for pp in schema['allOf']:
        if 'profile' not in pp.get('if',{}).get('properties',{}):continue
        q=sample(pp);code=q['profile']
        # independently remove every other required payload field; existing first field test preserved
        for field in list(q['content'])[1:]:
            y=copy.deepcopy(q);del y['content'][field];cases.append((code+' missing '+field,not ok(y)))
        y=copy.deepcopy(q);y['purpose']='   ';cases.append((code+' blank purpose',not ok(y)))
    for label,changes in [('draft approval date',{'approved_at':t}),('draft approval reference',{'approval_ref':'decision:invalid'}),('draft end without start',{'effective_to':'2026-12-06T12:00:00Z'}),('draft suspended',{'effectiveness_state':'SUSPENDED'}),('next review before revision',{'next_review_at':'2026-12-04T12:00:00Z'}),('draft claimed compliant',{'compliance_state':'PASS','implementation_state':'IMPLEMENTED','evidence_refs':['synthetic']})]:
        y=copy.deepcopy(x);y.update(changes);cases.append((label,not ok(y)))
    y=copy.deepcopy(z);y.update(revised_at='2026-12-05T13:00:00Z');cases.append(('approval before revision rejected',not ok(y)))
    y=copy.deepcopy(z);y.update(approved_at='2026-12-06T12:00:00Z',published_at='2026-12-06T12:00:00Z',effective_from='2026-12-06T12:00:00Z',effectiveness_state='SCHEDULED');cases.append(('future approval rejected',not ok(y)))
    negative('CMP','orphan mapping source',lambda c:c['mappings'][0].update(source_ref='missing'))
    negative('CMP','orphan mapping requirement',lambda c:c['mappings'][0].update(requirement_ref='missing'))
    negative('CAT','duplicate semantic key',lambda c:c['entries'].append(dict(c['entries'][0],entry_id='other')))
    return {'total':len(cases),'pass':sum(v for _,v in cases),'fail':sum(not v for _,v in cases),'cases':[{'case':k,'pass':v} for k,v in cases],'scope':'Synthetic envelope and structured payload validation for 28 profiles; selected semantic invariants. Full domain validation pending. No database, external reference resolution, normative clause verification or human approval.'}


# AGCKO-TST-STD-001 — validação editorial do acervo real (E5).
# A estrutura de pastas é verificada por listagem externa; snapshot local é plano.
# O resultado não comprova a completude do payload especializado ou conformidade ISO.
from pathlib import Path
import re, hashlib
EDITORIAL_KEYS = ['Identificador canônico', 'Versão', 'Perfil documental', 'Tipo documental', 'Estado documental', 'Estado de aprovação', 'Estado de vigência', 'Estado de implementação', 'Estado de conformidade', 'Emissão', 'Revisão documental', 'Aprovação em', 'Publicação em', 'Vigente desde', 'Vigente até', 'Próxima revisão', 'Proprietário funcional', 'Autor responsável', 'Revisor independente', 'Aprovador autorizado', 'Referência de aprovação', 'Classificação', 'Idioma', 'Formato', 'Objetivo', 'Escopo', 'Referências e base de evidência', 'Dependências', 'Evidências', 'Direitos', 'Regra de acesso', 'Regra de preservação', 'Regra de retenção', 'Gatilho de revisão', 'Identidade Drive', 'Revisão e hash', 'Motivo da revisão', 'Pendências de controle']

def read_header(text):
    lines=text.splitlines(); start=next((i for i,l in enumerate(lines) if l.startswith('| Campo de controle | Valor |')),None)
    if start is None: return {},['cabeçalho ausente']
    out={};errors=[]
    for line in lines[start+2:]:
        if not line.startswith('|'):break
        parts=re.split(r'(?<!\\)\|',line.strip().strip('|'))
        if len(parts)!=2:errors.append('linha de cabeçalho inválida');continue
        key,value=map(str.strip,parts)
        if key in out:errors.append('campo repetido: '+key)
        out[key]=value
    if list(out)[:len(EDITORIAL_KEYS)]!=EDITORIAL_KEYS:errors.append('ordem/campos editoriais incorretos')
    for k in EDITORIAL_KEYS:
        if not out.get(k):errors.append('campo vazio/ausente: '+k)
    return out,errors

def validate_release(root, manifest):
    root=Path(root); rows=manifest['artifacts']; ids=[a['artifact_id'] for a in rows]; names=[a['name'] for a in rows]; drive=[a['drive_id'] for a in rows]; problems=[]; results=[]
    for field,values in [('artifact_id',ids),('name',names),('drive_id',drive)]:
        if len(set(values))!=len(values):problems.append('duplicidade '+field)
    expected=set(names); present={p.name for p in root.iterdir() if p.is_file() and not p.name.startswith('.')}
    if expected!=present:problems.append('diferença no snapshot: '+str(sorted(expected^present)))
    for a in rows:
        e=[]; name=a['name']; p=root/name
        if not re.fullmatch(r'AGCKO-[A-Z]+(?:-[A-Z]+)*-[0-9]{3}_[A-Z0-9_.a-z]+\.[A-Za-z0-9]+',name) or not name.startswith(a['artifact_id']+'_'):e.append('nome/id incompatível')
        if not re.fullmatch(r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)',a['semantic_version']):e.append('versão inválida')
        if a.get('document_profile') not in {'POL','NOR','STD','PRC','INS','PLN','SPC','TPL','RPT','AUD','ARC','REQST','REC','CON','META','DICT','CAT','RCM','RSK','CMP','REQ','TST','EVD','OPN','ADR','REL','EXC','INC'}:e.append('perfil não registrado')
        if not p.is_file():e.append('arquivo ausente')
        else:
            if a['artifact_id']!='AGCKO-REL-001' and hashlib.sha256(p.read_bytes()).hexdigest()!=a.get('sha256'):e.append('hash divergente')
            if name.endswith('.md'):
                h,he=read_header(p.read_text(encoding='utf-8'));e+=he
                for key,val in [('Identificador canônico',a['artifact_id']),('Versão',a['semantic_version']),('Perfil documental',a['document_profile']),('Identidade Drive',a['drive_id'])]:
                    if h.get(key)!=val:e.append('catálogo divergente: '+key)
                for key,val in [('Estado documental','DRAFT'),('Estado de aprovação','PENDING'),('Estado de vigência','NOT_EFFECTIVE')]:
                    if h.get(key)!=val:e.append('estado não permitido nesta baseline: '+key)
                for key in ['Aprovação em','Publicação em','Vigente desde','Vigente até','Próxima revisão','Referência de aprovação']:
                    if not h.get(key,'').startswith('NULL — '):e.append('valor pendente sem justificativa: '+key)
                if not a['folder'].startswith('00. Governança do Projeto/'):e.append('documento fora de governança')
        results.append({'artifact_id':a['artifact_id'],'pass':not e,'errors':e})
    return {'total':len(rows),'pass':sum(x['pass'] for x in results),'fail':sum(not x['pass'] for x in results),'global_errors':problems,'results':results,'scope':'Controle editorial e integridade do snapshot; pasta remota conferida separadamente; conteúdo especializado, direitos, implementação e aprovação não homologados.'}


def validate_requirement_register(root, schema):
    import csv
    root=Path(root)
    def input_path(name, folder):
        path=root/name
        if root.name == 'templates' and folder != 'templates':
            path=root.parent/folder/name
        if not path.is_file() or path.is_symlink():
            raise ValueError('missing or unsafe requirement input: '+name)
        return path
    def rows(name, folder):
        with input_path(name,folder).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
    reqs=rows('AGCKO-REQ-002_REGISTRO_REQUISITOS_DOCUMENTAIS.csv','templates')
    sources={r['source_id'] for r in rows('AGCKO-SRC-002_INVENTARIO_FONTES.csv','normative')}
    artifacts={a['artifact_id'] for a in json.loads(input_path('AGCKO-REL-001_MANIFESTO_RELEASE.json','releases').read_text(encoding='utf-8-sig'))['artifacts']}
    profile=next(a['then']['properties']['content'] for a in schema['allOf'] if a.get('if',{}).get('properties',{}).get('profile',{}).get('const')=='REQ')
    validator=Draft202012Validator(profile,format_checker=FormatChecker());results=[];seen=set();tests=set()
    for r in reqs:
        errors=[];rid=r['requirement_id'];tid=r['test_ref_candidate'];
        c={'requirement_id':rid,'statement':r['statement'],'origin':{'source_ref':'AGCKO-REQ-002','edition':r['registry_version'],'locator':r['control_id'],'evidence_class':r['evidence_class'],'obligation_class':r['requirement_class']},'applicability':{'state':'APPLICABLE' if r['applicability']=='APPLICABLE_INTERNAL' else 'PENDING','reason':r['applicability_reason']},'acceptance_criterion':{'metric':r['acceptance_test'],'operator':'PASS','threshold':'PASS'},'verification_method':r['verification_method_candidate'],'test_refs':[tid]}
        errors.extend(e.message for e in validator.iter_errors(c))
        if rid in seen or tid in tests:errors.append('duplicate requirement/test candidate')
        seen.add(rid);tests.add(tid)
        if not set(r['source_refs_thematic'].split(';'))<=sources:errors.append('unknown thematic source')
        if not set(r['artifact_refs'].split(';'))<=artifacts:errors.append('unknown artifact')
        if r['requirement_class']!='PROP' or r['evidence_class']!='E5' or r['normative_claim_status']!='INTERNAL_E5_NOT_ISO_CLAUSE':errors.append('unexpected claim classification')
        if r['approval_state']!='PENDING' or r['test_ref_state']!='PLANNED_NOT_EXECUTED_AS_LINKED_TEST':errors.append('false approval/test claim')
        if not r['evidence_scope'].strip():errors.append('missing evidence scope')
        results.append({'requirement_id':rid,'pass':not errors,'errors':errors})
    return {'total':len(results),'pass':sum(r['pass'] for r in results),'fail':sum(not r['pass'] for r in results),'results':results,'scope':'Real CSV projection to REQ content + source/artifact reference resolution; test IDs are reserved candidates, not executed tests; no full envelope, no approval.'}


def validate_policy_register(root,schema):
    """Real Markdown incidence projection, not full document or runtime assurance."""
    root=Path(root); profile=next(a['then']['properties']['content'] for a in schema['allOf'] if a.get('if',{}).get('properties',{}).get('profile',{}).get('const')=='POL')
    v=Draft202012Validator(profile,format_checker=FormatChecker()); results=[]
    for p in sorted(root.glob('*POLITICA*.md')):
        text=p.read_text();h,errors=read_header(text);blocks=re.findall(r'```json agcko-pol-incidence\n(.*?)\n```',text,re.S)
        if len(blocks)!=1:results.append({'artifact_id':h.get('Identificador canônico',p.name),'pass':False,'errors':errors+['one incidence block required']});continue
        rows=json.loads(blocks[0]); original=text.split('## Incidência POL normalizada — E5, projeção candidata')[0];targets={};rules=[];ids=set()
        for row in rows:
            rid=row['rule_id'];line=row['source_row'];parts=[x.strip() for x in line.strip('|').split('|')];matches=[x for x in original.splitlines() if re.match(r'^\| '+re.escape(rid)+r'(?:\s+[^|]*)?\s*\|',x)]
            if rid in ids:errors.append('duplicate rule '+rid)
            ids.add(rid)
            if not matches or line!=matches[-1] or hashlib.sha256(line.encode()).hexdigest()!=row['source_row_sha256']:errors.append('source row drift '+rid)
            prefix=rid.split('-')[0]
            if len(parts)<(4 if prefix=='IA' else 3):errors.append('invalid source row '+rid);continue
            field_cell=parts[2] if prefix=='IA' else parts[1]
            # Remove object labels before colon; some policies specify fields only.
            field_groups=field_cell.split(';'); expected_fields=set()
            for fg in field_groups:
                if ':' in fg: fg=fg.split(':',1)[1]
                elif fg.strip() in ('Drive permission','Drive revision'):continue
                for token in fg.split(','):
                    token=token.strip()
                    if not token:continue
                    if token in ('effective_from/to','valid_from/to'):
                        stem=token.split('_')[0];expected_fields.update([stem+'_from',stem+'_to']);continue
                    if prefix=='DGP' and '.' in token:token=token.rsplit('.',1)[1]
                    expected_fields.add(token)
            actual_fields={field for g in row['groups'] for field in g['fields'] if field!='-'}
            if expected_fields!=actual_fields:errors.append('source field coverage mismatch '+rid+': '+str(sorted(expected_fields^actual_fields)))
            refs=[]
            for group in row['groups']:
                for field in group['fields']:
                    for op in group['operations']:
                        obj=group['object_ref'];key=(obj,field,op);tid='target:'+hashlib.sha256(('|'.join(key)).encode()).hexdigest()[:24]
                        targets[key]={'target_id':tid,'object_type':'RESOURCE','object_ref':obj,'field_ref':None if field=='-' else field,'field_na_reason':'Object-level source row; candidate' if field=='-' else None,'operation':op,'mapping_state':'PROPOSED','physical_ref':None};refs.append(tid)
            if len(refs)!=len(set(refs)):errors.append('duplicate target in rule '+rid)
            control=re.findall(r'(?<![A-Za-z0-9-])C-IA-\d+',line) or ['C-POL:'+rid];test=re.findall(r'(?<![A-Za-z0-9-])T-[A-Za-z0-9-]+',line) or ['T-POL:'+rid]
            rules.append({'rule_id':rid,'statement':' ; '.join(parts[1:]),'modality':row['modality'],'condition':'Condições da linha original: '+' ; '.join(parts[1:]),'target_refs':list(dict.fromkeys(refs)),'control_refs':control,'test_refs':test,'source_refs':[{'source_ref':h['Identificador canônico'],'edition':h['Versão'],'locator':rid,'evidence_class':'E5','obligation_class':'PROP'}],'implementation_state':'NOT_IMPLEMENTED'})
        expected_ids={m.group(1) for m in re.finditer(r'^\| ((?:GOV-P|IA-R|AUT-|RSK-C|RET-R|DGP-|LIC-P|SRC-R)\d{2})(?:\s+[^|]*)?\s*\|',original,re.M)}
        if ids!=expected_ids:errors.append('missing or extra incidence rule: '+str(sorted(ids^expected_ids)))
        payload={'authority_ref':'AGCKO-GOV-001','rules':rules,'scope_targets':list(targets.values()),'exception_process':'Exceções: texto da política; sem decisão vigente','enforcement_plan':'Controles candidatos: texto da política; não executados','communication_plan':'Comunicação e ciência: texto da política; aprovação pendente','monitoring_plan':'Monitoramento: texto da política; sem eficácia comprovada'}
        errors.extend(e.message for e in v.iter_errors(payload))
        targetids={x['target_id'] for x in payload['scope_targets']}
        if {x for r in rules for x in r['target_refs']}!=targetids:errors.append('target reference mismatch')
        if any(t['mapping_state']!='PROPOSED' or t['physical_ref'] is not None for t in targets.values()):errors.append('unverified physical claim')
        results.append({'artifact_id':h['Identificador canônico'],'rules':len(rules),'targets':len(targets),'pass':not errors,'errors':errors})
    return {'total':len(results),'pass':sum(x['pass'] for x in results),'fail':sum(not x['pass'] for x in results),'rules':sum(x.get('rules',0) for x in results),'targets':sum(x.get('targets',0) for x in results),'results':results,'scope':'Real source row identity, candidate normalized targets, POL content projection. No physical mapping, policy enforcement, full envelope, legal claim or approval.'}


def run_policy_mutations(root,schema):
    import tempfile, shutil
    root=Path(root); cases=[]; sample=next(root.glob('*AGT-003_POLITICA*.md'))
    for label,mutate in [
      ('source row changed',lambda a:a[0].update(source_row='invented')),
      ('source field removed',lambda a:a[0]['groups'][0]['fields'].pop()),
      ('unexpected field',lambda a:a[0]['groups'][0]['fields'].append('fake_field')),
      ('unknown operation',lambda a:a[0]['groups'][0]['operations'].append('UNKNOWN_OP')),
      ('duplicate rule',lambda a:a.append(copy.deepcopy(a[0]))),
      ('missing rule',lambda a:a.pop()),
      ('duplicate field-operation target',lambda a:a[0]['groups'][0]['fields'].append(a[0]['groups'][0]['fields'][0])),
      ('empty modality',lambda a:a[0].update(modality=''))]:
        with tempfile.TemporaryDirectory() as d:
            text=sample.read_text();m=re.search(r'```json agcko-pol-incidence\n(.*?)\n```',text,re.S);a=json.loads(m.group(1));mutate(a);(Path(d)/sample.name).write_text(text[:m.start(1)]+json.dumps(a,ensure_ascii=False)+text[m.end(1):]);res=validate_policy_register(d,schema);cases.append({'case':label,'pass':res['fail']==1})
    return {'total':len(cases),'pass':sum(c['pass'] for c in cases),'fail':sum(not c['pass'] for c in cases),'cases':cases}

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--policy-mutations':
        root=Path(sys.argv[2]);schema=json.loads((root/'AGCKO-TPL-CON-001_CONTRATO_DOCUMENTAL.json').read_text());result=run_policy_mutations(root,schema);print(json.dumps(result,ensure_ascii=False,indent=2));sys.exit(bool(result['fail']))
    if len(sys.argv)>1 and sys.argv[1]=='--policies':
        root=Path(sys.argv[2]);schema=json.loads((root/'AGCKO-TPL-CON-001_CONTRATO_DOCUMENTAL.json').read_text());result=validate_policy_register(root,schema);print(json.dumps(result,ensure_ascii=False,indent=2));sys.exit(bool(result['fail'] or result['total']!=8 or result['rules']!=63))
    if len(sys.argv)>1 and sys.argv[1]=='--requirements':
        root=Path(sys.argv[2]);schema=json.loads((root/'AGCKO-TPL-CON-001_CONTRATO_DOCUMENTAL.json').read_text());result=validate_requirement_register(root,schema);print(json.dumps(result,ensure_ascii=False,indent=2));sys.exit(bool(result['fail']))
    if len(sys.argv)>1 and sys.argv[1]=='--release':
        root=Path(sys.argv[2]); manifest=json.loads((root/'AGCKO-REL-001_MANIFESTO_RELEASE.json').read_text(encoding='utf-8'))
        result=validate_release(root,manifest);print(json.dumps(result,ensure_ascii=False,indent=2));sys.exit(bool(result['fail'] or result['global_errors']))
    with open(sys.argv[1],encoding='utf-8') as f:schema=json.load(f)
    result=run(schema);print(json.dumps(result,ensure_ascii=False,indent=2));sys.exit(bool(result['fail']))
