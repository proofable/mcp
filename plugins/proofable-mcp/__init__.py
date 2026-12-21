"""Proofable MCP plugin for Hermes Agent.

Reads the project's existing runtime mount at session start and adds the
mounted agent to the system prompt. The mount has one owner:

- ``.hermes/proofable.json`` (written by ``proofable mount <agentId> --apply hermes``)
- ``.proofable/mount.json`` (schema ``proofable.runtime-mount.v1``)

This module is a reader only. It adds no schema, no roster and no policy.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

POINTER_RELATIVE = Path(".hermes") / "proofable.json"
MOUNT_SCHEMA = "proofable.runtime-mount.v1"
SECTION_ID = "proofable.mount"
MAX_SECTION_CHARS = 4000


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
