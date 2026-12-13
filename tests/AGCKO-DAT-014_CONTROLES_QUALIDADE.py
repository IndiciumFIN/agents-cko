#!/usr/bin/env python3
"""AGCKO-DAT-014 v0.1.0 — qualidade de metadados de design (E5).
DRAFT_INTERNAL / PENDING / NOT_EFFECTIVE. Não valida dados operacionais nem ISO.
Uso: python AGCKO-DAT-014_CONTROLES_QUALIDADE.py <pasta dos artefatos> [<pasta base>]
Limiares de integridade = 100% propostos; indicadores semânticos e operacionais HOLD.
"""
import csv,json,sys,hashlib,collections
from pathlib import Path
ARTIFACT_ID='AGCKO-DAT-014'; VERSION='0.1.0'
def run(root,base=None):
 def f(n):
  paths=list(root.glob('AGCKO-DAT-'+n+'_*'))
  if not paths and base:paths=list(base.glob('AGCKO-DAT-'+n+'_*'))
  if len(paths)!=1:raise ValueError('identidade ausente/ambigua: '+n)
  return paths[0]
 def csvread(n):
  with f(n).open(encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h,delimiter=';'))
 def js(n):return json.loads(f(n).read_text())
 def sha(n):return hashlib.sha256(f(n).read_bytes()).hexdigest()
 D,V,C,M=map(csvread,['007','008','009','017']);L=js('013');I=js('018');model=js('004');k=lambda r:'.'.join((r['schema_name'],r['table_name'],r['column_name']))
 keys={k(r) for r in D};cols={r['column_ref']:r for r in L['column_lineage']};maps={r['mapping_id']:r for r in L['design_lineage']};mid={r['mapping_id'] for r in M};doms={r['domain_id'] for r in V};cons={r['constraint_id'] for r in C};lfields={r['logical_field_id'] for r in model['logical_fields']};tids={r['case_id'] for r in I['synthetic_reference_test_evidence']['tests']}
 results=[]
 def add(id,dimension,desc,ok,total,exceptions=None,hold=False):
  results.append(dict(rule_id=id,dimension=dimension,criterion=desc,success_count=ok,population=total,threshold=1.0,observed_ratio=ok/total if total else None,status='HOLD' if hold or not total else ('PASS' if ok==total else 'FAIL'),exceptions=exceptions or [],evidence_layer='STATIC_METADATA',approval='PENDING'))
 def each(id,dim,desc,rows,test,ident,hold=False):
  bad=[ident(r) for r in rows if not test(r)];add(id,dim,desc,len(rows)-len(bad),len(rows),bad,hold)
 add('DQ-01','unicidade','Uma linha por coluna física',len(keys),len(D))
 add('DQ-02','unicidade','Uma linha por incidência original',len(mid),len(M))
 add('DQ-03','consistência','IDs originais preservados na matriz lineage',len(mid&set(maps)),len(mid),sorted(mid-set(maps)));add('DQ-04','unicidade','Uma linha por incidência no lineage',len(maps),len(L['design_lineage']))
 add('DQ-05','consistência','Colunas do lineage coincidem com o dicionário',len(keys&set(cols)),len(keys|set(cols)),sorted(keys^set(cols)))
 each('DQ-06','validade','Referência de domínio candidato ou declarado existe',D,lambda r:bool(r['domain_proposal_ref'] or r['domain_id']) and (r['domain_proposal_ref'] or r['domain_id']) in doms,k)
 each('DQ-07','consistência','Referência de constraint existe no catálogo',L['column_lineage'],lambda r:set(r['constraint_refs'])<=cons,lambda r:r['column_ref'])
 each('DQ-08','rastreabilidade','Campo lógico existe no modelo de origem',L['design_lineage'],lambda r:r['logical_field_id'] in lfields,lambda r:r['mapping_id'])
 each('DQ-09','consistência','Mapeamento DDL exato aponta a coluna declarada', [r for r in L['design_lineage'] if r['physical_mapping_state']=='DDL_EXACT_DECLARED'],lambda r:r['physical_candidate'] in keys,lambda r:r['mapping_id'])
 each('DQ-10','rastreabilidade','Referência de teste sintético resolve no registro',L['design_lineage'],lambda r:set(r['reference_test_ids'])<=tids,lambda r:r['mapping_id'])
 each('DQ-11','integridade','SHA-256 dos bytes do dicionário/domínios correntes coincide',[(n,L[s]['sha256']) for n,s in [('007','current_dictionary'),('008','current_domains')]],lambda r:sha(r[0])==r[1],lambda r:r[0])
 each('DQ-12','validade','Nenhuma aprovação ou autorização inferida no lineage',L['design_lineage'],lambda r:r['approval']=='PENDING' and r['authorization_effect']=='NONE',lambda r:r['mapping_id'])
 each('DQ-13','completude','Domínio formalmente vinculado no dicionário (não equivale a aprovado)',D,lambda r:bool(r['domain_id']),k,True)
 each('DQ-14','completude','Conceito formalmente vinculado no dicionário',D,lambda r:bool(r['concept_id']),k,True)
 each('DQ-15','completude','Steward formalmente registrado',D,lambda r:bool(r['steward_id']),k,True)
 each('DQ-16','completude','Classificação formal registrada',D,lambda r:bool(r['classification']),k,True)
 each('DQ-17','rastreabilidade','Requisito atomizado vinculado',L['design_lineage'],lambda r:bool(r['requirement_id']),lambda r:r['mapping_id'],True)
 each('DQ-18','rastreabilidade','Evidência operacional de execução vinculada',L['design_lineage'],lambda r:bool(r['runtime_evidence_id']),lambda r:r['mapping_id'],True)
 add('DQ-19','acurácia','Comparação com fonte de verdade de negócio',0,0,hold=True);add('DQ-20','temporalidade','Vigência e atualidade verificadas em dados reais',0,0,hold=True)
 return dict(artifact_id=ARTIFACT_ID,version=VERSION,scope='Metadados de design; limiares candidatos; sem validação de negócio, PostgreSQL ou produção',source_hashes={n:sha(n) for n in ['004','005','007','008','009','013','017','018']},results=results,summary=dict(collections.Counter(r['status'] for r in results)))
if __name__=='__main__':
 report=run(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None);print(json.dumps(report,ensure_ascii=False,indent=2));sys.exit(1 if report['summary'].get('FAIL',0) else 0)
