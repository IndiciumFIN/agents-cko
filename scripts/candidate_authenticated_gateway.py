"""Isolated authenticated envelope candidate; no transport, dispatch or production keys."""
import hashlib
import hmac
import json
from candidate_agent_journal import REQUEST_KEYS, observation, process, valid_digest, valid_text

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
    return process(conn,envelope["request"],trusted,instance,catalog,child)
