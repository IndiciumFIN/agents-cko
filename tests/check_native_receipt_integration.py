"""Disposable PostgreSQL + SQLite + OPA integration; no production mapping."""
import copy
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import time
import uuid
from candidate_agent_journal import initialize, snapshot, digest
from check_journal_opa_integration import ROOT, fixture, policy_input, evaluate, require, verify_authentication_boundary
from logical_restore_rehearsal import fixture_for_restore
from reorganization_layout import resolve

PG = "postgres:17@sha256:97fb53376be3e4fb1a8a61421daa69dcc3bf2fa39bda3259f5245f9a455af1a9"
NAMESPACE = uuid.UUID("9e284caa-051d-4935-b71d-36266e97beed")


def literal(value):
    # Only fixed, bounded synthetic identifier/digest values enter SQL.
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9._-]{1,128}", value),
            "invalid fixture literal")
    return "'" + value + "'"


def identity(kind, *parts):
    return str(uuid.uuid5(NAMESPACE, json.dumps([kind, *parts], separators=(",", ":"))))


def receipt_ddl(source):
    start = " CREATE TABLE agent_candidate.agcko_receipt_request ("
    stop = " INSERT INTO agent_candidate.agent_versions VALUES(a,av,'receipt-fixture'"
    require(source.count(start) == source.count(stop) == 1, "receipt fixture boundary drift")
    body = source.split(start, 1)[1].split(stop, 1)[0]
    ddl = start + body
    require(ddl.count("CREATE TABLE ") == 2 and ddl.count("CREATE TRIGGER ") == 2
            and "REFERENCES agent_candidate.action_requests" in ddl
            and "REFERENCES agent_candidate.agcko_receipt_request" in ddl, "receipt fixture scope drift")
    return ddl


def sql_for_receipt(value):
    r = value["receipt"]
    tenant = identity("tenant", r["tenant_id"])
    request = identity("request", r["tenant_id"], r["request_id"])
    agent = identity("agent", r["tenant_id"], r["agent_id"], r["agent_version"])
    vals = lambda *items: "(" + ",".join(literal(x) for x in items) + ")"
    return (
        "INSERT INTO agent_candidate.agent_versions VALUES" +
        vals(tenant, agent, r["agent_id"], r["agent_version"], "a"*64) + ";\n" +
        "INSERT INTO agent_candidate.action_requests"
        "(tenant_id,request_id,agent_version_id,action_digest,resource_ref,operation,requested_at) VALUES"
        "(" + ",".join(literal(x) for x in (tenant,request,agent,r["action_digest"],r["resource_id"],r["operation"]))
        + ",statement_timestamp());\n" +
        "INSERT INTO agent_candidate.agcko_receipt_request VALUES" +
        vals(tenant,request,r["request_sha256"],agent,r["resource_id"],r["action_digest"],r["operation"]) + ";\n" +
        "INSERT INTO agent_candidate.agcko_receipt_context VALUES" +
        vals(tenant,request,r["request_sha256"],r["context_sha256"]) + ";\n"
    )


def read_sql(value):
    r = value["receipt"]
    tenant = identity("tenant", r["tenant_id"])
    request = identity("request", r["tenant_id"], r["request_id"])
    return """SELECT jsonb_build_object('request_sha256',c.request_sha256,'context_sha256',c.context_sha256,
      'agent_id',a.agent_id,'agent_version',a.version_ref,'resource_id',q.resource_ref,
      'action_digest',q.action_digest,'operation',q.operation)::text
      FROM agent_candidate.agcko_receipt_context c
      JOIN agent_candidate.agcko_receipt_request q USING(tenant_id,request_id,request_sha256)
      JOIN agent_candidate.agent_versions a USING(tenant_id,agent_version_id)
      WHERE c.tenant_id=""" + literal(tenant) + " AND c.request_id=" + literal(request) + ";\n"


def run():
    name = "agcko-native-receipt-" + uuid.uuid4().hex
    started = False
    conn = sqlite3.connect(":memory:")
    try:
        initialize(conn)
        authentication_verified=verify_authentication_boundary(conn,fixture())
        values = [policy_input(conn, fixture()), policy_input(conn, fixture("draft","fixture-b"))]
        before = snapshot(conn)
        subprocess.run(["docker","run","-d","--name",name,"--network","none",
                        "-e","POSTGRES_PASSWORD=synthetic-ci-only","-e","POSTGRES_DB=agcko_test",PG],
                       check=True, capture_output=True, timeout=180)
        started = True
        for _ in range(40):
            probe = subprocess.run(["docker","exec",name,"pg_isready","-U","postgres","-d","agcko_test"],
                                   capture_output=True,timeout=10)
            if probe.returncode == 0:
                # pg_isready via TCP avoids the temporary init server.
                probe = subprocess.run(["docker","exec",name,"pg_isready","-h","127.0.0.1","-U","postgres",
                                        "-d","agcko_test"],capture_output=True,timeout=10)
                if probe.returncode == 0:
                    break
            time.sleep(1)
        else:
            raise ValueError("disposable PostgreSQL not ready")

        def query(sql):
            out = subprocess.run(["docker","exec","-i",name,"psql","-XqAt","-U","postgres",
                                  "-d","agcko_test","-v","ON_ERROR_STOP=1"],input=sql,text=True,
                                 capture_output=True,timeout=180)
            if out.returncode:
                raise ValueError("synthetic PostgreSQL failure: "+out.stderr[-1800:])
            return out.stdout.strip()

        query(resolve(ROOT, "canonical/AGCKO-DAT-005_DDL_INICIAL.sql").read_text(encoding="utf-8-sig"))
        source = (ROOT/"tests/physical/source_identity_candidate.sql").read_text(encoding="utf-8-sig")
        query(fixture_for_restore(source))
        # All receipt insertions and reads use the exact already-tested relational DDL.
        sql = "BEGIN;\n" + receipt_ddl(source) + "\n" + "".join(sql_for_receipt(v) for v in values)
        sql += "".join(read_sql(v) for v in values)
        sql += "SELECT count(*) FROM agent_candidate.agcko_receipt_context;\nROLLBACK;\n"
        rows = query(sql).splitlines()
        require(len(rows) == 3 and rows[-1] == "2","receipt population mismatch")
        results = []
        for v, raw in zip(values, rows[:2]):
            row = json.loads(raw)
            r = v["receipt"]
            require(set(row) == {"request_sha256","context_sha256","agent_id","agent_version",
                                 "resource_id","action_digest","operation"}, "unexpected PostgreSQL receipt shape")
            require(all(r[k] == val for k,val in row.items()),"cross-engine receipt mismatch")
            r.update(row)
            actual = evaluate(v)
            require(actual=="HOLD","native policy did not preserve HOLD")
            results.append({"id":v["receipt"]["operation"],"expected":"HOLD","observed":actual,
                            "input_sha256":digest(v),"relational_sha256":digest(row)})
        # The context digest remains independently derived from SQLite fixture input.
        bad = copy.deepcopy(values[0])
        bad["receipt"]["context_sha256"] = values[1]["receipt"]["context_sha256"]
        actual = evaluate(bad)
        require(actual=="DENY","foreign context digest accepted")
        results.append({"id":"foreign_context","expected":"DENY","observed":actual,"input_sha256":digest(bad)})
        bad = copy.deepcopy(values[0])
        bad["receipt"]["operation"] = values[1]["receipt"]["operation"]
        actual = evaluate(bad)
        require(actual=="DENY","foreign operation accepted")
        results.append({"id":"foreign_operation","expected":"DENY","observed":actual,"input_sha256":digest(bad)})
        require(query("SELECT to_regclass('agent_candidate.agcko_receipt_context') IS NULL AND "
                      "to_regclass('agent_candidate.agcko_receipt_request') IS NULL;")=="t","rollback incomplete")
        require(snapshot(conn,before["logical_sha256"])["status"]=="PASS_SCOPE","SQLite snapshot drift")
        print("PostgreSQL-SQLite-OPA integration: 2 HOLD, 2 DENY; exact persisted receipt reconciliation; rollback PASS; no dispatch")
        return {"cases":results,"snapshot_sha256":before["logical_sha256"],
                "observations":before["observations"],"receipts":before["receipts"],
                "rollback_verified":True,"snapshot_verified":True,"relational_match":True,
                "authentication_verified":authentication_verified,"rule_bound_receipt_verified":True}
    finally:
        conn.close()
        if started:
            subprocess.run(["docker","rm","-f","-v",name],check=True,capture_output=True,timeout=60)


if __name__ == "__main__":
    run()
