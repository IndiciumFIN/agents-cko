# R1.4 — Two evidence gates (historical technical observation)

Current governance criteria are consolidated in [AGCKO-RSK-002](../policies/AGCKO-RSK-002_POLITICA_RISCOS_APETITE.md), section Separação de evidência, remediação e adoção. The observations below describe the historical implementation and are not current approval evidence.

Historical run 49126475218: 19/20 jobs; engineering closure FAIL. PostgreSQL artifact 16681625985 ZIP digest 420e8401ba7481617c90a0371c6f2d63be89f0595716f80e98fd4aa5591c2331. APK 45/46 binary observations; virtual .postgresql-rundeps identified. Old artifact has no raw APK database. New collection uses exact local candidate without running a container, binds database bytes to installed inventory digest. Direct dependencies only; ambiguous/unsupported constraints and unavailable provider bytes HOLD. Metadata hashes are never binary hashes. Binary, inventory and repeat reports are attested and verified again in closure.

External experimental V4 source is not in this repository; secondary successor uses mandatory attested sources and deterministic canonical projection plus additional structural checks. It shares canonical primitives; not a fully independent implementation. Both processes must return integer zero, each failure/absence is listed separately. Sixteen projected scopes F02–F17; 17 backlog lots F01–F17. PASS_SCOPE is not program PASS. Version zero and Medium+ remain unchanged.

Rebuild diagnostic compares ordered DiffIDs; R1.3 PostgreSQL had 9/10 common layers. No cause or original inputs proven. R1.4 pending CI; no review, approval, or risk acceptance closed.

Independent inspection of the historical ZIP found 21 unique SPDX DEPENDENCY_OF edges to the virtual package. All 21 provider identities have current signed-name/version APK binary observations (not original input hashes). The new verifier requires the resolved direct provider population to equal the SPDX edge population; missing/extra edges remain HOLD. The raw APK database from R1.3 was not retained, so its dependency expressions cannot be independently replayed.

The historical development image also had a single divergent layer (2/2 total; one matching). R1.4 adds a same-run comparison of the first and repeat installed package database digests and exact name/version/architecture populations. First-build data must match the earlier installed inventory. Identical package populations do not establish identical original inputs or image contents.
