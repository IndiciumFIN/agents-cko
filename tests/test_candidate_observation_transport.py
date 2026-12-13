"""Boundary regressions using the exact native fixture; no real secrets or network."""
import io
import json
import sqlite3
import unittest
from unittest.mock import Mock
from candidate_agent_journal import initialize
from candidate_observation_transport import MAX_BODY, PATH, handle, make_app
from check_journal_opa_integration import fixture, envelope_fixture


class TransportTests(unittest.TestCase):
    def setUp(self):
        self.conn=sqlite3.connect(":memory:")
        initialize(self.conn)
        self.args=fixture()
        self.envelope,self.keys=envelope_fixture(self.args[0])
        self.body=json.dumps(self.envelope).encode()
        self.resolve=Mock(return_value=self.args[1:])

    def tearDown(self):
        self.conn.close()

    def invoke(self,body=None,media="application/json",now=100):
        status,result=handle(self.conn,self.body if body is None else body,media,
                             self.keys,now,self.resolve)
        self.assertIs(result["authorization"],False)
        self.assertIs(result["dispatch"],False)
        return status,result["outcome"]

    def empty(self):
        self.assertEqual(self.conn.execute("SELECT count(*) FROM journal").fetchone()[0],0)
        self.resolve.assert_not_called()

    def test_receipt_and_replay(self):
        self.assertEqual(self.invoke(),(200,"RECORDED_HOLD"))
        self.assertEqual(self.invoke(),(409,"HOLD_REPLAY"))
        self.assertEqual(self.conn.execute("SELECT count(*) FROM journal_receipt").fetchone()[0],1)

    def test_duplicate_top_level_key(self):
        self.assertEqual(self.invoke(b'{"key_id":"a","key_id":"b"}'),(400,"HOLD_TRANSPORT"))
        self.empty()

    def test_duplicate_nested_key(self):
        self.assertEqual(self.invoke(b'{"request":{"id":"a","id":"b"}}'),(400,"HOLD_TRANSPORT"))
        self.empty()

    def test_malformed_and_nonfinite(self):
        for body in (b'{',b'\xff',b'{"issued_at":NaN}',b'{"issued_at":Infinity}'):
            with self.subTest(body=body):
                self.assertEqual(self.invoke(body),(400,"HOLD_TRANSPORT"))
        self.empty()

    def test_oversized(self):
        self.assertEqual(self.invoke(b'x'*(MAX_BODY+1)),(413,"HOLD_TRANSPORT"))
        self.empty()

    def test_wrong_media(self):
        self.assertEqual(self.invoke(media="text/plain"),(415,"HOLD_MEDIA_TYPE"))
        self.empty()

    def test_wrong_signature_before_resolution(self):
        changed=dict(self.envelope,signature="0"*64)
        self.assertEqual(self.invoke(json.dumps(changed).encode()),(401,"HOLD_AUTHENTICATION"))
        self.empty()

    def test_revoked_before_resolution(self):
        self.keys[self.envelope["key_id"]]["enabled"]=False
        self.assertEqual(self.invoke(),(401,"HOLD_AUTHENTICATION"))
        self.empty()

    def test_expired_before_resolution(self):
        self.assertEqual(self.invoke(now=150),(401,"HOLD_AUTHENTICATION"))
        self.empty()

    def test_injected_trusted_context(self):
        changed=dict(self.envelope,trusted={"evidence":True})
        self.assertEqual(self.invoke(json.dumps(changed).encode()),(401,"HOLD_AUTHENTICATION"))
        self.empty()

    def test_legacy_alias_rejected(self):
        request=dict(self.args[0],policy_ref="0.1.0")
        envelope,self.keys=envelope_fixture(request)
        self.assertEqual(self.invoke(json.dumps(envelope).encode()),(422,"HOLD_EVIDENCE"))
        self.empty()

    def test_resolution_failure(self):
        self.resolve.side_effect=RuntimeError("fixture failure")
        self.assertEqual(self.invoke(),(503,"HOLD_DEPENDENCY"))
        self.assertEqual(self.conn.execute("SELECT count(*) FROM journal").fetchone()[0],0)

    def test_wsgi_contract(self):
        def factory():
            conn=sqlite3.connect(":memory:")
            initialize(conn)
            return conn
        app=make_app(factory,lambda:self.keys,lambda:100,self.resolve)
        def call(**changes):
            environ=dict(REQUEST_METHOD="POST",PATH_INFO=PATH,QUERY_STRING="",
                         CONTENT_LENGTH=str(len(self.body)),CONTENT_TYPE="application/json",
                         **{"wsgi.input":io.BytesIO(self.body)})
            environ.update(changes)
            response=[]
            raw=b"".join(app(environ,lambda status,headers:response.append((status,dict(headers)))))
            status,headers=response[0]
            self.assertEqual(headers["Content-Length"],str(len(raw)))
            self.assertEqual(headers["Cache-Control"],"no-store")
            result=json.loads(raw)
            self.assertFalse(result["dispatch"])
            self.assertFalse(result["authorization"])
            return int(status.split()[0]),result["outcome"]
        self.assertEqual(call(),(200,"RECORDED_HOLD"))
        self.assertEqual(call(REQUEST_METHOD="GET")[0],405)
        self.assertEqual(call(PATH_INFO="/other")[0],404)
        self.assertEqual(call(QUERY_STRING="x=1")[0],404)
        self.assertEqual(call(CONTENT_LENGTH="")[0],400)
        self.assertEqual(call(CONTENT_LENGTH=str(MAX_BODY+1))[0],413)
        self.assertEqual(call(CONTENT_LENGTH=str(len(self.body)+1))[0],400)


if __name__=="__main__":
    unittest.main()
