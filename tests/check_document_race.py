"""Exercise two overlapping transactions in the disposable PostgreSQL container."""
import re
import subprocess
import sys
import time
import uuid


def artifact_key(nonce):
    # DAT-005 fixes the numeric suffix at three digits. Put the nonce in
    # the optional alphabetic-leading component to isolate overlapping runs.
    return "AGCKO-TST-R" + nonce.upper() + "-970"


def race(container):
    if not re.fullmatch(r"(?:[a-f0-9]{12,64}|agcko-(?:macrolot|remediation)-[a-f0-9]{32})", container):
        raise ValueError("expected disposable container id or fixture name")
    command = ["docker", "exec", "-i", container, "psql", "-XqAt", "-U", "postgres",
               "-d", "agcko_test", "-v", "ON_ERROR_STOP=1"]

    def query(sql):
        return subprocess.run(command, input=sql, text=True, stdout=subprocess.PIPE,
                              check=True, timeout=15).stdout.strip()

    # No real connection options or committed fixtures. The first session owns
    # the key until the second has actually encountered the uncommitted write.
    nonce = uuid.uuid4().hex
    label = "fixture_" + nonce
    key = artifact_key(nonce)
    insert = ("INSERT INTO documents.artifacts(artifact_id,title,artifact_type,canonical_name) "
              f"VALUES ('{key}','concurrency','TST','{label}');")
    count = f"SELECT count(*) FROM documents.artifacts WHERE artifact_id='{key}';"
    with subprocess.Popen(command, stdin=subprocess.PIPE, text=True) as first:
        try:
            first.stdin.write("BEGIN; SET LOCAL idle_in_transaction_session_timeout='45s';\n"
                              + insert + f"\nSET LOCAL application_name='{label}';\n")
            first.stdin.flush()
            deadline = time.monotonic() + 15
            while query(f"SELECT state FROM pg_stat_activity WHERE application_name='{label}';") != "idle in transaction":
                if first.poll() is not None or time.monotonic() >= deadline:
                    raise RuntimeError("first session did not hold the fixture")
                time.sleep(0.1)
            if query(count) != "0":
                raise RuntimeError("dirty read")
            print("PASS T73 uncommitted document invisible to second session", flush=True)
            query("BEGIN; SET LOCAL lock_timeout='750ms'; SET LOCAL statement_timeout='6s';"
                  "DO $race$ BEGIN " + insert +
                  " RAISE EXCEPTION 'unexpected competing write';"
                  " EXCEPTION WHEN lock_not_available THEN NULL; END $race$; ROLLBACK;")
            print("PASS T74 competing insert blocked by uncommitted unique key", flush=True)
            first.communicate("ROLLBACK;\n", timeout=10)
            if first.returncode != 0:
                raise RuntimeError("writer rollback failed")
        finally:
            if first.poll() is None:
                first.kill()
                first.wait(timeout=10)
    if query("BEGIN;" + insert + count + "ROLLBACK;" + count) != "1\n0":
        raise RuntimeError("key reuse or fixture cleanup failed")
    print("PASS T75 key reusable after rollback and no residual row")


if __name__ == "__main__":
    race(sys.argv[1])
