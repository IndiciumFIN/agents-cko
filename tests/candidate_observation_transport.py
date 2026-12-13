"""Bounded JSON/WSGI observation adapter; no listener, production credentials or dispatch."""
import json
import re
from candidate_agent_journal import observation
from candidate_authenticated_gateway import verify, key_window, submit_rule_bound
from policy_bound_evidence import rule_contracts

MAX_BODY=16384
PATH="/v1/observations"
STATUS={200:"200 OK",400:"400 Bad Request",401:"401 Unauthorized",
        404:"404 Not Found",405:"405 Method Not Allowed",409:"409 Conflict",
        413:"413 Payload Too Large",415:"415 Unsupported Media Type",
        422:"422 Unprocessable Entity",503:"503 Service Unavailable"}


def unique_object(pairs):
    result={}
    for key,value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key]=value
    return result


def reject_constant(_):
    raise ValueError("non-finite JSON value")


def handle(conn, body, content_type, keyring, now, resolve):
    """Resolve trusted context only after authenticating the exact rule envelope.

    Resolve is a server-owned dependency: request payloads cannot set catalog,
    trusted context, delegation, clock or key material. This adapter returns
    observations only. Connection ownership remains with the caller.
    """
    if content_type!="application/json":
        return 415,observation("HOLD_MEDIA_TYPE")
    if not isinstance(body,bytes):
        return 400,observation("HOLD_TRANSPORT")
    if len(body)>MAX_BODY:
        return 413,observation("HOLD_TRANSPORT")
    try:
        envelope=json.loads(body.decode("utf-8"),object_pairs_hook=unique_object,
                            parse_constant=reject_constant)
    except (UnicodeError,ValueError,RecursionError):
        return 400,observation("HOLD_TRANSPORT")
    if not verify(envelope,keyring,now) or not key_window(envelope,keyring,now):
        return 401,observation("HOLD_AUTHENTICATION")
    request=envelope["request"]
    try:
        if request["policy_ref"] not in rule_contracts():
            return 422,observation("HOLD_EVIDENCE")
        resolved=resolve(dict(request))
        if not isinstance(resolved,tuple) or len(resolved)!=4:
            return 422,observation("HOLD_EVIDENCE")
        trusted,instance,catalog,child=resolved
        result=submit_rule_bound(conn,envelope,keyring,now,trusted,instance,catalog,child)
    except Exception:
        # Dependency failures cannot expose raw request, secrets, or error details.
        return 503,observation("HOLD_DEPENDENCY")
    if result.get("authorization") is not False or result.get("dispatch") is not False:
        return 503,observation("HOLD_DEPENDENCY")
    outcome=result["outcome"]
    if outcome=="RECORDED_HOLD":
        return 200,result
    if outcome=="HOLD_AUTHENTICATION":
        return 401,result
    if outcome in ("HOLD_REPLAY","HOLD_REPLAY_CONFLICT"):
        return 409,result
    return 422,result


def make_app(connection_factory,keyring_provider,clock,resolve):
    """Inject trusted dependencies; never bind a socket or provision a service."""
    def app(environ,start_response):
        path=environ.get("PATH_INFO")
        method=environ.get("REQUEST_METHOD")
        length=environ.get("CONTENT_LENGTH","")
        if path!=PATH or environ.get("QUERY_STRING",""):
            status,result=404,observation("HOLD_TRANSPORT")
        elif method!="POST":
            status,result=405,observation("HOLD_TRANSPORT")
        elif not isinstance(length,str) or re.fullmatch(r"[0-9]{1,6}",length) is None:
            status,result=400,observation("HOLD_TRANSPORT")
        elif int(length)>MAX_BODY:
            status,result=413,observation("HOLD_TRANSPORT")
        elif environ.get("CONTENT_TYPE")!="application/json":
            status,result=415,observation("HOLD_MEDIA_TYPE")
        else:
            conn=None
            try:
                raw=environ["wsgi.input"].read(int(length))
                if not isinstance(raw,bytes) or len(raw)!=int(length):
                    status,result=400,observation("HOLD_TRANSPORT")
                else:
                    conn=connection_factory()
                    status,result=handle(conn,raw,environ["CONTENT_TYPE"],
                                         keyring_provider(),clock(),resolve)
            except Exception:
                status,result=503,observation("HOLD_DEPENDENCY")
            finally:
                if conn is not None:
                    conn.close()
        payload=json.dumps(result,sort_keys=True,separators=(",",":")).encode("utf-8")
        headers=[("Content-Type","application/json"),("Content-Length",str(len(payload))),
                 ("Cache-Control","no-store"),("X-Content-Type-Options","nosniff")]
        if status==405:
            headers.append(("Allow","POST"))
        start_response(STATUS[status],headers)
        return [payload]
    return app
