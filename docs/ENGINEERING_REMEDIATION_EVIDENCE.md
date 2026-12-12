# Engineering remediation — evidence register (rc.41)

Baseline: 08655cf75d0ae557799aba000b9e9494ba7e26e3; CI 49031638860, jobs 150816790148, 150816790194, 150817616195. Integrity and 12 other jobs PASS; both second-wave reports fail with scanner image config digest mismatch. Closure FAIL. No independent approval or production authorization.

## Evidence and decision

- OCI issue https://github.com/opencontainers/image-spec/issues/1333 (opened 2026-08-19; closed 2026-10-22), PR https://github.com/opencontainers/image-spec/pull/1336 and https://github.com/opencontainers/image-spec/blob/main/config.md : implementations no longer share one definition of ImageID. Distinguish local daemon ID from exported config digest. Docker discussion https://github.com/moby/moby/discussions/53307 corroborates.
- Docker https://docs.docker.com/reference/cli/docker/image/save/ documents platform-specific export. Extract only the config from one manifest, verify content address and compare ordered DiffIDs against daemon inspection. Recheck before smoke and report. Grype scans explicit docker ID; compare returned configuration byte hash or complete canonical JSON hash and layer IDs; no missing-config fallback. Retain raw scan hash. This is a candidate correction, not verified runtime success.
- Anchore https://oss.anchore.com/docs/guides/vulnerability/scan-targets/ and pinned action https://github.com/anchore/scan-action/blob/e1165082ffb1fe366ebaf02d8526e7c4989ea9d2/action.yml : explicit source; keep complete vulnerability findings, severity high threshold aligned with existing gate. High/critical counts still fail closure. No VEX, exclusions or waivers without vulnerability-specific evidence.
- NIST SP 800-218 SSDF 1.1 https://csrc.nist.gov/pubs/sp/800/218/final (RV.1/RV.2) and AI profile https://csrc.nist.gov/pubs/sp/800/218/a/final : identify, prioritize, remediate and retain evidence. SLSA https://slsa.dev/spec/v1.2/verifying-artifacts : bind subject and digest. Mapping only; no compliance claim or SLSA level awarded.

## Nine closure controls

| Control | Acceptance evidence | Action / state |
|---|---|---|
| P0-01 CodeQL | Exact commit analysis and private triage of open alerts | HOLD; successful job not independent triage |
| P0-02 containers | Exact artifact identity, fresh database, complete findings, zero High/Critical and smoke for adopted images | Candidate fix A01, remediation still FAIL until new scan and separately approved adoption |
| P0-03 secrets | Secret scanning and push protection settings + alert triage | HOLD_ADMIN; https://docs.github.com/en/code-security/concepts/secret-security/about-alerts |
| P0-04 main | Active ruleset, required PR review/checks, block force push/deletion, verify no broad bypass | HOLD_ADMIN: protected=false, rulesets empty, protection GET 403 |
| P1-01 projects/packages | Owner-authorized inventory, scoped packages, cost and access reviewed | HOLD |
| P1-02 CD/environments | Separate nonproduction, protected production, independent reviewers and tested rollback | HOLD; https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments |
| P1-03 Dev Container | Build actual definition and features; run lifecycle and tests with isolated synthetic data | HOLD |
| P1-04 Codespaces | Entitlement, quota and actual lifecycle with no private exports | HOLD |
| P2-01 release | Immutable signed tag, provenance tied to digest, retention and independent approval | HOLD |

## Administrator handoff

GitHub ruleset API https://docs.github.com/en/rest/repos/rules#create-a-repository-ruleset requires Administration write. The repository is public and currently has no rulesets. The connector cannot access the branch protection endpoint. Use repository Settings > Rules > Rulesets; target main, prohibit deletion and force push, require PR with independent approval and dismiss stale approvals; select actual passing PR check names from a test PR. Do not require push-only closure jobs on PRs (they are skipped by design); enforce those in the separately authorized release gate. Enable code scanning merge protection and secret scanning/push protection when available, review alerts privately. Do not enable paid resources or create production environments without authorized owner review. No change was made to administrative settings.

Source guidance: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets ; https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/manage-your-configuration/set-merge-protection . No third-party normative text copied.

## rc.42 — per-finding triage

Observed rc.41 run 49032298733, development rebuild job 150818908409: exact exported config hash matched; smoke success. 8 Critical and 107 High matches (13 not-fixed, 102 wont-fix, zero fixed). These are occurrences, not unique CVEs. The earlier approved PostgreSQL pin scan observed 7 Critical and 206 High matches (job 150818908672); rebuilt PostgreSQL not yet observed at this checkpoint.

The previous artifacts retained counts but did not retain sufficient per-package identity to independently choose patches. New sanitized summaries retain package identity, installed version, namespace, vulnerability ID, reported fix versions, match types, aliases, multiplicity and ignored-match counts; closure reconciles them. No raw paths or secrets included, no automatic acceptance. The complete JSON is hashed canonically, not claimed to be a raw byte hash. CISA KEV remains unqueried until actual IDs are available. Review each finding against the distribution advisory (including backports), then patch or compare alternative base and rerun exact-identity scan and compatibility smoke. Wont-fix is not a risk acceptance. No exceptions without separately reviewed evidence.

References: https://oss.anchore.com/docs/guides/vulnerability/interpreting-results/ ; https://oss.anchore.com/docs/guides/vulnerability/ecosystems/ ; https://security-tracker.debian.org/tracker ; https://www.debian.org/security/faq ; https://www.cisa.gov/known-exploited-vulnerabilities-catalog ; https://csrc.nist.gov/pubs/sp/800/218/final .
