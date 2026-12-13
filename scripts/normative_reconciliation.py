"""F03 divergence classification, adapted from the supplied seven-class motor."""
RESOLVED="IDENTITY_RESOLVED";AMBIGUOUS="IDENTITY_AMBIGUOUS";UNRESOLVED="IDENTITY_UNRESOLVED"
CLASSES=("CONFIRMED_MATCH","SOURCE_CONFLICT","IDENTITY_UNRESOLVED","VERSION_UNRESOLVED","NOT_APPLICABLE_PENDING_REVIEW","SOURCE_UNAVAILABLE","HOLD")
def require(ok,why):
    if not ok:raise ValueError(why)
def classify(identity_status,claims,source_status=None):
    require(identity_status in (RESOLVED,AMBIGUOUS,UNRESOLVED),"identity")
    source_status=source_status or {}
    require(all(c.get("affected") is None or type(c["affected"]) is bool for c in claims),"claim type")
    observed=sorted(s for s,v in source_status.items() if v=="OBSERVED")
    unavailable=sorted(s for s,v in source_status.items() if v=="SOURCE_UNAVAILABLE")
    affirmative=[c for c in claims if c.get("affected") is True];negative=[c for c in claims if c.get("affected") is False]
    versions={c["fixed_version"] for c in affirmative if c.get("fixed_version")}
    if identity_status!=RESOLVED:k,why="IDENTITY_UNRESOLVED","identity not exact"
    elif affirmative and negative or len(versions)>1:k,why="SOURCE_CONFLICT","conflicting explicit claims"
    elif negative:k,why="NOT_APPLICABLE_PENDING_REVIEW","independent review required"
    elif affirmative and versions:k,why="CONFIRMED_MATCH","explicit source claims; not risk acceptance"
    elif affirmative:k,why="VERSION_UNRESOLVED","no fixed version"
    elif unavailable and not observed:k,why="SOURCE_UNAVAILABLE","source unavailable"
    else:k,why="HOLD","references or ranges alone do not prove applicability"
    return {"divergence_class":k,"reasons":[why],"observed_sources":observed,"unavailable_sources":unavailable}
def reconcile(rows):
    classified=[]
    for r in rows:classified.append({k:r[k] for k in ("observation_sha256","vulnerability_id","spdx_id")}|classify(r["identity_status"],r["claims"],r["source_status"]))
    counts={k:sum(r["divergence_class"]==k for r in classified) for k in CLASSES}
    return {"scope":"NORMATIVE_DIVERGENCE_CLASSIFICATION_NOT_APPROVAL","population":len(rows),"counts":counts,"rows":classified}
def validate(report,inputs):
    require(report==reconcile(inputs),"reconstructed divergence drift")
    require(type(report["population"]) is int and all(type(v) is int and v>=0 for v in report["counts"].values()),"count type")
    return True
