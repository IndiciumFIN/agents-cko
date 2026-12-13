"""Pure synthetic distribution observations; no transport or authorization."""
from datetime import datetime
import re

FIELDS={"tenant","distribution_id","version","sha256","recipient","channel"}
EVENTS={"DELIVERY_OBSERVED","ACKNOWLEDGEMENT_OBSERVED","REVOCATION_OBSERVED"}


def instant(value):
    if not isinstance(value,str):
        raise ValueError("timestamp required")
    t=datetime.fromisoformat(value)
    if t.utcoffset() is None:
        raise ValueError("timezone required")
    return t


def digest(value):
    return isinstance(value,str) and re.fullmatch(r"[a-f0-9]{64}",value) is not None


def reconcile(binding,events):
    if (not isinstance(binding,dict) or set(binding)!=FIELDS
        or not all(isinstance(v,str) and v.strip() for v in binding.values())
        or not digest(binding["sha256"]) or not isinstance(events,list)):
        raise ValueError("invalid binding")
    prior=None
    seen=set()
    delivered=acknowledged=revoked=False
    for event in events:
        if not isinstance(event,dict) or set(event)!=FIELDS|{"event_id","kind","observed_at","evidence_sha256"}:
            raise ValueError("invalid event")
        if any(event[k]!=binding[k] for k in FIELDS) or not digest(event["evidence_sha256"]):
            raise ValueError("event binding drift")
        ident=event["event_id"]
        if not isinstance(ident,str) or not ident.strip() or ident in seen:
            raise ValueError("event identity")
        when=instant(event["observed_at"])
        if prior is not None and when<prior:
            raise ValueError("chronology")
        kind=event["kind"]
        if kind not in EVENTS or revoked:
            raise ValueError("invalid event after revocation or unknown kind")
        if kind=="DELIVERY_OBSERVED":
            if delivered:
                raise ValueError("duplicate delivery")
            delivered=True
        elif kind=="ACKNOWLEDGEMENT_OBSERVED":
            if not delivered or acknowledged:
                raise ValueError("acknowledgement order")
            acknowledged=True
        elif kind=="REVOCATION_OBSERVED":
            if not delivered:
                raise ValueError("revocation before delivery")
            revoked=True
        prior=when
        seen.add(ident)
    return {"scope":"SYNTHETIC_DISTRIBUTION_OBSERVATIONS_ONLY","events":len(seen),
            "delivery_observed":delivered,"acknowledgement_observed":acknowledged,
            "revocation_observed":revoked,"status":"HOLD","actual_delivery":False,
            "actual_revocation":False,"authorization":False,"formal_approval":False}
