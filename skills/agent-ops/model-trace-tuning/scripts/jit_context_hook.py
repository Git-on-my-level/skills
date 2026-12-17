#!/usr/bin/env python3
"""SessionStart JIT context hook for Claude Code and Codex (layer 3).

Reads the hook's JSON input on stdin, works out the session's model and
runner, loads the matching tiny markdown slices, and prints the standard
SessionStart output:

    {"hookSpecificOutput": {"hookEventName": "SessionStart",
                            "additionalContext": "..."}}

Slice layout (``--slices-dir``, default ``$JIT_SLICES_DIR`` or
``~/.config/agent-jit``):

    models/<name>.md    loaded when <name> is a substring of the model id
                        (lowercased); every match loads in the order it appears in
                        the id, so
                        models/claude.md + models/opus.md both apply to
                        "claude-opus-5-5"
    runners/<name>.md   loaded when <name> equals the runner

Model: stdin ``model`` (string, or object with ``id``/``name``), then
``$JIT_MODEL``, then the harness default env var (claude: ``$ANTHROPIC_MODEL``,
codex: ``$CODEX_MODEL``).
Runner: ``--runner``, then ``$JIT_RUNNER``.

Fail-open: any error prints nothing and exits 0, so a broken slice never
blocks a session. Stdlib only.

Install (Claude Code ``settings.json``):

    "hooks": {"SessionStart": [{"hooks": [{"type": "command",
      "command": "python3 /path/to/jit_context_hook.py --harness claude"}]}]}
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

MAX_SLICE_BYTES = 1_200
MAX_TOTAL_BYTES = 4_000
HARNESS_MODEL_ENV = {"claude": "ANTHROPIC_MODEL", "codex": "CODEX_MODEL"}


def resolve_model(payload: dict, harness: str) -> str:
    model = payload.get("model")
    if isinstance(model, dict):
        model = model.get("id") or model.get("name") or model.get("display_name")
    if not isinstance(model, str) or not model:
        model = os.environ.get("JIT_MODEL") or os.environ.get(HARNESS_MODEL_ENV.get(harness, ""), "")
    return model.strip().lower()


def read_slice(path: Path) -> str:
    text = path.read_text(encoding="utf-8").strip()
    return text[:MAX_SLICE_BYTES]


def collect(slices_dir: Path, model: str, runner: str) -> list[str]:
    parts: list[str] = []
    models_dir = slices_dir / "models"
    if model and models_dir.is_dir():
        names = sorted((p for p in models_dir.glob("*.md") if p.stem.lower() in model), key=lambda p: (model.find(p.stem.lower()), p.stem))
        parts.extend(read_slice(p) for p in names)
    runner_file = slices_dir / "runners" / f"{runner}.md"
    if runner and runner_file.is_file():
        parts.append(read_slice(runner_file))
    return [p for p in parts if p]


def render(parts: list[str]) -> str:
    context = "\n\n".join(parts)[:MAX_TOTAL_BYTES]
    return json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context}})


def run(args: argparse.Namespace) -> int:
    raw = sys.stdin.read() if not sys.stdin.isatty() else ""
    payload = json.loads(raw) if raw.strip() else {}
    if not isinstance(payload, dict):
        payload = {}
    model = resolve_model(payload, args.harness)
    runner = (args.runner or os.environ.get("JIT_RUNNER", "")).strip().lower()
    parts = collect(Path(args.slices_dir).expanduser(), model, runner)
    if parts:
        print(render(parts))
    return 0


def self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "models").mkdir()
        (root / "runners").mkdir()
        (root / "models" / "claude.md").write_text("- family rule\n")
        (root / "models" / "opus.md").write_text("- opus rule\n")
        (root / "models" / "astra.md").write_text("- astra rule\n")
        (root / "runners" / "headless.md").write_text("- runner rule\n")
        parts = collect(root, "claude-opus-5-5", "headless")
        assert parts == ["- family rule", "- opus rule", "- runner rule"], parts
        assert collect(root, "", "") == []
        assert collect(root, "gpt-6.3-astra", "missing") == ["- astra rule"]
        assert resolve_model({"model": {"id": "Claude-Opus-5-5"}}, "claude") == "claude-opus-5-5"
        out = json.loads(render(parts))
        assert out["hookSpecificOutput"]["hookEventName"] == "SessionStart"
        assert "opus rule" in out["hookSpecificOutput"]["additionalContext"]
    print("self-test OK")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="SessionStart hook: inject per-model and per-runner markdown slices.")
    parser.add_argument("--slices-dir", default=os.environ.get("JIT_SLICES_DIR", "~/.config/agent-jit"), help="directory holding models/*.md and runners/*.md")
    parser.add_argument("--harness", choices=sorted(HARNESS_MODEL_ENV), default="claude", help="which env var supplies the model when stdin has none")
    parser.add_argument("--runner", default="", help="runner name to match runners/<name>.md (default $JIT_RUNNER)")
    parser.add_argument("--self-test", action="store_true", help="run built-in checks and exit")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    try:
        return run(args)
    except Exception:  # fail-open: never block a session
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
