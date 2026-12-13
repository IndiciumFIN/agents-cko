"""Isolated authenticated envelope candidate; no transport, dispatch or production keys."""
import hashlib
import hmac
import json
from candidate_agent_journal import REQUEST_KEYS, observation, process, valid_digest, valid_text, digest

CLAIMS={"key_id","principal","audience","issued_at","expires_at","request"}
AUDIENCE="agcko-synthetic-journal-v1"
MAX_LIFETIME=300
SCOPE_FIELDS=("tenant","agent","version","resource","operation","policy_ref")


def signed_bytes(claims):
    return b"AGCKO-CANDIDATE-ENVELOPE-V1\x00"+json.dumps(
        claims,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")


def verify(envelope, keyring, now):
    """Keyring and clock are injected trusted fixture inputs, never request fields."""
    if (not isinstance(envelope,dict) or set(envelope)!=CLAIMS|{"signature"}
        or not isinstance(keyring,dict) or type(now) is not int):
        return False
    claims={k:envelope[k] for k in CLAIMS}
    req=claims["request"]
    if (not isinstance(req,dict) or set(req)!=REQUEST_KEYS
        or not all(valid_text(v) for v in req.values())
        or not all(valid_text(claims[k]) for k in ("key_id","principal","audience"))
        or claims["audience"]!=AUDIENCE or not valid_digest(envelope["signature"])):
        return False
    issued,expiry=claims["issued_at"],claims["expires_at"]
    if (type(issued) is not int or type(expiry) is not int
        or not 0<=issued<=now<expiry or not 0<expiry-issued<=MAX_LIFETIME):
        return False
    key=keyring.get(claims["key_id"])
    if (not isinstance(key,dict) or key.get("enabled") is not True
        or key.get("principal")!=claims["principal"]
        or not all(key.get(k)==req[k] for k in SCOPE_FIELDS)):
        return False
    secret=key.get("secret")
    if not isinstance(secret,bytes) or len(secret)<32:
        return False
    expected=hmac.new(secret,signed_bytes(claims),hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected,envelope["signature"])


def submit(conn,envelope,keyring,now,trusted,instance,catalog,child):
    """Only authenticate a candidate request; the journal remains fail-closed.

    No externally supplied trusted context or key management is implemented here.
    Successful authentication is not authorization, and no agent is dispatched.
    """
    if not verify(envelope,keyring,now):
        return observation("HOLD_AUTHENTICATION")
    request=envelope["request"]
    if request["policy_ref"].startswith("AGCKO-"):
        return submit_rule_bound(conn,envelope,keyring,now,trusted,instance,catalog,child)
    # Unversioned synthetic aliases are retained only for legacy regression fixtures.
    return process(conn,request,trusted,instance,catalog,child)


def key_window(envelope,keyring,now):
    """A rule-bound envelope must fit completely within the trusted key lifetime."""
    key=keyring[envelope["key_id"]]
    start,end=key.get("valid_from"),key.get("valid_until")
    return (type(start) is int and type(end) is int and
            0<=start<=envelope["issued_at"]<=now<envelope["expires_at"]<=end)


def submit_rule_bound(conn,envelope,keyring,now,trusted,instance,catalog,child):
    """Connect a frozen rule's evidence to the authenticated candidate journal.

    This is an evidence-observation entrypoint, not a policy authorization engine.
    Trusted context, keyring and clock remain external, fixture-owned inputs.
    No real identity provider, execution or production authorization is implied.
    """
    from policy_bound_evidence import rule_contracts, assess_bound
    if not verify(envelope,keyring,now) or not key_window(envelope,keyring,now):
        return observation("HOLD_AUTHENTICATION")
    request=envelope["request"]
    request_hash=digest(request)
    try:
        contract=rule_contracts().get(request["policy_ref"])
    except (OSError,ValueError,TypeError,KeyError):
        return observation("HOLD_EVIDENCE",request_hash)
    if (contract is None or not isinstance(trusted,dict)
        or trusted.get("required_fields")!=contract["fields"]):
        return observation("HOLD_EVIDENCE",request_hash)
    fields=contract["fields"]
    scope={k:v for k,v in contract.items() if k!="fields"}
    scope.update(tenant=request["tenant"],resource=request["resource"],request_sha256=request_hash)
    outcome=assess_bound(fields,instance,catalog,scope,now)
    if outcome!="PASS_SCOPE":
        return observation(outcome,request_hash)
    # The existing journal accepts one receipt reference per field. Bind the
    # exact set of validated source records (including validity and rule scope)
    # into a deterministic per-field digest, rather than discarding list members.
    journal_instance={}
    journal_catalog={}
    for field in fields:
        value=instance[field]
        refs=value if isinstance(value,list) else [value]
        proof=digest({"scope":"CANDIDATE_RULE_EVIDENCE_PROJECTION_V1","field":field,
                      "records":[{"ref":ref,"record":catalog[ref]} for ref in sorted(refs)]})
        ref="rule-proof:"+proof
        journal_instance[field]=ref
        journal_catalog[ref]={"tenant":request["tenant"],"verified":True,
                              "resource":request["resource"],"policy_ref":request["policy_ref"],
                              "field":field,"request_sha256":request_hash,"evidence_sha256":proof}
    proof=digest({"scope":"VERIFIED_CANDIDATE_ENVELOPE_V1","envelope":envelope,
                  "key_valid_from":keyring[envelope["key_id"]]["valid_from"],
                  "key_valid_until":keyring[envelope["key_id"]]["valid_until"]})
    return process(conn,request,trusted,journal_instance,journal_catalog,child,
                   authentication_sha256=proof)
