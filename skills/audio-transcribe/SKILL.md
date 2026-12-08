---
name: audio-transcribe
description: Transcribe audio and video (voice notes from Telegram or WhatsApp, meetings, calls, recordings) with the OpenAI transcription API, including long files and optional speaker labels. Use when the user shares or points to an audio/video file and needs its text, a summary, or answers about what was said.
---

# Audio Transcribe

The script normalizes any input with ffmpeg (ogg/opus voice notes, m4a, mp4, webm, wav), splits it into chunks, uploads each chunk to `POST /v1/audio/transcriptions`, and joins the text. It uses only the Python standard library and deletes its temporary files.

## Requirements

- `ffmpeg` on PATH.
- `OPENAI_API_KEY` in the environment, or in the agents-config secrets file (`~/.config/agents-config/secrets.env`, Windows `%APPDATA%\agents-config\secrets.env`). Never print it.

## Run

```bash
T=~/.agents/skills/audio-transcribe/scripts/transcribe.py
uv run --no-project "$T" voice.ogg --language es
uv run --no-project "$T" meeting.m4a --diarize --format json --output /tmp/meeting.json
uv run --no-project "$T" a.ogg b.ogg --prompt "Kubernetes, PostgreSQL, OAuth"
```

`python3` works instead of `uv run --no-project`. Progress goes to stderr; the transcript goes to stdout or `--output`.

| Option | Use |
| --- | --- |
| `--language es` | Set when known; improves accuracy and latency. |
| `--prompt "..."` | Names, product terms, acronyms the model should spell correctly. Ignored with `--diarize`. |
| `--model` | `gpt-4o-transcribe` (default, best), `gpt-4o-mini-transcribe` (cheaper, faster), `whisper-1` (returns timestamped segments). |
| `--diarize` | Uses `gpt-4o-transcribe-diarize` and prints `[start] chunk:speaker: text`. Speaker letters restart in each chunk, so raise `--chunk-seconds` (e.g. 1200) for meetings to keep labels consistent, and verify who is who from context. |
| `--format json` | Full result with per-chunk text and segments; timestamps are shifted to the original file. |
| `--chunk-seconds` | Default 600. Lower it if the API rejects a chunk as too long or too large. |

## Understanding the audio

Transcribe first, then answer the user's question, summarize, or extract action items from the transcript yourself. Quote the transcript when precision matters and say when a passage was inaudible or uncertain.

## Data handling

Audio is sent to OpenAI. Do not transcribe audio the user did not share or ask about. Keep transcripts out of repos and chats unless requested; delete output files you created only for the task when done.
