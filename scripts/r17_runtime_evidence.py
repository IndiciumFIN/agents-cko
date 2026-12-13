"""Execute distinct local candidate suites; do not claim external operation."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import unittest
from test_r17_candidate_runtime import KnowledgeTests,AdminTests
import f12_evidence
import f13_evidence
OPERATIONS={"f12":f12_evidence,"f13":f13_evidence}

ROOT=Path(__file__).resolve().parents[1]
CONFIG={
 "f12":(KnowledgeTests,("scripts/candidate_knowledge_runtime.py","scripts/test_r17_candidate_runtime.py","scripts/r17_runtime_evidence.py","canonical/AGCKO-MDL-001_REGISTRO_MODELOS.json","canonical/AGCKO-MEM-001_POLITICA_MEMORIA.json","canonical/AGCKO-TOL-001_CONTRATOS_FERRAMENTAS.json")),
 "f13":(AdminTests,("scripts/candidate_admin_runtime.py","scripts/candidate_journal_read.py","scripts/candidate_agent_journal.py","scripts/check_candidate_agent_boundary.py","scripts/check_candidate_orchestration.py","scripts/test_candidate_agent_journal.py","scripts/test_r17_candidate_runtime.py","scripts/r17_runtime_evidence.py","canonical/AGCKO-OBS-001_CONTRATO_TELEMETRIA.json"))}
def require(ok,why):
    if not ok:raise ValueError(why)
def facts(front):
    cls,paths=CONFIG[front]
    names=unittest.defaultTestLoader.getTestCaseNames(cls)
    paths=(*paths,"scripts/"+front+"_evidence.py")
    return {"test_ids":names,"tests_executed":len(names),"source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},
            "local_candidate_executed":True,"external_operation_verified":False,"production_iam_verified":False,"formal_approval":False,"production_authorized":False,"promotion_authorized":False}
def validate(d,front,ident):
    require(type(d["schema_version"]) is int and d["schema_version"]==1 and d["scope"]=="LOCAL_CANDIDATE_RUNTIME_NOT_OPERATIONAL_HOMOLOGATION" and d["front"]==front and tuple(d[k] for k in ("commit","run_id","run_attempt"))==ident,"identity")
    expected=facts(front)
    require(json.dumps(d["facts"],sort_keys=True)==json.dumps(expected,sort_keys=True),"candidate facts")
    require(d["status"]=="PASS_SCOPE" and d["operational_status"]=="HOLD_NO_SOURCE","boundary")
    require(json.dumps(d["runtime_observation"],sort_keys=True)==json.dumps(OPERATIONS[front].expected(),sort_keys=True),"actual runtime observation")
    expected["runtime_observation"]=d["runtime_observation"]
    return expected
def main():
    p=argparse.ArgumentParser();p.add_argument("--front",choices=CONFIG,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    ident=tuple(os.environ[k] for k in ("GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT"))
    require(os.environ["GITHUB_REPOSITORY"]=="IndiciumFIN/agents-cko" and re.fullmatch(r"[a-f0-9]{40}",ident[0]) and all(re.fullmatch(r"[1-9][0-9]*",x) for x in ident[1:]),"CI identity")
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(CONFIG[a.front][0])
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    require(result.wasSuccessful() and result.testsRun==facts(a.front)["tests_executed"] and not result.skipped,"mandatory local tests")
    observation=OPERATIONS[a.front].execute()
    require(observation==OPERATIONS[a.front].expected(),"runtime observation mismatch")
    doc={"runtime_observation":observation,"schema_version":1,"scope":"LOCAL_CANDIDATE_RUNTIME_NOT_OPERATIONAL_HOMOLOGATION","front":a.front,**dict(zip(("commit","run_id","run_attempt"),ident)),"facts":facts(a.front),"status":"PASS_SCOPE","operational_status":"HOLD_NO_SOURCE"}
    with a.output.open("x") as out:json.dump(doc,out,sort_keys=True,indent=2);out.write("\n")
if __name__=="__main__":main()
