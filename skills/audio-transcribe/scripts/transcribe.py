"""Transcribe audio or video files with the OpenAI transcription API.

Normalizes any input with ffmpeg, splits long audio into chunks, uploads each chunk,
and joins the results. Temporary files are always removed. No third-party packages.
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

API_URL = "https://api.openai.com/v1/audio/transcriptions"
DEFAULT_MODEL = "gpt-4o-transcribe"
DIARIZE_MODEL = "gpt-4o-transcribe-diarize"
RETRY_STATUSES = {408, 409, 429, 500, 502, 503, 504}
ATTEMPTS = 4


def secrets_file() -> Path:
    if platform.system() == "Windows" and os.environ.get("APPDATA"):
        return Path(os.environ["APPDATA"]) / "agents-config" / "secrets.env"
    return Path.home() / ".config" / "agents-config" / "secrets.env"


def read_secret(name: str, path: Path | None = None) -> str | None:
    if os.environ.get(name):
        return os.environ[name]
    source = path or secrets_file()
    if not source.is_file():
        return None
    for line in source.read_text(encoding="utf-8").splitlines():
        key, sep, value = line.strip().removeprefix("export ").partition("=")
        if sep and key.strip() == name:
            return value.strip().strip("'\"") or None
    return None


def require(tool: str) -> str:
    path = shutil.which(tool)
    if not path:
        raise RuntimeError(f"{tool} is required; install ffmpeg")
    return path


def split_audio(source: Path, workdir: Path, chunk_seconds: int) -> list[Path]:
    """Convert to mono 16 kHz MP3 and split into chunk_seconds segments."""
    pattern = workdir / "chunk-%03d.mp3"
    command = [
        require("ffmpeg"),
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(source),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-c:a",
        "libmp3lame",
        "-b:a",
        "48k",
        "-f",
        "segment",
        "-segment_time",
        str(chunk_seconds),
        "-reset_timestamps",
        "1",
        str(pattern),
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise RuntimeError(f"ffmpeg failed for {source}: {result.stderr.strip()}")
    chunks = sorted(workdir.glob("chunk-*.mp3"))
    if not chunks:
        raise RuntimeError(f"ffmpeg produced no audio for {source}")
    return chunks


def multipart(fields: dict[str, str], file_path: Path) -> tuple[bytes, str]:
    boundary = uuid.uuid4().hex
    parts: list[bytes] = []
    for name, value in fields.items():
        parts.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n'
            f"{value}\r\n".encode()
        )
    mime = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    parts.append(
        f'--{boundary}\r\nContent-Disposition: form-data; name="file"; '
        f'filename="{file_path.name}"\r\nContent-Type: {mime}\r\n\r\n'.encode()
    )
    parts.append(file_path.read_bytes())
    parts.append(f"\r\n--{boundary}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def request_fields(args: argparse.Namespace) -> dict[str, str]:
    fields = {"model": args.model}
    if args.diarize:
        fields["response_format"] = "diarized_json"
        fields["chunking_strategy"] = "auto"
    elif args.model == "whisper-1":
        fields["response_format"] = "verbose_json"
    else:
        fields["response_format"] = "json"
    if args.language:
        fields["language"] = args.language
    if args.prompt and not args.diarize:
        fields["prompt"] = args.prompt
    return fields


def transcribe_chunk(chunk: Path, fields: dict[str, str], api_key: str) -> dict:
    body, content_type = multipart(fields, chunk)
    request = urllib.request.Request(
        API_URL,
        data=body,
        method="POST",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": content_type},
    )
    for attempt in range(1, ATTEMPTS + 1):
        try:
            with urllib.request.urlopen(request, timeout=600) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", "replace")[:2000]
            if error.code not in RETRY_STATUSES or attempt == ATTEMPTS:
                raise RuntimeError(f"OpenAI API {error.code}: {detail}") from error
        except urllib.error.URLError as error:
            if attempt == ATTEMPTS:
                raise RuntimeError(f"OpenAI API unreachable: {error.reason}") from error
        time.sleep(2**attempt)
    raise AssertionError("unreachable")


def shift_segments(segments: list[dict], offset: float) -> list[dict]:
    shifted = []
    for segment in segments:
        item = dict(segment)
        for key in ("start", "end"):
            if isinstance(item.get(key), int | float):
                item[key] = round(item[key] + offset, 3)
        shifted.append(item)
    return shifted


def transcribe_file(source: Path, args: argparse.Namespace, api_key: str) -> dict:
    fields = request_fields(args)
    with tempfile.TemporaryDirectory(prefix="transcribe-") as tmp:
        chunks = split_audio(source, Path(tmp), args.chunk_seconds)
        results: list[dict] = []
        for index, chunk in enumerate(chunks):
            payload = transcribe_chunk(chunk, fields, api_key)
            offset = float(index * args.chunk_seconds)
            results.append(
                {
                    "index": index,
                    "offset": offset,
                    "text": (payload.get("text") or "").strip(),
                    "segments": shift_segments(payload.get("segments") or [], offset),
                }
            )
            print(f"[{source.name}] chunk {index + 1}/{len(chunks)} done", file=sys.stderr)
    return {
        "file": str(source),
        "model": args.model,
        "text": "\n".join(str(item["text"]) for item in results if item["text"]),
        "chunks": results,
    }


def render_text(result: dict, diarize: bool) -> str:
    if not diarize:
        return result["text"]
    lines = []
    for chunk in result["chunks"]:
        for segment in chunk["segments"]:
            speaker = f"{chunk['index']}:{segment.get('speaker', '?')}"
            lines.append(f"[{segment.get('start', 0):>8.1f}s] {speaker}: {segment['text'].strip()}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Transcribe audio/video with OpenAI.")
    parser.add_argument("files", nargs="+", type=Path, help="Audio or video files.")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Default {DEFAULT_MODEL}.")
    parser.add_argument("--language", help="ISO-639-1 hint, e.g. es or en.")
    parser.add_argument("--prompt", help="Vocabulary/context hint (names, jargon).")
    parser.add_argument("--diarize", action="store_true", help=f"Speaker labels ({DIARIZE_MODEL}).")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument(
        "--chunk-seconds", type=int, default=600, help="Split length (default 600)."
    )
    parser.add_argument("--output", type=Path, help="Write the result here instead of stdout.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.diarize and args.model == DEFAULT_MODEL:
        args.model = DIARIZE_MODEL
    api_key = read_secret("OPENAI_API_KEY")
    if not api_key:
        print(
            "error: OPENAI_API_KEY is not set (env or agents-config secrets.env)", file=sys.stderr
        )
        return 2
    missing = [str(path) for path in args.files if not path.is_file()]
    if missing:
        print(f"error: file not found: {', '.join(missing)}", file=sys.stderr)
        return 2
    try:
        results = [transcribe_file(path, args, api_key) for path in args.files]
    except RuntimeError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if args.format == "json":
        output = json.dumps(
            results if len(results) > 1 else results[0], ensure_ascii=False, indent=2
        )
    else:
        rendered = [render_text(result, args.diarize) for result in results]
        if len(results) > 1:
            rendered = [
                f"## {r['file']}\n\n{text}" for r, text in zip(results, rendered, strict=True)
            ]
        output = "\n\n".join(rendered)
    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")
        print(args.output)
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
