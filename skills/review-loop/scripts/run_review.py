"""Run a non-interactive review and copy output to a temp log."""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

from reviewers import Launch, build_launch, list_agents_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run a non-interactive, review-only agent pass.")
    parser.add_argument(
        "--agent",
        help="Reviewer id. Required unless --list-agents.",
    )
    parser.add_argument(
        "--list-agents",
        action="store_true",
        help="Print supported reviewers and their review-only launch notes.",
    )
    parser.add_argument("--model", help="Model id if the agent accepts one.")
    parser.add_argument("--effort", help="Reasoning effort if the agent accepts one.")
    parser.add_argument("--repo", default=".", help="Git repository path used for merge-base.")
    target = parser.add_mutually_exclusive_group()
    target.add_argument(
        "--uncommitted",
        action="store_true",
        help="Review staged, unstaged, and untracked changes.",
    )
    target.add_argument(
        "--base",
        metavar="REF",
        help="Review the current branch against a base ref.",
    )
    parser.add_argument(
        "--log-file", help="Optional explicit log path. Defaults to the system temp directory."
    )
    return parser


def default_log_file() -> Path:
    with tempfile.NamedTemporaryFile(prefix="review-loop-", suffix=".log", delete=False) as handle:
        return Path(handle.name)


def run_and_capture(launch: Launch, log_file: Path) -> int:
    try:
        process = subprocess.Popen(
            launch.argv,
            stdin=subprocess.PIPE if launch.stdin is not None else None,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )
    except FileNotFoundError:
        message = f"{launch.argv[0]} executable was not found on PATH."
        log_file.write_text(message + "\n", encoding="utf-8")
        print(message, file=sys.stderr)
        print(f"Review log: {log_file}", file=sys.stderr)
        return 127

    if launch.stdin is not None:
        assert process.stdin is not None
        process.stdin.write(launch.stdin)
        process.stdin.close()

    with log_file.open("w", encoding="utf-8", newline="") as log:
        assert process.stdout is not None
        for line in process.stdout:
            print(line, end="")
            log.write(line)

    return_code = process.wait()
    print(f"Review log: {log_file}", file=sys.stderr)
    return return_code


def main() -> int:
    args = build_parser().parse_args()
    if args.list_agents:
        print(list_agents_text(), end="")
        return 0
    if not args.agent:
        print("run_review.py: --agent is required", file=sys.stderr)
        print(list_agents_text(), end="", file=sys.stderr)
        return 2
    if not args.uncommitted and not args.base:
        print("run_review.py: --uncommitted or --base is required", file=sys.stderr)
        return 2
    try:
        launch = build_launch(
            args.agent,
            uncommitted=args.uncommitted,
            base=args.base,
            repo=Path(args.repo).resolve(),
            model=args.model,
            effort=args.effort,
        )
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    log_file = Path(args.log_file).expanduser() if args.log_file else default_log_file()
    log_file.parent.mkdir(parents=True, exist_ok=True)
    return run_and_capture(launch, log_file)


if __name__ == "__main__":
    raise SystemExit(main())
