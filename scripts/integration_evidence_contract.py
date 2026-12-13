"""Dependency-free verification of native integration evidence, never approval."""
import re

FILES = ("tests/check_journal_opa_integration.py","tests/check_native_receipt_integration.py",
         "scripts/integration_evidence.py","scripts/integration_evidence_contract.py","tests/candidate_agent_journal.py",
         "tests/check_candidate_agent_boundary.py","tests/check_candidate_orchestration.py",
         "tests/candidate_authenticated_gateway.py","tests/candidate_observation_transport.py","scripts/policy_bound_evidence.py",
         "scripts/verify_candidate_policy_register.py","releases/AGCKO-REL-001_MANIFESTO_RELEASE.json",
         "scripts/logical_restore_rehearsal.py","tests/physical/AGCKO-DAT-005_DDL_INICIAL.sql",
         "tests/physical/source_identity_candidate.sql","tests/authorization/AGCKO-OPA-003_AUTORIZACAO_AGENTES.rego",
         "tests/authorization/candidate_gateway.rego","tests/authorization/receipt_gateway_candidate.rego")
EXPECTED = {
    "sqlite_opa":{"read":"HOLD","draft":"HOLD","context_hash":"DENY","request_hash":"DENY",
                  "tenant":"DENY","operation":"DENY","dispatch":"DENY","kill_switch":"DENY",
                  "expired_rights":"DENY","cross_tenant_receipt_swap":"DENY","missing_receipt":"DENY"},
    "postgres_sqlite_opa":{"read":"HOLD","draft":"HOLD","foreign_context":"DENY","foreign_operation":"DENY"}}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def valid_hash(value):
    return isinstance(value,str) and re.fullmatch(r"[0-9a-f]{64}",value) is not None


def reconcile(sqlite, native):
    suites = {"sqlite_opa":sqlite,"postgres_sqlite_opa":native}
    for name,suite in suites.items():
        expected = EXPECTED[name]
        rows = suite["cases"]
        require(len(rows)==len(expected) and {r["id"] for r in rows}==set(expected),"case population")
        require(all(r["expected"]==r["observed"]==expected[r["id"]]
                    and valid_hash(r["input_sha256"]) for r in rows),"case outcome or digest")
        require(suite.get("authentication_verified") is True,"authenticated entry boundary")
        require(suite.get("rule_bound_receipt_verified") is True,"exact-rule v2 receipt boundary")
        require(suite["snapshot_verified"] is True and valid_hash(suite["snapshot_sha256"])
                and suite["observations"]==suite["receipts"]==2,"snapshot evidence")
    require(sqlite["replay_verified"] is True and native["rollback_verified"] is True
            and native["relational_match"] is True,"integration boundary")
    require(all(valid_hash(r.get("relational_sha256")) for r in native["cases"] if r["expected"]=="HOLD"),
            "relational evidence")
    require(sqlite["snapshot_sha256"]==native["snapshot_sha256"],"cross-suite journal drift")
    for case in ("read","draft"):
        digests = [next(r["input_sha256"] for r in s["cases"] if r["id"]==case) for s in suites.values()]
        require(digests[0]==digests[1],"cross-suite policy input drift")
    return {"scope":"SYNTHETIC_NATIVE_INTEGRATION_NOT_HOMOLOGATION","status":"PASS_SCOPE",
            "cases":sum(len(s["cases"]) for s in suites.values()),"suites":suites,
            "formal_approval":False,"production_authorized":False,"dispatch":False,
            "durability_verified":False,"authentication_verified":True,"rule_bound_receipt_verified":True}



def verify_report(report, commit, run, attempt, input_hashes, images):
    require(report["commit"]==commit and report["run_id"]==run and report["run_attempt"]==attempt,
            "integration run identity")
    require(set(input_hashes)==set(FILES) and all(valid_hash(v) for v in input_hashes.values())
            and report["input_sha256"]==input_hashes,"integration source digest mismatch")
    require(report["images"]==images,"integration pinned images")
    require(set(report["suites"])==set(EXPECTED),"integration suite population")
    checked=reconcile(report["suites"]["sqlite_opa"],report["suites"]["postgres_sqlite_opa"])
    require(all(report.get(k)==v for k,v in checked.items()),"integration reconciliation mismatch")
    for key in ("formal_approval","production_authorized","dispatch","durability_verified"):
        require(report[key] is False,"integration approval boundary")
    return {"scope":checked["scope"],"status":"PASS_SCOPE","cases":checked["cases"],
            "suite_counts":{k:len(v["cases"]) for k,v in checked["suites"].items()},
            "snapshot_sha256":checked["suites"]["sqlite_opa"]["snapshot_sha256"],
            "authentication_verified":checked["authentication_verified"],
            "rule_bound_receipt_verified":checked["rule_bound_receipt_verified"],
            "formal_approval":False,"production_authorized":False,"dispatch":False,
            "durability_verified":False}
