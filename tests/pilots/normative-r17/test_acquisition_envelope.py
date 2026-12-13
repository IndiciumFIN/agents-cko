"""Synthetic HTTP response gate: no network, secrets or external acquisitions."""
import hashlib
import json
import math
import unittest

URI = 'https://example.invalid/fixture'
MAX = 65536


def pairs(items):
    result = {}
    for k, v in items:
        if k in result:
            raise ValueError('duplicate key')
        result[k] = v
    return result


def reject_constant(value):
    raise ValueError('nonfinite number')


def finite_float(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError('nonfinite number')
    return number


def envelope(response, authorized=False):
    # Synthetic-only permission flag. Never a production authorization decision.
    if authorized is not True:
        raise PermissionError('fixture authorization required')
    if response['uri'] != URI or response['final_uri'] != URI:
        raise ValueError('unexpected route or redirect')
    if response['method'] != 'GET':
        raise ValueError('unexpected method')
    status = response['status']
    if type(status) is int and status == 429:
        delay = response.get('retry_after')
        if type(delay) is not int or not 0 <= delay <= 3600:
            raise ValueError('invalid retry interval')
        return {'state': 'HOLD_RATE_LIMIT', 'retry_after': delay, 'promotion_authorized': False}
    if type(status) is not int or status != 200:
        raise ValueError('unexpected HTTP status')
    if response['media_type'] != 'application/json' or response.get('content_encoding') not in (None, 'identity'):
        raise ValueError('unsupported media or encoding')
    body = response['body']
    if not isinstance(body, bytes) or not 0 < len(body) <= MAX or type(response['content_length']) is not int or response['content_length'] != len(body):
        raise ValueError('invalid body length')
    data = json.loads(body.decode('utf-8'), object_pairs_hook=pairs, parse_constant=reject_constant, parse_float=finite_float)
    if not isinstance(data, dict) or not isinstance(data.get('items'), list) or len(data['items']) > 100:
        raise ValueError('unexpected payload')
    if data.get('next') is not None:
        raise ValueError('pagination not authorized in single-page profile')
    return {'state': 'FIXTURE_ONLY', 'raw_sha256': hashlib.sha256(body).hexdigest(),
            'byte_count': len(body), 'items': len(data['items']), 'promotion_authorized': False}


def fixture(body=b'{"items":[1],"next":null}', **overrides):
    return dict(uri=URI, final_uri=URI, method='GET', status=200, media_type='application/json',
                body=body, content_length=len(body)) | overrides


class AcquisitionTests(unittest.TestCase):
    def test_positive(self):
        r = fixture()
        e = envelope(r, True)
        self.assertEqual(e['raw_sha256'], hashlib.sha256(r['body']).hexdigest())
        self.assertEqual(e, envelope(r, True))
        self.assertFalse(e['promotion_authorized'])

    def test_denied(self):
        with self.assertRaises(PermissionError):
            envelope(fixture())

    def test_rate_limit(self):
        self.assertEqual(envelope(fixture(status=429, retry_after=60), True)['state'], 'HOLD_RATE_LIMIT')
        for delay in (-1, 3601, '60', None, True):
            with self.subTest(delay=delay), self.assertRaises(ValueError):
                envelope(fixture(status=429, retry_after=delay), True)

    def test_rejections(self):
        cases = [fixture(uri='http://example.invalid/fixture'), fixture(final_uri='https://other.invalid/'),
                 fixture(method='POST'), fixture(status=302), fixture(status=304), fixture(status=401),
                 fixture(status=403), fixture(status=404), fixture(status=500), fixture(status='200'),
                 fixture(media_type='text/html'), fixture(content_encoding='gzip'), fixture(content_length=0),
                 fixture(body=b''), fixture(body=b' '*65537), fixture(body=b'\xff'),
                 fixture(body=b'{"items":[],"items":[]}'), fixture(body=b'{"items":[NaN]}'), fixture(body=b'{"items":[1e999]}'),
                 fixture(body=b'[]'), fixture(body=b'{"items":1}'),
                 fixture(body=json.dumps({'items': list(range(101))}).encode()),
                 fixture(body=b'{"items":[],"next":"https://other.invalid/"}')]
        for i, r in enumerate(cases):
            with self.subTest(i=i), self.assertRaises(ValueError):
                envelope(r, True)
