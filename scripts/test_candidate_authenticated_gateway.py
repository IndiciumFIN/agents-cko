"""Synthetic authentication and journal integration regression cases."""
import copy
import hashlib
import hmac
import sqlite3
import unittest
from candidate_agent_journal import initialize, digest
from candidate_authenticated_gateway import AUDIENCE, signed_bytes, submit, submit_rule_bound
from test_candidate_agent_journal import fixture

# Synthetic deterministic test material only; not a deployed credential.
TEST_BYTES=bytes(range(32))


class GatewayTests(unittest.TestCase):
    def setUp(self):
        self.conn=sqlite3.connect(":memory:")
        initialize(self.conn)
        self.req,self.trusted,self.instance,self.catalog,self.child=fixture()
        self.now=1000
        self.keys={"k1":dict(self.req,principal="fixture-user",secret=TEST_BYTES,enabled=True)}
        self.claims={"key_id":"k1","principal":"fixture-user","audience":AUDIENCE,
                     "issued_at":990,"expires_at":1100,"request":self.req}

    def tearDown(self):
        self.conn.close()

    def envelope(self, **changes):
        claims=copy.deepcopy(dict(self.claims,**changes))
        signature=hmac.new(TEST_BYTES,signed_bytes(claims),hashlib.sha256).hexdigest()
        return dict(claims,signature=signature)

    def invoke(self,envelope,expected):
        result=submit(self.conn,envelope,self.keys,self.now,self.trusted,
                      self.instance,self.catalog,self.child)
        self.assertEqual(result["outcome"],expected)
        self.assertIs(result["dispatch"],False)
        self.assertIs(result["authorization"],False)
        return result

    def rejected(self,envelope):
        self.invoke(envelope,"HOLD_AUTHENTICATION")
        self.assertEqual(self.conn.execute("SELECT count(*) FROM journal").fetchone()[0],0)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM journal_receipt").fetchone()[0],0)

    def test_valid_then_replay(self):
        e=self.envelope()
        first=self.invoke(e,"RECORDED_HOLD")
        self.assertIn("context_sha256",first)
        self.invoke(e,"HOLD_REPLAY")
        self.assertEqual(self.conn.execute("SELECT count(*) FROM journal").fetchone()[0],1)

    def test_payload_tampering(self):
        e=self.envelope()
        e["request"]["id"]="changed"
        self.rejected(e)

    def test_wrong_signature(self):
        self.rejected(dict(self.envelope(),signature="0"*64))

    def test_wrong_principal(self):
        self.rejected(self.envelope(principal="other"))

    def test_wrong_audience(self):
        self.rejected(self.envelope(audience="other"))

    def test_unknown_key(self):
        self.rejected(self.envelope(key_id="unknown"))

    def test_revoked_key(self):
        self.keys["k1"]["enabled"]=False
        self.rejected(self.envelope())

    def test_cross_tenant_signed(self):
        self.rejected(self.envelope(request=dict(self.req,tenant="other")))

    def test_scope_escalation_signed(self):
        for field in ("agent","version","resource","operation","policy_ref"):
            with self.subTest(field=field):
                self.rejected(self.envelope(request=dict(self.req,**{field:"other"})))

    def test_invalid_clock_window(self):
        for changes in ({"expires_at":1000},{"issued_at":1001},{"expires_at":1291},
                        {"issued_at":True},{"expires_at":1100.0}):
            with self.subTest(changes=changes):
                self.rejected(self.envelope(**changes))

    def test_extra_claim(self):
        self.rejected(dict(self.envelope(),trusted=True))

    def test_short_key(self):
        self.keys["k1"]["secret"]=b"x"
        self.rejected(self.envelope())

    def test_authenticated_request_still_requires_evidence(self):
        self.catalog["e1"]["verified"]=False
        self.invoke(self.envelope(),"HOLD_UNVERIFIED")
        self.assertEqual(self.conn.execute("SELECT count(*) FROM journal_receipt").fetchone()[0],0)

    def test_authentication_failure_cannot_reserve_identity(self):
        self.rejected(dict(self.envelope(),signature="0"*64))
        self.invoke(self.envelope(),"RECORDED_HOLD")


class ExactRuleGatewayTests(unittest.TestCase):
    def setUp(self):
        from policy_bound_evidence import rule_contracts, fixture as evidence_fixture
        self.conn=sqlite3.connect(":memory:")
        initialize(self.conn)
        self.req,self.trusted,_,_,self.child=fixture()
        self.ref,self.contract=next((k,v) for k,v in rule_contracts().items()
                                    if v["policy_id"]=="AGCKO-SUP-001" and v["rule_id"]=="SUP-01")
        self.req["policy_ref"]=self.ref
        self.trusted.update(policy_ref=self.ref,request_sha256=digest(self.req),
                            required_fields=self.contract["fields"])
        self.child["policy"]=self.ref
        self.scope={k:v for k,v in self.contract.items() if k!="fields"}
        self.scope.update(tenant=self.req["tenant"],resource=self.req["resource"],request_sha256=digest(self.req))
        self.instance,self.catalog=evidence_fixture(self.contract["fields"],self.scope)
        self.keys={"k1":dict(self.req,principal="fixture-user",secret=TEST_BYTES,enabled=True,
                             valid_from=0,valid_until=50)}
        self.now=20

    def tearDown(self):
        self.conn.close()

    def envelope(self):
        claims={"key_id":"k1","principal":"fixture-user","audience":AUDIENCE,
                "issued_at":10,"expires_at":40,"request":dict(self.req)}
        return dict(claims,signature=hmac.new(TEST_BYTES,signed_bytes(claims),hashlib.sha256).hexdigest())

    def invoke(self,expected):
        result=submit_rule_bound(self.conn,self.envelope(),self.keys,self.now,self.trusted,
                                 self.instance,self.catalog,self.child)
        self.assertEqual(result["outcome"],expected)
        self.assertIs(result["authorization"],False)
        self.assertIs(result["dispatch"],False)
        return result

    def assert_empty(self):
        self.assertEqual(self.conn.execute("SELECT count(*) FROM journal").fetchone()[0],0)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM journal_receipt").fetchone()[0],0)

    def test_rule_receipt_and_replay(self):
        first=self.invoke("RECORDED_HOLD")
        self.invoke("HOLD_REPLAY")
        self.assertEqual(self.conn.execute("SELECT context_sha256 FROM journal_receipt").fetchone()[0],
                         first["context_sha256"])

    def test_wrong_rule_evidence(self):
        self.catalog[next(iter(self.catalog))]["rule_id"]="different"
        self.invoke("HOLD_UNVERIFIED")
        self.assert_empty()

    def test_expired_evidence(self):
        self.now=30
        self.invoke("HOLD_EXPIRED")
        self.assert_empty()

    def test_untrusted_field_selection(self):
        self.trusted["required_fields"]=self.contract["fields"][:1]
        self.invoke("HOLD_EVIDENCE")
        self.assert_empty()

    def test_wrong_policy_ref(self):
        self.req["policy_ref"]="unknown"
        self.keys["k1"]["policy_ref"]="unknown"
        self.invoke("HOLD_EVIDENCE")
        self.assert_empty()

    def test_invalid_authentication(self):
        self.keys["k1"]["enabled"]=False
        self.invoke("HOLD_AUTHENTICATION")
        self.assert_empty()

    def test_multiple_evidence_members(self):
        field=self.contract["fields"][0]
        ref=self.instance[field]
        self.catalog["additional"]=dict(self.catalog[ref],evidence_sha256="b"*64)
        self.instance[field]=[ref,"additional"]
        first=self.invoke("RECORDED_HOLD")
        self.assertIn("context_sha256",first)
        self.instance[field]=["additional",ref]
        self.invoke("HOLD_REPLAY")

    def test_key_window_required(self):
        self.keys["k1"].pop("valid_from")
        self.invoke("HOLD_AUTHENTICATION")
        self.assert_empty()

    def test_key_not_yet_valid(self):
        self.keys["k1"]["valid_from"]=21
        self.invoke("HOLD_AUTHENTICATION")
        self.assert_empty()

    def test_envelope_outlives_key(self):
        self.keys["k1"]["valid_until"]=39
        self.invoke("HOLD_AUTHENTICATION")
        self.assert_empty()

    def test_key_validity_boolean_rejected(self):
        self.keys["k1"]["valid_from"]=False
        self.invoke("HOLD_AUTHENTICATION")
        self.assert_empty()

    def test_generic_entrypoint_cannot_skip_rule_binding(self):
        self.catalog[next(iter(self.catalog))]["rule_id"]="different"
        result=submit(self.conn,self.envelope(),self.keys,self.now,self.trusted,
                      self.instance,self.catalog,self.child)
        self.assertEqual(result["outcome"],"HOLD_UNVERIFIED")
        self.assert_empty()

    def test_signer_changes_receipt_in_fresh_journal(self):
        first=self.invoke("RECORDED_HOLD")["context_sha256"]
        self.conn.close()
        self.conn=sqlite3.connect(":memory:")
        initialize(self.conn)
        claims={k:v for k,v in self.envelope().items() if k!="signature"}
        claims["key_id"]="k2"
        claims["principal"]="fixture-rotated"
        rotated=bytes(reversed(range(32)))
        self.keys["k2"]=dict(self.keys["k1"],principal=claims["principal"],secret=rotated)
        self.keys["k1"]["enabled"]=False
        signature=hmac.new(rotated,signed_bytes(claims),hashlib.sha256).hexdigest()
        result=submit_rule_bound(self.conn,dict(claims,signature=signature),self.keys,self.now,
                                 self.trusted,self.instance,self.catalog,self.child)
        self.assertEqual(result["outcome"],"RECORDED_HOLD")
        self.assertNotEqual(first,result["context_sha256"])
        self.assertFalse(result["authorization"])
        self.assertFalse(result["dispatch"])

    def test_duplicate_evidence_members(self):
        field=self.contract["fields"][0]
        ref=self.instance[field]
        self.instance[field]=[ref,ref]
        self.invoke("HOLD_DUPLICATE")
        self.assert_empty()


if __name__=="__main__":
    unittest.main()
