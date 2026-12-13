"""Shared pending-front routing; no approval."""
TECHNICAL_CLOSURES={"A01","A02","A03","A04"}

ROUTES={
 "A01":("L07","REGRESSION_ONLY","scanner identity and smoke"),
 "A02":("L04","REGRESSION_ONLY","disposable PostgreSQL readiness"),
 "A03":("L01","REGRESSION_ONLY","manifest and inventory reconciliation"),
 "A04":("L07","REGRESSION_ONLY","exact backlog reconciliation"),
 "A05":("L07","EXTERNAL_REVIEW","private custody, license and risk decisions, verified adoption"),
 "A06":("L07","ADMIN_AUTHORIZATION","strict checks, independent review and security settings"),
 "B01":("L01","EXTERNAL_REVIEW","five held source objects; rights and retention"),
 "B02":("L01","EXTERNAL_INPUT","85 historical revisions; original bytes and retention"),
 "B03":("L04","MIXED","semantic contract review and identity/grain"),
 "B04":("L04","MIXED","physical equivalence, IAM and canonical migration"),
 "B05":("L05","MIXED","evidence-bound policies and business approval"),
 "B06":("L06","MIXED","authenticated gateway and integrated acceptance"),
 "C01":("L08","INDEPENDENT_REVIEW","independent acceptance and exact evidence"),
 "C02":("L08","RELEASE_AUTHORIZATION","approved acceptance and authorized release")}
