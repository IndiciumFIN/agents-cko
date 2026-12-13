"""Synthetic authentication and journal integration regression cases."""
import copy
import hashlib
import hmac
import sqlite3
import unittest
from candidate_agent_journal import initialize
from candidate_authenticated_gateway import AUDIENCE, signed_bytes, submit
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


if __name__=="__main__":
    unittest.main()
