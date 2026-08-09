#!/usr/bin/env python3
"""Small, dependency-free state machine for the Codex Vibe Workflow.

The script intentionally manages only workflow metadata and Markdown artifacts.
It never edits application source files and never overwrites existing authored
files by default.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable


SCHEMA_VERSION = 1
WORKFLOW_NAME = "codex-vibe"
WORKFLOW_DIR = Path("docs/workflows")
STATE_DIR = Path(".codex-vibe")
MANIFEST_NAME = "manifest.json"

ROUTES: dict[str, list[str]] = {
    "quick": ["brief", "plan", "tasks", "build", "review"],
    "guided": [
        "brief",
        "clarify",
        "research",
        "prd",
        "plan",
        "tasks",
        "build",
        "review",
        "converge",
    ],
    "standard": ["brief", "research", "prd", "plan", "tasks", "build", "review"],
    "formal": [
        "brief",
        "research",
        "prd",
        "tech-design",
        "spec",
        "plan",
        "tasks",
        "build",
        "review",
        "converge",
    ],
}

STAGE_FILES: dict[str, str] = {
    "brief": "01-brief.md",
    "clarify": "02-clarify.md",
    "research": "02-research.md",
    "prd": "03-prd.md",
    "tech-design": "04-tech-design.md",
    "spec": "05-spec.md",
    "plan": "06-plan.md",
    "tasks": "07-tasks.md",
    "build": "08-build.md",
    "review": "09-review.md",
    "converge": "10-converge.md",
}

STAGE_ACTIONS: dict[str, str] = {
    "brief": "Capture the user outcome, scope, non-goals, constraints, and open questions.",
    "clarify": "Ask one high-impact question at a time, explain terms, record the answer, and wait for confirmation.",
    "research": "Collect primary sources and record findings, assumptions, and unknowns.",
    "prd": "Define user scenarios, functional requirements, acceptance criteria, and out-of-scope work.",
    "tech-design": "Choose architecture, interfaces, data flow, failure modes, and security controls.",
    "spec": "Create or hand off to a formal specification workflow when traceability is required.",
    "plan": "Break the approved direction into ordered, independently verifiable slices.",
    "tasks": "Turn the plan into small tasks with acceptance criteria, verification, files, and dependencies.",
    "build": "Implement one task at a time, test it, verify it, and record the result.",
    "review": "Run tests and review correctness, security, dependency, observability, and rollback risks.",
    "converge": "Resolve findings, record the final decision, and close the workflow with evidence.",
}

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    "brief": (
        "## User Outcome",
        "## Scope",
        "## Non-Goals",
        "## Constraints and Risks",
        "## Open Questions",
        "## Handoff Context",
    ),
    "clarify": (
        "## Conversation Contract",
        "## Question Queue",
        "## Decisions Confirmed",
        "## Beginner Glossary",
        "## Readiness Check",
        "## Handoff Context",
    ),
    "research": (
        "## Research Question",
        "## Sources",
        "## Findings",
        "## Assumptions",
        "## Risks and Unknowns",
        "## Handoff Context",
    ),
    "prd": (
        "## Problem",
        "## Users and Scenarios",
        "## Functional Requirements",
        "## Non-Functional Requirements",
        "## Out of Scope",
        "## Acceptance Criteria",
        "## Handoff Context",
    ),
    "tech-design": (
        "## Context and Goals",
        "## Proposed Architecture",
        "## Interfaces and Data Flow",
        "## Failure Modes and Security",
        "## Alternatives",
        "## Handoff Context",
    ),
    "spec": (
        "## Specification Scope",
        "## Requirements",
        "## Scenarios and Acceptance",
        "## Constraints",
        "## Traceability",
        "## Handoff Context",
    ),
    "plan": (
        "## Overview",
        "## Architecture Decisions",
        "## Ordered Slices",
        "## Verification Checkpoints",
        "## Risks and Mitigations",
        "## Handoff Context",
    ),
    "tasks": (
        "## Task List",
        "## Dependencies",
        "## Acceptance Criteria",
        "## Verification Commands",
        "## Definition of Done",
        "## Handoff Context",
    ),
    "build": (
        "## Completed Increments",
        "## Verification Evidence",
        "## Deviations",
        "## Remaining Work",
        "## Handoff Context",
    ),
    "review": (
        "## Scope Reviewed",
        "## Tests and Checks",
        "## Findings",
        "## Security and Data Review",
        "## Decision",
        "## Handoff Context",
    ),
    "converge": (
        "## Final Outcome",
        "## Findings Resolved",
        "## Evidence",
        "## Follow-Ups",
        "## Decision",
        "## Handoff Context",
    ),
}

SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bsk-(?:proj-|ant-|or-)?[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"-----BEGIN (?:RSA|DSA|EC|OPENSSH) PRIVATE KEY-----"),
)

UNPINNED_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"@[Ll]atest\b"),
    re.compile(r":[Ll]atest\b"),
)


class WorkflowError(RuntimeError):
    """Expected user-facing workflow error."""


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    if not slug:
        raise WorkflowError("Workflow id/title must contain at least one letter or number.")
    return slug[:64].rstrip("-")


def project_root(args: argparse.Namespace) -> Path:
    return Path(args.root).expanduser().resolve()


def templates_dir() -> Path:
    return Path(__file__).resolve().parents[1] / "templates" / "codex-vibe"


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise WorkflowError(f"Missing file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise WorkflowError(f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise WorkflowError(f"Expected a JSON object in {path}.")
    return value


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def require_initialized(root: Path) -> None:
    config = root / STATE_DIR / "config.json"
    if not config.exists():
        raise WorkflowError(
            f"{root} is not initialized. Run: python3 scripts/codex-vibe.py init"
        )


def workflow_path(root: Path, workflow_id: str) -> Path:
    return root / WORKFLOW_DIR / workflow_id


def manifest_path(bundle: Path) -> Path:
    return bundle / MANIFEST_NAME


def load_manifest(bundle: Path) -> dict[str, Any]:
    manifest = read_json(manifest_path(bundle))
    if manifest.get("workflow") != WORKFLOW_NAME:
        raise WorkflowError(f"Unsupported workflow in {manifest_path(bundle)}.")
    return manifest


def parse_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        return {}
    try:
        end = lines.index("---", 1)
    except ValueError:
        return {}
    values: dict[str, str] = {}
    for line in lines[1:end]:
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip()
    return values


def set_frontmatter_status(path: Path, status: str) -> None:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise WorkflowError(f"Missing frontmatter in {path}.")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise WorkflowError(f"Unclosed frontmatter in {path}.") from exc
    replaced = False
    for index in range(1, end):
        if lines[index].startswith("status:"):
            lines[index] = f"status: {status}"
            replaced = True
            break
    if not replaced:
        lines.insert(end, f"status: {status}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def replace_tokens(text: str, values: dict[str, str]) -> str:
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def route_stages(route: str) -> list[str]:
    if route not in ROUTES:
        raise WorkflowError(f"Unknown route '{route}'. Choose quick, standard, or formal.")
    return ROUTES[route][:]


def cmd_init(args: argparse.Namespace) -> int:
    root = project_root(args)
    state = root / STATE_DIR
    workflows = root / WORKFLOW_DIR
    state.mkdir(parents=True, exist_ok=True)
    workflows.mkdir(parents=True, exist_ok=True)
    project_map = root / "docs" / "PROJECT-MAP.md"
    if not project_map.exists():
        project_map_template = templates_dir() / "project-map.md"
        if not project_map_template.exists():
            raise WorkflowError(f"Missing project map template: {project_map_template}")
        project_map.parent.mkdir(parents=True, exist_ok=True)
        project_map.write_text(
            project_map_template.read_text(encoding="utf-8"),
            encoding="utf-8",
        )
    config_path = state / "config.json"
    if config_path.exists() and not args.force:
        print(f"Already initialized: {config_path}")
        return 0
    if config_path.exists() and args.force:
        backup = config_path.with_suffix(".json.bak")
        backup.write_text(config_path.read_text(encoding="utf-8"), encoding="utf-8")
    config = {
        "workflow": WORKFLOW_NAME,
        "schema_version": SCHEMA_VERSION,
        "workflow_root": str(WORKFLOW_DIR),
        "default_route": "standard",
        "beginner_route": "guided",
        "created_at": now_iso(),
        "language_policy": {
            "conversation": "user-preference",
            "repository_artifacts": "en",
            "code_identifiers": "preserve",
            "source_quotes": "original",
            "guided_explanation": "user-language",
        },
        "interaction": {
            "guided_one_question_at_a_time": True,
            "confirm_before_implementation": True,
            "explain_terms_in_user_language": True,
        },
        "policy": {
            "preserve_agents": True,
            "approval_required_for": [
                "secrets",
                "auth",
                "schema",
                "infrastructure",
                "dependency",
                "external-integration",
                "destructive",
                "production",
            ],
        },
    }
    write_json(config_path, config)
    readme = state / "README.md"
    if not readme.exists() or args.force:
        readme.write_text(
            "# Codex Vibe Workflow State\n\n"
            "This directory stores workflow configuration only. Request artifacts "
            "live under docs/workflows/<workflow-id>/.\n\n"
            "The initializer never overwrites AGENTS.md or existing workflow bundles "
            "unless an explicit backup/force action is requested.\n",
            encoding="utf-8",
        )
    keep = workflows / ".gitkeep"
    keep.touch(exist_ok=True)
    print(f"Initialized {WORKFLOW_NAME} in {root}")
    print("Default route: standard")
    print("Next: python3 scripts/codex-vibe.py new <workflow-id> --route standard")
    return 0


def install_sources() -> list[tuple[Path, Path]]:
    source_root = Path(__file__).resolve().parents[1]
    return [
        (source_root / "scripts" / "codex-vibe.py", Path("scripts/codex-vibe.py")),
        (source_root / "templates" / "codex-vibe", Path("templates/codex-vibe")),
        (
            source_root / ".agents" / "skills" / "codex-vibe" / "SKILL.md",
            Path(".agents/skills/codex-vibe/SKILL.md"),
        ),
        (
            source_root / "docs" / "CODEX-VIBE-WORKFLOW.md",
            Path("docs/CODEX-VIBE-WORKFLOW.md"),
        ),
        (
            source_root / "docs" / "LANGUAGE-POLICY.md",
            Path("docs/LANGUAGE-POLICY.md"),
        ),
    ]


def source_files(source: Path) -> list[Path]:
    if source.is_file():
        return [source]
    return [path for path in source.rglob("*") if path.is_file()]


def cmd_install(args: argparse.Namespace) -> int:
    target = Path(args.target).expanduser().resolve()
    target.mkdir(parents=True, exist_ok=True)
    mappings = install_sources()
    conflicts: list[Path] = []
    for source, relative_destination in mappings:
        if not source.exists():
            raise WorkflowError(f"Installer source is missing: {source}")
        destination = target / relative_destination
        if source.is_file():
            if destination.exists():
                conflicts.append(destination)
        else:
            for file_path in source_files(source):
                relative_file = file_path.relative_to(source)
                candidate = destination / relative_file
                if candidate.exists():
                    conflicts.append(candidate)
    if conflicts and not args.force:
        lines = "\n".join(f"- {path}" for path in conflicts)
        raise WorkflowError(
            "Target already contains workflow files; no files were changed. "
            "Choose another target or use --force after reviewing:\n" + lines
        )
    copied = 0
    for source, relative_destination in mappings:
        destination = target / relative_destination
        if source.is_file():
            destination.parent.mkdir(parents=True, exist_ok=True)
            if destination.exists() and args.force:
                backup = destination.with_name(destination.name + ".bak")
                shutil.copy2(destination, backup)
            shutil.copy2(source, destination)
            copied += 1
            continue
        for file_path in source_files(source):
            relative_file = file_path.relative_to(source)
            destination_file = destination / relative_file
            destination_file.parent.mkdir(parents=True, exist_ok=True)
            if destination_file.exists() and args.force:
                backup = destination_file.with_name(destination_file.name + ".bak")
                shutil.copy2(destination_file, backup)
            shutil.copy2(file_path, destination_file)
            copied += 1
    init_namespace = argparse.Namespace(root=str(target), force=False)
    cmd_init(init_namespace)
    print(f"Installed {copied} Codex Vibe Workflow files into {target}")
    print("Existing AGENTS.md and authored workflow bundles were not changed.")
    return 0


def cmd_new(args: argparse.Namespace) -> int:
    root = project_root(args)
    require_initialized(root)
    workflow_id = slugify(args.workflow_id)
    route = args.route
    stages = route_stages(route)
    bundle = workflow_path(root, workflow_id)
    if bundle.exists():
        raise WorkflowError(
            f"Workflow already exists: {bundle}. Choose a new id; no overwrite is performed."
        )
    bundle.mkdir(parents=True)
    title = args.title or workflow_id.replace("-", " ").title()
    values = {
        "WORKFLOW_ID": workflow_id,
        "TITLE": title,
        "ROUTE": route,
        "DATE": now_iso()[:10],
    }
    artifacts: dict[str, dict[str, str]] = {}
    template_root = templates_dir()
    for stage in stages:
        template = template_root / f"{stage}.md"
        if not template.exists():
            raise WorkflowError(f"Missing template for stage '{stage}': {template}")
        destination = bundle / STAGE_FILES[stage]
        status = "in_progress" if stage == stages[0] else "pending"
        content = replace_tokens(template.read_text(encoding="utf-8"), values)
        content = content.replace("status: draft", f"status: {status}", 1)
        destination.write_text(content, encoding="utf-8")
        artifacts[stage] = {"file": STAGE_FILES[stage], "status": status}
    manifest = {
        "workflow": WORKFLOW_NAME,
        "schema_version": SCHEMA_VERSION,
        "workflow_id": workflow_id,
        "title": title,
        "route": route,
        "status": "active",
        "current_stage": stages[0],
        "created_at": now_iso(),
        "updated_at": now_iso(),
        "stages": stages,
        "artifacts": artifacts,
    }
    write_json(manifest_path(bundle), manifest)
    print(f"Created {route} workflow: {workflow_id}")
    print(f"Bundle: {bundle}")
    print(f"Current stage: {stages[0]} — {STAGE_ACTIONS[stages[0]]}")
    return 0


def artifact_entries(manifest: dict[str, Any]) -> Iterable[tuple[str, dict[str, str]]]:
    artifacts = manifest.get("artifacts", {})
    if not isinstance(artifacts, dict):
        return []
    return ((stage, info) for stage, info in artifacts.items() if isinstance(info, dict))


def cmd_status(args: argparse.Namespace) -> int:
    root = project_root(args)
    require_initialized(root)
    bundle = workflow_path(root, slugify(args.workflow_id))
    manifest = load_manifest(bundle)
    print(f"Workflow: {manifest['workflow_id']}")
    print(f"Title: {manifest.get('title', '')}")
    print(f"Route: {manifest['route']}")
    print(f"Status: {manifest.get('status', 'unknown')}")
    print(f"Current stage: {manifest.get('current_stage', 'none')}")
    print("")
    print("| Stage | Status | Artifact |")
    print("|---|---|---|")
    for stage in manifest["stages"]:
        info = manifest["artifacts"][stage]
        print(f"| {stage} | {info['status']} | {info['file']} |")
    current = manifest.get("current_stage")
    if current:
        print("")
        print(f"Next action: {STAGE_ACTIONS[current]}")
    return 0


def cmd_next(args: argparse.Namespace) -> int:
    root = project_root(args)
    require_initialized(root)
    bundle = workflow_path(root, slugify(args.workflow_id))
    manifest = load_manifest(bundle)
    current = manifest.get("current_stage")
    if not current:
        print("No remaining stage. Workflow is complete.")
        return 0
    info = manifest["artifacts"][current]
    print(f"Stage: {current}")
    print(f"Artifact: {info['file']}")
    print(f"Action: {STAGE_ACTIONS[current]}")
    if current in {"brief", "research", "prd", "tech-design", "spec", "plan", "tasks"}:
        print("Gate: complete the artifact and run validate before completing the stage.")
    elif current == "clarify":
        print("Gate: ask one question, explain why it matters, record the answer, and get user confirmation before continuing.")
    elif current == "build":
        print("Gate: implement one task increment, run focused checks, and record evidence.")
    else:
        print("Gate: record checks, findings, and the decision before completing the stage.")
    return 0


def cmd_complete(args: argparse.Namespace) -> int:
    root = project_root(args)
    require_initialized(root)
    bundle = workflow_path(root, slugify(args.workflow_id))
    manifest = load_manifest(bundle)
    stage = args.stage
    if stage not in manifest["stages"]:
        raise WorkflowError(f"Stage '{stage}' is not part of the {manifest['route']} route.")
    if manifest.get("current_stage") != stage:
        raise WorkflowError(
            f"Only the current stage can be completed (current: {manifest.get('current_stage')})."
        )
    info = manifest["artifacts"][stage]
    artifact = bundle / info["file"]
    issues = validate_bundle(root, bundle, only_stage=stage)
    if stage == "clarify":
        issues.extend(guided_clarify_completion_issues(artifact))
    if issues:
        formatted = "\n".join(f"- {issue}" for issue in issues)
        raise WorkflowError(f"Cannot complete {stage}; fix validation issues:\n{formatted}")
    info["status"] = "complete"
    info["completed_at"] = now_iso()
    set_frontmatter_status(artifact, "complete")
    index = manifest["stages"].index(stage)
    if index + 1 < len(manifest["stages"]):
        next_stage = manifest["stages"][index + 1]
        manifest["current_stage"] = next_stage
        manifest["artifacts"][next_stage]["status"] = "in_progress"
        set_frontmatter_status(bundle / manifest["artifacts"][next_stage]["file"], "in_progress")
    else:
        manifest["current_stage"] = None
        manifest["status"] = "complete"
    manifest["updated_at"] = now_iso()
    write_json(manifest_path(bundle), manifest)
    print(f"Completed stage: {stage}")
    if manifest["current_stage"]:
        print(f"Next stage: {manifest['current_stage']}")
    else:
        print("Workflow complete.")
    return 0


def guided_clarify_completion_issues(artifact: Path) -> list[str]:
    """Require explicit readiness confirmation before leaving Guided clarification."""
    text = artifact.read_text(encoding="utf-8")
    issues: list[str] = []
    if "Status: confirmed" not in text:
        issues.append("clarify: mark the current decision Status as confirmed after the user's answer.")
    readiness = (
        "The user can state the desired outcome in their own words.",
        "The minimum useful scope is agreed.",
        "Important constraints and risks are understood.",
        "Open questions are either answered or explicitly deferred.",
        "The user confirms readiness for the next stage.",
    )
    missing = [f"- [x] {item}" for item in readiness if f"- [x] {item}" not in text]
    if missing:
        issues.append("clarify: mark every Readiness Check item as [x] after reviewing it with the user.")
    return issues


def validate_bundle(root: Path, bundle: Path, only_stage: str | None = None) -> list[str]:
    issues: list[str] = []
    try:
        manifest = load_manifest(bundle)
    except WorkflowError as exc:
        return [str(exc)]
    route = manifest.get("route")
    if route not in ROUTES:
        issues.append(f"Unsupported route: {route}")
        return issues
    expected_stages = ROUTES[route]
    if manifest.get("stages") != expected_stages:
        issues.append("Manifest stage order does not match the route contract.")
    if manifest.get("workflow_id") != bundle.name:
        issues.append("Manifest workflow_id does not match the bundle directory name.")
    if manifest.get("schema_version") != SCHEMA_VERSION:
        issues.append(f"Unsupported schema_version: {manifest.get('schema_version')}")
    stages = [only_stage] if only_stage else expected_stages
    for stage in stages:
        if stage not in expected_stages:
            issues.append(f"Stage is not part of route: {stage}")
            continue
        info = manifest.get("artifacts", {}).get(stage, {})
        relative_file = info.get("file")
        if relative_file != STAGE_FILES[stage]:
            issues.append(f"{stage}: artifact filename must be {STAGE_FILES[stage]}.")
            continue
        artifact = bundle / relative_file
        if not artifact.exists():
            issues.append(f"{stage}: missing artifact {relative_file}.")
            continue
        text = artifact.read_text(encoding="utf-8")
        frontmatter = parse_frontmatter(text)
        expected_status = info.get("status")
        if frontmatter.get("workflow") != WORKFLOW_NAME:
            issues.append(f"{stage}: frontmatter workflow must be {WORKFLOW_NAME}.")
        if frontmatter.get("workflow_id") != manifest.get("workflow_id"):
            issues.append(f"{stage}: frontmatter workflow_id does not match manifest.")
        if frontmatter.get("route") != route:
            issues.append(f"{stage}: frontmatter route does not match manifest.")
        if frontmatter.get("stage") != stage:
            issues.append(f"{stage}: frontmatter stage does not match filename.")
        if frontmatter.get("status") != expected_status:
            issues.append(f"{stage}: frontmatter status does not match manifest.")
        for heading in REQUIRED_HEADINGS[stage]:
            if heading not in text:
                issues.append(f"{stage}: missing required heading {heading}.")
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                issues.append(f"{stage}: possible secret or private key pattern detected.")
                break
        for pattern in UNPINNED_PATTERNS:
            if pattern.search(text):
                issues.append(f"{stage}: unpinned latest dependency/image marker detected.")
                break
    return sorted(set(issues))


def cmd_validate(args: argparse.Namespace) -> int:
    root = project_root(args)
    require_initialized(root)
    bundle = workflow_path(root, slugify(args.workflow_id))
    issues = validate_bundle(root, bundle)
    if issues:
        print("FAIL")
        for issue in issues:
            print(f"- {issue}")
        return 1
    manifest = load_manifest(bundle)
    print(f"PASS: {manifest['workflow_id']} ({manifest['route']})")
    print(f"Validated stages: {', '.join(manifest['stages'])}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Codex Vibe Workflow state manager")
    parser.add_argument("--root", default=".", help="Project root (default: current directory)")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init = subparsers.add_parser("init", help="Initialize workflow state without touching authored rules")
    init.add_argument("--force", action="store_true", help="Back up and recreate only .codex-vibe/config.json")
    init.set_defaults(handler=cmd_init)

    install = subparsers.add_parser(
        "install", help="Copy the portable workflow starter into another project"
    )
    install.add_argument("target", help="Target project directory")
    install.add_argument(
        "--force",
        action="store_true",
        help="Back up conflicting starter files before replacing them",
    )
    install.set_defaults(handler=cmd_install)

    new = subparsers.add_parser("new", help="Create a quick, standard, or formal workflow bundle")
    new.add_argument("workflow_id")
    new.add_argument("--route", choices=sorted(ROUTES), default="standard")
    new.add_argument("--title")
    new.set_defaults(handler=cmd_new)

    for name, handler in (("status", cmd_status), ("next", cmd_next)):
        command = subparsers.add_parser(name, help=f"Show {name} workflow information")
        command.add_argument("workflow_id")
        command.set_defaults(handler=handler)

    complete = subparsers.add_parser("complete", help="Complete the current stage and advance the manifest")
    complete.add_argument("workflow_id")
    complete.add_argument("stage", choices=sorted(STAGE_FILES))
    complete.set_defaults(handler=cmd_complete)

    validate = subparsers.add_parser("validate", help="Validate one workflow bundle")
    validate.add_argument("workflow_id")
    validate.set_defaults(handler=cmd_validate)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.handler(args)
    except WorkflowError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
