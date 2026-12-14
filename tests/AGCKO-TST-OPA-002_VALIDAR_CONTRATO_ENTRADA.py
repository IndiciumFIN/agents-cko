# AGCKO-TST-OPA-002 | 0.2.1 | DRAFT_INTERNAL
import copy, importlib.util, pathlib, sys
root=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("validator", sys.argv[2] if len(sys.argv)>2 else root/"AGCKO-OPA-005_VALIDADOR_SCHEMA.py")
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
v=mod.SchemaValidator(sys.argv[1] if len(sys.argv)>1 else root.parent/"templates"/"AGCKO-OPA-004_CONTRATO_ENTRADA_AUTORIZACAO.json")
h="a"*64
p={"context":{"verified":True,"policy_version":"0.1.0","now_ns":100,"kill_switch":False,"within_limits":True,"audit_ready":True,"trace_id":"t","request_id":"q"},"agent":{"id":"a","version":"1","tenant_id":"t","status":"active"},"action":{"id":"x","tenant_id":"t","prohibited":False,"financial":False,"contractual":False,"irreversible":False,"external":False,"risk_level":"low","operation":"read","resource_id":"r","digest":h},"tool":{"id":"tool","version":"1","risk_level":"low"},"rights":{"decision":"ALLOW","verified":True,"action_digest":h,"tenant_id":"t","expires_ns":200},"permissions":[{"verified":True,"agent_id":"a","agent_version":"1","tenant_id":"t","tool_id":"tool","tool_version":"1","operation":"read","resource_id":"r","expires_ns":200}]}
cases=[("valid",p,True)]
for k in p:
 q=copy.deepcopy(p); del q[k];cases.append(("missing_"+k,q,False))
for parent in ["context","agent","action","tool","rights"]:
 for k in p[parent]:
  q=copy.deepcopy(p);del q[parent][k];cases.append(("missing_"+parent+"_"+k,q,False))
for parent,k,val in [("context","now_ns",-1),("context","now_ns",1.5),("context","verified","true"),("context","policy_version","999"),("agent","id",""),("agent","status","unknown"),("action","digest","bad"),("action","operation","delete"),("tool","risk_level","unknown"),("rights","decision","unknown")]:
 q=copy.deepcopy(p);q[parent][k]=val;cases.append((parent+"_"+k+"_invalid",q,False))
for parent,k,val in [("context","kill_switch",True),("rights","decision","DENY"),("agent","status","suspended"),("action","risk_level","critical")]:
 q=copy.deepcopy(p);q[parent][k]=val;cases.append((parent+"_"+k+"_shape_only",q,True))
q=copy.deepcopy(p);q["approval"]={"approved":True};cases.append(("unbound_approval",q,False))
q=copy.deepcopy(p);q["unexpected"]=True;cases.append(("unknown_field",q,False))
q=copy.deepcopy(p);q["permissions"][0].pop("tenant_id");cases.append(("unbound_permission",q,False))
q=copy.deepcopy(p);q["permissions"]=[];cases.append(("no_permissions_shape_only",q,True))
q=copy.deepcopy(p);q["action"]["risk_level"]="high";cases.append(("high_missing_approval_shape_only",q,True))
a={"verified":True,"decision":"APPROVED","human":True,"approver_id":"u","agent_id":"a","agent_version":"1","tenant_id":"t","action_id":"x","action_digest":h,"policy_version":"0.1.0","issued_ns":90,"expires_ns":200}
q=copy.deepcopy(q);q["approval"]=a;cases.append(("bound_approval_shape",q,True))
for k in a:
 t=copy.deepcopy(q);del t["approval"][k];cases.append(("approval_missing_"+k,t,False))
for name,q,expected in cases:
 before=copy.deepcopy(q); result=v.validate(q);assert result["valid"]==expected, (name,result);assert before==q, name
print(f"PASS {len(cases)}/{len(cases)} — schema validation only; not an authorization decision")
