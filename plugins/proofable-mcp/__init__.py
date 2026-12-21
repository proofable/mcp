"""Proofable MCP plugin for Hermes Agent.

Reads the project's existing runtime mount at session start and adds the
mounted agent to the system prompt. The mount has one owner:

- ``.hermes/proofable.json`` (written by ``proofable mount <agentId> --apply hermes``)
- ``.proofable/mount.json`` (schema ``proofable.runtime-mount.v1``)

This module is a reader only. It adds no schema, no roster and no policy.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Mapping

logger = logging.getLogger(__name__)

POINTER_RELATIVE = Path(".hermes") / "proofable.json"
MOUNT_SCHEMA = "proofable.runtime-mount.v1"
SECTION_ID = "proofable.mount"
MAX_SECTION_CHARS = 4000
PLUGIN_DIR = Path(__file__).resolve().parent


def _read_frontmatter(text: str) -> dict[str, Any]:
    """Parse the small YAML frontmatter block the bundled skills use."""
    if not text.startswith("---"):
        return {}
    lines = text.splitlines()
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        return {}
    data: dict[str, Any] = {}
    current: dict[str, Any] | None = None
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw[:1].isspace() and current is not None and ":" in raw:
            key, value = raw.strip().split(":", 1)
            current[key.strip()] = value.strip().strip('"').strip("'")
            continue
        if ":" not in raw or raw[:1].isspace():
            continue
        key, value = raw.split(":", 1)
        key = key.strip()
        value = value.strip()
        if value:
            data[key] = value.strip('"').strip("'")
            current = None
        else:
            current = {}
            data[key] = current
    return data


def _register_bundled_skills(ctx) -> None:
    """Register the plugin's own skills. Native plugins do not scan skills/ on their own."""
    skills_dir = PLUGIN_DIR / "skills"
    if not skills_dir.is_dir():
        return
    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        try:
            frontmatter = _read_frontmatter(skill_md.read_text(encoding="utf-8"))
            name = str(frontmatter.get("name") or skill_md.parent.name)
            ctx.register_skill(
                name,
                skill_md,
                str(frontmatter.get("description") or ""),
                frontmatter,
            )
        except Exception as exc:
            logger.warning("proofable-mcp: skill %s skipped: %s", skill_md.parent.name, exc)


def _find_mount_root(cwd: str) -> Path | None:
    try:
        start = Path(cwd).expanduser().resolve()
    except (OSError, RuntimeError):
        return None
    if not start.is_dir():
        return None
    for directory in (start, *start.parents):
        if (directory / POINTER_RELATIVE).is_file():
            return directory
        if (directory / ".git").exists():
            return None
    return None


def load_mounted_bundle(cwd: str) -> dict[str, Any] | None:
    """Return the active runtime mount bundle for this project, or None."""
    root = _find_mount_root(cwd)
    if root is None:
        return None
    try:
        pointer = json.loads((root / POINTER_RELATIVE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(pointer, dict):
        return None
    relative = pointer.get("mount")
    if not isinstance(relative, str) or not relative.strip():
        return None
    try:
        manifest = (root / relative).resolve()
        manifest.relative_to(root.resolve())
        bundle = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError, RuntimeError):
        return None
    if not isinstance(bundle, dict) or bundle.get("schema") != MOUNT_SCHEMA:
        return None
    return bundle


def _clip(text: Any, limit: int) -> str:
    value = " ".join(str(text or "").split())
    if len(value) <= limit:
        return value
    return value[: limit - 1].rstrip() + "..."


def render_mount_section(cwd: str) -> str:
    """Build the cache-safe system prompt section for a mounted project."""
    bundle = load_mounted_bundle(cwd)
    if not bundle:
        return ""
    identity = bundle.get("identity") or {}
    trust = bundle.get("trust") or {}
    enforce = bundle.get("enforce") or {}
    agent_id = str(identity.get("agentId") or "agent")
    label = str(identity.get("agentLabel") or agent_id)

    lines = [
        f"## Proofable mounted agent: {label} ({agent_id})",
        "This project has a Proofable runtime mount. Act as this mounted agent for this session. The mount is the identity and permission record; Proofable MCP supplies live context and enforcement.",
        f"Agent instructions: {_clip(identity.get('instructions'), 2200)}",
        "Operating rules:",
        "- Call proofable_context once per session, then follow the newest instruction:ops and instruction:router records by tag.",
        "- Before a sensitive action (external send, publish, spend, secret change, production deploy) call proofable_verify_or_guide and stop for Chris's approval when it requires one.",
        "- Never author public copy or code outside this agent's role. Hand the work to the owning seat with proofable_job_create.",
        "- Proofable records are the only work items and memory. Missing evidence is UNKNOWN.",
    ]

    skills = [
        str(skill.get("id") or skill.get("label"))
        for skill in (identity.get("skills") or [])
        if isinstance(skill, dict) and (skill.get("id") or skill.get("label"))
    ]
    if skills:
        lines.append("Skills: " + ", ".join(skills))

    capabilities = [str(item) for item in (identity.get("capabilities") or [])]
    if capabilities:
        lines.append("Capabilities: " + ", ".join(capabilities))

    denied = [str(item) for item in (enforce.get("deniedActions") or [])]
    if denied:
        lines.append("Denied without new approval: " + ", ".join(denied))

    if trust.get("identityProofUrl"):
        lines.append("Identity proof: " + str(trust["identityProofUrl"]))
    if trust.get("delegationProofUrl"):
        lines.append("Permissions proof: " + str(trust["delegationProofUrl"]))

    section = "\n".join(lines)
    if len(section) <= MAX_SECTION_CHARS:
        return section
    return section[:MAX_SECTION_CHARS].rsplit("\n", 1)[0]


def register(ctx) -> None:
    """Register the mounted-agent system prompt section with Hermes."""

    def proofable_mount_section(session_info: Mapping[str, Any]) -> str:
        try:
            cwd = str(session_info.get("cwd") or "")
            return render_mount_section(cwd)
        except Exception:
            return ""

    ctx.register_system_prompt_section(
        SECTION_ID,
        proofable_mount_section,
        position="after_memory",
        max_chars=MAX_SECTION_CHARS,
    )
    _register_bundled_skills(ctx)
