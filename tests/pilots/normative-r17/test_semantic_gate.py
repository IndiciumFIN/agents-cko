"""Internal relation profile rehearsal, not a native SHACL/ReqIF/OCL validator."""
import unittest


def validate(nodes, edges, predicates, modalities):
    ids = [n['id'] for n in nodes]
    if any(not isinstance(i, str) or not i for i in ids) or len(ids) != len(set(ids)):
        raise ValueError('node identity')
    known = set(ids)
    edge_ids, triples = set(), set()
    for e in edges:
        key = e['id']
        a, p, b, m = (e[k] for k in ('ref_from', 'predicate', 'ref_to', 'modality'))
        if not isinstance(key, str) or not key or key in edge_ids:
            raise ValueError('edge identity')
        edge_ids.add(key)
        if a not in known or b not in known:
            raise ValueError('unresolved endpoint')
        if p not in predicates or p == 'REF_FROM' or m not in modalities:
            raise ValueError('predicate or modality')
        if predicates[p] and predicates[p] != modalities[m]:
            raise ValueError('modality mismatch')
        triple = (a, p, b, m)
        if triple in triples:
            raise ValueError('duplicate relation')
        triples.add(triple)
    return sorted((b, a, key) for key, a, b in ((e['id'], e['ref_from'], e['ref_to']) for e in edges))


class SemanticGateTests(unittest.TestCase):
    def fixture(self):
        return ([{'id':'N1'}, {'id':'N2'}],
                [{'id':'R1','ref_from':'N1','ref_to':'N2','predicate':'MUST_TO','modality':'MUST'}],
                {'MUST_TO':'OBLIGATION','REF_FROM':None,'REF_TO':None},
                {'MUST':'OBLIGATION','SHOULD':'RECOMMENDATION'})

    def test_inverse_projection(self):
        self.assertEqual(validate(*self.fixture()), [('N2','N1','R1')])

    def test_missing_endpoint(self):
        n,e,p,m = self.fixture(); e[0]['ref_to']='missing'
        with self.assertRaisesRegex(ValueError,'unresolved endpoint'): validate(n,e,p,m)

    def test_modality_downgrade(self):
        n,e,p,m = self.fixture(); e[0]['modality']='SHOULD'
        with self.assertRaisesRegex(ValueError,'modality mismatch'): validate(n,e,p,m)

    def test_derived_not_stored(self):
        n,e,p,m = self.fixture(); e[0]['predicate']='REF_FROM'
        with self.assertRaisesRegex(ValueError,'predicate or modality'): validate(n,e,p,m)

    def test_duplicate_node(self):
        n,e,p,m = self.fixture(); n.append(n[0])
        with self.assertRaisesRegex(ValueError,'node identity'): validate(n,e,p,m)

    def test_duplicate_relation(self):
        n,e,p,m = self.fixture(); e.append(dict(e[0],id='R2'))
        with self.assertRaisesRegex(ValueError,'duplicate relation'): validate(n,e,p,m)

    def test_duplicate_edge_id(self):
        n,e,p,m = self.fixture(); e.append(dict(e[0],predicate='REF_TO'))
        with self.assertRaisesRegex(ValueError,'edge identity'): validate(n,e,p,m)

    def test_unknown_vocabulary(self):
        for k in ('predicate','modality'):
            n,e,p,m = self.fixture(); e[0][k]='UNKNOWN'
            with self.subTest(k=k), self.assertRaisesRegex(ValueError,'predicate or modality'): validate(n,e,p,m)
