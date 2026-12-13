"""Full synthetic logical dump/restore in a disposable CI PostgreSQL service only."""
import hashlib
import json
import re
import subprocess
import sys
import uuid
from pathlib import Path
from verify_physical_coverage import MAPPINGS

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))
from reorganization_layout import resolve
ROLES = ("agcko_src_test_a", "agcko_src_test_b", "agcko_src_test_unmapped")
SCHEMAS = ("metadata", "documents", "policy", "requirements", "testing",
           "source_candidate", "source_candidate_private", "rights_candidate",
           "agent_candidate", "identity_candidate", "governance_candidate",
           "risk_candidate", "security_candidate", "release_candidate")
SCHEMA_LIST = ",".join("'" + s + "'" for s in SCHEMAS)
# Catalog signatures deliberately omit OIDs and include security definitions.
CATALOG = """
WITH rel AS (
 SELECT c.oid,n.nspname AS ns,c.relname AS name,c.relrowsecurity,c.relforcerowsecurity,
        c.relacl AS raw_acl,c.relowner AS owner_id,pg_get_userbyid(c.relowner) AS owner
 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
 WHERE c.relkind='r' AND n.nspname IN (%s)
)
SELECT jsonb_build_object(
 'table',r.ns||'.'||r.name,'rls',r.relrowsecurity,'force_rls',r.relforcerowsecurity,
 'acl',COALESCE((SELECT jsonb_agg(jsonb_build_array(pg_get_userbyid(x.grantor),
 CASE WHEN x.grantee=0 THEN 'PUBLIC' ELSE pg_get_userbyid(x.grantee) END,x.privilege_type,x.is_grantable)
 ORDER BY x.grantor,x.grantee,x.privilege_type,x.is_grantable)
 FROM aclexplode(NULLIF(COALESCE(r.raw_acl,acldefault('r',r.owner_id)), '{}'::aclitem[])) x),'[]'::jsonb),'owner',r.owner,
 'columns',COALESCE((SELECT jsonb_agg(jsonb_build_array(a.attname,format_type(a.atttypid,a.atttypmod),
 a.attnotnull,a.attgenerated::text,a.attidentity::text,pg_get_expr(d.adbin,d.adrelid),
 COALESCE((SELECT jsonb_agg(jsonb_build_array(pg_get_userbyid(x.grantor),
 CASE WHEN x.grantee=0 THEN 'PUBLIC' ELSE pg_get_userbyid(x.grantee) END,x.privilege_type,x.is_grantable)
 ORDER BY x.grantor,x.grantee,x.privilege_type,x.is_grantable)
 FROM aclexplode(NULLIF(a.attacl, '{}'::aclitem[])) x),'[]'::jsonb)) ORDER BY a.attnum)
 FROM pg_attribute a LEFT JOIN pg_attrdef d ON d.adrelid=a.attrelid AND d.adnum=a.attnum
 WHERE a.attrelid=r.oid AND a.attnum>0 AND NOT a.attisdropped),'[]'::jsonb),
 'constraints',COALESCE((SELECT jsonb_agg(jsonb_build_array(c.conname,c.contype::text,
 pg_get_constraintdef(c.oid),c.convalidated) ORDER BY c.conname) FROM pg_constraint c WHERE c.conrelid=r.oid),'[]'::jsonb),
 'indexes',COALESCE((SELECT jsonb_agg(pg_get_indexdef(i.indexrelid) ORDER BY pg_get_indexdef(i.indexrelid))
 FROM pg_index i WHERE i.indrelid=r.oid),'[]'::jsonb),
 'triggers',COALESCE((SELECT jsonb_agg(jsonb_build_array(t.tgname,t.tgenabled::text,pg_get_triggerdef(t.oid)) ORDER BY t.tgname)
 FROM pg_trigger t WHERE t.tgrelid=r.oid AND NOT t.tgisinternal),'[]'::jsonb),
 'policies',COALESCE((SELECT jsonb_agg(jsonb_build_array(p.polname,p.polcmd::text,p.polpermissive,
 ARRAY(SELECT CASE WHEN role_id=0 THEN 'PUBLIC' ELSE pg_get_userbyid(role_id) END FROM unnest(p.polroles) role_id ORDER BY 1),
 pg_get_expr(p.polqual,p.polrelid),pg_get_expr(p.polwithcheck,p.polrelid)) ORDER BY p.polname)
 FROM pg_policy p WHERE p.polrelid=r.oid),'[]'::jsonb)
 ) FROM rel r ORDER BY r.ns,r.name;
""" % SCHEMA_LIST
LEGACY_CATALOG = """
WITH rel AS (
 SELECT c.oid,n.nspname AS ns,c.relname AS name,c.relrowsecurity,c.relforcerowsecurity,
        c.relacl::text AS acl,pg_get_userbyid(c.relowner) AS owner
 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
 WHERE c.relkind='r' AND n.nspname IN (%s)
)
SELECT jsonb_build_object(
 'table',r.ns||'.'||r.name,'rls',r.relrowsecurity,'force_rls',r.relforcerowsecurity,
 'acl',r.acl,'owner',r.owner,
 'columns',COALESCE((SELECT jsonb_agg(jsonb_build_array(a.attname,format_type(a.atttypid,a.atttypmod),
 a.attnotnull,a.attgenerated::text,a.attidentity::text,pg_get_expr(d.adbin,d.adrelid),a.attacl::text) ORDER BY a.attnum)
 FROM pg_attribute a LEFT JOIN pg_attrdef d ON d.adrelid=a.attrelid AND d.adnum=a.attnum
 WHERE a.attrelid=r.oid AND a.attnum>0 AND NOT a.attisdropped),'[]'::jsonb),
 'constraints',COALESCE((SELECT jsonb_agg(jsonb_build_array(c.conname,c.contype::text,
 pg_get_constraintdef(c.oid),c.convalidated) ORDER BY c.conname) FROM pg_constraint c WHERE c.conrelid=r.oid),'[]'::jsonb),
 'indexes',COALESCE((SELECT jsonb_agg(pg_get_indexdef(i.indexrelid) ORDER BY pg_get_indexdef(i.indexrelid))
 FROM pg_index i WHERE i.indrelid=r.oid),'[]'::jsonb),
 'triggers',COALESCE((SELECT jsonb_agg(jsonb_build_array(t.tgname,t.tgenabled::text,pg_get_triggerdef(t.oid)) ORDER BY t.tgname)
 FROM pg_trigger t WHERE t.tgrelid=r.oid AND NOT t.tgisinternal),'[]'::jsonb),
 'policies',COALESCE((SELECT jsonb_agg(jsonb_build_array(p.polname,p.polcmd::text,p.polpermissive,
 ARRAY(SELECT CASE WHEN role_id=0 THEN 'PUBLIC' ELSE pg_get_userbyid(role_id) END FROM unnest(p.polroles) role_id ORDER BY 1),
 pg_get_expr(p.polqual,p.polrelid),pg_get_expr(p.polwithcheck,p.polrelid)) ORDER BY p.polname)
 FROM pg_policy p WHERE p.polrelid=r.oid),'[]'::jsonb)
 ) FROM rel r ORDER BY r.ns,r.name;
""" % SCHEMA_LIST

FUNCTIONS = """
SELECT jsonb_build_array(n.nspname,p.proname,pg_get_function_identity_arguments(p.oid),
 pg_get_functiondef(p.oid),COALESCE((SELECT jsonb_agg(jsonb_build_array(pg_get_userbyid(x.grantor),
 CASE WHEN x.grantee=0 THEN 'PUBLIC' ELSE pg_get_userbyid(x.grantee) END,x.privilege_type,x.is_grantable)
 ORDER BY x.grantor,x.grantee,x.privilege_type,x.is_grantable)
 FROM aclexplode(NULLIF(COALESCE(p.proacl,acldefault('f',p.proowner)), '{}'::aclitem[])) x),'[]'::jsonb),pg_get_userbyid(p.proowner))
 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
 WHERE n.nspname IN (%s) AND p.prokind IN ('f','p') ORDER BY 1;
""" % SCHEMA_LIST
NAMESPACES = """
SELECT jsonb_build_array(nspname,COALESCE((SELECT jsonb_agg(jsonb_build_array(pg_get_userbyid(x.grantor),
 CASE WHEN x.grantee=0 THEN 'PUBLIC' ELSE pg_get_userbyid(x.grantee) END,x.privilege_type,x.is_grantable)
 ORDER BY x.grantor,x.grantee,x.privilege_type,x.is_grantable)
 FROM aclexplode(NULLIF(COALESCE(nspacl,acldefault('n',nspowner)), '{}'::aclitem[])) x),'[]'::jsonb),pg_get_userbyid(nspowner))
 FROM pg_namespace WHERE nspname IN (%s) ORDER BY nspname;
""" % SCHEMA_LIST


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fixture_for_restore(sql):
    """Only replace the unique final transaction boundary in this disposable copy."""
    marker = "\nROLLBACK;\nDO $test$\nBEGIN\n    IF EXISTS(SELECT FROM documents.artifacts"
    require(sql.count(marker) == 1 and sql.count("\nROLLBACK;") == 1, "fixture boundary drift")
    require(sql.count("\nBEGIN;\n") == 1, "fixture transaction drift")
    return sql.split(marker)[0] + "\nCOMMIT;\n"


def identifier(name):
    require(re.fullmatch(r"[a-z_][a-z_0-9]*", name) is not None, "invalid identifier")
    return '"' + name + '"'


def qualified(name):
    parts = name.split(".")
    require(len(parts) == 2 and parts[0] in SCHEMAS, "invalid relation scope")
    return ".".join(identifier(p) for p in parts)


def differences(before, after, path="snapshot", limit=24):
    """Bounded, precise diagnostics; no source row content is stored in snapshots."""
    if before == after:
        return []
    if type(before) is not type(after):
        return [{"path":path, "before":repr(before)[:300], "after":repr(after)[:300]}]
    if isinstance(before, dict):
        out = []
        for key in sorted(before.keys() | after.keys()):
            if key not in before or key not in after:
                out.append({"path":path+"."+key,"before_present":key in before,"after_present":key in after})
            else:
                out.extend(differences(before[key], after[key], path+"."+key, limit-len(out)))
            if len(out) >= limit:
                break
        return out[:limit]
    if isinstance(before, list):
        out = []
        if len(before) != len(after):
            out.append({"path":path+".length","before":len(before),"after":len(after)})
        for index, (left, right) in enumerate(zip(before, after)):
            out.extend(differences(left, right, path+"["+str(index)+"]", limit-len(out)))
            if len(out) >= limit:
                break
        return out[:limit]
    return [{"path":path,"before":repr(before)[:300],"after":repr(after)[:300]}][:limit]


def compare(before, after):
    require(before.keys() == after.keys(), "snapshot population drift")
    # Catalog order is irrelevant, but object identity and every captured definition matter.
    for section in before:
        left, right = before[section], after[section]
        if section == "catalog":
            require(len({r["table"] for r in left}) == len(left)
                    and len({r["table"] for r in right}) == len(right), "duplicate catalog relation")
            left = {r["table"]:r for r in left}
            right = {r["table"]:r for r in right}
        if left != right:
            delta = differences(left, right, section)
            print("RESTORE_DIFFERENCE "+json.dumps(delta,ensure_ascii=True), flush=True)
            raise ValueError("restoration mismatch: " + section)


def legacy_catalog_diagnosis(before, after):
    """Reproduce rc.98 comparison; distinguish ACL serialization from other drift."""
    def indexed(rows):
        result = {row["table"]: row for row in rows}
        require(len(result) == len(rows), "duplicate legacy catalog relation")
        return result

    left, right = indexed(before), indexed(after)
    require(left.keys() == right.keys(), "legacy catalog population drift")
    changes = []
    for name in sorted(left):
        a, b = left[name], right[name]
        if a["acl"] != b["acl"]:
            changes.append({"table":name,"field":"acl","before":a["acl"],"after":b["acl"]})
        require(len(a["columns"]) == len(b["columns"]), "legacy column population drift")
        for col_a, col_b in zip(a["columns"], b["columns"]):
            require(col_a[:-1] == col_b[:-1], "legacy non-ACL column drift: " + name)
            if col_a[-1] != col_b[-1]:
                changes.append({"table":name,"field":"column_acl:"+col_a[0],
                                "before":col_a[-1],"after":col_b[-1]})
        require({k:v for k,v in a.items() if k not in ("acl","columns")} ==
                {k:v for k,v in b.items() if k not in ("acl","columns")},
                "legacy non-ACL catalog drift: " + name)
    return {"legacy_equal":before == after,"acl_serialization_differences":changes,
            "affected_tables":len({c["table"] for c in changes}),
            "other_catalog_differences":0,
            "reproduced":bool(changes) and before != after,
            "interpretation":"ACL_REPRESENTATION_ONLY" if changes else "NOT_REPRODUCED"}


def rehearse(container, output):
    require(re.fullmatch(r"[a-f0-9]{12,64}", container) is not None, "CI service ID required")
    require(not output.exists(), "report already exists")
    suffix = uuid.uuid4().hex
    source = "agcko_restore_src_" + suffix
    target = "agcko_restore_dst_" + suffix
    role_list = ",".join("'" + role + "'" for role in ROLES)

    def cmd(args, data=None):
        try:
            return subprocess.run(["docker", "exec", "-i", container, *args], input=data,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  check=True, timeout=180).stdout
        except subprocess.CalledProcessError as error:
            # This command is limited to the synthetic disposable CI service.
            print("RESTORE_COMMAND_FAILURE", args[0], error.returncode,
                  (error.stderr or b"").decode("utf-8", errors="replace")[-4000:],
                  file=sys.stderr, flush=True)
            raise

    def query(db, sql):
        return cmd(["psql", "-XqAt", "-U", "postgres", "-d", db,
                    "-v", "ON_ERROR_STOP=1"], sql.encode()).decode().strip()

    def rows(db, sql):
        return [json.loads(line) for line in query(db, sql).splitlines()]

    def snapshot(db):
        catalog = rows(db, CATALOG)
        names = {t["table"] for t in catalog}
        require(set(MAPPINGS.values()) <= names and len(names) == len(catalog), "fixture coverage")
        require(len(names) >= 83, "native population")
        data = {}
        for t in catalog:
            table = t["table"]
            # JSONB canonicalization and Python byte sorting preserve duplicate rows.
            # No raw records are included in the retained evidence.
            records = query(db, "SELECT to_jsonb(t)::text FROM " + qualified(table) + " t;").splitlines()
            digest = hashlib.sha256(("\n".join(sorted(records)) + "\n").encode()).hexdigest()
            data[table] = {"rows":len(records), "sha256":digest}
        return {"catalog":catalog, "data":data, "functions":rows(db, FUNCTIONS),
                "schemas":rows(db, NAMESPACES)}

    def read_boundary(db):
        result = {}
        for role in ROLES:
            visible = {}
            for table in sorted(MAPPINGS.values()):
                visible[table] = int(query(db, "SET SESSION AUTHORIZATION " + identifier(role) +
                                           "; SELECT count(*) FROM " + qualified(table) + ";"))
            result[role] = visible
        require(all(n == 0 for n in result[ROLES[2]].values()), "unmapped role exposure")
        require(sum(result[ROLES[0]].values()) > 0, "mapped role has no test data")
        return result

    def identity_projection(db):
        from identity_migration_candidates import derive_contracts,observe_rows
        from prepare_model_migration_review import derive
        result=[]
        for contract in derive_contracts(derive())["records"]:
            columns=list(dict.fromkeys(contract["target_key"]+contract["discriminators"]))
            # Project only fixed catalog identifiers. Cast to text for deterministic JSON comparison.
            selection=", ".join(identifier(k)+"::text AS "+identifier(k) for k in columns)
            values=rows(db,"SELECT to_jsonb(p)::text FROM (SELECT "+selection+
                        " FROM "+qualified(contract["fixture"])+") p;")
            result.append(observe_rows(contract,values))
        return result

    def verify_primary_db():
        require(query("agcko_test", "SELECT count(*) FROM pg_namespace WHERE nspname LIKE '%_candidate%'") == "0",
                "primary CI database contains candidate schema")

    verify_primary_db()
    require(query("postgres", "SELECT count(*) FROM pg_roles WHERE rolname IN (" + role_list + ")") == "0",
            "fixture roles already exist")
    made = []
    report = None
    try:
        for name in (source, target):
            cmd(["createdb", "-U", "postgres", "--template=template0", name])
            made.append(name)
        query(source, resolve(ROOT, "canonical/AGCKO-DAT-005_DDL_INICIAL.sql").read_text(encoding="utf-8-sig"))
        fixture = (ROOT / "tests/physical/source_identity_candidate.sql").read_text(encoding="utf-8-sig")
        query(source, fixture_for_restore(fixture))
        before = snapshot(source)
        legacy_before = rows(source, LEGACY_CATALOG)
        boundaries_before = read_boundary(source)
        identity_before = identity_projection(source)
        archive = cmd(["pg_dump", "-U", "postgres", "-Fc", source])
        require(bool(archive), "empty dump")
        cmd(["pg_restore", "-U", "postgres", "--exit-on-error", "--single-transaction", "-d", target], archive)
        after = snapshot(target)
        compare(before, after)
        legacy = legacy_catalog_diagnosis(legacy_before, rows(target, LEGACY_CATALOG))
        print("LEGACY_CATALOG_DIAGNOSIS "+json.dumps(legacy,ensure_ascii=True), flush=True)
        compare(boundaries_before, read_boundary(target))
        compare({'identity_projection':identity_before},{'identity_projection':identity_projection(target)})
        compare(before, snapshot(source))
        catalog = before["catalog"]
        report = {"scope":"SYNTHETIC_DISPOSABLE_LOGICAL_RESTORE",
                  "tables":len(catalog), "mapped_entities":len(MAPPINGS),
                  "rows":sum(d["rows"] for d in before["data"].values()),
                  "foreign_keys":sum(c[1]=="f" for t in catalog for c in t["constraints"]),
                  "user_triggers":sum(len(t["triggers"]) for t in catalog),
                  "policies":sum(len(t["policies"]) for t in catalog),
                  "forced_rls_tables":sum(t["force_rls"] for t in catalog),
                  "functions":len(before["functions"]), "schemas":len(before["schemas"]),
                  "role_table_read_checks":len(ROLES)*len(MAPPINGS),
                  "archive_sha256":hashlib.sha256(archive).hexdigest(),
                  "table_data":before["data"], "catalog_match":True,
                  "identity_projection":identity_before,"identity_projection_restored":True,
                  "legacy_catalog_diagnosis":legacy,
                  "source_preserved":True,"production_authorized":False,
                  "formal_approval":False,"operational_restore":"HOLD",
                  "global_roles_restored_from_archive":False,
                  "archive_retained":False}
    finally:
        for name in reversed(made):
            cmd(["dropdb", "-U", "postgres", "--if-exists", "--force", name])
        # Roles were absent on entry and created only by the isolated synthetic fixture.
        if made:
            query("postgres", "DROP ROLE IF EXISTS " + ",".join(identifier(r) for r in ROLES) + ";")
        require(query("postgres", "SELECT count(*) FROM pg_database WHERE datname IN ('" + source + "','" + target + "')") == "0",
                "temporary databases survived")
        require(query("postgres", "SELECT count(*) FROM pg_roles WHERE rolname IN (" + role_list + ")") == "0",
                "fixture roles survived")
        verify_primary_db()
    require(report is not None, "no restore evidence")
    report["cleanup_verified"] = True
    from physical_ci_evidence import stamp
    report.update(stamp())
    with output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    print("PASS: synthetic dump/restore", {k:v for k,v in report.items() if k!="table_data"})


if __name__ == "__main__":
    rehearse(sys.argv[1], Path(sys.argv[2]))
