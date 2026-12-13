import unittest
from global_execution_evidence import CHECKS, ORDER, GATES, JOBS, ROUTES, reconcile


def fixture():
    identity={"commit":"c","run_id":"1","run_attempt":"2"}
    hashes={"backlog":"a"*64,"closure":"b"*64}
    rows=[]
    for lot in ORDER:
        names=[k for k,_ in CHECKS[lot]]
        if lot=="L07":
            names+=["python_sbom","python_supply_chain"]
        if lot in {"L04","L05","L06"}:
            names+=["native_runtime"]
        rows.append({"lot":lot,"check_status":"PASS","completion_status":"HOLD",
                     "checks":[{"check":k,"status":"DELEGATED" if k=="native_runtime" else "PASS"} for k in names]})
    static=dict(identity,scope="AVAILABLE_CHECKS_NOT_FORMAL_HOMOLOGATION",mode="STATIC_ONLY",
                check_status="PASS",completion_status="HOLD",backlog_sha256=hashes["backlog"],lots=rows)
    core=dict(identity,scope="CI_ONLY_NOT_FORMAL_HOMOLOGATION",jobs={k:"success" for k in JOBS},
              all_required_jobs_passed=True)
    gates=[{"id":k,"status":"FAIL" if k=="P0-02" else "HOLD"} for k in sorted(GATES)]
    closure=dict(identity,scope="ENGINEERING_CLOSURE_NOT_HOMOLOGATION",status="FAIL",rows=gates,
                 formal_approval=False,production_authorized=False)
    packet=dict(identity,scope="INDEPENDENT_REVIEW_PACKET_NOT_APPROVAL",status="HOLD",
                reviewed_approved=0,risk_accepted=0,promotion_authorized=False,public_archive_distribution_authorized=False,
                native_integration_review={"status":"PASS_SCOPE","cases":15,"authentication_verified":True,"formal_approval":False,
                                           "production_authorized":False,"dispatch":False,"durability_verified":False},
                baseline_gates=[dict(r) for r in gates],input_sha256={"closure":hashes["closure"]})
    backlog={"formal_approval":False,"production_authorized":False,
             "rows":[{"id":k,"remaining":"review","status":"PARTIAL"} for k in ROUTES]}
    return [static,core,closure,packet,backlog,hashes,"c","1","2"]


class GlobalTests(unittest.TestCase):
    def test_all_lots(self):
        r=reconcile(*fixture())
        self.assertEqual(r["macrolots"],8)
        self.assertEqual(len(r["backlog_items"]),14)
        self.assertEqual(r["closure_status"],"FAIL")
        self.assertTrue(all(x["item_completion"]=="HOLD" for x in r["backlog_items"]))
        self.assertFalse(r["release_authorized"])

    def test_technical_closure_is_not_approval(self):
        x=fixture()
        for row in x[4]["rows"]:
            if row["id"] in {"A01","A02","A03","A04"}:
                row["status"]="TECHNICALLY_CLOSED"
        report=reconcile(*x)
        self.assertEqual(report["active_backlog_items"],10)
        self.assertEqual(report["technically_closed_items"],4)
        self.assertFalse(report["release_authorized"])
        self.assertTrue(all(row["acceptance"]=="HOLD" for row in report["backlog_items"]))

    def test_unsupported_technical_closure(self):
        x=fixture()
        next(row for row in x[4]["rows"] if row["id"]=="A05")["status"]="TECHNICALLY_CLOSED"
        with self.assertRaises(ValueError):
            reconcile(*x)

    def test_failed_backlog_not_promoted(self):
        x=fixture()
        next(r for r in x[4]["rows"] if r["id"]=="A05")["status"]="FAIL"
        report=reconcile(*x)
        row=next(r for r in report["backlog_items"] if r["id"]=="A05")
        self.assertEqual(row["item_completion"],"FAIL")
        self.assertEqual(row["acceptance"],"HOLD")

    def test_document_requirement_support(self):
        report=reconcile(*fixture())["document_requirement_support"]
        self.assertEqual(report["requirements"],24)
        self.assertEqual(report["with_passed_supporting_checks"],22)
        self.assertEqual(report["without_direct_evidence"],2)
        self.assertEqual(report["full_linked_tests_executed"],0)
        self.assertEqual({r["requirement_id"] for r in report["records"] if r["supporting_status"]=="HOLD_NO_DIRECT_EVIDENCE"},{"REQ-DOC-012","REQ-DOC-013"})
        self.assertTrue(all(r["acceptance"]=="HOLD" for r in report["records"]))

    def test_document_requirement_failed_support(self):
        from document_requirement_ci_links import link
        static,core,*_=fixture()
        row=next(r for r in static["lots"] if r["lot"]=="L01")
        next(c for c in row["checks"] if c["check"]=="baseline_integrity")["status"]="FAIL"
        report=link(static,core)
        first=report["records"][0]
        self.assertEqual(first["supporting_status"],"HOLD_SUPPORTING_CHECK_NOT_PASSED")
        self.assertFalse(first["full_linked_test_executed"])

    def test_document_requirement_missing_support(self):
        from document_requirement_ci_links import link
        static,core,*_=fixture()
        row=next(r for r in static["lots"] if r["lot"]=="L03")
        row["checks"]=[c for c in row["checks"] if c["check"]!="document_contract"]
        with self.assertRaises(ValueError):
            link(static,core)

    def test_document_requirement_wrong_attempt(self):
        from document_requirement_ci_links import link
        static,core,*_=fixture()
        core["run_attempt"]="3"
        with self.assertRaises(ValueError):
            link(static,core)

    def test_missing_lot(self):
        x=fixture()
        x[0]["lots"].pop()
        with self.assertRaises(ValueError):
            reconcile(*x)

    def test_duplicate_check(self):
        x=fixture()
        x[0]["lots"][0]["checks"][1]=x[0]["lots"][0]["checks"][0]
        with self.assertRaises(ValueError):
            reconcile(*x)

    def test_other_attempt(self):
        x=fixture()
        x[3]["run_attempt"]="3"
        with self.assertRaises(ValueError):
            reconcile(*x)

    def test_closure_attempt_mismatch(self):
        x=fixture()
        x[2]["run_attempt"]="1"
        with self.assertRaises(ValueError):
            reconcile(*x)

    def test_closure_result_drift(self):
        x=fixture()
        x[2]["status"]="HOLD"
        with self.assertRaises(ValueError):
            reconcile(*x)

    def test_duplicate_packet_gate(self):
        x=fixture()
        x[3]["baseline_gates"].append(dict(x[3]["baseline_gates"][0]))
        with self.assertRaises(ValueError):
            reconcile(*x)

    def test_native_authentication_missing(self):
        x=fixture()
        x[3]["native_integration_review"].pop("authentication_verified")
        with self.assertRaises(ValueError):
            reconcile(*x)

    def test_native_authority_injection(self):
        x=fixture()
        x[3]["native_integration_review"]["dispatch"]=True
        with self.assertRaises(ValueError):
            reconcile(*x)

    def test_failed_core(self):
        x=fixture()
        x[1]["jobs"]["ddl-smoke"]="failure"
        with self.assertRaises(ValueError):
            reconcile(*x)

    def test_packet_drift(self):
        x=fixture()
        x[3]["baseline_gates"][0]["status"]="PASS"
        with self.assertRaises(ValueError):
            reconcile(*x)

    def test_approval_injection(self):
        x=fixture()
        x[3]["promotion_authorized"]=True
        with self.assertRaises(ValueError):
            reconcile(*x)


if __name__=="__main__":
    unittest.main()
