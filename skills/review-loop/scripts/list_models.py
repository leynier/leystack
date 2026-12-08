"""List the live model catalog for a review-loop agent."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from typing import Any

from reviewers import get_reviewer

CATALOG_TIMEOUT_SECONDS = 45


def _run(command: list[str], *, extra: list[str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [*command, *(extra or [])],
        check=False,
        capture_output=True,
        text=True,
        timeout=CATALOG_TIMEOUT_SECONDS,
    )


def _parse_codex(stdout: str) -> dict[str, Any]:
    data = json.loads(stdout)
    models: list[dict[str, Any]] = []
    for item in data.get("models") or []:
        if not isinstance(item, dict):
            continue
        slug = str(item.get("slug") or "").strip()
        if not slug:
            continue
        if item.get("visibility") not in {None, "list"}:
            continue
        models.append(
            {
                "id": slug,
                "label": str(item.get("display_name") or slug),
                "description": str(item.get("description") or ""),
                "default": item.get("priority") == 1,
            }
        )
    default = next((item["id"] for item in models if item["default"]), None)
    if default is None and models:
        models[0]["default"] = True
        default = models[0]["id"]
    return {"default": default, "models": models}


def _parse_grok(stdout: str) -> dict[str, Any]:
    default: str | None = None
    models: list[dict[str, Any]] = []
    for raw in stdout.splitlines():
        line = raw.strip()
        if line.lower().startswith("default model:"):
            default = line.split(":", 1)[1].strip() or None
            continue
        match = re.match(r"^[\*\-]\s+(\S+)(?:\s+\((default)\))?$", line)
        if not match:
            continue
        model_id = match.group(1)
        is_default = match.group(2) == "default" or model_id == default
        models.append({"id": model_id, "label": line.lstrip("*- ").strip(), "default": is_default})
        if is_default:
            default = model_id
    return {"default": default, "models": models}


def _parse_cursor(stdout: str) -> dict[str, Any]:
    models: list[dict[str, Any]] = []
    default: str | None = None
    for raw in stdout.splitlines():
        line = raw.strip()
        if not line or line.lower() == "available models":
            continue
        if " - " not in line:
            continue
        model_id, label = line.split(" - ", 1)
        model_id = model_id.strip()
        label = label.strip()
        is_default = "default" in label.lower()
        models.append({"id": model_id, "label": label, "default": is_default})
        if is_default:
            default = model_id
    if default is None and models:
        models[0]["default"] = True
        default = models[0]["id"]
    return {"default": default, "models": models}


def _parse_agy(stdout: str) -> dict[str, Any]:
    models: list[dict[str, Any]] = []
    for raw in stdout.splitlines():
        line = raw.strip()
        if not line or line.lower().startswith("fetching"):
            continue
        if "\t" in line:
            model_id, label = line.split("\t", 1)
        else:
            match = re.match(r"^([a-z0-9][a-z0-9.+_-]*?)\s*([A-Z].+)$", line)
            if match:
                model_id, label = match.group(1), match.group(2)
            else:
                model_id, label = line, line
        models.append({"id": model_id, "label": label, "default": False})
    if models:
        models[0]["default"] = True
    return {"default": models[0]["id"] if models else None, "models": models}


def _parse_opencode(stdout: str) -> dict[str, Any]:
    models: list[dict[str, Any]] = []
    seen: set[str] = set()
    for raw in stdout.splitlines():
        line = raw.strip()
        if not line or line.startswith("{") or line.startswith("}"):
            continue
        if "/" not in line or " " in line:
            continue
        if line in seen:
            continue
        seen.add(line)
        models.append({"id": line, "label": line, "default": False})
    if models:
        models[0]["default"] = True
    return {"default": models[0]["id"] if models else None, "models": models}


def _parse_pi(stdout: str) -> dict[str, Any]:
    models: list[dict[str, Any]] = []
    for raw in stdout.splitlines():
        line = raw.strip()
        if not line or line.lower().startswith("provider"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        provider, name = parts[0], parts[1]
        model_id = f"{provider}/{name}"
        models.append({"id": model_id, "label": f"{name} ({provider})", "default": False})
    if models:
        models[0]["default"] = True
    return {"default": models[0]["id"] if models else None, "models": models}


_PARSERS = {
    "codex": _parse_codex,
    "grok": _parse_grok,
    "cursor": _parse_cursor,
    "agy": _parse_agy,
    "opencode": _parse_opencode,
    "pi": _parse_pi,
}

# Claude Code has no catalog CLI. These are the public --model aliases.
FIXED_CATALOGS = {
    "claude": {
        "default": "sonnet",
        "models": [
            {
                "id": "haiku",
                "label": "Haiku",
                "description": "Fast and cheap",
                "default": False,
            },
            {
                "id": "sonnet",
                "label": "Sonnet",
                "description": "Balanced default",
                "default": True,
            },
            {
                "id": "opus",
                "label": "Opus",
                "description": "Highest quality",
                "default": False,
            },
            {
                "id": "fable",
                "label": "Fable",
                "description": "Latest Claude Code alias",
                "default": False,
            },
        ],
    },
}


def list_models(agent: str) -> dict[str, Any]:
    """Return the live catalog for an agent that exposes a model-list CLI."""
    reviewer = get_reviewer(agent)
    payload: dict[str, Any] = {
        "agent": reviewer.id,
        "default": None,
        "models": [],
    }
    if not reviewer.model_flag:
        payload["error"] = "this agent does not accept --model"
        return payload
    if reviewer.id in FIXED_CATALOGS:
        payload.update(FIXED_CATALOGS[reviewer.id])
        return payload
    if reviewer.catalog_command is None:
        payload["error"] = "this agent has no model catalog CLI"
        return payload
    command = list(reviewer.catalog_command)
    try:
        completed = _run(command)
        if reviewer.id == "codex" and completed.returncode != 0:
            completed = _run(command, extra=["--bundled"])
    except FileNotFoundError:
        payload["error"] = f"{command[0]} executable was not found on PATH"
        return payload
    except subprocess.TimeoutExpired:
        payload["error"] = f"{' '.join(command)} timed out"
        return payload
    if completed.returncode != 0:
        message = (completed.stderr or completed.stdout).strip() or f"exit {completed.returncode}"
        payload["error"] = message
        return payload
    parser = _PARSERS[reviewer.id]
    parsed = parser(completed.stdout)
    payload["default"] = parsed.get("default")
    payload["models"] = parsed.get("models") or []
    if not payload["models"]:
        payload["error"] = "model catalog was empty"
    return payload


def print_text(payload: dict[str, Any]) -> None:
    print(f"agent: {payload['agent']}")
    if payload.get("error"):
        print(f"error: {payload['error']}")
        return
    if payload.get("default"):
        print(f"default: {payload['default']}")
    print("models:")
    for item in payload["models"]:
        marker = "*" if item.get("default") else "-"
        label = item.get("label") or item["id"]
        extra = f" — {item['description']}" if item.get("description") else ""
        print(f"  {marker} {item['id']}\t{label}{extra}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", required=True, help="Reviewer id")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    args = parser.parse_args()
    try:
        payload = list_models(args.agent)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print_text(payload)
    return 1 if payload.get("error") else 0


if __name__ == "__main__":
    raise SystemExit(main())
