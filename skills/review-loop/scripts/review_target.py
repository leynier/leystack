"""Inspect a Git worktree and propose the correct review target."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from reviewers import format_command, normalize_agent


@dataclass(frozen=True)
class Candidate:
    ref: str
    reason: str
    ahead: int | None = None
    behind: int | None = None

    def as_dict(self, *, command: str | None = None) -> dict[str, Any]:
        data: dict[str, Any] = {"ref": self.ref, "reason": self.reason}
        if self.ahead is not None:
            data["ahead"] = self.ahead
        if self.behind is not None:
            data["behind"] = self.behind
        if command is not None:
            data["command"] = command
        return data


def run_git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=False,
        capture_output=True,
        text=True,
    )
    if check and result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip()
        raise RuntimeError(f"git {' '.join(args)} failed: {message}")
    return result


def git_output(repo: Path, *args: str, check: bool = True) -> str:
    return run_git(repo, *args, check=check).stdout.strip()


def ref_exists(repo: Path, ref: str) -> bool:
    return run_git(repo, "rev-parse", "--verify", "--quiet", ref, check=False).returncode == 0


def current_branch(repo: Path) -> str:
    branch = git_output(repo, "branch", "--show-current", check=False)
    if branch:
        return branch
    return git_output(repo, "rev-parse", "--short", "HEAD")


def default_remote_branch(repo: Path) -> str | None:
    symbolic = git_output(
        repo, "symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD", check=False
    )
    if symbolic:
        return symbolic
    return None


def upstream_branch(repo: Path) -> str | None:
    upstream = git_output(
        repo, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}", check=False
    )
    if upstream:
        return upstream
    return None


def ahead_behind(repo: Path, base: str) -> tuple[int | None, int | None]:
    result = git_output(repo, "rev-list", "--left-right", "--count", f"{base}...HEAD", check=False)
    parts = result.split()
    if len(parts) != 2:
        return None, None
    try:
        behind = int(parts[0])
        ahead = int(parts[1])
    except ValueError:
        return None, None
    return ahead, behind


def add_candidate(
    repo: Path, candidates: list[Candidate], seen: set[str], ref: str | None, reason: str
) -> None:
    if not ref or ref in seen or not ref_exists(repo, ref):
        return
    head = git_output(repo, "rev-parse", "--verify", "HEAD")
    ref_sha = git_output(repo, "rev-parse", "--verify", ref)
    if ref_sha == head:
        return
    ahead, behind = ahead_behind(repo, ref)
    candidates.append(Candidate(ref=ref, reason=reason, ahead=ahead, behind=behind))
    seen.add(ref)


def branch_candidates(repo: Path) -> list[Candidate]:
    candidates: list[Candidate] = []
    seen: set[str] = set()

    add_candidate(repo, candidates, seen, default_remote_branch(repo), "origin default branch")

    for ref in ("origin/main", "origin/master", "origin/develop", "origin/dev"):
        add_candidate(repo, candidates, seen, ref, "common remote integration branch")

    for ref in ("main", "master", "develop", "dev"):
        add_candidate(repo, candidates, seen, ref, "common local integration branch")

    upstream = upstream_branch(repo)
    current = current_branch(repo)
    if upstream and upstream.rsplit("/", 1)[-1] != current:
        add_candidate(repo, candidates, seen, upstream, "configured upstream branch")

    return candidates


def _command(
    agent: str | None, *, uncommitted: bool = False, base: str | None = None
) -> str | None:
    if agent is None:
        return None
    parts = ["run_review.py", "--agent", agent]
    if uncommitted:
        parts.append("--uncommitted")
    else:
        assert base is not None
        parts.extend(["--base", base])
    return format_command(parts)


def build_result(repo_arg: Path, *, agent: str | None = None) -> dict[str, Any]:
    root_text = git_output(repo_arg, "rev-parse", "--show-toplevel")
    repo = Path(root_text)
    status = git_output(repo, "status", "--porcelain=v1", "--untracked-files=all")
    branch = current_branch(repo)
    agent_id = normalize_agent(agent) if agent else None

    if status:
        changes = [line for line in status.splitlines() if line.strip()]
        result: dict[str, Any] = {
            "repo": str(repo),
            "branch": branch,
            "mode": "uncommitted",
            "reason": "staged, unstaged, or untracked changes are present",
            "changed_entries": len(changes),
        }
        if agent_id:
            result["agent"] = agent_id
            result["command"] = _command(agent_id, uncommitted=True)
        return result

    candidates = branch_candidates(repo)
    result = {
        "repo": str(repo),
        "branch": branch,
        "mode": "branch",
        "reason": "worktree is clean; user must explicitly choose a base branch",
        "candidates": [
            candidate.as_dict(command=_command(agent_id, base=candidate.ref) if agent_id else None)
            for candidate in candidates
        ],
    }
    if agent_id:
        result["agent"] = agent_id
    return result


def print_text(result: dict[str, Any]) -> None:
    print(f"repo: {result['repo']}")
    print(f"branch: {result['branch']}")
    print(f"mode: {result['mode']}")
    print(f"reason: {result['reason']}")
    if result.get("agent"):
        print(f"agent: {result['agent']}")

    if result["mode"] == "uncommitted":
        print(f"changed_entries: {result['changed_entries']}")
        if result.get("command"):
            print(f"command: {result['command']}")
        return

    candidates = result.get("candidates", [])
    if not candidates:
        print("candidates: none detected; ask the user for the base branch")
        return

    print("candidates:")
    for index, candidate in enumerate(candidates, start=1):
        ahead = candidate.get("ahead")
        behind = candidate.get("behind")
        counts = ""
        if ahead is not None and behind is not None:
            counts = f" (ahead {ahead}, behind {behind})"
        print(f"  {index}. {candidate['ref']}{counts} - {candidate['reason']}")
        if candidate.get("command"):
            print(f"     {candidate['command']}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Git repository path to inspect")
    parser.add_argument("--agent", help="Reviewer id used to print the matching CLI command")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    args = parser.parse_args()

    try:
        result = build_result(Path(args.repo).resolve(), agent=args.agent)
    except (RuntimeError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print_text(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
