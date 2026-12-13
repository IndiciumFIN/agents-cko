"""Offline candidate registry audit. No acquisition, deletion or promotion."""
from collections import Counter, defaultdict
import unicodedata


def norm(value):
    if value is None:
        return None
    return unicodedata.normalize('NFC', str(value)).strip().casefold()


def groups(rows, fields):
    result = defaultdict(list)
    for row in rows:
        result[tuple(norm(row.get(k)) for k in fields)].append(row)
    return [v for v in result.values() if len(v) > 1]


def unique(rows, fields):
    if any(any(not r.get(k) for k in fields) for r in rows):
        raise ValueError('missing key: ' + ','.join(fields))
    if groups(rows, fields):
        raise ValueError('duplicate key: ' + ','.join(fields))


def audit(norms, aliases, sources, links, source_aliases, rights):
    unique(norms, ['normative_ref'])
    unique(sources, ['source_ref'])
    unique(aliases, ['namespace', 'alias'])
    unique(links, ['link_id'])
    unique(source_aliases, ['historical_source_ref'])
    unique(rights, ['rights_id'])
    unique(rights, ['source_ref', 'action', 'purpose'])
    nids = {r['normative_ref'] for r in norms}
    sids = {r['source_ref'] for r in sources}
    for r in norms:
        if (r.get('primary_source_ref') is not None and r['primary_source_ref'] not in sids) or r.get('homologation') != 'HOLD':
            raise ValueError('normative source or authority')
    for r in aliases:
        if r['normative_ref'] not in nids:
            raise ValueError('orphan alias')
    for r in links:
        if r['normative_ref'] not in nids or r['source_ref'] not in sids:
            raise ValueError('orphan link')
    if groups(links, ['normative_ref', 'source_ref', 'role', 'locator']):
        raise ValueError('duplicate source relation')
    for r in source_aliases:
        if r['source_ref'] not in sids:
            raise ValueError('orphan source alias')
    for r in rights:
        if r['source_ref'] not in sids or r['decision'] not in ('HOLD', 'BLOCK'):
            raise ValueError('orphan or unauthorized right')
    if Counter(r['source_ref'] for r in rights) != {s: 6 for s in sids}:
        raise ValueError('rights population')
    by_alias = defaultdict(set)
    for r in aliases:
        by_alias[norm(r['alias'])].add(r['normative_ref'])
    collisions = {k: sorted(v) for k, v in by_alias.items() if len(v) > 1}
    weak = ['authority_ref', 'document_series', 'standard_number', 'part_number', 'edition_label', 'amendment_number', 'amendment_year', 'corrigendum_number', 'project_stage', 'identity_kind']
    strong = ['family_ref', 'identity_kind', 'edition_label', 'amendment_number', 'amendment_year', 'corrigendum_number', 'project_stage']
    def candidates(fields):
        return [sorted(r['normative_ref'] for r in v) for v in groups(norms, fields)]
    return {'norms': len(norms), 'sources': len(sources), 'aliases': len(aliases),
            'links': len(links), 'source_aliases': len(source_aliases), 'rights': len(rights),
            'weak_key_candidates': candidates(weak), 'family_key_candidates': candidates(strong),
            'cross_namespace_alias_conflicts': collisions, 'missing_family': sorted(r['normative_ref'] for r in norms if not r.get('family_ref')),
            'missing_primary_source': sorted(r['normative_ref'] for r in norms if r.get('primary_source_ref') is None),
            'missing_source_url': sorted(r['source_ref'] for r in sources if not r.get('source_url')),
            'missing_source_locator': sorted(r['source_ref'] for r in sources if not (r.get('source_url') or r.get('non_web_locator'))),
            'automatic_merges': 0, 'promotion_authorized': False}
