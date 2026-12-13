# M06F — Legacy migration preflight and engineering controls

Status: CANDIDATE. Scope: 610 non-empty auxiliary files after M06G. The 4 external sources remain HOLD; no Drive deletion, upload, or homologation is authorized by this procedure.

## Offline migration gate
1. Export the complete 778-file legacy directory into a private local directory; keep byte fidelity and separately preserve Drive metadata and historical revisions. A text export is not binary proof for a native Google document.
2. Independently review each candidate for publication rights, personal/confidential data and secrets. Record the SHA-256 of the exact reviewed bytes. Record reviewer and traceable evidence in a private ledger. Do not store that ledger or unapproved data in the public repository or a public Codespace.
3. Run the read-only planning command from the repository:
```sh
python scripts/preflight_legacy.py --source /private/legacy-export --ledger /private/review.json --output /private/plan.json
python scripts/test_preflight_legacy.py
```
The ledger is a JSON object with a records array. Each approval includes path (relative to export root), decision = APPROVED_PUBLICATION, rights_reviewed, privacy_reviewed and secrets_reviewed (all true), reviewer, evidence_ref, source_size and sha256. Missing approvals remain pending; mismatches abort the preflight. The script does not authenticate the reviewer or infer rights from filenames. The complete individual census is now read automatically from `audit/legacy-census/batch-*.json`. Every export path and byte count must match the 778-record census, including unreviewed files. This proves path and size reconciliation only; obtain source IDs and provider SHA-256, verify byte identity and independently establish publication rights for each candidate. A same-size replacement is detected only when its trusted hash is verified.
4. A distinct reviewed write step must compare the preflight with source IDs and manifest, rerun hashes, enforce Git path isolation and check Git blob identity. Update history/legacy/AGCKO-HIS-002_MANIFESTO_MIGRACAO_LEGADO.json only for verified committed files; run verify_legacy.py and the full CI; retain original files until final cutover approval.

## GitHub activation checks (GH-05 through GH-14)

Use authenticated local GitHub CLI and an account authorized for IndiciumFIN/agents-cko. Commands below are read-only discovery; availability depends on actual plan and settings. Do not include secrets or private source contents in public logs.

| Capability | Verification | Gate before declaring active |
|---|---|---|
| CLI / Git | `gh auth status`, `git status --short` | Successful authenticated read, clean worktree |
| Rulesets | `gh api repos/IndiciumFIN/agents-cko/rulesets` | Review actual rules, require all three CI jobs, prohibit main force-push and deletion |
| Branch protection | `gh api repos/IndiciumFIN/agents-cko/branches/main/protection` | Inspect effective protections and bypass list; 404 alone does not prove disabled |
| Pull requests | `gh pr checks 1 -R IndiciumFIN/agents-cko` | Check exact head SHA, independent approval and no unresolved blocking threads |
| Issues | `gh issue list -R IndiciumFIN/agents-cko --state all` | Track work with acceptance evidence |
| Codespaces | `gh codespace list -R IndiciumFIN/agents-cko` | Review quotas and permissions before provisioning; no private export in public environment |
| Actions | `gh run list -R IndiciumFIN/agents-cko` | CI pass and evidence bound to commit |
| Releases | `gh release list -R IndiciumFIN/agents-cko` | Immutable baseline, verified tag, change log, rollback and approval |
| Dependency/security | `gh api repos/IndiciumFIN/agents-cko` | Confirm security settings; introduce reviewed dependency/security workflows separately |
| Projects, Packages, attestations, CD | Inspect account/repo entitlement and settings | Confirm permissions, costs, evidence requirements, environment separation before activation |

Never treat an API error, missing scope, or disabled setting as a successful check. Do not bypass main protection, fabricate approvals, create paid resources, publish third-party sources, or perform production deployments.

## One-command isolated bulk candidate (rc.40)

On an authenticated local machine, export the entire 778-file source into a private directory and independently review exact bytes. In addition to the preflight ledger fields, each approved row requires `publication_scope=PROJECT_OPERATIONAL_ARTIFACT_ONLY`, `source_id`, `source_sha256` and `source_hash_basis` (PROVIDER_SHA256 or COMPLETE_RAW_DOWNLOAD). The script validates declarations, not reviewer identity or rights themselves. Never put the private ledger in Git.

```sh
python scripts/orchestrate_legacy.py --source /private/legacy-export --ledger /private/review.json --worktree /private/agcko-candidate --expected-head "$(git rev-parse HEAD)"
```

This creates a detached local candidate commit only after preflight, verifies exact staged bytes, updates the four migration registers and affected census batches, and runs five reconciliation checks. No push, branch update, Drive deletion or release. The output worktree must not exist; after a failure inspect the detached worktree and choose a fresh directory for a new run. Independently validate the ledger and inspect the candidate before any promotion. Full hosted CI and release/version approval remain separate. No private export is allowed in a public runner.

### rc.46 transaction regression

The bulk test builds a synthetic 778-record / 43-group Git fixture with 164 pre-existing empty files, 610 eligible nonempty files and four external HOLD files. It uses the real legacy, census and cross-register validators, and explicitly stubs only the two canonical/history validators in that synthetic fixture (real canonical tests remain in the regular CI). Two approved synthetic files must be committed in a detached worktree with the original main and all originals unchanged. Same-size source drift must fail before worktree creation. Input symlinks and overlapping private source/repository paths are rejected; candidate status and census updates are reconciled. No actual Drive content is processed by this test.

## Explicit source-rights boundary (rc.61)

Ordinary review ledgers cannot release the five held source paths or their exact SHA-256 digests. `python scripts/verify_legacy_rights.py` verifies the current tracked tree by original paths and exact Git blobs, cross-checks the census and migration register, and verifies that the rights-observation register grants no approval. It does not inspect history, transformed copies, or external systems. Releasing a held item requires a separately reviewed and versioned change to the rights decision and corresponding gates. Private re-downloads are temporary, not a durable backup. Historical source records remain unchanged; the original 208-record UCUM substring statement is refined to 207 specification and one license record. See `history/legacy/AGCKO-HIS-004_OBSERVACAO_DIREITOS_LEGADO.json`.
