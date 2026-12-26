#!/usr/bin/env python3
"""Small, dependency-free ICM run manager.

Python 3.11+ and Git are required. This validates recorded workflow evidence;
it does not authenticate a human identity or replace GitHub branch protection.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - clear runtime error on old Python
    tomllib = None  # type: ignore[assignment]

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = Path(".icm/config.toml")
RUNS_DIR = Path(".icm/runs")
TEMPLATE_DIR = Path("templates/stages")
RUN_ID_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
LOGIN_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")

STAGES = (
    "01-select",
    "02-research",
    "03-investigate",
    "04-plan",
    "05-implement",
    "06-audit",
    "07-remediate",
    "08-verify",
    "09-deliver",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    "01-select": (
        "Request and objective", "Scope and exclusions", "Requirements and success criteria",
        "Risk and security applicability", "Open decisions", "Human decision",
    ),
    "02-research": (
        "Research questions", "Sources and evidence", "Findings", "Research disposition",
    ),
    "03-investigate": (
        "Current-state evidence", "Affected components and ownership", "Invariants and boundaries",
        "Failure and concurrency analysis", "Conclusion",
    ),
    "04-plan": (
        "Proposed change", "Requirements traceability", "Design and contracts",
        "Security and risk controls", "Tests and verification", "Definition of done",
        "Rollout and recovery", "Owner decision",
    ),
    "05-implement": (
        "Delivered changes", "Implementation contributors", "Plan conformance", "Commands and test evidence",
        "Dependencies and supply chain", "Known limitations",
    ),
    "06-audit": (
        "Audit basis", "Requirement and evidence matrix", "Findings", "Residual risk",
        "Audit outcome", "Human review attestation",
    ),
    "07-remediate": (
        "Finding disposition", "Corrections made", "Implementation change decision",
        "Regression evidence", "Remaining risk",
    ),
    "08-verify": (
        "Candidate revision", "Required gates", "Commands and results",
        "Unavailable or unexecuted checks", "Verification outcome",
    ),
    "09-deliver": (
        "Delivered scope", "Requirements disposition", "Audit and verification references",
        "Approvals actually received", "Release and integration handoff", "Final status",
    ),
}

PLACEHOLDERS = (
    "[todo]", "[tbd]", "[describe", "[write", "replace me", "{{", "<fill in", "<!-- todo:", "todo:",
)


class ICMError(Exception):
    """Expected validation or workflow error."""


def fail(message: str) -> None:
    raise ICMError(message)


def run_git(root: Path, *args: str, binary: bool = False) -> str | bytes:
    result = subprocess.run(
        ["git", *args], cwd=root, check=False, capture_output=True,
        text=not binary, encoding=None if binary else "utf-8", timeout=30,
    )
    if result.returncode != 0:
        detail = result.stderr if binary else (result.stderr.strip() or result.stdout.strip())
        if isinstance(detail, bytes):
            detail = detail.decode("utf-8", errors="replace")
        fail(f"git {' '.join(args)} failed: {detail}")
    return result.stdout


def git_head(root: Path) -> str:
    value = str(run_git(root, "rev-parse", "HEAD")).strip()
    if not SHA_RE.fullmatch(value):
        fail("Git returned an invalid HEAD commit SHA")
    return value


def ensure_clean(root: Path) -> None:
    status = str(run_git(root, "status", "--porcelain", "--untracked-files=all"))
    if status.strip():
        fail("working tree must be clean before an ICM transition; commit the current evidence first")


def load_config(root: Path) -> dict[str, Any]:
    if tomllib is None:
        fail("Python 3.11 or newer is required (tomllib is unavailable)")
    path = root / CONFIG_PATH
    if not path.is_file():
        fail(f"missing ICM configuration: {CONFIG_PATH.as_posix()}")
    try:
        with path.open("rb") as handle:
            config = tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        fail(f"invalid ICM configuration: {exc}")
    if config.get("schema_version") != 1:
        fail("unsupported .icm/config.toml schema_version; expected 1")
    project = config.get("project")
    if not isinstance(project, dict) or not isinstance(project.get("slug"), str):
        fail(".icm/config.toml must define [project].slug")
    layout = config.get("layout", {})
    if layout.get("runs_dir", RUNS_DIR.as_posix()) != RUNS_DIR.as_posix():
        fail("this ICM release requires layout.runs_dir = '.icm/runs'")
    return config


def run_directory(root: Path, run_id: str) -> Path:
    if not RUN_ID_RE.fullmatch(run_id):
        fail("run ID must be a lowercase slug (1–63 characters; letters, digits and hyphens)")
    directory = root / RUNS_DIR / run_id
    for component in (root / ".icm", root / RUNS_DIR, directory):
        if component.is_symlink():
            fail(f"run directory path must not contain symbolic links: {component.relative_to(root)}")
    return directory


def safe_run_file(root: Path, run_id: str, relative: str) -> Path:
    candidate = Path(relative)
    if candidate.is_absolute() or ".." in candidate.parts:
        fail(f"artifact path must be relative and traversal-free: {relative}")
    directory = run_directory(root, run_id).resolve()
    path = (root / candidate).resolve()
    try:
        path.relative_to(directory)
    except ValueError:
        fail(f"artifact must remain inside the run directory: {relative}")
    current = root
    for part in candidate.parts:
        current = current / part
        if current.is_symlink():
            fail(f"artifact path must not traverse a symbolic link: {relative}")
    return path


def read_manifest(root: Path, run_id: str) -> dict[str, Any]:
    path = run_directory(root, run_id) / "run.json"
    if not path.is_file() or path.is_symlink():
        fail(f"run manifest not found or is not a regular file: {path.relative_to(root)}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"cannot read run manifest: {exc}")
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        fail("unsupported or malformed run manifest")
    if data.get("run_id") != run_id:
        fail("run manifest ID does not match its directory")
    return data


def atomic_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(data, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
    except OSError:
        try:
            os.unlink(temp_name)
        except OSError:
            pass
        raise


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


# Stage report iterations are one-based in both the run manifest and file paths.
def artifact_path(run_id: str, stage: str, iteration: int) -> str:
    return f"{RUNS_DIR.as_posix()}/{run_id}/stages/{stage}-{iteration:02d}.md"


def stage_template(root: Path, stage: str) -> str:
    path = root / TEMPLATE_DIR / f"{stage}.md"
    if not path.is_file():
        fail(f"missing stage template: {path.relative_to(root)}")
    return path.read_text(encoding="utf-8")


def committed_blob(root: Path, relative: str, revision: str = "HEAD") -> bytes:
    result = subprocess.run(
        ["git", "show", f"{revision}:{relative}"],
        cwd=root, check=False, capture_output=True, timeout=30,
    )
    if result.returncode != 0:
        fail(f"artifact is not present at {revision}: {relative}")
    return result.stdout


def decision_value(content: str, field: str, allowed: tuple[str, ...]) -> str:
    matches = re.findall(rf"^{re.escape(field)}:\s*([a-z_]+)\s*$", content, flags=re.MULTILINE)
    if len(matches) != 1 or matches[0] not in allowed:
        choices = "|".join(allowed)
        fail(f"stage report must contain exactly one machine-readable `{field}: {choices}` decision")
    return matches[0]


def validate_report(root: Path, run_id: str, stage: str, relative: str) -> str:
    path = safe_run_file(root, run_id, relative)
    if not path.is_file():
        fail(f"stage report is missing: {relative}")
    content = path.read_text(encoding="utf-8")
    lower = content.lower()
    for placeholder in PLACEHOLDERS:
        if placeholder in lower:
            fail(f"stage report still contains a template placeholder ({placeholder}): {relative}")
    missing = [heading for heading in REQUIRED_HEADINGS[stage] if f"## {heading}" not in content]
    if missing:
        fail(f"stage report {relative} is missing required headings: {', '.join(missing)}")
    committed = committed_blob(root, relative)
    if committed != content.encode("utf-8"):
        fail(f"stage report must be committed unchanged before completion: {relative}")
    return hashlib.sha256(committed).hexdigest()


def changed_paths(root: Path, base_sha: str, head_sha: str) -> list[str]:
    return str(run_git(root, "diff", "--name-only", f"{base_sha}..{head_sha}")).splitlines()


def allowed_post_candidate_changes(root: Path, candidate_sha: str, run_id: str) -> None:
    if not candidate_sha or not SHA_RE.fullmatch(candidate_sha):
        fail("candidate SHA is missing or malformed")
    run_git(root, "cat-file", "-e", f"{candidate_sha}^{{commit}}")
    result = subprocess.run(
        ["git", "merge-base", "--is-ancestor", candidate_sha, git_head(root)],
        cwd=root, check=False, capture_output=True, timeout=30,
    )
    if result.returncode != 0:
        fail("current HEAD is not a descendant of the recorded implementation candidate")
    changed = changed_paths(root, candidate_sha, "HEAD")
    prefix = f"{RUNS_DIR.as_posix()}/{run_id}/"
    unexpected = [path for path in changed if not path.startswith(prefix)]
    if unexpected:
        fail("implementation changed after its candidate revision; remediation must record a new candidate: " + ", ".join(unexpected))


def next_stage(stage: str, outcome: str | None, implementation_changed: bool | None) -> str | None:
    index = STAGES.index(stage)
    if stage == "09-deliver":
        return None
    if stage == "07-remediate":
        return "06-audit" if implementation_changed else "08-verify"
    if stage == "08-verify":
        return "09-deliver" if outcome == "pass" else "07-remediate"
    return STAGES[index + 1]


def current_artifact(data: dict[str, Any]) -> str:
    value = data.get("next_artifact")
    if not isinstance(value, str):
        fail("manifest has no pending stage artifact")
    return value


def command_template_check(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    config = load_config(root)
    failures: list[str] = []
    for stage in STAGES:
        template = root / TEMPLATE_DIR / f"{stage}.md"
        if not template.is_file():
            failures.append(f"missing stage template: {template.relative_to(root)}")
            continue
        for heading in REQUIRED_HEADINGS[stage]:
            if f"## {heading}" not in template.read_text(encoding="utf-8"):
                failures.append(f"{stage} template missing required heading: {heading}")
    if config.get("template", {}).get("mode") is True:
        if config.get("project", {}).get("slug") != "your-project":
            failures.append("template mode requires the placeholder project slug 'your-project'")
    if failures:
        for failure in failures:
            print(f"ICM TEMPLATE VIOLATION: {failure}", file=sys.stderr)
        return 1
    print(f"ICM template contract passed (v{config.get('template', {}).get('version', 'unknown')}, {len(STAGES)} stages, project={config['project']['slug']}).")
    return 0


def command_init(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    config = load_config(root)
    if config.get("template", {}).get("mode") is True:
        fail("this repository is still in template mode; set template.mode = false and configure the project before initializing runs")
    ensure_clean(root)
    if not LOGIN_RE.fullmatch(args.actor_login):
        fail("actor login must be a valid GitHub-style login or a short local identifier")
    if not args.title.strip():
        fail("run title cannot be empty")
    directory = run_directory(root, args.run_id)
    if directory.exists():
        fail(f"run already exists: {args.run_id}")
    revision = git_head(root)
    directory.mkdir(parents=True)
    first = artifact_path(args.run_id, STAGES[0], 1)
    report = safe_run_file(root, args.run_id, first)
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(stage_template(root, STAGES[0]), encoding="utf-8", newline="\n")
    data = {
        "schema_version": 1,
        "run_id": args.run_id,
        "title": args.title.strip(),
        "change_type": args.change_type,
        "risk": args.risk,
        "security_relevant": args.security_relevant == "yes",
        "project_slug": config["project"]["slug"],
        "base_sha": revision,
        "candidate_sha": None,
        "status": "in_progress",
        "current_stage": STAGES[0],
        "next_artifact": first,
        "created_at": utc_now(),
        "events": [],
    }
    atomic_json(directory / "run.json", data)
    print(f"Initialized ICM run '{args.run_id}' at {revision}; complete {STAGES[0]} in {first}.")
    return 0


def command_status(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    data = read_manifest(root, args.run_id)
    print(f"Run: {data['run_id']}\nTitle: {data['title']}\nStatus: {data['status']}\nCurrent stage: {data['current_stage']}\nNext artifact: {data.get('next_artifact') or 'none'}\nCandidate SHA: {data.get('candidate_sha') or 'not established'}\nCompleted events: {len(data['events'])}")
    return 0


def command_complete(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    config = load_config(root)
    ensure_clean(root)
    data = read_manifest(root, args.run_id)
    if data.get("status") != "in_progress":
        fail("run is already complete; create a new run for additional work")
    stage = data.get("current_stage")
    if stage not in STAGES:
        fail("manifest current_stage is invalid")
    if not LOGIN_RE.fullmatch(args.actor_login):
        fail("actor login must be a valid GitHub-style login or a short local identifier")
    if args.actor_kind not in ("human", "agent", "automation"):
        fail("actor kind must be human, agent or automation")
    implementation_changed_here = stage == "05-implement" or (
        stage == "07-remediate" and args.implementation_changed == "yes"
    )
    if args.implementation_contributor and not implementation_changed_here:
        fail("--implementation-contributor is only valid for Stage 05 or code-changing Stage 07 remediation")
    implementation_contributors: list[str] = []
    if implementation_changed_here:
        for login in [args.actor_login, *(args.implementation_contributor or [])]:
            if not LOGIN_RE.fullmatch(login):
                fail(f"invalid implementation contributor login: {login!r}")
            if login.casefold() not in {item.casefold() for item in implementation_contributors}:
                implementation_contributors.append(login)
    if args.audit_outcome is not None and stage != "06-audit":
        fail("--audit-outcome is only valid for 06-audit")
    if args.implementation_changed is not None and stage != "07-remediate":
        fail("--implementation-changed is only valid for 07-remediate")
    if args.result is not None and stage != "08-verify":
        fail("--result is only valid for 08-verify")
    if stage == "06-audit" and args.audit_outcome not in ("pass", "findings"):
        fail("06-audit requires --audit-outcome pass|findings")
    if stage == "07-remediate" and args.implementation_changed not in ("yes", "no"):
        fail("07-remediate requires --implementation-changed yes|no")
    if stage == "08-verify" and args.result not in ("pass", "fail"):
        fail("08-verify requires --result pass|fail")

    relative = data.get("next_artifact")
    if not isinstance(relative, str):
        fail("manifest next_artifact is missing")
    digest = validate_report(root, args.run_id, stage, relative)
    report_content = safe_run_file(root, args.run_id, relative).read_text(encoding="utf-8")
    if stage == "06-audit":
        recorded_decision = decision_value(report_content, "decision", ("pass", "findings"))
        if recorded_decision != args.audit_outcome:
            fail("--audit-outcome does not match the machine-readable decision in the audit report")
    if stage == "07-remediate":
        recorded_change = decision_value(report_content, "implementation_changed", ("yes", "no"))
        if recorded_change != args.implementation_changed:
            fail("--implementation-changed does not match the machine-readable decision in the remediation report")
    if stage == "08-verify":
        recorded_result = decision_value(report_content, "result", ("pass", "fail"))
        if recorded_result != args.result:
            fail("--result does not match the machine-readable decision in the verification report")

    implementation_actors: set[str] = set()
    for prior_event in data["events"]:
        if prior_event.get("stage") == "05-implement" or (
            prior_event.get("stage") == "07-remediate" and prior_event.get("implementation_changed") is True
        ):
            declared = prior_event.get("implementation_contributors") or [prior_event["actor"]["login"]]
            implementation_actors.update(login.casefold() for login in declared if isinstance(login, str))
    if stage == "06-audit":
        if args.actor_kind != "human":
            fail("Stage 06 must be performed by a human reviewer")
        if args.actor_login.casefold() in implementation_actors:
            fail("Stage 06 reviewer must differ from every declared implementation actor")
    candidate_sha = data.get("candidate_sha")
    if stage == "05-implement":
        candidate_sha = git_head(root)
    elif stage == "07-remediate" and args.implementation_changed == "yes":
        if not candidate_sha:
            fail("cannot record a remediation candidate before Stage 05")
        previous = str(candidate_sha)
        candidate_sha = git_head(root)
        if previous == candidate_sha:
            fail("implementation_changed=yes requires a new implementation commit")
        changed = changed_paths(root, previous, candidate_sha)
        prefix = f"{RUNS_DIR.as_posix()}/{args.run_id}/"
        if not any(not path.startswith(prefix) for path in changed):
            fail("implementation_changed=yes requires a committed path change outside this run's evidence directory")
    elif candidate_sha:
        allowed_post_candidate_changes(root, str(candidate_sha), args.run_id)

    revision = git_head(root)
    if not is_descendant(root, data["base_sha"], revision):
        fail("current revision is not a descendant of the run's immutable base SHA")
    next_value = next_stage(stage, args.result, args.implementation_changed == "yes" if args.implementation_changed else False)
    event: dict[str, Any] = {
        "sequence": len(data["events"]) + 1,
        "stage": stage,
        "artifact": relative,
        "artifact_sha256": digest,
        "revision": revision,
        "actor": {"login": args.actor_login, "kind": args.actor_kind},
        "completed_at": utc_now(),
        "candidate_sha": candidate_sha,
    }
    if implementation_changed_here:
        event["implementation_contributors"] = implementation_contributors
    if stage == "06-audit":
        event["outcome"] = args.audit_outcome
    if stage == "07-remediate":
        event["implementation_changed"] = args.implementation_changed == "yes"
    if stage == "08-verify":
        event["outcome"] = args.result
    data["events"].append(event)
    data["candidate_sha"] = candidate_sha
    data["current_stage"] = next_value
    data["status"] = "ready_for_integration" if next_value is None else "in_progress"
    if next_value is None:
        data["next_artifact"] = None
    else:
        iteration = sum(1 for prior in data["events"] if prior["stage"] == next_value) + 1
        next_relative = artifact_path(args.run_id, next_value, iteration)
        data["next_artifact"] = next_relative
        next_path = safe_run_file(root, args.run_id, next_relative)
        next_path.parent.mkdir(parents=True, exist_ok=True)
        next_path.write_text(stage_template(root, next_value), encoding="utf-8", newline="\n")
    data["updated_at"] = utc_now()
    atomic_json(run_directory(root, args.run_id) / "run.json", data)
    print(f"Completed {stage}; next stage: {next_value or 'none'}; run status: {data['status']}.")
    return 0


def is_descendant(root: Path, ancestor: str, descendant: str) -> bool:
    result = subprocess.run(
        ["git", "merge-base", "--is-ancestor", ancestor, descendant],
        cwd=root, check=False, capture_output=True, timeout=30,
    )
    return result.returncode == 0


def validate_manifest(root: Path, run_id: str, config: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    try:
        data = read_manifest(root, run_id)
    except ICMError as exc:
        return [str(exc)]
    if data.get("schema_version") != 1:
        return ["unsupported schema_version"]
    if data.get("project_slug") != config.get("project", {}).get("slug"):
        errors.append("run project slug does not match current project configuration")
    base_sha = data.get("base_sha")
    if not isinstance(base_sha, str) or not SHA_RE.fullmatch(base_sha):
        errors.append("base_sha is missing or malformed")
    else:
        try:
            run_git(root, "cat-file", "-e", f"{base_sha}^{{commit}}")
            base_ancestry = subprocess.run(
                ["git", "merge-base", "--is-ancestor", base_sha, git_head(root)],
                cwd=root, check=False, capture_output=True, timeout=30,
            )
            if base_ancestry.returncode != 0:
                errors.append("current HEAD does not descend from the immutable run base SHA")
        except ICMError as exc:
            errors.append(f"base_sha is not available in Git history: {exc}")
    events = data.get("events")
    if not isinstance(events, list) or len(events) > 128:
        return errors + ["events must be an array with no more than 128 entries"]
    expected_stage: str | None = STAGES[0]
    candidate_sha: str | None = None
    implementation_actors: set[str] = set()
    previous_revision: str | None = None
    for index, event in enumerate(events):
        if not isinstance(event, dict):
            errors.append(f"event {index} is not an object")
            break
        stage = event.get("stage")
        if stage not in STAGES or stage != expected_stage:
            errors.append(f"event {index} is out of order; expected {expected_stage}, got {stage}")
            break
        if event.get("sequence") != index + 1:
            errors.append(f"event {index} has an invalid sequence number")
            break
        actor = event.get("actor")
        if not isinstance(actor, dict) or not isinstance(actor.get("login"), str) or actor.get("kind") not in ("human", "agent", "automation"):
            errors.append(f"event {index} has invalid actor attribution")
            break
        revision = event.get("revision")
        if not isinstance(revision, str) or not SHA_RE.fullmatch(revision):
            errors.append(f"event {index} has invalid revision")
            break
        if not isinstance(actor.get("login"), str) or not LOGIN_RE.fullmatch(actor["login"]):
            errors.append(f"event {index} has invalid actor login")
            break
        try:
            run_git(root, "cat-file", "-e", f"{revision}^{{commit}}")
        except ICMError:
            errors.append(f"event {index} revision is missing from Git history")
            break
        if previous_revision is not None:
            chain = subprocess.run(
                ["git", "merge-base", "--is-ancestor", previous_revision, revision],
                cwd=root, check=False, capture_output=True, timeout=30,
            )
            if chain.returncode != 0:
                errors.append(f"event {index} revision does not descend from the preceding ICM revision")
                break
        previous_revision = revision
        ancestry = subprocess.run(["git", "merge-base", "--is-ancestor", revision, git_head(root)], cwd=root, check=False, capture_output=True, timeout=30)
        if ancestry.returncode != 0:
            errors.append(f"event {index} revision is not an ancestor of current HEAD")
            break
        if stage == "05-implement":
            contributors = event.get("implementation_contributors")
            if not isinstance(contributors, list) or not contributors:
                errors.append(f"event {index} must record every implementation contributor")
                break
            normalized = [item.casefold() for item in contributors if isinstance(item, str) and LOGIN_RE.fullmatch(item)]
            if len(normalized) != len(contributors) or len(set(normalized)) != len(normalized):
                errors.append(f"event {index} has invalid or duplicate implementation contributor logins")
                break
            if actor["login"].casefold() not in normalized:
                errors.append(f"event {index} implementation contributors must include the Stage 05 actor")
                break
            candidate_sha = revision
            implementation_actors.update(normalized)
        elif stage == "07-remediate":
            previous_candidate = candidate_sha
            if event.get("implementation_changed") is True:
                if not previous_candidate:
                    errors.append(f"event {index} claims remediation before an implementation candidate")
                    break
                prefix = f"{RUNS_DIR.as_posix()}/{run_id}/"
                changed = changed_paths(root, previous_candidate, revision)
                implementation_paths = [path for path in changed if not path.startswith(prefix)]
                if not implementation_paths:
                    errors.append(f"event {index} claims implementation changed but records no non-run path change")
                    break
                contributors = event.get("implementation_contributors")
                if not isinstance(contributors, list) or not contributors:
                    errors.append(f"event {index} must record every remediation implementation contributor")
                    break
                normalized = [item.casefold() for item in contributors if isinstance(item, str) and LOGIN_RE.fullmatch(item)]
                if len(normalized) != len(contributors) or len(set(normalized)) != len(normalized):
                    errors.append(f"event {index} has invalid or duplicate remediation contributor logins")
                    break
                if actor["login"].casefold() not in normalized:
                    errors.append(f"event {index} remediation contributors must include the Stage 07 actor")
                    break
                candidate_sha = revision
                implementation_actors.update(normalized)
            elif event.get("implementation_changed") is False:
                if event.get("implementation_contributors") not in (None, []):
                    errors.append(f"event {index} cannot declare implementation contributors when no implementation changed")
                    break
            else:
                errors.append(f"event {index} must state whether implementation changed")
                break
        if stage == "06-audit":
            if actor.get("kind") != "human" or actor["login"].casefold() in implementation_actors:
                errors.append(f"event {index} does not satisfy independent human audit attribution")
                break
            if event.get("outcome") not in ("pass", "findings"):
                errors.append(f"event {index} has invalid audit outcome")
                break
        if stage == "08-verify" and event.get("outcome") not in ("pass", "fail"):
            errors.append(f"event {index} has invalid verification outcome")
            break
        relative = event.get("artifact")
        digest = event.get("artifact_sha256")
        stage_iteration = sum(1 for prior in events[:index] if isinstance(prior, dict) and prior.get("stage") == stage) + 1
        expected_relative = artifact_path(run_id, stage, stage_iteration)
        if relative != expected_relative:
            errors.append(f"event {index} artifact path does not match its stage iteration; expected {expected_relative}")
            break
        if not isinstance(relative, str) or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            errors.append(f"event {index} has invalid artifact reference or digest")
            break
        try:
            safe_run_file(root, run_id, relative)
            content = committed_blob(root, relative, revision)
        except ICMError as exc:
            errors.append(f"event {index} artifact cannot be verified at its recorded revision: {exc}")
            break
        if hashlib.sha256(content).hexdigest() != digest:
            errors.append(f"event {index} artifact digest does not match committed content")
            break
        try:
            report_text = content.decode("utf-8")
        except UnicodeDecodeError:
            errors.append(f"event {index} artifact is not UTF-8 text")
            break
        if any(marker in report_text.lower() for marker in PLACEHOLDERS):
            errors.append(f"event {index} artifact still contains template placeholders")
            break
        if stage in REQUIRED_HEADINGS:
            missing_headings = [heading for heading in REQUIRED_HEADINGS[stage] if f"## {heading}" not in report_text]
            if missing_headings:
                errors.append(f"event {index} artifact is missing required headings: {', '.join(missing_headings)}")
                break
        try:
            if stage == "06-audit" and decision_value(report_text, "decision", ("pass", "findings")) != event.get("outcome"):
                errors.append(f"event {index} audit decision differs from its report")
                break
            if stage == "07-remediate":
                expected_change = "yes" if event.get("implementation_changed") is True else "no"
                if decision_value(report_text, "implementation_changed", ("yes", "no")) != expected_change:
                    errors.append(f"event {index} remediation decision differs from its report")
                    break
            if stage == "08-verify" and decision_value(report_text, "result", ("pass", "fail")) != event.get("outcome"):
                errors.append(f"event {index} verification decision differs from its report")
                break
        except ICMError as exc:
            errors.append(f"event {index} has an invalid machine-readable decision: {exc}")
            break
        if stage == "05-implement" and candidate_sha != event.get("candidate_sha"):
            errors.append(f"event {index} candidate SHA does not match implementation revision")
            break
        if stage == "07-remediate" and candidate_sha != event.get("candidate_sha"):
            errors.append(f"event {index} candidate SHA does not match remediation decision")
            break
        if stage not in ("05-implement", "07-remediate") and event.get("candidate_sha") != candidate_sha:
            errors.append(f"event {index} references a different implementation candidate")
            break
        expected_stage = next_stage(stage, event.get("outcome"), event.get("implementation_changed"))

    expected_status = "ready_for_integration" if expected_stage is None else "in_progress"
    if data.get("current_stage") != expected_stage:
        errors.append("current_stage does not match the event history")
    if data.get("status") != expected_status:
        errors.append("status does not match the event history")
    if data.get("candidate_sha") != candidate_sha:
        errors.append("manifest candidate_sha does not match the event history")
    if expected_stage is None:
        if not events or not isinstance(events[-1], dict) or events[-1].get("stage") != "09-deliver":
            errors.append("ready_for_integration requires a completed delivery stage")
        if not any(
            isinstance(event, dict) and event.get("stage") == "08-verify" and event.get("outcome") == "pass"
            for event in events
        ):
            errors.append("delivery requires a passing verification event")
    if candidate_sha:
        try:
            allowed_post_candidate_changes(root, candidate_sha, run_id)
        except ICMError as exc:
            errors.append(str(exc))
    if expected_stage is None:
        if data.get("next_artifact") is not None:
            errors.append("completed run must not retain a next_artifact")
    else:
        next_iteration = sum(1 for event in events if isinstance(event, dict) and event.get("stage") == expected_stage) + 1
        expected_next_artifact = artifact_path(run_id, expected_stage, next_iteration)
        if data.get("next_artifact") != expected_next_artifact:
            errors.append(f"next_artifact does not match current stage; expected {expected_next_artifact}")
        else:
            try:
                pending = safe_run_file(root, run_id, expected_next_artifact)
                if not pending.is_file():
                    errors.append("next_artifact does not exist")
            except (ICMError, TypeError):
                errors.append("next_artifact path is invalid")
    return errors


def command_validate(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    config = load_config(root)
    if not (root / RUNS_DIR).is_dir():
        print("No ICM runs directory found; nothing to validate.")
        return 0
    if args.run_id:
        ids = [args.run_id]
    else:
        ids = sorted(path.name for path in (root / RUNS_DIR).iterdir() if path.is_dir())
    failures = 0
    for run_id in ids:
        try:
            errors = validate_manifest(root, run_id, config)
        except ICMError as exc:
            errors = [str(exc)]
        if errors:
            failures += 1
            for error in errors:
                print(f"ICM VIOLATION [{run_id}]: {error}", file=sys.stderr)
        else:
            data = read_manifest(root, run_id)
            print(f"ICM PASS [{run_id}]: {data['status']} ({len(data['events'])} completed stage events)")
    if failures:
        return 1
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="ICM: evidence-based engineering lifecycle manager")
    parser.add_argument("--root", default=".", help=argparse.SUPPRESS)
    commands = parser.add_subparsers(dest="command", required=True)

    check = commands.add_parser("template-check", help="validate the reusable ICM template structure")
    check.set_defaults(func=command_template_check)

    init = commands.add_parser("init", help="create a new ICM run and its first stage report")
    init.add_argument("--run-id", required=True)
    init.add_argument("--title", required=True)
    init.add_argument("--change-type", choices=("feature", "bugfix", "security", "refactor", "migration", "documentation", "operations"), default="feature")
    init.add_argument("--risk", choices=("low", "medium", "high", "critical"), default="medium")
    init.add_argument("--security-relevant", choices=("yes", "no"), default="yes")
    init.add_argument("--actor-login", required=True)
    init.add_argument("--actor-kind", choices=("human", "agent", "automation"), default="human")
    init.set_defaults(func=command_init)

    status = commands.add_parser("status", help="show the current stage of an ICM run")
    status.add_argument("--run-id", required=True)
    status.set_defaults(func=command_status)

    complete = commands.add_parser("complete", help="record a stage transition after its evidence is committed")
    complete.add_argument("--run-id", required=True)
    complete.add_argument("--actor-login", required=True)
    complete.add_argument("--actor-kind", choices=("human", "agent", "automation"), default="agent")
    complete.add_argument("--audit-outcome", choices=("pass", "findings"))
    complete.add_argument("--implementation-changed", choices=("yes", "no"))
    complete.add_argument(
        "--implementation-contributor", action="append",
        help="additional human/agent login that materially changed the candidate; repeat for each contributor",
    )
    complete.add_argument("--result", choices=("pass", "fail"))
    complete.set_defaults(func=command_complete)

    validate = commands.add_parser("validate", help="validate ICM run manifests and revision-bound evidence")
    validate.add_argument("--run-id", help="validate one run; omitted means all runs")
    validate.set_defaults(func=command_validate)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except (ICMError, OSError, KeyError, TypeError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"ICM ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
