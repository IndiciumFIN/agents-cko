"""Offline pilot for the pinned private recovery bundle; emit aggregates only."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from convert_xlsx import convert, records
from registry_integrity import audit

PREFIX = 'agents-cko-normative/'
ACTIONS = {'AUTOMATED_PARSE', 'CAPTURE_METADATA', 'DERIVE', 'DOWNLOAD_RAW', 'REDISTRIBUTE', 'TDM_AI'}


def require(condition, code):
    if not condition:
        raise ValueError(code)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def audit_bundle(path, expected_sha):
    path = Path(path)
    require(path.is_file() and path.stat().st_size <= 64*1024*1024, 'BUNDLE_SIZE')
    raw = path.read_bytes()
    require(re.fullmatch(r'[a-f0-9]{64}', expected_sha) and sha(raw) == expected_sha, 'BUNDLE_HASH')
    from io import BytesIO
    with ZipFile(BytesIO(raw)) as archive, TemporaryDirectory() as temporary:
        infos = archive.infolist()
        names = [x.filename for x in infos]
        require(len(names) == len(set(names)) and len(names) <= 1000 and
                sum(x.file_size for x in infos) <= 256*1024*1024, 'BUNDLE_LIMITS')
        require(all(n.startswith(PREFIX) and '..' not in PurePosixPath(n).parts and '\\' not in n for n in names), 'BUNDLE_PATH')

        def read(name):
            return archive.read(PREFIX+name)

        def load(name):
            return json.loads(read(name))

        manifest = load('registry/manifest.json')
        require(manifest['baseline'] == 'R11+R12' and manifest['homologation'] == 'HOLD', 'BASELINE_AUTHORITY')
        require(len(manifest['workbooks']) == 2, 'WORKBOOKS')
        tables, valid, cells = {}, {}, 0
        for rev, workbook in zip(('R11', 'R12'), manifest['workbooks']):
            name = workbook['workbook']
            require(PurePosixPath(name).name == name and name.endswith('.xlsx'), 'WORKBOOK_PATH')
            data = read(f'archive/{rev}/{name}')
            require(sha(data) == workbook['sha256'], 'WORKBOOK_HASH')
            work = Path(temporary)/rev
            work.mkdir()
            source = work/name
            source.write_bytes(data)
            rebuilt = convert(source, work/'projection')
            require(rebuilt == workbook, 'WORKBOOK_ROUNDTRIP')
            for sheet in workbook['sheets']:
                filename = sheet['json']
                require(PurePosixPath(filename).name == filename, 'PROJECTION_PATH')
                snapshot = f'registry/snapshots/{rev}/{filename}'
                table = f'registry/tables/{rev}/{filename}'
                blob = read(snapshot)
                require(sha(blob) == sheet['sha256'] and blob == (work/'projection'/filename).read_bytes(), 'PROJECTION_HASH')
                document = json.loads(blob)
                derived = load(table)
                rows = records(document)
                require(derived['source'] == snapshot and derived['sheet'] == sheet['sheet'] and derived['records'] == rows, 'TABLE_ROUNDTRIP')
                require(derived['status'] == 'SOURCE_PROJECTION_NOT_HOMOLOGATED', 'TABLE_AUTHORITY')
                key = (rev, sheet['sheet'])
                require(key not in tables, 'DUPLICATE_SHEET')
                tables[key] = rows
                for row in rows:
                    row_key = (*key, row['_row'])
                    require(row_key not in valid, 'DUPLICATE_ROW')
                    valid[row_key] = table
                cells += sum(len(row['cells']) for row in document['rows'])
        require(len(tables) == 48, 'SHEET_COUNT')
        def get(sheet):
            return tables['R11', sheet]
        norms, aliases, sources, links, source_aliases, rights = [get(s) for s in ('01_Normativos','03_Aliases','04_Fontes','05_Norma_Fonte','06_Alias_Fontes','10_Direitos')]
        report = audit(norms, aliases, sources, links, source_aliases, rights)
        nids = {r['normative_ref'] for r in norms}
        sids = {r['source_ref'] for r in sources}
        require(all({r['action'] for r in rights if r['source_ref'] == s} == ACTIONS for s in sids), 'RIGHTS_ACTIONS')
        require(Counter(r['normative_ref'] for r in get('25_Camadas')) == {n:21 for n in nids}, 'LAYERS')
        ix = load('registry/normative_index.json')
        require(ix['status'] == 'DERIVED_INDEX_NOT_CONFORMITY' and not ix['unresolved'], 'INDEX_AUTHORITY')
        require(len(ix['normatives']) == len(nids) and {r['normative_ref'] for r in ix['normatives']} == nids, 'INDEX_IDENTITIES')
        linked = set()
        link_count = 0
        for n in ix['normatives']:
            seen = set()
            for edge in n['records']:
                key = (edge['revision'], edge['sheet'], edge['row'])
                require(key in valid and valid[key] == edge['table'] and key not in seen, 'INDEX_EDGE')
                require(bool(edge['roles']) and set(edge['roles']) <= {'DIRECT','VIA_SOURCE','CONTEXTUAL_DEFINITION'}, 'INDEX_ROLE')
                seen.add(key)
            require(n['count'] == len(seen), 'INDEX_COUNT')
            linked.update(seen)
            link_count += len(seen)
        unlinked = {(e['revision'],e['sheet'],e['row']) for e in ix['unlinked_rows']}
        require(len(unlinked) == len(ix['unlinked_rows']) and not linked & unlinked and linked | unlinked == set(valid), 'INDEX_PARTITION')
        require(link_count == manifest['index_links'] and len(unlinked) == manifest['unlinked_rows'], 'INDEX_TOTALS')
        require(all(report[k] == manifest[m] for k,m in [('norms','normatives'),('sources','sources'),('links','links'),('rights','rights')]), 'MANIFEST_TOTALS')
        return {'scope':'OFFLINE_STRUCTURAL_REPLAY_NOT_HOMOLOGATION','bundle_sha256':expected_sha,
                'sheets':len(tables),'explicit_cells':cells,'table_rows':len(valid),
                'normatives':len(nids),'sources':len(sids),'aliases':len(aliases),'source_links':len(links),
                'source_aliases':len(source_aliases),'rights':dict(Counter(r['decision'] for r in rights)),
                'index_links':link_count,'unlinked_rows':len(unlinked),'automatic_merges':0,
                'formal_approval':False,'production_authorized':False,'promotion_authorized':False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle', type=Path)
    parser.add_argument('--sha256', required=True, help='Expected SHA-256 from independent custody record')
    args = parser.parse_args()
    try:
        result = audit_bundle(args.bundle, args.sha256)
    except Exception:
        # Never print private rows, filenames or parser exceptions.
        raise SystemExit('HOLD: offline recovery validation failed') from None
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
