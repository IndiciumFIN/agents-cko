# Changelog — Agents-CKO

This ledger distinguishes a candidate engineering milestone from a formally homologated release. Version identifiers here are documentary labels; no Git tag, signed release or production deployment is implied.

## v0.38.0-rc.1 — 2026-12-06 (candidate)

### Consolidation
- PR #1: merge a66d1ba5d9a6aa9a303a5a794fcf9b6f9dca9be9 — 164 zero-byte legacy records, manifest, verifier, dev container and engineering workflow.
- PR #2: merge 498defcfda12a2ff0dacd610542caf062bcee3b5 — offline dry-run preflight, eight synthetic tests, CI gate and operational runbook.
- PR #4: merge 1d4ba1b1da8e7b6236f3d3d35e0bf52b0f1175ac — Dependabot configuration, security policy, issue form and acceptance checklist.
- All 12 original candidate commits preserved through merge commits. Main is the canonical permanent branch. Prefer direct versioned changes for low-risk work with tests, or temporary PR branches where review is required. Respect effective repository protection. Delete temporary refs only after integration, zero exclusive commits, successful final CI and absence of dependent open PRs.
- At merge 1d4ba1b1da8e7b6236f3d3d35e0bf52b0f1175ac, comparisons reported ahead_by=0 and zero changed files for migration/legacy-batch-01, engineering/legacy-preflight and engineering/security-governance-01. Actual ref deletion not verified.
- Pre-merge CI: runs 47607097497, 47607605877 and 47607897967 passed. Combined post-merge CI run 47608197972 was pending at recording time.

### Migration status
- 119 canonical + 164 legacy empty records = 283/897 (31.55%) integrated.
- Remaining: 610 nonempty auxiliary files and 4 external HOLD files.
- Historical textual revisions: 8/252 per prior migration report; binary identity not established.
- No Drive deletion, rights clearance, administrative security activation, or independent formal homologation asserted.

### Baseline
- v0.37.0 frozen source artifacts remain unchanged. Platform candidate labels, artifact versions, Git SHAs and CI evidence are tracked independently.
- Release and signed tag require final CI, approved review, traceable scope and explicit release criteria.
