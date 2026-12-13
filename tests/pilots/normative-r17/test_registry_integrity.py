"""Synthetic registry fixtures; no third-party normative content."""
import copy
import unittest
from registry_integrity import audit


def fixture():
    norms = [dict(normative_ref='N1', family_ref='F1', authority_ref='A', identity_kind='EDITION_UNRESOLVED', primary_source_ref='S1', homologation='HOLD'),
             dict(normative_ref='N2', family_ref='F2', authority_ref='A', identity_kind='EDITION_UNRESOLVED', primary_source_ref=None, homologation='HOLD')]
    aliases = [dict(namespace='LOCAL', alias='Alias', normative_ref='N1')]
    sources = [dict(source_ref='S1', non_web_locator='local synthetic fixture')]
    links = [dict(link_id='L1', normative_ref='N1', source_ref='S1', role='PRIMARY')]
    source_aliases = [dict(historical_source_ref='OLD', source_ref='S1')]
    rights = [dict(rights_id=f'R{i}', source_ref='S1', action=f'A{i}', purpose='P', decision='HOLD') for i in range(6)]
    return [norms, aliases, sources, links, source_aliases, rights]


class RegistryTests(unittest.TestCase):
    def test_baseline(self):
        report = audit(*fixture())
        self.assertEqual(report['weak_key_candidates'], [['N1', 'N2']])
        self.assertEqual(report['family_key_candidates'], [])
        self.assertEqual(report['missing_primary_source'], ['N2'])
        self.assertEqual(report['missing_source_locator'], [])
        self.assertEqual(report['automatic_merges'], 0)
        self.assertFalse(report['promotion_authorized'])

    def test_rejections(self):
        cases = [(0, lambda a: a.append(copy.deepcopy(a[0]))),
                 (1, lambda a: a.append(dict(a[0], alias=' alias '))),
                 (3, lambda a: a.append(dict(a[0], link_id='L2'))),
                 (3, lambda a: a[0].update(source_ref='MISSING')),
                 (5, lambda a: a[0].update(decision='ALLOW')),
                 (5, lambda a: a.pop()),
                 (0, lambda a: a[0].update(homologation='PASS'))]
        for i, mutate in cases:
            data = fixture()
            mutate(data[i])
            with self.subTest(table=i), self.assertRaises(ValueError):
                audit(*data)

    def test_ambiguous_alias(self):
        data = fixture()
        data[1].append(dict(namespace='OTHER', alias='ALIAS', normative_ref='N2'))
        self.assertEqual(audit(*data)['cross_namespace_alias_conflicts'], {'alias': ['N1', 'N2']})

    def test_family_collision_no_merge(self):
        data = fixture()
        data[0][1]['family_ref'] = 'F1'
        result = audit(*data)
        self.assertEqual(result['family_key_candidates'], [['N1', 'N2']])
        self.assertEqual(result['automatic_merges'], 0)


if __name__ == '__main__':
    unittest.main()
