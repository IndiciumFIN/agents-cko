#!/usr/bin/env python3
"""AGCKO-DAT-016 v0.1.0 — plano executável candidato (E5).
Rascunho, aprovação pendente, não vigente. Python 3, somente dados sintéticos.
Uso: python AGCKO-DAT-016_PLANO_TESTES_BANCO.py DAT-018.json
A execução valida um protótipo de invariantes, NÃO o DDL, a autorização real,
o ambiente PostgreSQL, OPA, o tenant ou a conformidade normativa.
"""
import json, sys, hashlib
from pathlib import Path
from datetime import datetime, timezone

ARTIFACT_ID='AGCKO-DAT-016'
VERSION='0.1.0'
SOURCE='AGCKO-DAT-018@0.2.0'
# As 16 categorias de execução física são registradas com critérios e estado NOT_RUN.
PHYSICAL_PLAN = [
 ('STR-01','PK','inserção válida; duplicata e NULL rejeitados; PK composta'),
 ('STR-02','FK','referência válida; órfão e vínculo intertenant rejeitados; ações referenciais'),
 ('STR-03','UNIQUE','chave distinta; duplicata; semântica NULL e versão'),
 ('STR-04','NOT NULL','presença e ausência de campos obrigatórios'),
 ('STR-05','CHECK','limites, códigos, datas e NULL combinado com NOT NULL'),
 ('STR-06','EXCLUDE','intervalos válidos/conflitantes quando aplicável; N/A justificado'),
 ('STR-07','DEFAULT','default legítimo; ausência não cria ALLOW/PASS'),
 ('STR-08','Índices','pg_catalog, EXPLAIN, concorrência e redundâncias'),
 ('STR-09','RLS/GRANTS','USING/WITH CHECK, cruzamento de tenant, owner/BYPASSRLS/FORCE'),
 ('STR-10','Transações','concorrência, invariantes multilinha, rollback'),
 ('STR-11','Versões','imutabilidade aprovada; nova versão ligada à anterior'),
 ('STR-12','Auditoria','autoria, instante, versão, correlação, evidência, minimização'),
 ('STR-13','Migrations','forward/rollback, compatibilidade, locks, drift'),
 ('STR-14','Qualidade','completude, validade, unicidade, consistência, acurácia e limiares'),
 ('STR-15','Retenção','prazo/fundamento, legal hold, descarte e evidência'),
 ('STR-16','Rastreabilidade','requisito aprovado ou justificativa interna por campo/regra'),
]

def validate(field, x):
    """Protótipo de referência: campos ausentes falham; sem autorização operacional."""
    try:
        if field=='source_edition_id':
            return bool(x['used'] and x['authorized'] and x['used']==x['authorized'] and x['purpose']==x['authorized_purpose'] and x['decision_active'] is True)
        if field=='reviewer':
            return all(bool(x['reviews'].get(role,{}).get('actor')) and x['reviews'][role]['competent'] is True and bool(x['reviews'][role]['evidence']) and x['reviews'][role]['object']==obj for role,obj in x['required'].items())
        if field=='scope':
            return set(x['decision'])<=set(x['authorization']) and set(x['after_revocation'])<=set(x['decision']) and set(x['requested'])<=set(x['after_revocation'])
        if field in ('valid_from','valid_to'):
            dt=lambda z:datetime.fromisoformat(z.replace('Z','+00:00')).astimezone(timezone.utc)
            a,b,c,d,t=map(dt,[x['decision_from'],x['decision_to'],x['authorization_from'],x['authorization_to'],x['at']]);return a<b and c<d and max(a,c)<=t<min(b,d) and not x['revoked']
        if field=='hash':
            return x['metadata_digest']==hashlib.sha256(x['metadata_bytes'].encode()).hexdigest() and (not x['claims_edition_verified'] or (x['edition_bytes'] is not None and x['edition_digest']==hashlib.sha256(x['edition_bytes'].encode()).hexdigest()))
        if field=='revision_id':
            return x['before']['file']==x['after']['file'] and x['before']['revision']!=x['after']['revision'] and x['before']['work']==x['after']['work'] and x['before']['edition']==x['after']['edition']
        if field=='external_id':
            return all(r['work'] and r['edition'] and r['namespace'] and r['external'] for r in x['rows']) and len({(r['namespace'],r['external']):r['edition'] for r in x['rows']})==len({(r['namespace'],r['external'],r['edition']) for r in x['rows']}) and len({(r['work'],r['edition']) for r in x['rows']})==len({r['edition'] for r in x['rows']}) and len({r['edition'] for r in x['rows']})==x['expected_distinct_editions']
        if field=='applicability':
            expected='ALLOW' if x['rights']=='ALLOW' and x['rights_active'] is True and x['conditions_met'] is True else ('DENY' if x['rights']=='DENY' else 'HOLD')
            return x['claimed_outcome']==expected
        if field=='affected_derivatives':
            return set(x['targets'])<=set(x['affected']) and len(x['affected'])==len(set(x['affected'])) and len(x['targets'])==len(set(x['targets'])) and bool(x['authorization'])
        if field=='containment':
            return bool(x['action_ref'] and x['evidence_ref'] and x['action_ref']!=x['evidence_ref'] and x['evidence_status']=='EXECUTED' and not (x['action']=='DELETE' and x['legal_hold']))
        if field=='owner':
            return all(bool(x['owners'][r]['actor']) and x['owners'][r]['authority'] is True for r in x['required_roles']) and (not x['lift_requested'] or x['lift_authority'] is True)
    except (KeyError,TypeError,ValueError):
        return False
    return False

h=hashlib.sha256(b'cadastro sintetico').hexdigest()
base={'decision_from':'2026-01-01T00:00:00Z','decision_to':'2026-04-01T00:00:00Z','authorization_from':'2026-02-01T00:00:00Z','authorization_to':'2026-03-01T00:00:00Z','at':'2026-02-15T00:00:00Z','revoked':False}
review={'required':{'decision':'D1','revocation':'R1'},'reviews':{'decision':{'actor':'U1','competent':True,'evidence':'E1','object':'D1'},'revocation':{'actor':'U2','competent':True,'evidence':'E2','object':'R1'}}}
rows=[{'work':'W1','edition':'ED1','namespace':'PUB','external':'PUB-1'},{'work':'W1','edition':'ED2','namespace':'PUB','external':'PUB-2'}]
fixtures={
 'source_edition_id':({'used':'A','authorized':'A','purpose':'READ','authorized_purpose':'READ','decision_active':True},{'used':'B','authorized':'A','purpose':'READ','authorized_purpose':'READ','decision_active':True}),
 'reviewer':(review,{**review,'reviews':{'decision':review['reviews']['decision']}}),
 'scope':({'decision':['READ'],'authorization':['READ'],'after_revocation':['READ'],'requested':['READ']},{'decision':['READ','TRAIN'],'authorization':['READ'],'after_revocation':['READ','TRAIN'],'requested':['TRAIN']}),
 'valid_from':(base,{**base,'at':'2026-01-15T00:00:00Z'}),
 'valid_to':(base,{**base,'at':'2026-03-01T00:00:00Z'}),
 'hash':({'metadata_bytes':'cadastro sintetico','metadata_digest':h,'claims_edition_verified':False,'edition_bytes':None,'edition_digest':None},{'metadata_bytes':'cadastro sintetico','metadata_digest':h,'claims_edition_verified':True,'edition_bytes':None,'edition_digest':h}),
 'revision_id':({'before':{'file':'F1','revision':'R1','work':'W1','edition':'ED1'},'after':{'file':'F1','revision':'R2','work':'W1','edition':'ED1'}},{'before':{'file':'F1','revision':'R1','work':'W1','edition':'ED1'},'after':{'file':'F1','revision':'R2','work':'W2','edition':'ED2'}}),
 'external_id':({'rows':rows+[rows[0]],'expected_distinct_editions':2},{'rows':[rows[0],{**rows[1],'edition':'ED1'}],'expected_distinct_editions':2}),
 'applicability':({'applicable':True,'public':True,'rights':'HOLD','rights_active':False,'conditions_met':False,'claimed_outcome':'HOLD'},{'applicable':True,'public':True,'rights':'HOLD','rights_active':False,'conditions_met':False,'claimed_outcome':'ALLOW'}),
 'affected_derivatives':({'affected':['D1','D2'],'targets':['D1'],'authorization':'A1'},{'affected':['D1','D2'],'targets':['D3'],'authorization':'A1'}),
 'containment':({'action':'SUSPEND','action_ref':'A1','evidence_ref':'E1','evidence_status':'EXECUTED','legal_hold':True},{'action':'DELETE','action_ref':'A1','evidence_ref':'E1','evidence_status':'EXECUTED','legal_hold':True}),
 'owner':({'owners':{'incident':{'actor':'U1','authority':True},'takedown':{'actor':'U2','authority':True},'hold':{'actor':'U3','authority':True}},'required_roles':['incident','takedown','hold'],'lift_requested':False,'lift_authority':False},{'owners':{'incident':{'actor':'U1','authority':True},'takedown':{'actor':'U2','authority':True},'hold':{'actor':'U3','authority':True}},'required_roles':['incident','takedown','hold'],'lift_requested':True,'lift_authority':False})}

def run(src):
    data=json.loads(src.read_text()); blockers={b['field']:b for b in data['semantic_blockers'] if b['field'] is not None}
    assert set(blockers)==set(fixtures), 'drift nos campos de origem'
    results=[]
    for field,(pos,neg) in fixtures.items():
        b=blockers[field]; assert b['technical_review']['source_rule_hash_verified']
        for suffix,case,expected in [('POS',pos,True),('NEG',neg,False)]:
            actual=validate(field,case)
            results.append({'case_id':f"{b['logical_field_id']}-{suffix}",'field':field,'logical_field_id':b['logical_field_id'],'mapping_ids':b['mapping_ids'],'source_rules':b['origin'],'source_case':b['technical_review']['positive_case' if expected else 'negative_case'],'expected_accept':expected,'actual_accept':actual,'result':'PASS' if actual==expected else 'FAIL','layer':'SYNTHETIC_REFERENCE_PYTHON','physical_state':'NOT_RUN'})
    return {'artifact_id':ARTIFACT_ID,'version':VERSION,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'source_version':data['version'],'status':'DRAFT_INTERNAL','approval':'PENDING','tests':results,'passed':sum(r['result']=='PASS' for r in results),'total':len(results),'physical_plan':[{'id':i,'control':c,'criteria':t,'state':'NOT_RUN','required_environment':'PostgreSQL isolado; schema e dados sintéticos; papel de aplicação e auditor separados; logs e rollback; sem produção'} for i,c,t in PHYSICAL_PLAN],'limitations':'Fixtures E5 e predicados de referência; um caso positivo/negativo por campo não cobre todas as variantes. Sem teste de banco, autorização, RLS, OPA, concorrência ou homologação.'}

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('usage: python plan.py DAT-018.json')
    r=run(Path(sys.argv[1]));print(json.dumps(r,ensure_ascii=False,indent=2));raise SystemExit(r['passed']!=r['total'])
