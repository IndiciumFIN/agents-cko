"""Synthetic approval gate rehearsal. No external acquisition or production authority."""
import hashlib
import re
import unittest
from datetime import datetime, timezone, timedelta
from copy import deepcopy

ACTIONS = frozenset(('CAPTURE_METADATA','DOWNLOAD_RAW','AUTOMATED_PARSE','TDM_AI','DERIVE','REDISTRIBUTE'))
HEX = re.compile(r'[0-9a-f]{64}')
NOW = datetime(2026, 12, 13, tzinfo=timezone.utc)


def evaluate_fixture(request, approval, trusted, now):
    """Trusted fixture mapping stands in for independently verified signed approval.
    It is not a signature verifier and cannot grant real-world authorization.
    """
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        return 'HOLD_CLOCK'
    if request.get('scope') != 'SYNTHETIC_OWNED' or approval.get('scope') != 'SYNTHETIC_OWNED':
        return 'HOLD_SCOPE'
    if approval.get('decision') != 'ALLOW' or approval.get('legal_basis') != 'OWNED_FIXTURE':
        return 'HOLD_DECISION'
    fields = ('source_ref','artifact_version','artifact_sha256','action','purpose','destination')
    if any(not isinstance(request.get(k), str) or not request[k] or request[k] != approval.get(k) for k in fields):
        return 'HOLD_BINDING'
    if request['action'] not in ACTIONS or not HEX.fullmatch(request['artifact_sha256']):
        return 'HOLD_BINDING'
    if not isinstance(approval.get('evidence_hash'), str) or not HEX.fullmatch(approval['evidence_hash']):
        return 'HOLD_EVIDENCE'
    ref = approval.get('approval_ref')
    if not isinstance(ref,str) or not ref or trusted.get(ref) != approval or approval.get('revoked') is not False:
        return 'HOLD_TRUST'
    if not approval.get('reviewer') or approval.get('reviewer') == approval.get('requester') or not approval.get('requester'):
        return 'HOLD_REVIEW'
    start, end = approval.get('valid_from'), approval.get('valid_to_exclusive')
    if any(not isinstance(x,datetime) or x.tzinfo is None or x.utcoffset() is None for x in (start,end)):
        return 'HOLD_CLOCK'
    if not start <= now < end:
        return 'HOLD_EXPIRY'
    return 'ALLOW_FIXTURE_ONLY'


def fixture():
    req = dict(scope='SYNTHETIC_OWNED',source_ref='FIXTURE-1',artifact_version='1',artifact_sha256=hashlib.sha256(b'own synthetic data').hexdigest(), action='DOWNLOAD_RAW',purpose='TEST',destination='LOCAL_ONLY')
    approval = dict(req, decision='ALLOW',legal_basis='OWNED_FIXTURE',evidence_hash=hashlib.sha256(b'fixture evidence').hexdigest(),approval_ref='FIXTURE-APPROVAL-1',requester='fixture-actor-1',reviewer='fixture-actor-2',revoked=False,valid_from=NOW-timedelta(days=1),valid_to_exclusive=NOW+timedelta(days=1))
    return req,approval,{approval['approval_ref']:deepcopy(approval)}


class RightsGateTests(unittest.TestCase):
    def test_positive(self):
        self.assertEqual(evaluate_fixture(*fixture(),NOW),'ALLOW_FIXTURE_ONLY')
    def test_binding(self):
        for field in ('source_ref','artifact_version','artifact_sha256','action','purpose','destination'):
            req,a,t=fixture(); req[field]='OTHER'
            with self.subTest(field=field): self.assertEqual(evaluate_fixture(req,a,t,NOW),'HOLD_BINDING')
    def test_decision(self):
        for state in ('HOLD','BLOCK',None):
            r,a,t=fixture();a['decision']=state;t[a['approval_ref']]=deepcopy(a)
            with self.subTest(state=state): self.assertEqual(evaluate_fixture(r,a,t,NOW),'HOLD_DECISION')
    def test_trust(self):
        r,a,t=fixture(); self.assertEqual(evaluate_fixture(r,a,{},NOW),'HOLD_TRUST')
        a['revoked']=True;t[a['approval_ref']]=deepcopy(a)
        self.assertEqual(evaluate_fixture(r,a,t,NOW),'HOLD_TRUST')
    def test_expiry(self):
        r,a,t=fixture();self.assertEqual(evaluate_fixture(r,a,t,a['valid_to_exclusive']),'HOLD_EXPIRY')
        self.assertEqual(evaluate_fixture(r,a,t,a['valid_from']-timedelta(seconds=1)),'HOLD_EXPIRY')
        self.assertEqual(evaluate_fixture(r,a,t,a['valid_from']),'ALLOW_FIXTURE_ONLY')
    def test_scope(self):
        r,a,t=fixture();r['scope']='EXTERNAL';a['scope']='EXTERNAL';t[a['approval_ref']]=deepcopy(a)
        self.assertEqual(evaluate_fixture(r,a,t,NOW),'HOLD_SCOPE')
    def test_review_and_evidence(self):
        for k,v,expected in [('reviewer','fixture-actor-1','HOLD_REVIEW'),('evidence_hash','bad','HOLD_EVIDENCE'),('valid_from',datetime(2026,12,1),'HOLD_CLOCK')]:
            r,a,t=fixture();a[k]=v;t[a['approval_ref']]=deepcopy(a)
            with self.subTest(k=k): self.assertEqual(evaluate_fixture(r,a,t,NOW),expected)
