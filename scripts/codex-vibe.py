#!/usr/bin/env python3
"""Small, dependency-free state machine for the Codex Vibe Workflow.

The script intentionally manages only workflow metadata and Markdown artifacts.
It never edits application source files and never overwrites existing authored
files by default.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable


WORKFLOW_VERSION = "0.2.0"
SCHEMA_VERSION = 2
SUPPORTED_SCHEMA_VERSIONS = {1, 2}
WORKFLOW_NAME = "codex-vibe"
WORKFLOW_DIR = Path("docs/workflows")
STATE_DIR = Path(".codex-vibe")
MANIFEST_NAME = "manifest.json"
PROJECT_MAP_PATH = Path("docs/PROJECT-MAP.md")

CAPABILITY_PROFILES: dict[str, dict[str, Any]] = {
    "beginner-coach": {
        "label": "Beginner Coach",
        "description": "Explain terms, ask one question at a time, and confirm every major handoff.",
        "conversation": "user-language",
        "confirmation": "high",
        "review_depth": "standard",
    },
    "fast-iteration": {
        "label": "Fast Iteration",
        "description": "Keep context concise and favor small, low-risk increments with focused checks.",
        "conversation": "user-preference",
        "confirmation": "standard",
        "review_depth": "focused",
    },
    "balanced-builder": {
        "label": "Balanced Builder",
        "description": "Balance discovery, implementation speed, verification, and clear handoffs.",
        "conversation": "user-preference",
        "confirmation": "standard",
        "review_depth": "standard",
    },
    "deep-review": {
        "label": "Deep Review",
        "description": "Use deeper research, explicit risk analysis, and stronger completion evidence.",
        "conversation": "user-preference",
        "confirmation": "high",
        "review_depth": "deep",
    },
    "no-tools": {
        "label": "No Tools",
        "description": "Produce artifacts and manual instructions without claiming tool execution.",
        "conversation": "user-preference",
        "confirmation": "standard",
        "review_depth": "manual",
    },
}

AGENTS_SNIPPET = """# Codex Vibe Workflow routing

When a request does not name another lifecycle, use the local Codex Vibe Workflow and choose the smallest safe route:

- Quick: brief → plan → tasks → build → review.
- Guided: brief → clarify → research → PRD → plan → tasks → build → review → converge.
- Standard: brief → research → PRD → plan → tasks → build → review.
- Formal: brief → research → PRD → TechDesign/spec → plan → tasks → build → review → converge.

If the user is a beginner or asks for tutoring, choose Guided and ask one question at a time. Use `doctor`, `resume`, and `prompt` to recover focused context. Do not silently chain another lifecycle or bypass approval gates.
"""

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

STRICT_STAGE_SECTIONS: dict[str, tuple[str, ...]] = {
    "brief": ("User Outcome", "Scope"),
    "clarify": ("Question Queue", "Decisions Confirmed"),
    "research": ("Research Question", "Sources", "Findings"),
    "prd": ("Problem", "Functional Requirements", "Acceptance Criteria"),
    "tech-design": ("Proposed Architecture", "Interfaces and Data Flow", "Failure Modes and Security"),
    "spec": ("Requirements", "Scenarios and Acceptance", "Traceability"),
    "plan": ("Overview", "Ordered Slices", "Verification Checkpoints"),
    "tasks": ("Task List", "Acceptance Criteria", "Verification Commands"),
    "build": ("Completed Increments", "Verification Evidence"),
    "review": ("Tests and Checks", "Findings", "Decision"),
    "converge": ("Final Outcome", "Evidence", "Decision"),
}

PLACEHOLDER_LINE_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"^\s*(describe|summarize|state|what should|what must|choose one|add one|given:|when:|then:)", re.I),
    re.compile(r"^\s*[-*]\s*$"),
    re.compile(r"^\s*\|\s*(?:\|\s*)+$"),
    re.compile(r"^\s*\|\s*(?:source|type|date checked|relevant claim|confidence|option|advantages|costs/risks|decision)\s*\|", re.I),
    re.compile(r"^\s*\[\s*\]\s*$"),
    re.compile(r"^\s*(?:TODO|TBD|N/?A)\s*$", re.I),
)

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


def timestamp_slug() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def backup_path(path: Path) -> Path:
    """Return a non-destructive, timestamped backup path for an existing file."""
    candidate = path.with_name(f"{path.name}.bak.{timestamp_slug()}")
    counter = 1
    while candidate.exists():
        candidate = path.with_name(f"{path.name}.bak.{timestamp_slug()}.{counter}")
        counter += 1
    return candidate


def default_config() -> dict[str, Any]:
    return {
        "workflow": WORKFLOW_NAME,
        "workflow_version": WORKFLOW_VERSION,
        "schema_version": SCHEMA_VERSION,
        "workflow_root": str(WORKFLOW_DIR),
        "default_route": "standard",
        "beginner_route": "guided",
        "default_profile": "balanced-builder",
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


def merge_missing(defaults: dict[str, Any], current: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    """Add missing nested defaults while preserving authored values and unknown keys."""
    changed = False
    merged = dict(current)
    for key, value in defaults.items():
        if key not in merged:
            merged[key] = value
            changed = True
        elif isinstance(value, dict) and isinstance(merged.get(key), dict):
            nested, nested_changed = merge_missing(value, merged[key])
            merged[key] = nested
            changed = changed or nested_changed
    return merged, changed


def migrate_config(config: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    """Migrate schema v1 config to the current schema without dropping custom keys."""
    workflow = config.get("workflow")
    if workflow != WORKFLOW_NAME:
        raise WorkflowError(f"Unsupported workflow in config: {workflow!r}.")
    version = config.get("schema_version", 1)
    if not isinstance(version, int) or version not in SUPPORTED_SCHEMA_VERSIONS:
        raise WorkflowError(
            f"Unsupported config schema_version {version!r}; supported versions: "
            + ", ".join(str(item) for item in sorted(SUPPORTED_SCHEMA_VERSIONS))
        )
    migrated, changed = merge_missing(default_config(), config)
    if migrated.get("schema_version") != SCHEMA_VERSION:
        migrated["schema_version"] = SCHEMA_VERSION
        changed = True
    if migrated.get("workflow_version") != WORKFLOW_VERSION:
        migrated["workflow_version"] = WORKFLOW_VERSION
        changed = True
    return migrated, changed


def config_path(root: Path) -> Path:
    return root / STATE_DIR / "config.json"


def load_config(root: Path, *, migrate: bool = False) -> dict[str, Any]:
    path = config_path(root)
    config = read_json(path)
    migrated, changed = migrate_config(config)
    if migrate and changed:
        backup = backup_path(path)
        shutil.copy2(path, backup)
        write_json(path, migrated)
        print(f"Migrated config: {path} (backup: {backup.name})")
    return migrated


def profile_data(profile: str) -> dict[str, Any]:
    if profile not in CAPABILITY_PROFILES:
        choices = ", ".join(sorted(CAPABILITY_PROFILES))
        raise WorkflowError(f"Unknown capability profile '{profile}'. Choose: {choices}.")
    return CAPABILITY_PROFILES[profile]


def resolve_profile(config: dict[str, Any], requested: str | None = None) -> str:
    profile = requested or config.get("default_profile", "balanced-builder")
    profile_data(profile)
    return profile


def emit(payload: Any, *, as_json: bool = False) -> None:
    if as_json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    elif isinstance(payload, str):
        print(payload)
    else:
        print(json.dumps(payload, indent=2, ensure_ascii=False))


def path_is_within(path: Path, root: Path) -> bool:
    try:
        path.resolve(strict=False).relative_to(root.resolve(strict=False))
        return True
    except ValueError:
        return False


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
    path = config_path(root)
    if not path.exists():
        raise WorkflowError(
            f"{root} is not initialized. Run: python3 scripts/codex-vibe.py init"
        )
    load_config(root)


def workflow_path(root: Path, workflow_id: str) -> Path:
    return root / WORKFLOW_DIR / workflow_id


def manifest_path(bundle: Path) -> Path:
    return bundle / MANIFEST_NAME


def migrate_manifest(manifest: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    """Normalize v1 manifests in memory; the next state-changing command persists the upgrade."""
    version = manifest.get("schema_version", 1)
    if not isinstance(version, int) or version not in SUPPORTED_SCHEMA_VERSIONS:
        raise WorkflowError(f"Unsupported manifest schema_version: {version!r}.")
    migrated = dict(manifest)
    changed = False
    if migrated.get("workflow_version") != WORKFLOW_VERSION:
        migrated["workflow_version"] = WORKFLOW_VERSION
        changed = True
    if migrated.get("schema_version") != SCHEMA_VERSION:
        migrated["schema_version"] = SCHEMA_VERSION
        changed = True
    if "capability_profile" not in migrated:
        migrated["capability_profile"] = "balanced-builder"
        changed = True
    if not isinstance(migrated.get("transition_history"), list) or not migrated["transition_history"]:
        stages = migrated.get("stages")
        first_stage = stages[0] if isinstance(stages, list) and stages else None
        migrated["transition_history"] = [
            {
                "event": "created",
                "stage": first_stage,
                "at": migrated.get("created_at", now_iso()),
                "profile": migrated["capability_profile"],
                "migrated_from_schema": version,
            }
        ]
        changed = True
    return migrated, changed


def load_manifest(bundle: Path) -> dict[str, Any]:
    raw = read_json(manifest_path(bundle))
    manifest, _ = migrate_manifest(raw)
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
        choices = ", ".join(sorted(ROUTES))
        raise WorkflowError(f"Unknown route '{route}'. Choose: {choices}.")
    return ROUTES[route][:]


def cmd_init(args: argparse.Namespace) -> int:
    root = project_root(args)
    as_json = getattr(args, "json", False)
    quiet = getattr(args, "quiet", False) or as_json
    state = root / STATE_DIR
    workflows = root / WORKFLOW_DIR
    if state.is_symlink() or workflows.is_symlink():
        raise WorkflowError("Refusing to initialize through a symlinked workflow state directory.")
    state.mkdir(parents=True, exist_ok=True)
    workflows.mkdir(parents=True, exist_ok=True)
    project_map = root / PROJECT_MAP_PATH
    if not project_map.exists():
        project_map_template = templates_dir() / "project-map.md"
        if not project_map_template.exists():
            raise WorkflowError(f"Missing project map template: {project_map_template}")
        project_map.parent.mkdir(parents=True, exist_ok=True)
        project_map.write_text(
            project_map_template.read_text(encoding="utf-8"),
            encoding="utf-8",
        )
    path = state / "config.json"
    if path.exists():
        raw_config = read_json(path)
        migrated, changed = migrate_config(raw_config)
        if args.force or changed:
            backup = backup_path(path)
            shutil.copy2(path, backup)
            write_json(path, migrated)
            if not quiet:
                print(f"Updated configuration: {path} (backup: {backup.name})")
            config = migrated
        else:
            if not quiet:
                print(f"Already initialized: {path}")
            config = migrated
            if not as_json:
                return 0
    else:
        config = default_config()
        write_json(path, config)
    readme = state / "README.md"
    if not readme.exists():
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
    if as_json:
        emit(
            {
                "workflow": WORKFLOW_NAME,
                "workflow_version": WORKFLOW_VERSION,
                "schema_version": SCHEMA_VERSION,
                "root": str(root),
                "config": str(path),
                "project_map": str(project_map),
                "default_route": config.get("default_route", "standard"),
                "default_profile": config.get("default_profile", "balanced-builder"),
            },
            as_json=True,
        )
        return 0
    if not quiet:
        print(f"Initialized {WORKFLOW_NAME} in {root}")
        print(f"Version: {WORKFLOW_VERSION}")
        print(f"Default route: {config.get('default_route', 'standard')}")
        print(
            "Next: python3 scripts/codex-vibe.py new <workflow-id> "
            f"--route {config.get('default_route', 'standard')}"
        )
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
        (
            source_root / "docs" / "CAPABILITIES.md",
            Path("docs/CAPABILITIES.md"),
        ),
        (
            source_root / "docs" / "COMPATIBILITY.md",
            Path("docs/COMPATIBILITY.md"),
        ),
        (source_root / "START-HERE.md", Path("START-HERE.md")),
        (source_root / "VERSION", Path("VERSION")),
    ]


def source_files(source: Path) -> list[Path]:
    if source.is_file():
        if source.is_symlink():
            raise WorkflowError(f"Installer source cannot be a symlink: {source}")
        return [source]
    return sorted(
        path for path in source.rglob("*") if path.is_file() and not path.is_symlink()
    )


def safe_target(args: argparse.Namespace, *, create: bool = True) -> Path:
    target_input = Path(args.target).expanduser()
    if target_input.exists() and target_input.is_symlink():
        raise WorkflowError(f"Refusing to use a symlink as an installer target: {target_input}")
    if not target_input.exists() and not create:
        raise WorkflowError(f"Installer target does not exist: {target_input}")
    target = target_input.resolve()
    if create:
        target.mkdir(parents=True, exist_ok=True)
    if not target.is_dir():
        raise WorkflowError(f"Installer target is not a directory: {target}")
    return target


def safe_destination(target: Path, destination: Path) -> None:
    relative = destination.relative_to(target)
    current = target
    for part in relative.parts[:-1]:
        current = current / part
        if current.is_symlink():
            raise WorkflowError(f"Refusing to traverse symlinked installer directory: {current}")
    if destination.is_symlink():
        raise WorkflowError(f"Refusing to overwrite symlinked installer destination: {destination}")
    if not path_is_within(destination, target):
        raise WorkflowError(f"Installer destination escapes target: {destination}")


def install_entries() -> list[tuple[Path, Path]]:
    entries: list[tuple[Path, Path]] = []
    for source, relative_destination in install_sources():
        if not source.exists():
            raise WorkflowError(f"Installer source is missing: {source}")
        if source.is_file():
            entries.append((source, relative_destination))
            continue
        for file_path in source_files(source):
            relative_file = file_path.relative_to(source)
            entries.append((file_path, relative_destination / relative_file))
    return entries


def install_diff(target: Path) -> dict[str, list[str]]:
    added: list[str] = []
    changed: list[str] = []
    unchanged: list[str] = []
    conflicts: list[str] = []
    for source, relative_destination in install_entries():
        destination = target / relative_destination
        safe_destination(target, destination)
        label = str(relative_destination)
        if destination.is_symlink():
            conflicts.append(f"{label} (symlink; manual review required)")
        elif not destination.exists():
            added.append(label)
        elif not destination.is_file():
            conflicts.append(f"{label} (not a regular file)")
        elif destination.read_bytes() == source.read_bytes():
            unchanged.append(label)
        else:
            changed.append(label)
    return {
        "added": sorted(added),
        "changed": sorted(changed),
        "unchanged": sorted(unchanged),
        "conflicts": sorted(conflicts),
    }


def apply_install(target: Path, *, force: bool, update_only: bool = False) -> dict[str, Any]:
    diff = install_diff(target)
    if diff["conflicts"]:
        lines = "\n".join(f"- {item}" for item in diff["conflicts"])
        raise WorkflowError("Unsafe installer conflicts; no files were changed:\n" + lines)
    if not force:
        if diff["changed"]:
            lines = "\n".join(f"- {item}" for item in diff["changed"])
            action = "update" if update_only else "install"
            raise WorkflowError(
                f"{action.capitalize()} requires explicit --force after review; no files were changed:\n{lines}"
            )
    copied: list[str] = []
    for source, relative_destination in install_entries():
        destination = target / relative_destination
        if destination.exists() and destination.is_file() and destination.read_bytes() == source.read_bytes():
            continue
        safe_destination(target, destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            backup = backup_path(destination)
            shutil.copy2(destination, backup)
        shutil.copy2(source, destination)
        copied.append(str(relative_destination))
    return {"copied": copied, "diff": diff}


def cmd_install(args: argparse.Namespace) -> int:
    target = safe_target(args)
    result = apply_install(target, force=args.force)
    init_namespace = argparse.Namespace(root=str(target), force=False, quiet=getattr(args, "json", False))
    cmd_init(init_namespace)
    payload = {
        "target": str(target),
        "copied": result["copied"],
        "count": len(result["copied"]),
        "backups": "timestamped for replaced files",
    }
    if getattr(args, "json", False):
        emit(payload, as_json=True)
        return 0
    print(f"Installed {len(result['copied'])} Codex Vibe Workflow files into {target}")
    print("Existing AGENTS.md and authored workflow bundles were not changed.")
    return 0


def cmd_diff(args: argparse.Namespace) -> int:
    target = safe_target(args, create=False)
    diff = install_diff(target)
    payload = {"target": str(target), **diff}
    if getattr(args, "json", False):
        emit(payload, as_json=True)
        return 0
    print(f"Workflow diff for {target}")
    for key, label in (("added", "Added"), ("changed", "Changed"), ("unchanged", "Unchanged"), ("conflicts", "Conflicts")):
        print(f"\n{label} ({len(diff[key])})")
        for item in diff[key]:
            print(f"- {item}")
    return 1 if diff["conflicts"] else 0


def cmd_update(args: argparse.Namespace) -> int:
    target = safe_target(args, create=False)
    diff = install_diff(target)
    if not args.force:
        payload = {"target": str(target), "dry_run": True, **diff}
        if getattr(args, "json", False):
            emit(payload, as_json=True)
        else:
            print("Dry run only. Review the diff, then rerun with --force to apply updates.")
            cmd_diff(argparse.Namespace(target=str(target), json=False))
        return 1 if diff["conflicts"] else 0
    result = apply_install(target, force=True, update_only=True)
    init_namespace = argparse.Namespace(root=str(target), force=False, quiet=getattr(args, "json", False))
    cmd_init(init_namespace)
    payload = {"target": str(target), "updated": result["copied"], "count": len(result["copied"])}
    if getattr(args, "json", False):
        emit(payload, as_json=True)
    else:
        print(f"Updated {len(result['copied'])} Codex Vibe Workflow files in {target}")
        print("Existing AGENTS.md and authored workflow bundles were not changed.")
    return 0


def cmd_uninstall(args: argparse.Namespace) -> int:
    target = safe_target(args, create=False)
    removable: list[str] = []
    modified: list[str] = []
    conflicts: list[str] = []
    entries = install_entries()
    for source, relative_destination in entries:
        destination = target / relative_destination
        safe_destination(target, destination)
        if not destination.exists():
            continue
        if not destination.is_file():
            conflicts.append(f"{relative_destination} (not a regular file)")
            continue
        if destination.read_bytes() == source.read_bytes():
            removable.append(str(relative_destination))
        else:
            modified.append(str(relative_destination))
    if conflicts:
        lines = "\n".join(f"- {item}" for item in conflicts)
        raise WorkflowError("Unsafe uninstall conflicts; no files were changed:\n" + lines)
    if not args.force:
        payload = {
            "target": str(target),
            "dry_run": True,
            "removable": sorted(removable),
            "modified": sorted(modified),
            "backup_location": ".codex-vibe/removed/<timestamp>/",
        }
        if getattr(args, "json", False):
            emit(payload, as_json=True)
        else:
            print("Dry run only. Matching starter files would be moved to a timestamped recovery folder.")
            print(f"Removable unchanged files: {len(removable)}")
            print(f"Modified files requiring --force: {len(modified)}")
        return 0
    backup_root = target / STATE_DIR / "removed" / timestamp_slug()
    moved: list[str] = []
    for relative in removable + modified:
        source_path = target / relative
        safe_destination(target, source_path)
        destination = backup_root / relative
        safe_destination(target, destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(source_path), str(destination))
        moved.append(relative)
    payload = {
        "target": str(target),
        "moved": sorted(moved),
        "count": len(moved),
        "backup_location": str(backup_root),
    }
    if getattr(args, "json", False):
        emit(payload, as_json=True)
    else:
        print(f"Moved {len(moved)} workflow starter files to {backup_root}")
        print("No AGENTS.md or authored workflow bundle was removed.")
    return 0


def cmd_new(args: argparse.Namespace) -> int:
    root = project_root(args)
    require_initialized(root)
    config = load_config(root)
    workflow_id = slugify(args.workflow_id)
    route = args.route
    stages = route_stages(route)
    profile = resolve_profile(config, getattr(args, "profile", None))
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
        "workflow_version": WORKFLOW_VERSION,
        "schema_version": SCHEMA_VERSION,
        "workflow_id": workflow_id,
        "title": title,
        "route": route,
        "capability_profile": profile,
        "status": "active",
        "current_stage": stages[0],
        "created_at": now_iso(),
        "updated_at": now_iso(),
        "stages": stages,
        "artifacts": artifacts,
        "transition_history": [
            {
                "event": "created",
                "stage": stages[0],
                "at": now_iso(),
                "profile": profile,
            }
        ],
    }
    write_json(manifest_path(bundle), manifest)
    payload = {
        "workflow_id": workflow_id,
        "title": title,
        "route": route,
        "capability_profile": profile,
        "current_stage": stages[0],
        "bundle": str(bundle),
    }
    if getattr(args, "json", False):
        emit(payload, as_json=True)
        return 0
    print(f"Created {route} workflow: {workflow_id}")
    print(f"Bundle: {bundle}")
    print(f"Capability profile: {profile} — {profile_data(profile)['description']}")
    print(f"Current stage: {stages[0]} — {STAGE_ACTIONS[stages[0]]}")
    return 0


def artifact_entries(manifest: dict[str, Any]) -> Iterable[tuple[str, dict[str, str]]]:
    artifacts = manifest.get("artifacts", {})
    if not isinstance(artifacts, dict):
        return []
    return ((stage, info) for stage, info in artifacts.items() if isinstance(info, dict))


def artifact_info(manifest: dict[str, Any], stage: str) -> dict[str, Any]:
    artifacts = manifest.get("artifacts")
    if not isinstance(artifacts, dict) or not isinstance(artifacts.get(stage), dict):
        raise WorkflowError(f"Manifest is missing a valid artifact entry for stage '{stage}'.")
    return artifacts[stage]


def section_body(text: str, heading: str) -> str:
    marker = f"## {heading}"
    lines = text.splitlines()
    try:
        start = lines.index(marker) + 1
    except ValueError:
        return ""
    collected: list[str] = []
    for line in lines[start:]:
        if line.startswith("## "):
            break
        collected.append(line)
    return "\n".join(collected)


def has_meaningful_content(body: str) -> bool:
    for raw_line in body.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("<!--") or line.endswith("-->"):
            continue
        if any(pattern.search(line) for pattern in PLACEHOLDER_LINE_PATTERNS):
            continue
        if line.startswith("#"):
            continue
        if line.startswith("|"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if not any(cell and cell != "-" and not re.fullmatch(r":?-+:?", cell) for cell in cells):
                continue
        if line in {"-", "*", "_", "—"}:
            continue
        return True
    return False


def strict_content_issues(stage: str, artifact: Path) -> list[str]:
    text = artifact.read_text(encoding="utf-8")
    issues: list[str] = []
    if "{{" in text or "}}" in text:
        issues.append(f"{stage}: unresolved template token remains.")
    for heading in STRICT_STAGE_SECTIONS.get(stage, ()):
        if not has_meaningful_content(section_body(text, heading)):
            issues.append(f"{stage}: section '{heading}' still contains only template prompts.")
    if stage == "clarify":
        if not re.search(r"Answer \([^\n]+\):\s*\S", text):
            issues.append("clarify: record at least one user answer before completion.")
        if not re.search(r"Decision \(normalized English\):\s*\S", text):
            issues.append("clarify: record a normalized decision before completion.")
    elif stage == "research":
        if not re.search(r"https?://\S+", text):
            issues.append("research: record at least one source URL or repository path.")
    elif stage in {"prd", "spec", "tasks"}:
        if "[x]" not in text:
            issues.append(f"{stage}: check at least one acceptance or definition-of-done item.")
    elif stage == "review":
        if not re.search(r"\b(accepted|blocked|changes requested|accepted with follow-up)\b", text, re.I):
            issues.append("review: record an explicit decision.")
    elif stage == "converge":
        if not re.search(r"\b(shipped|ready for human merge|deferred|blocked)\b", text, re.I):
            issues.append("converge: record an explicit final decision.")
    return issues


def manifest_integrity_issues(manifest: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    route = manifest.get("route")
    expected = ROUTES.get(route, [])
    stages = manifest.get("stages")
    if stages != expected:
        issues.append("Manifest stage order does not match the route contract.")
        return issues
    artifacts = manifest.get("artifacts")
    if not isinstance(artifacts, dict):
        return ["Manifest artifacts must be an object."]
    statuses = [artifacts.get(stage, {}).get("status") for stage in expected]
    current = manifest.get("current_stage")
    active_indexes = [index for index, status in enumerate(statuses) if status == "in_progress"]
    if manifest.get("status") == "complete":
        if current is not None or any(status != "complete" for status in statuses):
            issues.append("Completed manifest must have no current stage and all stages complete.")
    else:
        if len(active_indexes) != 1:
            issues.append("Active manifest must have exactly one in_progress stage.")
        elif expected[active_indexes[0]] != current:
            issues.append("Manifest current_stage does not match the in_progress artifact.")
        if current is not None:
            current_index = expected.index(current) if current in expected else -1
            if current_index >= 0:
                for index, status in enumerate(statuses):
                    expected_status = "complete" if index < current_index else "in_progress" if index == current_index else "pending"
                    if status != expected_status:
                        issues.append(f"Stage status sequence is inconsistent at '{expected[index]}'.")
                        break
    history = manifest.get("transition_history")
    if not isinstance(history, list) or not history:
        issues.append("Manifest transition_history must contain at least the creation event.")
    elif history[0].get("event") != "created":
        issues.append("Manifest transition_history must begin with a created event.")
    return sorted(set(issues))


def append_transition(manifest: dict[str, Any], event: dict[str, Any]) -> None:
    history = manifest.setdefault("transition_history", [])
    if not isinstance(history, list):
        history = []
        manifest["transition_history"] = history
    history.append(event)


def cmd_status(args: argparse.Namespace) -> int:
    root = project_root(args)
    require_initialized(root)
    bundle = workflow_path(root, slugify(args.workflow_id))
    manifest = load_manifest(bundle)
    integrity = manifest_integrity_issues(manifest)
    current = manifest.get("current_stage")
    artifacts = manifest.get("artifacts") if isinstance(manifest.get("artifacts"), dict) else {}
    payload = {
        "workflow_id": manifest["workflow_id"],
        "title": manifest.get("title", ""),
        "route": manifest["route"],
        "capability_profile": manifest.get("capability_profile", "balanced-builder"),
        "status": manifest.get("status", "unknown"),
        "current_stage": current,
        "stages": [
            {
                "stage": stage,
                "status": artifacts.get(stage, {}).get("status", "invalid"),
                "artifact": artifacts.get(stage, {}).get("file", ""),
            }
            for stage in manifest["stages"]
        ],
        "next_action": STAGE_ACTIONS.get(current) if current else "Workflow is complete.",
        "integrity_issues": integrity,
        "transition_count": len(manifest.get("transition_history", [])),
    }
    if getattr(args, "json", False):
        emit(payload, as_json=True)
        return 1 if integrity else 0
    print(f"Workflow: {manifest['workflow_id']}")
    print(f"Title: {manifest.get('title', '')}")
    print(f"Route: {manifest['route']}")
    print(f"Capability profile: {payload['capability_profile']}")
    print(f"Status: {manifest.get('status', 'unknown')}")
    print(f"Current stage: {manifest.get('current_stage', 'none')}")
    print(f"Transition history: {payload['transition_count']} event(s)")
    print("")
    print("| Stage | Status | Artifact |")
    print("|---|---|---|")
    for stage in manifest["stages"]:
        info = artifacts.get(stage, {})
        print(f"| {stage} | {info.get('status', 'invalid')} | {info.get('file', '')} |")
    if current:
        print("")
        print(f"Next action: {STAGE_ACTIONS[current]}")
    if integrity:
        print("\nIntegrity warnings:")
        for issue in integrity:
            print(f"- {issue}")
    return 0


def cmd_next(args: argparse.Namespace) -> int:
    root = project_root(args)
    require_initialized(root)
    bundle = workflow_path(root, slugify(args.workflow_id))
    manifest = load_manifest(bundle)
    current = manifest.get("current_stage")
    integrity = manifest_integrity_issues(manifest)
    if not current:
        payload = {"workflow_id": manifest["workflow_id"], "current_stage": None, "complete": True, "integrity_issues": integrity}
        if getattr(args, "json", False):
            emit(payload, as_json=True)
        else:
            print("No remaining stage. Workflow is complete.")
        return 0
    info = artifact_info(manifest, current)
    payload = {
        "workflow_id": manifest["workflow_id"],
        "route": manifest["route"],
        "capability_profile": manifest.get("capability_profile", "balanced-builder"),
        "stage": current,
        "artifact": info["file"],
        "action": STAGE_ACTIONS[current],
        "integrity_issues": integrity,
    }
    if getattr(args, "json", False):
        emit(payload, as_json=True)
        return 1 if integrity else 0
    print(f"Stage: {current}")
    print(f"Artifact: {info['file']}")
    print(f"Capability profile: {payload['capability_profile']}")
    print(f"Action: {STAGE_ACTIONS[current]}")
    if current in {"brief", "research", "prd", "tech-design", "spec", "plan", "tasks"}:
        print("Gate: complete the artifact and run validate before completing the stage.")
    elif current == "clarify":
        print("Gate: ask one question, explain why it matters, record the answer, and get user confirmation before continuing.")
    elif current == "build":
        print("Gate: implement one task increment, run focused checks, and record evidence.")
    else:
        print("Gate: record checks, findings, and the decision before completing the stage.")
    if integrity:
        print("Integrity warnings:")
        for issue in integrity:
            print(f"- {issue}")
    return 0


def cmd_complete(args: argparse.Namespace) -> int:
    root = project_root(args)
    require_initialized(root)
    bundle = workflow_path(root, slugify(args.workflow_id))
    manifest = load_manifest(bundle)
    stage = args.stage
    stages = manifest.get("stages")
    if not isinstance(stages, list):
        raise WorkflowError("Manifest stages must be a list.")
    if stage not in stages:
        raise WorkflowError(f"Stage '{stage}' is not part of the {manifest['route']} route.")
    if manifest.get("current_stage") != stage:
        raise WorkflowError(
            f"Only the current stage can be completed (current: {manifest.get('current_stage')})."
        )
    info = artifact_info(manifest, stage)
    artifact = bundle / info["file"]
    issues = validate_bundle(root, bundle, only_stage=stage, strict=True)
    if stage == "clarify":
        issues.extend(guided_clarify_completion_issues(artifact))
    issues.extend(manifest_integrity_issues(manifest))
    if issues:
        formatted = "\n".join(f"- {issue}" for issue in issues)
        raise WorkflowError(
            f"Cannot complete {stage}; fill the artifact with meaningful evidence and fix validation issues:\n{formatted}"
        )
    profile = manifest.get("capability_profile", "balanced-builder")
    info["status"] = "complete"
    info["completed_at"] = now_iso()
    set_frontmatter_status(artifact, "complete")
    index = stages.index(stage)
    if index + 1 < len(stages):
        next_stage = stages[index + 1]
        manifest["current_stage"] = next_stage
        next_info = artifact_info(manifest, next_stage)
        next_info["status"] = "in_progress"
        set_frontmatter_status(bundle / next_info["file"], "in_progress")
    else:
        manifest["current_stage"] = None
        manifest["status"] = "complete"
    append_transition(
        manifest,
        {
            "event": "stage_completed",
            "stage": stage,
            "to_stage": manifest.get("current_stage"),
            "at": now_iso(),
            "profile": profile,
        },
    )
    manifest["updated_at"] = now_iso()
    write_json(manifest_path(bundle), manifest)
    if getattr(args, "json", False):
        emit(
            {
                "workflow_id": manifest["workflow_id"],
                "completed_stage": stage,
                "next_stage": manifest.get("current_stage"),
                "status": manifest["status"],
            },
            as_json=True,
        )
        return 0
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


def validate_bundle(
    root: Path,
    bundle: Path,
    only_stage: str | None = None,
    *,
    strict: bool = False,
) -> list[str]:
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
    if manifest.get("workflow_version") != WORKFLOW_VERSION:
        issues.append(f"Unsupported workflow_version: {manifest.get('workflow_version')}")
    if only_stage is None:
        issues.extend(manifest_integrity_issues(manifest))
    artifacts = manifest.get("artifacts")
    if not isinstance(artifacts, dict):
        return sorted(set(issues + ["Manifest artifacts must be an object."]))
    stages = [only_stage] if only_stage else expected_stages
    for stage in stages:
        if stage not in expected_stages:
            issues.append(f"Stage is not part of route: {stage}")
            continue
        info = artifacts.get(stage, {})
        if not isinstance(info, dict):
            issues.append(f"{stage}: manifest artifact entry must be an object.")
            continue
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
        if strict:
            issues.extend(strict_content_issues(stage, artifact))
    return sorted(set(issues))


def cmd_validate(args: argparse.Namespace) -> int:
    root = project_root(args)
    require_initialized(root)
    bundle = workflow_path(root, slugify(args.workflow_id))
    issues = validate_bundle(root, bundle, strict=getattr(args, "strict", False))
    if issues:
        payload = {
            "workflow_id": bundle.name,
            "strict": getattr(args, "strict", False),
            "status": "FAIL",
            "issues": issues,
        }
        if getattr(args, "json", False):
            emit(payload, as_json=True)
        else:
            print("FAIL")
            for issue in issues:
                print(f"- {issue}")
        return 1
    manifest = load_manifest(bundle)
    payload = {
        "workflow_id": manifest["workflow_id"],
        "route": manifest["route"],
        "strict": getattr(args, "strict", False),
        "status": "PASS",
        "validated_stages": manifest["stages"],
    }
    if getattr(args, "json", False):
        emit(payload, as_json=True)
    else:
        print(f"PASS: {manifest['workflow_id']} ({manifest['route']})")
        print(f"Validated stages: {', '.join(manifest['stages'])}")
    return 0


def context_packet(root: Path, manifest: dict[str, Any], bundle: Path, *, include_artifact: bool = False) -> dict[str, Any]:
    config = load_config(root)
    current = manifest.get("current_stage")
    profile = resolve_profile(config, manifest.get("capability_profile"))
    profile_info = profile_data(profile)
    read_paths: list[str] = []
    for candidate in (Path("AGENTS.md"), PROJECT_MAP_PATH):
        if (root / candidate).exists():
            read_paths.append(str(candidate))
    if current:
        current_file = artifact_info(manifest, current)["file"]
        read_paths.append(str((WORKFLOW_DIR / bundle.name / current_file)))
    skill_path = Path(".agents/skills/codex-vibe/SKILL.md")
    if (root / skill_path).exists():
        read_paths.append(str(skill_path))
    language = config.get("language_policy", {})
    behavior = [
        f"Use the {profile_info['label']} capability profile: {profile_info['description']}",
        "Keep the active route as the single primary lifecycle.",
        "Read only the listed context and the files relevant to the current stage.",
        "Use the user's preferred conversation language; write repository artifacts in English by default.",
        "Ask for approval before secrets, auth, dependencies, migrations, infrastructure, destructive, or production changes.",
    ]
    if profile == "beginner-coach" or manifest.get("route") == "guided":
        behavior.extend(
            [
                "Ask one high-impact question at a time.",
                "Explain technical terms in the user's language before asking for confirmation.",
                "Do not implement before the user confirms the scope and plan.",
            ]
        )
    if profile == "no-tools":
        behavior.append("Do not claim that commands, tools, tests, or external changes were executed.")
    if skill_path not in [Path(path) for path in read_paths]:
        behavior.append("The project-local skill is not installed; follow this context packet and the workflow artifacts directly.")
    prompt_lines = [
        "You are continuing the Codex Vibe Workflow.",
        "",
        f"Workflow: {manifest['workflow_id']}",
        f"Title: {manifest.get('title', '')}",
        f"Route: {manifest['route']}",
        f"Capability profile: {profile}",
        f"Current stage: {current or 'complete'}",
        "",
        "Read this focused context:",
    ]
    prompt_lines.extend(f"- {path}" for path in read_paths)
    prompt_lines.extend(["", "Operating contract:"])
    prompt_lines.extend(f"- {item}" for item in behavior)
    if current:
        prompt_lines.extend(["", f"Next action: {STAGE_ACTIONS[current]}"])
    else:
        prompt_lines.extend(["", "The workflow is complete. Summarize evidence and follow-ups rather than starting new work automatically."])
    if include_artifact and current:
        artifact = bundle / artifact_info(manifest, current)["file"]
        excerpt = artifact.read_text(encoding="utf-8")[:12000]
        prompt_lines.extend(["", "Current artifact excerpt:", "```markdown", excerpt, "```"])
    return {
        "workflow_id": manifest["workflow_id"],
        "title": manifest.get("title", ""),
        "route": manifest["route"],
        "capability_profile": profile,
        "current_stage": current,
        "read_paths": read_paths,
        "behavior": behavior,
        "language_policy": language,
        "next_action": STAGE_ACTIONS.get(current, "Workflow is complete."),
        "prompt": "\n".join(prompt_lines),
    }


def cmd_prompt(args: argparse.Namespace) -> int:
    root = project_root(args)
    require_initialized(root)
    bundle = workflow_path(root, slugify(args.workflow_id))
    manifest = load_manifest(bundle)
    packet = context_packet(root, manifest, bundle, include_artifact=getattr(args, "include_artifact", False))
    if getattr(args, "json", False):
        emit(packet, as_json=True)
    else:
        print(packet["prompt"])
    return 0


def cmd_resume(args: argparse.Namespace) -> int:
    root = project_root(args)
    require_initialized(root)
    bundle = workflow_path(root, slugify(args.workflow_id))
    manifest = load_manifest(bundle)
    packet = context_packet(root, manifest, bundle)
    artifacts = manifest.get("artifacts") if isinstance(manifest.get("artifacts"), dict) else {}
    completed = [stage for stage in manifest["stages"] if artifacts.get(stage, {}).get("status") == "complete"]
    pending = [stage for stage in manifest["stages"] if artifacts.get(stage, {}).get("status") != "complete"]
    history = manifest.get("transition_history", [])
    last_event = history[-1] if history else None
    payload = {
        "workflow_id": manifest["workflow_id"],
        "title": manifest.get("title", ""),
        "route": manifest["route"],
        "capability_profile": manifest.get("capability_profile", "balanced-builder"),
        "status": manifest.get("status", "unknown"),
        "current_stage": manifest.get("current_stage"),
        "completed_stages": completed,
        "remaining_stages": pending,
        "last_transition": last_event,
        "next_action": packet["next_action"],
        "read_paths": packet["read_paths"],
        "integrity_issues": manifest_integrity_issues(manifest),
    }
    if getattr(args, "json", False):
        emit(payload, as_json=True)
        return 1 if payload["integrity_issues"] else 0
    print(f"Resume: {payload['workflow_id']} — {payload['title']}")
    print(f"Route: {payload['route']} | Profile: {payload['capability_profile']}")
    print(f"Status: {payload['status']} | Current stage: {payload['current_stage'] or 'complete'}")
    print(f"Completed: {', '.join(completed) if completed else 'none'}")
    print(f"Remaining: {', '.join(pending) if pending else 'none'}")
    print(f"Next action: {payload['next_action']}")
    print("Read first:")
    for path in packet["read_paths"]:
        print(f"- {path}")
    if payload["integrity_issues"]:
        print("Integrity warnings:")
        for issue in payload["integrity_issues"]:
            print(f"- {issue}")
    return 0


def cmd_profiles(args: argparse.Namespace) -> int:
    payload = [
        {"name": name, **data}
        for name, data in sorted(CAPABILITY_PROFILES.items())
    ]
    if getattr(args, "json", False):
        emit(payload, as_json=True)
    else:
        for profile in payload:
            print(f"{profile['name']}: {profile['label']} — {profile['description']}")
    return 0


def cmd_agents_snippet(args: argparse.Namespace) -> int:
    payload = {"snippet": AGENTS_SNIPPET}
    if getattr(args, "json", False):
        emit(payload, as_json=True)
    else:
        print(AGENTS_SNIPPET.rstrip())
    return 0


def cmd_version(args: argparse.Namespace) -> int:
    payload = {
        "workflow": WORKFLOW_NAME,
        "workflow_version": WORKFLOW_VERSION,
        "schema_version": SCHEMA_VERSION,
        "python": platform.python_version(),
    }
    if getattr(args, "json", False):
        emit(payload, as_json=True)
    else:
        print(f"{WORKFLOW_NAME} {WORKFLOW_VERSION} (schema {SCHEMA_VERSION})")
        print(f"Python {payload['python']}")
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    root = project_root(args)
    checks: list[dict[str, Any]] = []

    def check(name: str, ok: bool, detail: str, remediation: str = "") -> None:
        checks.append({"name": name, "ok": ok, "detail": detail, "remediation": remediation})

    check(
        "python",
        sys.version_info >= (3, 9),
        f"Python {platform.python_version()} detected",
        "Install Python 3.9 or newer.",
    )
    check("project-root", root.exists() and root.is_dir(), str(root), "Choose an existing project directory.")
    config_file = config_path(root)
    if config_file.exists():
        try:
            raw_config = read_json(config_file)
            migrated, changed = migrate_config(raw_config)
            check(
                "configuration",
                True,
                f"schema {raw_config.get('schema_version')} / workflow {raw_config.get('workflow_version', 'legacy')}",
                "",
            )
            if changed:
                check("configuration-migration", False, "configuration has missing or legacy fields", "Run init to create a timestamped backup and migrate it.")
        except WorkflowError as exc:
            check("configuration", False, str(exc), "Run init after reviewing the configuration file.")
    else:
        check("configuration", False, f"missing {config_file}", "Run: python3 scripts/codex-vibe.py init")
    check("project-map", (root / PROJECT_MAP_PATH).exists(), str(PROJECT_MAP_PATH), "Run init or create the project map.")
    required = [templates_dir() / f"{stage}.md" for stage in set(STAGE_FILES)]
    missing_templates = [str(path) for path in required if not path.exists()]
    check("templates", not missing_templates, "all stage templates are present" if not missing_templates else ", ".join(missing_templates), "Restore the portable templates directory.")
    skill = Path(__file__).resolve().parents[1] / ".agents" / "skills" / "codex-vibe" / "SKILL.md"
    check("codex-skill", skill.exists(), str(skill), "Install the Codex Vibe skill files.")
    workflow_root = root / WORKFLOW_DIR
    if workflow_root.exists():
        bundles = sorted(path for path in workflow_root.iterdir() if path.is_dir())
        invalid: list[str] = []
        for bundle in bundles:
            try:
                invalid.extend(f"{bundle.name}: {issue}" for issue in validate_bundle(root, bundle, strict=getattr(args, "strict", False)))
            except WorkflowError as exc:
                invalid.append(f"{bundle.name}: {exc}")
        check("workflow-bundles", not invalid, f"{len(bundles)} bundle(s) checked" if not invalid else "; ".join(invalid), "Run validate on the affected workflow bundle.")
    else:
        check("workflow-bundles", True, "no workflow bundles created yet", "")
    check("write-access", os.access(root, os.W_OK), "project root is writable", "Choose a writable project directory.")
    failures = [item for item in checks if not item["ok"]]
    payload = {"root": str(root), "status": "PASS" if not failures else "FAIL", "checks": checks}
    if getattr(args, "json", False):
        emit(payload, as_json=True)
    else:
        print(f"Codex Vibe Doctor: {payload['status']} ({root})")
        for item in checks:
            marker = "PASS" if item["ok"] else "FAIL"
            print(f"[{marker}] {item['name']}: {item['detail']}")
            if not item["ok"] and item["remediation"]:
                print(f"       Fix: {item['remediation']}")
    return 0 if not failures else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Codex Vibe Workflow state manager")
    parser.add_argument("--root", default=".", help="Project root (default: current directory)")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init = subparsers.add_parser("init", help="Initialize workflow state without touching authored rules")
    init.add_argument("--force", action="store_true", help="Back up and repair .codex-vibe/config.json while preserving authored keys")
    init.add_argument("--json", action="store_true", help="Print machine-readable output")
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
    install.add_argument("--json", action="store_true", help="Print machine-readable output")
    install.set_defaults(handler=cmd_install)

    diff = subparsers.add_parser("diff", help="Preview workflow files that differ from the portable starter")
    diff.add_argument("target", help="Target project directory")
    diff.add_argument("--json", action="store_true", help="Print machine-readable output")
    diff.set_defaults(handler=cmd_diff)

    update = subparsers.add_parser("update", help="Preview or safely update an installed workflow starter")
    update.add_argument("target", help="Target project directory")
    update.add_argument("--force", action="store_true", help="Apply after review and back up replaced files")
    update.add_argument("--json", action="store_true", help="Print machine-readable output")
    update.set_defaults(handler=cmd_update)

    uninstall = subparsers.add_parser("uninstall", help="Preview or move the portable starter to a recovery folder")
    uninstall.add_argument("target", help="Target project directory")
    uninstall.add_argument("--force", action="store_true", help="Move matching and modified starter files into a timestamped recovery folder")
    uninstall.add_argument("--json", action="store_true", help="Print machine-readable output")
    uninstall.set_defaults(handler=cmd_uninstall)

    new = subparsers.add_parser("new", help="Create a quick, guided, standard, or formal workflow bundle")
    new.add_argument("workflow_id")
    new.add_argument("--route", choices=sorted(ROUTES), default="standard")
    new.add_argument("--title")
    new.add_argument("--profile", choices=sorted(CAPABILITY_PROFILES), help="Behavioral capability profile")
    new.add_argument("--json", action="store_true", help="Print machine-readable output")
    new.set_defaults(handler=cmd_new)

    for name, handler in (("status", cmd_status), ("next", cmd_next)):
        command = subparsers.add_parser(name, help=f"Show {name} workflow information")
        command.add_argument("workflow_id")
        command.add_argument("--json", action="store_true", help="Print machine-readable output")
        command.set_defaults(handler=handler)

    complete = subparsers.add_parser("complete", help="Complete the current stage and advance the manifest")
    complete.add_argument("workflow_id")
    complete.add_argument("stage", choices=sorted(STAGE_FILES))
    complete.add_argument("--json", action="store_true", help="Print machine-readable output")
    complete.set_defaults(handler=cmd_complete)

    validate = subparsers.add_parser("validate", help="Validate one workflow bundle")
    validate.add_argument("workflow_id")
    validate.add_argument("--strict", action="store_true", help="Require meaningful content before declaring the bundle valid")
    validate.add_argument("--json", action="store_true", help="Print machine-readable output")
    validate.set_defaults(handler=cmd_validate)

    prompt = subparsers.add_parser("prompt", help="Generate a focused Codex context packet for the current stage")
    prompt.add_argument("workflow_id")
    prompt.add_argument("--include-artifact", action="store_true", help="Include a bounded current-artifact excerpt")
    prompt.add_argument("--json", action="store_true", help="Print machine-readable output")
    prompt.set_defaults(handler=cmd_prompt)

    resume = subparsers.add_parser("resume", help="Summarize how to resume a workflow in a new Codex session")
    resume.add_argument("workflow_id")
    resume.add_argument("--json", action="store_true", help="Print machine-readable output")
    resume.set_defaults(handler=cmd_resume)

    profiles = subparsers.add_parser("profiles", help="List capability profiles")
    profiles.add_argument("--json", action="store_true", help="Print machine-readable output")
    profiles.set_defaults(handler=cmd_profiles)

    agents_snippet = subparsers.add_parser("agents-snippet", help="Print a read-only AGENTS.md routing snippet")
    agents_snippet.add_argument("--json", action="store_true", help="Print machine-readable output")
    agents_snippet.set_defaults(handler=cmd_agents_snippet)

    version = subparsers.add_parser("version", help="Show workflow and schema versions")
    version.add_argument("--json", action="store_true", help="Print machine-readable output")
    version.set_defaults(handler=cmd_version)

    doctor = subparsers.add_parser("doctor", help="Check environment, installation, and workflow integrity")
    doctor.add_argument("--strict", action="store_true", help="Apply strict content checks to all bundles")
    doctor.add_argument("--json", action="store_true", help="Print machine-readable output")
    doctor.set_defaults(handler=cmd_doctor)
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
