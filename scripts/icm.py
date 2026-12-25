#!/usr/bin/env python3
"""ICM project-state validator. Python 3.11+, standard library only."""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
import tomllib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
STAGE_IDS = [f"{number:02d}" for number in range(10)]
STAGE_TERMINAL = {"complete", "accepted_with_exceptions"}
STAGE_STATUSES = {"not_started", "in_progress", "blocked", *STAGE_TERMINAL}
PHASE_STATUSES = {"planned", "active", "blocked", *STAGE_TERMINAL}
SHA_PATTERN = re.compile(r"^[0-9a-f]{40}$")
PLACEHOLDERS = ("{{", "}}", "REPLACE_ME", "YOUR_GITHUB_USERNAME", "OWNER/REPOSITORY", "TODO", "TBD")


class ICMError(Exception):
    """Invalid or incomplete ICM control record."""


def load_toml(path: Path) -> dict[str, Any]:
    try:
        with path.open("rb") as handle:
            return tomllib.load(handle)
    except FileNotFoundError as exc:
        raise ICMError(f"Required file is missing: {path}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise ICMError(f"Invalid TOML in {path}: {exc}") from exc


def git_output(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=root,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise ICMError(f"Git command failed ({' '.join(args)}): {detail}")
    return result.stdout.strip()


def path_matches(path: str, patterns: list[str]) -> bool:
    normalized = path.replace(chr(92), "/")
    return any(fnmatch.fnmatchcase(normalized, pattern) for pattern in patterns)


def valid_transition(old: str, new: str, *, phase: bool = False) -> bool:
    if old == new:
        return True
    if old in STAGE_TERMINAL:
        return False
    if phase and old == "planned":
        return new in {"active", "blocked"}
    if old == "not_started":
        return new in {"in_progress", "blocked", "complete", "accepted_with_exceptions"}
    if old == "in_progress":
        return new in {"blocked", "complete", "accepted_with_exceptions"}
    if old == "blocked":
        return new in {"in_progress", "complete", "accepted_with_exceptions"}
    return False


def ensure_repo_relative(root: Path, raw_path: str) -> Path:
    relative = Path(raw_path)
    if relative.is_absolute() or ".." in relative.parts:
        raise ICMError(f"Artifact path must remain inside repository: {raw_path}")
    resolved_root = root.resolve()
    resolved_path = (root / relative).resolve()
    if resolved_path != resolved_root and resolved_root not in resolved_path.parents:
        raise ICMError(f"Artifact path escapes repository: {raw_path}")
    return resolved_path


def artifact_is_complete(root: Path, raw_path: str) -> tuple[bool, str]:
    try:
        path = ensure_repo_relative(root, raw_path)
    except ICMError as exc:
        return False, str(exc)
    if not path.is_file():
        return False, f"required artifact does not exist: {raw_path}"
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return False, f"required artifact cannot be read: {raw_path}: {exc}"
    if not content.strip():
        return False, f"required artifact is empty: {raw_path}"
    for marker in PLACEHOLDERS:
        if marker in content:
            return False, f"artifact still contains template placeholder {marker!r}: {raw_path}"
    return True, ""


def validate_project_files(root: Path, errors: list[str]) -> tuple[dict[str, Any], dict[str, Any]]:
    try:
        project_doc = load_toml(root / ".icm" / "project.toml")
        policy_doc = load_toml(root / ".icm" / "policy.toml")
        project = project_doc.get("project", {})
        policy = policy_doc.get("policy", {})
        if project_doc.get("schema_version") != SCHEMA_VERSION:
            errors.append(f".icm/project.toml: schema_version must be {SCHEMA_VERSION}")
        if policy_doc.get("schema_version") != SCHEMA_VERSION:
            errors.append(f".icm/policy.toml: schema_version must be {SCHEMA_VERSION}")
        for key in ("id", "name", "owner", "repository", "default_branch", "active_phase"):
            if not isinstance(project.get(key), str) or not project[key].strip():
                errors.append(f".icm/project.toml: project.{key} must be a non-empty string")
        if project.get("active_phase") and not re.fullmatch(r"\d{2,}", str(project["active_phase"])):
            errors.append(".icm/project.toml: active_phase must be a two-or-more digit phase ID")
        patterns = policy.get("metadata_only_paths")
        if not isinstance(patterns, list) or not patterns or not all(isinstance(item, str) and item for item in patterns):
            errors.append(".icm/policy.toml: metadata_only_paths must be a non-empty list of path globs")
        if not isinstance(policy.get("minimum_non_author_approvals"), int) or policy["minimum_non_author_approvals"] < 1:
            errors.append(".icm/policy.toml: minimum_non_author_approvals must be at least 1")
        if policy.get("require_independent_audit") is not True:
            errors.append(".icm/policy.toml: require_independent_audit must be true")
        return project, policy
    except ICMError as exc:
        errors.append(str(exc))
        return {}, {}


def validate_exception(root: Path, stage: dict[str, Any], errors: list[str], prefix: str) -> None:
    required = ("exception_id", "exception_rationale", "accepted_by", "exception_record")
    missing = [field for field in required if not str(stage.get(field, "")).strip()]
    if missing:
        errors.append(f"{prefix}: accepted_with_exceptions requires {', '.join(missing)}")
        return
    ok, reason = artifact_is_complete(root, str(stage["exception_record"]))
    if not ok:
        errors.append(f"{prefix}: {reason}")


def validate_stages(root: Path, phase: dict[str, Any], errors: list[str]) -> None:
    phase_id = str(phase.get("id", ""))
    if not re.fullmatch(r"\d{2,}", phase_id):
        errors.append(f"phase: invalid ID {phase_id!r}")
    if phase.get("status") not in PHASE_STATUSES:
        errors.append(f"phase {phase_id}: invalid phase status {phase.get('status')!r}")

    stages = phase.get("stages", [])
    if not isinstance(stages, list) or len(stages) != 10:
        errors.append(f"phase {phase_id}: exactly ten lifecycle stages (00–09) are required")
        return
    ids = [str(stage.get("id", "")) for stage in stages]
    if ids != STAGE_IDS:
        errors.append(f"phase {phase_id}: stages must be ordered exactly as {', '.join(STAGE_IDS)}")
        return

    by_id = {str(stage["id"]): stage for stage in stages}
    first_open: str | None = None
    saw_open = False
    saw_exception = False

    for stage_id in STAGE_IDS:
        stage = by_id[stage_id]
        status = stage.get("status")
        prefix = f"phase {phase_id} stage {stage_id}"
        if status not in STAGE_STATUSES:
            errors.append(f"{prefix}: invalid status {status!r}")
            continue
        if status not in STAGE_TERMINAL and first_open is None:
            first_open = stage_id
            saw_open = True
        elif status in STAGE_TERMINAL and saw_open:
            errors.append(f"{prefix}: cannot pass a stage while an earlier stage is open")

        if status == "accepted_with_exceptions":
            saw_exception = True
            validate_exception(root, stage, errors, prefix)

        if status == "complete":
            required = stage.get("required_artifacts", [])
            if not isinstance(required, list) or not required:
                errors.append(f"{prefix}: required_artifacts must contain at least one path")
                continue
            for raw_path in required:
                if not isinstance(raw_path, str):
                    errors.append(f"{prefix}: artifact paths must be strings")
                elif raw_path.startswith(".icm/evidence/"):
                    if not (root / raw_path).is_file():
                        errors.append(f"{prefix}: required evidence file missing: {raw_path}")
                else:
                    ok, reason = artifact_is_complete(root, raw_path)
                    if not ok:
                        errors.append(f"{prefix}: {reason}")

    expected_current = first_open if first_open is not None else "closed"
    if phase.get("current_stage") != expected_current:
        errors.append(f"phase {phase_id}: current_stage must be {expected_current!r}")

    if by_id["09"]["status"] in STAGE_TERMINAL:
        for required_id in ("06", "07", "08"):
            if by_id[required_id]["status"] not in STAGE_TERMINAL:
                errors.append(f"phase {phase_id}: Stage 09 cannot close before Stage {required_id}")

    all_terminal = all(by_id[item]["status"] in STAGE_TERMINAL for item in STAGE_IDS)
    if phase.get("status") == "complete":
        if not all_terminal:
            errors.append(f"phase {phase_id}: complete requires all ten stages to be terminal")
        if saw_exception or any(item["status"] != "complete" for item in stages):
            errors.append(f"phase {phase_id}: use accepted_with_exceptions when any stage has accepted exceptions")
    elif phase.get("status") == "accepted_with_exceptions":
        if not all_terminal or not saw_exception:
            errors.append(f"phase {phase_id}: accepted_with_exceptions requires terminal stages and at least one stage exception")
        if not phase.get("exception_ids") or not str(phase.get("accepted_by", "")).strip():
            errors.append(f"phase {phase_id}: phase exception IDs and accepted_by are required")
        record = str(phase.get("exception_record", "")).strip()
        if not record:
            errors.append(f"phase {phase_id}: phase.exception_record is required")
        else:
            ok, reason = artifact_is_complete(root, record)
            if not ok:
                errors.append(f"phase {phase_id}: {reason}")
    elif all_terminal:
        errors.append(f"phase {phase_id}: all stages are terminal; phase status must be closed")


def load_evidence(root: Path, name: str, section: str, errors: list[str]) -> dict[str, Any]:
    path = root / ".icm" / "evidence" / f"{name}.toml"
    try:
        doc = load_toml(path)
        if doc.get("schema_version") != SCHEMA_VERSION:
            errors.append(f"{path.relative_to(root)}: schema_version must be {SCHEMA_VERSION}")
        record = doc.get(section, {})
        if not isinstance(record, dict):
            errors.append(f"{path.relative_to(root)}: [{section}] table is required")
            return {}
        return record
    except ICMError as exc:
        errors.append(str(exc))
        return {}


def validate_candidate(root: Path, candidate: str, head: str, policy: dict[str, Any], errors: list[str]) -> None:
    try:
        git_output(root, "cat-file", "-e", f"{candidate}^{{commit}}")
        git_output(root, "cat-file", "-e", f"{head}^{{commit}}")
        ancestor = subprocess.run(
            ["git", "merge-base", "--is-ancestor", candidate, head],
            cwd=root, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
        )
        if ancestor.returncode != 0:
            errors.append("candidate_sha must be an ancestor of the current head")
            return
        if candidate == head:
            errors.append("candidate_sha must predate the evidence metadata commit; a candidate cannot attest to itself")
            return
        changed = git_output(root, "diff", "--name-only", f"{candidate}..{head}").splitlines()
        patterns = policy.get("metadata_only_paths", [])
        disallowed = [path for path in changed if not path_matches(path, patterns)]
        if disallowed:
            errors.append("implementation-affecting paths changed after candidate_sha; regenerate evidence: " + ", ".join(disallowed))
    except ICMError as exc:
        errors.append(f"candidate revision validation failed: {exc}")


def validate_evidence(
    root: Path, phase: dict[str, Any], policy: dict[str, Any], head: str | None, errors: list[str]
) -> None:
    stages = {str(item.get("id")): item for item in phase.get("stages", [])}
    implementation = load_evidence(root, "implementation", "implementation", errors)
    verification = load_evidence(root, "verification", "verification", errors)
    audit = load_evidence(root, "audit", "audit", errors)
    remediation = load_evidence(root, "remediation", "remediation", errors)
    records = {
        "implementation": implementation,
        "verification": verification,
        "audit": audit,
        "remediation": remediation,
    }
    active = {name: row for name, row in records.items() if row.get("status") not in (None, "", "not_started")}
    candidate = str(phase.get("candidate_sha", "")).strip()
    needs_evidence = any(stages.get(stage, {}).get("status") == "complete" for stage in ("06", "07", "08", "09"))
    if active or needs_evidence:
        if not SHA_PATTERN.fullmatch(candidate):
            errors.append("phase.candidate_sha must be a full 40-character lowercase Git commit SHA")
        for name, record in active.items():
            if record.get("candidate_sha") != candidate:
                errors.append(f".icm/evidence/{name}.toml: candidate_sha must match the phase candidate SHA")

    if stages.get("06", {}).get("status") == "complete":
        if implementation.get("status") != "complete" or not str(implementation.get("author", "")).strip():
            errors.append("Stage 06 requires completed implementation evidence with an author")
        if verification.get("status") != "passed" or not verification.get("commands") or not verification.get("results"):
            errors.append("Stage 06 requires passed verification evidence with commands and results")

    if stages.get("07", {}).get("status") == "complete":
        author = str(implementation.get("author", "")).strip()
        reviewer = str(audit.get("reviewer", "")).strip()
        if audit.get("status") != "completed" or not reviewer or audit.get("independent") is not True:
            errors.append("Stage 07 requires completed independent audit evidence and a reviewer")
        if author and reviewer and author.casefold() == reviewer.casefold():
            errors.append("Stage 07 reviewer must be different from implementation author")
        if not isinstance(audit.get("open_findings"), int) or audit.get("open_findings", -1) < 0:
            errors.append("Stage 07 audit.open_findings must be a non-negative integer")

    if stages.get("08", {}).get("status") == "complete":
        finding_count = audit.get("open_findings", 0)
        remediation_status = remediation.get("status")
        if finding_count == 0 and remediation_status not in {"not_required", "verified"}:
            errors.append("Stage 08 requires not_required or verified remediation when audit found no issues")
        if finding_count > 0 and remediation_status != "verified":
            errors.append("Stage 08 requires verified remediation for open audit findings")
        if remediation_status == "verified":
            if remediation.get("open_findings") != 0 or not str(remediation.get("verified_by", "")).strip():
                errors.append("Stage 08 verified remediation requires zero open findings and verified_by")
            verifier = str(remediation.get("verified_by", "")).strip()
            author = str(implementation.get("author", "")).strip()
            if verifier and author and verifier.casefold() == author.casefold():
                errors.append("Stage 08 remediation verifier must be independent of implementation author")

    if active or needs_evidence:
        if candidate and SHA_PATTERN.fullmatch(candidate) and head:
            validate_candidate(root, candidate, head, policy, errors)


def read_base_phase(root: Path, base: str, project: dict[str, Any]) -> tuple[dict[str, Any] | None, dict[str, Any] | None, str | None]:
    try:
        project_doc = tomllib.loads(git_output(root, "show", f"{base}:.icm/project.toml"))
        base_project = project_doc.get("project", {})
        base_active = str(base_project.get("active_phase", ""))
        phase_doc = tomllib.loads(git_output(root, "show", f"{base}:.icm/phases/phase-{base_active}.toml"))
        base_phase = phase_doc.get("phase", {})
        base_phase["stages"] = phase_doc.get("stages", [])
        return base_project, base_phase, None
    except (ICMError, tomllib.TOMLDecodeError):
        return None, None, "base ICM state unavailable; transition comparison was skipped"


def validate_transitions(
    base_project: dict[str, Any], base_phase: dict[str, Any] | None,
    project: dict[str, Any], phase: dict[str, Any], errors: list[str],
) -> None:
    old_active = str(base_project.get("active_phase", ""))
    new_active = str(project.get("active_phase", ""))
    if old_active and new_active and new_active < old_active:
        errors.append("project.active_phase cannot move backwards")
    if old_active and new_active and new_active > old_active:
        if base_phase and base_phase.get("status") not in STAGE_TERMINAL:
            errors.append("cannot activate a new phase before the previous phase is closed")
        return
    if base_phase is None or str(base_phase.get("id")) != str(phase.get("id")):
        return
    old_status, new_status = str(base_phase.get("status")), str(phase.get("status"))
    if not valid_transition(old_status, new_status, phase=True):
        errors.append(f"invalid phase transition: {old_status} -> {new_status}")
    old_stages = {str(row.get("id")): row for row in base_phase.get("stages", [])}
    new_stages = {str(row.get("id")): row for row in phase.get("stages", [])}
    for stage_id in STAGE_IDS:
        if stage_id in old_stages and stage_id in new_stages:
            old = str(old_stages[stage_id].get("status"))
            new = str(new_stages[stage_id].get("status"))
            if not valid_transition(old, new):
                errors.append(f"invalid stage {stage_id} transition: {old} -> {new}")


def validate_repository(root: Path, *, base_ref: str | None = None, head_ref: str | None = None) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    project, policy = validate_project_files(root, errors)
    phase: dict[str, Any] = {}
    active_phase = str(project.get("active_phase", ""))
    if active_phase:
        phase_path = root / ".icm" / "phases" / f"phase-{active_phase}.toml"
        try:
            phase_doc = load_toml(phase_path)
            if phase_doc.get("schema_version") != SCHEMA_VERSION:
                errors.append(f"{phase_path.relative_to(root)}: schema_version must be {SCHEMA_VERSION}")
            phase = phase_doc.get("phase", {})
            phase["stages"] = phase_doc.get("stages", [])
            if phase.get("id") != active_phase:
                errors.append(f"{phase_path.relative_to(root)}: phase.id must equal active_phase")
            validate_stages(root, phase, errors)
            for previous in (root / ".icm" / "phases").glob("phase-*.toml"):
                previous_id = previous.stem.removeprefix("phase-")
                if previous_id < active_phase:
                    previous_doc = load_toml(previous)
                    if previous_doc.get("phase", {}).get("status") not in STAGE_TERMINAL:
                        errors.append(f"{previous.relative_to(root)} must be closed before activating phase {active_phase}")
        except ICMError as exc:
            errors.append(str(exc))

    if project and phase and policy:
        if base_ref:
            base_project, base_phase, warning = read_base_phase(root, base_ref, project)
            if warning:
                warnings.append(warning)
            elif base_project is not None:
                validate_transitions(base_project, base_phase, project, phase, errors)
        validate_evidence(root, phase, policy, head_ref, errors)

    return {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "passed": not errors,
        "project": project.get("name"),
        "repository": project.get("repository"),
        "active_phase": active_phase,
        "phase_status": phase.get("status"),
        "current_stage": phase.get("current_stage"),
        "candidate_sha": phase.get("candidate_sha") or None,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate ICM project state and revision-bound evidence.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    validator = subparsers.add_parser("validate")
    validator.add_argument("--base", help="base commit SHA for transition validation")
    validator.add_argument("--head", help="candidate head commit SHA")
    validator.add_argument("--report", type=Path, help="write JSON validation report")
    args = parser.parse_args()

    if sys.version_info < (3, 11):
        print("ICM requires Python 3.11 or newer.", file=sys.stderr)
        return 2
    root = Path(__file__).resolve().parents[1]
    head = args.head
    if not head:
        try:
            head = git_output(root, "rev-parse", "HEAD")
        except ICMError:
            head = None
    report = validate_repository(root, base_ref=args.base, head_ref=head)
    output = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(output, encoding="utf-8")
    print(output, end="")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
