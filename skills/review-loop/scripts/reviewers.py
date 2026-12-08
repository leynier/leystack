"""Non-interactive, review-only launches for supported coding agents.

Each launch adds the CLI's non-interactive and read-only options. Codex keeps its native
`codex exec review` path; other agents receive the public Codex review rubric
as the task prompt.
"""

from __future__ import annotations

import shlex
import subprocess
from dataclasses import dataclass
from pathlib import Path

RUBRIC_PATH = Path(__file__).resolve().parent.parent / "prompts" / "rubric.md"

UNCOMMITTED_TASK = (
    "Review the current code changes (staged, unstaged, and untracked files) "
    "and provide prioritized findings."
)

CONSTRAINTS = (
    "This run is review-only. Do not edit, create, delete, rename, or apply "
    "patches to any files. Do not generate a PR fix. Inspect the diff with git "
    "and other read-only tools, then output findings using the schema in the "
    "review guidelines."
)


@dataclass(frozen=True, slots=True)
class Launch:
    """A non-interactive process to run."""

    argv: list[str]
    stdin: str | None = None


@dataclass(frozen=True, slots=True)
class Reviewer:
    """A coding agent that can run a headless review."""

    id: str
    executable: str
    aliases: tuple[str, ...]
    model_flag: str | None
    efforts: tuple[str, ...]
    effort_kind: str
    notes: str = ""
    catalog_command: tuple[str, ...] | None = None


REVIEWERS: tuple[Reviewer, ...] = (
    Reviewer(
        id="codex",
        executable="codex",
        aliases=("codex",),
        model_flag="--model",
        efforts=("minimal", "low", "medium", "high", "xhigh", "max", "ultra"),
        effort_kind="codex-config",
        notes="Native `codex exec review`; already review-only.",
        catalog_command=("codex", "debug", "models"),
    ),
    Reviewer(
        id="claude",
        executable="claude",
        aliases=("claude", "claude-code"),
        model_flag="--model",
        efforts=("low", "medium", "high", "xhigh", "max"),
        effort_kind="flag",
        notes="`claude -p --permission-mode plan`; models: haiku, sonnet, opus, fable.",
    ),
    Reviewer(
        id="copilot",
        executable="copilot",
        aliases=("copilot", "github-copilot"),
        model_flag="--model",
        efforts=("none", "minimal", "low", "medium", "high", "xhigh", "max"),
        effort_kind="flag",
        notes="`copilot -p --mode plan --allow-all-tools --no-ask-user`.",
    ),
    Reviewer(
        id="cursor",
        executable="cursor-agent",
        aliases=("cursor",),
        model_flag="--model",
        efforts=(),
        effort_kind="none",
        notes="`cursor-agent -p --mode ask` (read-only Q&A).",
        catalog_command=("cursor-agent", "models"),
    ),
    Reviewer(
        id="agy",
        executable="agy",
        aliases=("agy", "antigravity"),
        model_flag="--model",
        efforts=("low", "medium", "high"),
        effort_kind="flag",
        notes="`agy -p --mode plan --sandbox`.",
        catalog_command=("agy", "models"),
    ),
    Reviewer(
        id="opencode",
        executable="opencode",
        aliases=("opencode",),
        model_flag="--model",
        efforts=("minimal", "low", "medium", "high", "max"),
        effort_kind="variant",
        notes="`opencode run --auto`; writes are blocked only by the review prompt.",
        catalog_command=("opencode", "models"),
    ),
    Reviewer(
        id="pi",
        executable="pi",
        aliases=("pi",),
        model_flag="--model",
        efforts=("off", "minimal", "low", "medium", "high", "xhigh", "max"),
        effort_kind="thinking",
        notes="`pi -p --tools read,grep,find,ls,bash` (no edit/write tools).",
        catalog_command=("pi", "--list-models"),
    ),
    Reviewer(
        id="amp",
        executable="amp",
        aliases=("amp",),
        model_flag=None,
        efforts=("low", "medium", "high", "ultra"),
        effort_kind="amp-mode",
        notes="`amp -x`; writes are blocked only by the review prompt.",
    ),
    Reviewer(
        id="grok",
        executable="grok",
        aliases=("grok", "grok-build"),
        model_flag="--model",
        efforts=("none", "minimal", "low", "medium", "high", "xhigh", "max"),
        effort_kind="flag",
        notes="`grok -p --sandbox read-only --permission-mode plan`.",
        catalog_command=("grok", "models"),
    ),
    Reviewer(
        id="fx",
        executable="fx",
        aliases=("fx",),
        model_flag=None,
        efforts=(),
        effort_kind="none",
        notes="`fx ask --auto`; writes are blocked only by the review prompt.",
    ),
)

_BY_ALIAS = {alias: reviewer for reviewer in REVIEWERS for alias in reviewer.aliases}


def normalize_agent(name: str) -> str:
    """Return the canonical reviewer id."""
    key = name.strip().lower()
    reviewer = _BY_ALIAS.get(key)
    if reviewer is None:
        supported = ", ".join(item.id for item in REVIEWERS)
        raise ValueError(f"unsupported reviewer {name!r}; supported: {supported}")
    return reviewer.id


def get_reviewer(name: str) -> Reviewer:
    """Return the reviewer for an id or alias."""
    return _BY_ALIAS[normalize_agent(name)]


def format_command(command: list[str]) -> str:
    """Return a shell-readable command string."""
    return " ".join(shlex.quote(part) for part in command)


def list_agents_text() -> str:
    """Return the supported reviewer table."""
    lines = ["agent\texecutable\tmodel\teffort"]
    for reviewer in REVIEWERS:
        model = reviewer.model_flag or "unsupported"
        effort = ",".join(reviewer.efforts) if reviewer.efforts else "unsupported"
        lines.append(f"{reviewer.id}\t{reviewer.executable}\t{model}\t{effort}")
        if reviewer.notes:
            lines.append(f"\t{reviewer.notes}")
    return "\n".join(lines) + "\n"


def task_prompt(*, uncommitted: bool, base: str | None, repo: Path) -> str:
    """Return the Codex target prompt for this review."""
    if uncommitted:
        return UNCOMMITTED_TASK
    assert base is not None
    merge_base = _merge_base(repo, base)
    if merge_base:
        return (
            f"Review the code changes against the base branch '{base}'. "
            f"The merge base commit for this comparison is {merge_base}. "
            f"Run `git diff {merge_base}` to inspect the changes relative to {base}. "
            "Provide prioritized, actionable findings."
        )
    return (
        f"Review the code changes against the base branch '{base}'. "
        "Start by finding the merge diff between the current branch and "
        f"{base}'s upstream e.g. "
        f'(`git merge-base HEAD "$(git rev-parse --abbrev-ref "{base}@{{upstream}}")"`), '
        f"then run `git diff` against that SHA to see what changes we would merge "
        f"into the {base} branch. Provide prioritized, actionable findings."
    )


def full_prompt(*, uncommitted: bool, base: str | None, repo: Path) -> str:
    """Return rubric + target task + review-only constraints."""
    rubric = RUBRIC_PATH.read_text(encoding="utf-8").rstrip()
    task = task_prompt(uncommitted=uncommitted, base=base, repo=repo)
    return f"{rubric}\n\n# Task\n\n{task}\n\n# Constraints\n\n{CONSTRAINTS}\n"


def build_launch(
    name: str,
    *,
    uncommitted: bool,
    base: str | None,
    repo: Path,
    model: str | None = None,
    effort: str | None = None,
) -> Launch:
    """Build a non-interactive, review-only launch for the given agent."""
    reviewer = get_reviewer(name)
    model = model.strip() if model else None
    effort = effort.strip() if effort else None
    if model and not reviewer.model_flag:
        raise ValueError(f"{reviewer.id} does not accept --model")
    extra = _model_effort_args(reviewer, model, effort)
    if reviewer.id == "codex":
        argv = ["codex", "exec", "review", *extra]
        if uncommitted:
            argv.append("--uncommitted")
        else:
            assert base is not None
            argv.extend(["--base", base])
        return Launch(argv)
    prompt = full_prompt(uncommitted=uncommitted, base=base, repo=repo)
    return _prompt_launch(reviewer, extra, prompt)


def _model_effort_args(reviewer: Reviewer, model: str | None, effort: str | None) -> list[str]:
    args: list[str] = []
    if model:
        args.extend([reviewer.model_flag or "--model", model])
    if not effort:
        return args
    if not reviewer.efforts:
        raise ValueError(f"{reviewer.id} does not accept --effort")
    if effort not in reviewer.efforts:
        allowed = ", ".join(reviewer.efforts)
        raise ValueError(f"{reviewer.id} effort must be one of: {allowed}")
    if reviewer.effort_kind == "codex-config":
        args.extend(["--config", f"model_reasoning_effort={effort}"])
    elif reviewer.effort_kind == "flag":
        args.extend(["--effort", effort])
    elif reviewer.effort_kind == "thinking":
        args.extend(["--thinking", effort])
    elif reviewer.effort_kind == "variant":
        args.extend(["--variant", effort])
    elif reviewer.effort_kind == "amp-mode":
        args.extend(["--mode", effort])
    else:
        raise ValueError(f"{reviewer.id} does not accept --effort")
    return args


def _prompt_launch(reviewer: Reviewer, extra: list[str], prompt: str) -> Launch:
    agent = reviewer.id
    if agent == "claude":
        return Launch(
            [
                "claude",
                "--print",
                "--permission-mode",
                "plan",
                "--disallowedTools",
                "Edit,Write,NotebookEdit",
                *extra,
                prompt,
            ]
        )
    if agent == "copilot":
        return Launch(
            [
                "copilot",
                "--mode",
                "plan",
                "--allow-all-tools",
                "--no-ask-user",
                *extra,
                "--prompt",
                prompt,
            ]
        )
    if agent == "cursor":
        return Launch(["cursor-agent", "--print", "--mode", "ask", *extra, "--", prompt])
    if agent == "agy":
        return Launch(
            [
                "agy",
                "--print",
                "--mode",
                "plan",
                "--sandbox",
                *extra,
                "--prompt",
                prompt,
            ]
        )
    if agent == "opencode":
        return Launch(["opencode", "run", "--auto", *extra, prompt])
    if agent == "pi":
        return Launch(
            [
                "pi",
                "--print",
                "--tools",
                "read,grep,find,ls,bash",
                *extra,
                prompt,
            ]
        )
    if agent == "amp":
        return Launch(["amp", "--execute", *extra], stdin=prompt)
    if agent == "grok":
        return Launch(
            [
                "grok",
                "--sandbox",
                "read-only",
                "--permission-mode",
                "plan",
                *extra,
                "--single",
                prompt,
            ]
        )
    if agent == "fx":
        return Launch(["fx", "ask", "--auto", "--"], stdin=prompt)
    raise ValueError(f"no non-interactive review launch for {agent}")


def _merge_base(repo: Path, base: str) -> str | None:
    result = subprocess.run(
        ["git", "-C", str(repo), "merge-base", "HEAD", base],
        check=False,
        capture_output=True,
        text=True,
    )
    sha = result.stdout.strip()
    return sha or None
