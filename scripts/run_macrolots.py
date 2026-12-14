"""One-command execution of available Agents-CKO macrolot checks.

Read-only against tracked sources. Runtime checks use disposable containers.
PASS is a test result, never a claim of full completion or homologation.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
STD = "tests/AGCKO-TST-STD-001_VALIDAR_CONTRATO_DOCUMENTAL.py"

# GitHub engineering is a transversal prerequisite, irrespective of selection.
ORDER = ("L07", "L01", "L02", "L03", "L04", "L05", "L06", "L08")
CHECKS = {
    "L07": [
        ("action_pins", [PY, "scripts/verify_action_pins.py"]),
        ("action_pin_tests", [PY, "tests/test_action_pins.py"]),
        ("macrolot_runner_tests", [PY, "tests/test_macrolots.py"]),
        ("sbom_generator_tests", [PY, "tests/test_python_sbom.py"]),
        ("container_pins", [PY, "scripts/verify_container_pins.py"]),
        ("container_pin_tests", [PY, "tests/test_container_pins.py"]),
        ("supply_chain_audit_tests", [PY, "tests/test_python_supply_chain.py"]),
        ("candidate_package_tests", [PY, "tests/test_release_candidate.py"]),
        ("rollback_drill", [PY, "tests/test_git_rollback.py"]),
        ("developer_bootstrap_tests", [PY, "tests/test_bootstrap_dev.py"]),
        ("devcontainer_feature_lock_observation", [PY, "scripts/devcontainer_feature_lock.py"]),
        ("devcontainer_feature_lock_tests", [PY, "tests/test_devcontainer_feature_lock.py"]),
        ("collaboration_templates", [PY, "scripts/verify_collaboration_templates.py"]),
        ("collaboration_templates_tests", [PY, "tests/test_verify_collaboration_templates.py"]),
        ("lifecycle_closure_evidence_tests", [PY, "tests/test_lifecycle_closure_evidence.py"]),
        ("closure_tests", [PY, "tests/test_close_engineering.py"]),
        ("remediation_candidate_tests", [PY, "tests/test_candidate_images.py"]),
        ("rebuild_candidate_tests", [PY, "tests/test_rebuild_candidate_images.py"]),
        ("installed_package_rights_tests", [PY, "tests/test_installed_package_rights.py"]),
        ("package_binary_observation_tests", [PY, "tests/test_observe_package_binaries.py"]),
        ("residual_container_review_tests", [PY, "tests/test_residual_container_review.py"]),
        ("openvex_investigation_tests", [PY, "tests/test_openvex_investigation.py"]),
        ("scorecard_observation_tests", [PY, "tests/test_verify_scorecard_observation.py"]),
        ("corrective_macrolot_tests", [PY, "tests/test_corrective_macrolot_evidence.py"]),
        ("medium_plus_policy_tests", [PY, "tests/test_medium_plus_policy.py"]),
        ("medium_residual_plan_tests", [PY, "tests/test_medium_residual_plan.py"]),
        ("normative_security_tests", [PY, "tests/test_normative_security_evidence.py"]),
        ("f03_integration_tests", [PY, "tests/test_normative_integration.py"]),
        ("vex_interoperability_tests", [PY, "tests/test_vex_interoperability.py"]),
        ("p002_corrective_tests", [PY, "tests/test_p002_corrective.py"]),
        ("triage_governance_tests", [PY, "tests/test_triage_governance.py"]),
        ("f01_portable_tests", [PY, "tests/test_host_crypto_runtime.py"]),
        ("master_backlog", [PY, "scripts/verify_master_backlog.py"]),
        ("r12_evidence_tests", [PY, "tests/test_master_execution_evidence.py"]),
        ("r13_scan_and_journal_tests", [PY, "tests/test_scan_and_journal_controls.py"]),
        ("r14_virtual_and_dual_gate_tests", [PY, "tests/test_independent_evidence_gates.py"]),
        ("r15_license_governance_tests", [PY, "tests/test_license_governance.py"]),
        ("r16_f04_evidence_tests", [PY, "tests/test_medium_base_ancestry_evidence.py"]),
        ("r16_alternative_delta_tests", [PY, "tests/test_medium_candidate_alternatives.py"]),
        ("r16_seed_license_scope_tests", [PY, "tests/test_alternative_license_packet.py"]),
        ("r17_candidate_runtime_tests", [PY, "tests/test_candidate_knowledge_admin_runtime.py"]),
        ("r17_license_batch_draft_tests", [PY, "tests/test_license_batch_drafts.py"]),
        ("f02_prospective_tests", [PY, "tests/test_container_transaction_lock.py"]),
        ("f02_completion_tests", [PY, "tests/test_container_acceptance_projection.py"]),
        ("gaps_runtime_tests", [PY, "tests/test_gaps_runtime.py"]),
        ("source_package_publication_tests", [PY, "tests/test_source_package_publications.py"]),
        ("spdx_attestation_content_tests", [PY, "tests/test_verify_spdx_attestation.py"]),
        ("alpine_source_recipe_tests", [PY, "tests/test_alpine_source_recipe.py"]),
        ("ubuntu_vendor_review_tests", [PY, "tests/test_ubuntu_vendor_vulnerabilities.py"]),
        ("pip_seed_experiment_tests", [PY, "tests/test_pip_seed_experiment.py"]),
        ("pip_seed_license_tests", [PY, "tests/test_pip_wheel_license_evidence.py"]),
        ("execution_backlog", [PY, "scripts/verify_execution_backlog.py"]),
    ],
    "L01": [
        ("baseline_integrity", [PY, "scripts/verify_baseline_integrity.py"]),
        # Historical migration and recovery are deferred, not routine operational checks.
        # L02 retains the live rights boundary.
    ],
    "L02": [("source_rights_register", [PY, "scripts/verify_macro_baseline.py", "sources"]),
            ("legacy_rights_boundary", [PY, "scripts/verify_legacy_rights.py"]),
            ("legacy_rights_tests", [PY, "tests/test_legacy_rights.py"]),
            ("source_history_register_tests", [PY, "tests/test_register_boundaries.py"])],
    "L03": [
        ("document_contract", [PY, STD, "templates/AGCKO-TPL-CON-001_CONTRATO_DOCUMENTAL.json"]),
        ("document_requirements", [PY, STD, "--requirements", "templates"]),
        ("document_requirement_review", [PY, "scripts/prepare_document_requirement_review.py"]),
        ("document_requirement_review_tests", [PY, "tests/test_document_requirement_review.py"]),
        ("document_representation_review", [PY, "scripts/document_representation_review.py"]),
        ("sheet_projection_contract_tests", [PY, "tests/test_sheet_projection_contract.py"]),
        ("product_architecture", [PY, "scripts/verify_product_architecture.py"]),
        ("product_architecture_tests", [PY, "tests/test_product_architecture.py"]),
        ("document_lifecycle_candidate_tests", [PY, "tests/test_document_lifecycle_candidates.py"]),
    ],
    "L04": [
        ("column_contract", [PY, "tests/AGCKO-TST-DAT-001_VALIDAR_CONTRATO_COLUNA.py", "templates/AGCKO-DAT-002_CONTRATO_COLUNA.json"]),
        ("semantic_reconciliation", [PY, "scripts/verify_semantic_reconciliation.py"]),
        ("semantic_reconciliation_tests", [PY, "tests/test_semantic_reconciliation.py"]),
        ("semantic_contracts", [PY, "scripts/verify_semantic_contracts.py"]),
        ("semantic_contract_tests", [PY, "tests/test_semantic_contracts.py"]),
        ("decomposed_role_candidates", [PY, "tests/check_decomposed_role_candidates.py"]),
        ("decomposed_role_tests", [PY, "tests/test_decomposed_role_candidates.py"]),
        ("physical_coverage", [PY, "scripts/verify_physical_coverage.py"]),
        ("physical_coverage_tests", [PY, "tests/test_physical_coverage.py"]),
        ("model_migration_review", [PY, "scripts/prepare_model_migration_review.py"]),
        ("model_migration_review_tests", [PY, "tests/test_model_migration_review.py"]),
        ("identity_migration_candidates", [PY, "scripts/identity_migration_candidates.py"]),
        ("identity_migration_candidate_tests", [PY, "tests/test_identity_migration_candidates.py"]),
        ("physical_ci_evidence_tests", [PY, "tests/test_physical_ci_evidence.py"]),
        ("native_model_parser_tests", [PY, "tests/test_native_model.py"]),
        ("residual_migration_tests", [PY, "tests/test_residual_migration_review.py"]),
        ("representation_candidate", [PY, "tests/representation_candidate.py"]),
        ("representation_candidate_tests", [PY, "tests/test_representation_candidate.py"]),
        ("semantic_cross_field_candidate", [PY, "tests/semantic_cross_field_candidate.py"]),
        ("semantic_cross_field_tests", [PY, "tests/test_semantic_cross_field_candidate.py"]),
        ("logical_restore_rehearsal_tests", [PY, "tests/test_logical_restore_rehearsal.py"]),
        ("migration_dependency_tests", [PY, "tests/test_dependency_migration.py"]),
        ("database_reference_cases", [PY, "tests/AGCKO-DAT-016_PLANO_TESTES_BANCO.py", "templates/AGCKO-DAT-018_INVENTARIO_DEPENDENCIAS.json"]),
        ("data_quality", [PY, "tests/AGCKO-DAT-014_CONTROLES_QUALIDADE.py", "templates", "tests/physical"]),
    ],
    "L05": [
        ("authorization_input", [PY, "tests/AGCKO-TST-OPA-002_VALIDAR_CONTRATO_ENTRADA.py"]),
        ("policy_scope_tests", [PY, "tests/test_policy_scope.py"]),
        ("candidate_policy_register", [PY, "scripts/verify_candidate_policy_register.py"]),
        ("candidate_policy_register_tests", [PY, "tests/test_candidate_policy_register.py"]),
        ("candidate_policy_evidence_cases", [PY, "tests/check_candidate_policy_evidence.py"]),
        ("policy_bound_evidence", [PY, "scripts/policy_bound_evidence.py"]),
        ("policy_bound_evidence_tests", [PY, "tests/test_policy_bound_evidence.py"]),
        ("policy_incidence", [PY, "scripts/verify_policy_scope.py", "--policies"]),
        ("policy_mutations", [PY, "scripts/verify_policy_scope.py", "--policy-mutations"]),
    ],
    "L06": [("agent_contracts", [PY, "scripts/verify_macro_baseline.py", "agents"]),
            ("agent_boundary_fixture", [PY, "tests/check_candidate_agent_boundary.py"]),
            ("orchestration_fixture", [PY, "tests/check_candidate_orchestration.py"]),
            ("integrated_flow_fixture", [PY, "tests/check_candidate_integrated_flow.py"]),
            ("candidate_agent_journal_tests", [PY, "tests/test_candidate_agent_journal.py"]),
            ("authenticated_gateway_tests", [PY, "tests/test_candidate_authenticated_gateway.py"]),
            ("observation_transport_tests", [PY, "tests/test_candidate_observation_transport.py"])],
    "L08": [("independent_review_queue", [PY, "scripts/prepare_independent_review_queue.py"]),
            ("pending_front_reconciliation", [PY, "scripts/verify_execution_backlog.py", "--pending-fronts"])],
}
PENDING = {
    "L01": ["current baseline integrity; historical recovery deferred outside operational release scope"],
    "L02": ["primary source, edition, rights and requirement verification"],
    "L03": ["semantic review and independent document approval"],
    "L04": ["full physical model, business data and RLS validation"],
    "L05": ["remaining policies, operational CAAT/IPE evidence"],
    "L06": ["real agent execution, orchestration and integration"],
    "L07": ["administrative branch protection, supply-chain completion"],
    "L08": ["independent acceptance, E2E and authorized release"],
}

def select(all_lots, lots):
    chosen = set(ORDER if all_lots else lots)
    if not chosen or not chosen.issubset(ORDER):
        raise ValueError("select --all or valid --lots")
    chosen.add("L07")
    return [lot for lot in ORDER if lot in chosen]

def execute(name, argv, **kwargs):
    print(f"\n=== {name} ===", flush=True)
    start = time.monotonic()
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE", None)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONPATH"] = os.pathsep.join([str(ROOT/"tests"), str(ROOT/"scripts"), env.get("PYTHONPATH", "")]).rstrip(os.pathsep)
    try:
        proc = subprocess.run(argv, cwd=ROOT, env=env, timeout=300, **kwargs)
        return {"check": name, "status": "PASS" if proc.returncode == 0 else "FAIL",
                "returncode": proc.returncode, "seconds": round(time.monotonic()-start, 3)}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"check": name, "status": "FAIL", "error_type": type(exc).__name__}

def docker_ready():
    if not shutil.which("docker"):
        return False
    try:
        return subprocess.run(["docker", "info"], stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, timeout=20).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False

def runtime(lot):
    if not docker_ready():
        return [{"check": "container_runtime", "status": "HOLD", "reason": "Docker unavailable"}]
    if lot == "L06":
        return [execute("journal_opa_integration", [PY,"tests/check_journal_opa_integration.py"]),
                execute("native_receipt_integration", [PY,"tests/check_native_receipt_integration.py"])]
    if lot == "L05":
        return [execute("opa_native", ["docker", "run", "--rm", "--network", "none",
                "-v", str(ROOT/"tests/authorization")+":/candidate:ro",
                "openpolicyagent/opa:1.23.0-static@sha256:5eda3af02ff7b2c5f12bbf893a5bdebfde3adb8d6338e7fcf1f37d90b819e88d",
                "test", "-v", "/candidate/AGCKO-OPA-003_AUTORIZACAO_AGENTES.rego",
                "/candidate/AGCKO-TST-OPA-001_AUTORIZACAO_AGENTES_test.rego",
                "/candidate/candidate_gateway.rego","/candidate/candidate_gateway_test.rego",
                "/candidate/receipt_gateway_candidate.rego","/candidate/receipt_gateway_candidate_test.rego"])]
    # No exposed ports, no production credentials, unique container and guaranteed cleanup attempt.
    name = "agcko-macrolot-" + uuid.uuid4().hex
    results = []
    try:
        started = execute("postgres_start", ["docker", "run", "-d", "--name", name,
                          "--network", "none", "-e", "POSTGRES_PASSWORD=synthetic-ci-only",
                          "-e", "POSTGRES_DB=agcko_test", "postgres:17@sha256:97fb53376be3e4fb1a8a61421daa69dcc3bf2fa39bda3259f5245f9a455af1a9"])
        results.append(started)
        if started["status"] != "PASS":
            return results
        ready = False
        for _ in range(30):
            probe = subprocess.run(["docker", "exec", name, "pg_isready", "-h", "127.0.0.1", "-U", "postgres",
                                    "-d", "agcko_test"], stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, timeout=10)
            if probe.returncode == 0:
                ready = True
                break
            time.sleep(1)
        if not ready:
            results.append({"check": "postgres_ready", "status": "FAIL"})
            return results
        with (ROOT/"tests/physical/AGCKO-DAT-005_DDL_INICIAL.sql").open("rb") as ddl:
            results.append(execute("postgres_ddl", ["docker", "exec", "-i", name, "psql",
                           "-U", "postgres", "-d", "agcko_test", "-v", "ON_ERROR_STOP=1"], stdin=ddl))
        if results[-1]["status"] == "PASS":
            sql = ("SELECT count(*) FROM information_schema.tables WHERE table_schema IN "
                   "('metadata','documents','policy','requirements','testing') AND table_type='BASE TABLE'")
            p = subprocess.run(["docker", "exec", name, "psql", "-U", "postgres",
                               "-d", "agcko_test", "-Atc", sql], capture_output=True,
                               text=True, timeout=30)
            results.append({"check": "postgres_table_count",
                            "status": "PASS" if p.returncode == 0 and p.stdout.strip() == "19" else "FAIL"})
        if results[-1]["status"] == "PASS":
            with (ROOT/"tests/physical/ddl_constraints.sql").open("rb") as fixture:
                results.append(execute("postgres_constraints", ["docker", "exec", "-i", name, "psql",
                               "-U", "postgres", "-d", "agcko_test", "-v", "ON_ERROR_STOP=1"], stdin=fixture))
        if results[-1]["status"] == "PASS":
            with (ROOT/"tests/physical/source_identity_candidate.sql").open("rb") as fixture:
                results.append(execute("source_identity_candidate", ["docker", "exec", "-i", name, "psql",
                               "-U", "postgres", "-d", "agcko_test", "-v", "ON_ERROR_STOP=1"], stdin=fixture))
        if results[-1]["status"] == "PASS":
            results.append(execute("document_race", [PY, "tests/check_document_race.py", name]))
        return results
    except (OSError, subprocess.TimeoutExpired) as exc:
        results.append({"check": "postgres_runtime", "status": "FAIL", "error_type": type(exc).__name__})
        return results
    finally:
        try:
            cleanup = subprocess.run(["docker", "rm", "-f", "-v", name],
                                     capture_output=True, timeout=30)
            if cleanup.returncode and results and results[0]["status"] == "PASS":
                results.append({"check": "postgres_cleanup", "status": "FAIL"})
        except (OSError, subprocess.TimeoutExpired):
            results.append({"check": "postgres_cleanup", "status": "FAIL"})

def summarize(rows):
    statuses = {x["status"] for x in rows}
    if not statuses.issubset({"PASS", "FAIL", "HOLD", "DELEGATED"}) or "FAIL" in statuses:
        return "FAIL"
    if "HOLD" in statuses:
        return "HOLD"
    return "PASS" if "PASS" in statuses else "HOLD"

def run(lots, static_only=False, sbom_args=None):
    if not lots or lots[0] != "L07" or list(lots) != select(False, lots):
        raise ValueError("macrolots must be unique and ordered with L07 first")
    results = []
    for lot in lots:
        if lot != "L07" and results[0]["check_status"] != "PASS":
            checks = [{"check": "engineering_prerequisite", "status": "HOLD"}]
        else:
            checks = [execute(name, cmd) for name, cmd in CHECKS[lot]]
            if lot == "L07" and sbom_args and summarize(checks) == "PASS":
                checks.append(execute("python_sbom", [PY, "scripts/generate_python_sbom.py", *sbom_args]))
                if checks[-1]["status"] == "PASS":
                    sbom_path = Path(sbom_args[-1])
                    checks.append(execute("python_supply_chain", [PY, "scripts/audit_python_supply_chain.py",
                                          "--sbom", str(sbom_path), "--output",
                                          str(sbom_path.with_name("python-security-report.json"))]))
            if lot in {"L04", "L05", "L06"}:
                if static_only:
                    checks.append({"check": "native_runtime", "status": "DELEGATED",
                                   "reason": "Separate native CI job or integration step; not executed by static runner"})
                elif summarize(checks) == "PASS":
                    checks.extend(runtime(lot))
        results.append({"lot": lot, "check_status": summarize(checks),
                        "completion_status": "HOLD", "pending": PENDING[lot], "checks": checks})
    status = summarize([{"status": row["check_status"]} for row in results])
    return {"schema_version": 1, "scope": "AVAILABLE_CHECKS_NOT_FORMAL_HOMOLOGATION",
            "mode": "STATIC_ONLY" if static_only else "LOCAL_WITH_DISPOSABLE_RUNTIME",
            "check_status": status, "completion_status": "HOLD", "lots": results}

def output_path(path, root=ROOT):
    """Allow new JSON receipts outside the tree or in its root (CI artifacts only)."""
    path=Path(path)
    if path.is_symlink() or path.exists():
        raise ValueError("output must not overwrite a file or follow a symlink")
    target=path.resolve()
    root=Path(root).resolve()
    if target.suffix != ".json" or not target.parent.is_dir():
        raise ValueError("output must be a JSON file in an existing directory")
    if target.is_relative_to(root) and target.parent != root:
        raise ValueError("output must not be inside repository source directories")
    return target

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--all", action="store_true")
    mode.add_argument("--lots", nargs="+", choices=ORDER)
    parser.add_argument("--static-only", action="store_true")
    parser.add_argument("--ci-identity", action="store_true", help="bind report to current CI checkout and backlog")
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--pip-report", type=Path)
    parser.add_argument("--sbom", type=Path)
    args = parser.parse_args()
    if bool(args.pip_report) != bool(args.sbom):
        parser.error("--pip-report and --sbom must be supplied together")
    try:
        target=output_path(args.report)
        sbom_args=None
        if args.pip_report:
            sbom=output_path(args.sbom)
            security=output_path(sbom.with_name("python-security-report.json"))
            if len({target,sbom,security})!=3:
                raise ValueError("report outputs must have distinct paths")
            sbom_args=["--pip-report",str(args.pip_report.resolve()),"--output",str(sbom)]
    except ValueError as exc:
        parser.error(str(exc))
    report = run(select(args.all, args.lots or []), args.static_only, sbom_args)
    if args.ci_identity:
        commit=os.environ["GITHUB_SHA"]
        if subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()!=commit:
            raise ValueError("CI checkout identity mismatch")
        report.update(commit=commit,run_id=os.environ["GITHUB_RUN_ID"],
                      run_attempt=os.environ["GITHUB_RUN_ATTEMPT"],
                      backlog_sha256=hashlib.sha256((ROOT/"management/AGCKO-PMO-003_BACKLOG_EXECUCAO.json").read_bytes()).hexdigest())
    with target.open("x", encoding="utf-8") as out:
        json.dump(report, out, ensure_ascii=False, indent=2)
        out.write("\n")
    for row in report["lots"]:
        print(f"{row['lot']}: {row['check_status']} | completion {row['completion_status']}")
    print(f"Report: {target}")
    return {"PASS": 0, "FAIL": 1, "HOLD": 2}[report["check_status"]]

if __name__ == "__main__":
    raise SystemExit(main())
