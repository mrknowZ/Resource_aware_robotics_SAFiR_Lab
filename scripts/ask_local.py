#!/usr/bin/env python3
"""Ask the local Ollama model a question, optionally about files. Prints the answer.

Purpose: move bulk reading off the expensive model. Handing a 100k-line Unreal
log or a 300-line script to a local 32B and getting back the six relevant lines
costs nothing and saves a large amount of context.

WHAT THIS IS GOOD FOR
  - log triage            "which line causes the crash, and why"
  - file summarisation    "what does this script do, and does it call LiDAR"
  - bulk search           "which of these files write to pose_world_frame.txt"
  - boilerplate           where a test can verify the output

WHAT IT IS NOT FOR
  Anything where a confident wrong answer is expensive and hard to detect --
  experimental design, statistics, interpreting a result. Every serious problem
  in this project so far was a DETECTION problem: a 3 m frame offset that looked
  fine, a correlation of +0.347 that was one lucky fold, a "forest" that was a
  flat collision plane. More plausible-looking output does not help there; it
  adds to what must be checked.

So: delegate where verification is cheap, and check what comes back.

Examples
    python3 scripts/ask_local.py "which line causes the segfault?" sim.log
    python3 scripts/ask_local.py --tail 4000 "summarise the errors" big.log
    cat notes.txt | python3 scripts/ask_local.py "extract the numbers"
"""
import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

HOST = "http://127.0.0.1:11434"
DEFAULT_MODEL = "qwen2.5-coder:32b"


def read_slice(path: Path, head: int, tail: int) -> str:
    """Read a file, optionally only its head/tail, so huge logs stay affordable."""
    try:
        lines = path.read_text(errors="replace").splitlines()
    except Exception as exc:
        return f"<<could not read {path}: {exc}>>"
    n = len(lines)
    if head and n > head:
        body, note = lines[:head], f"(first {head} of {n} lines)"
    elif tail and n > tail:
        body, note = lines[-tail:], f"(last {tail} of {n} lines)"
    else:
        body, note = lines, f"({n} lines)"
    return f"===== {path} {note} =====\n" + "\n".join(body)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompt")
    ap.add_argument("files", nargs="*", help="files to include as context")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--head", type=int, default=0, help="only the first N lines of each file")
    ap.add_argument("--tail", type=int, default=0, help="only the last N lines of each file")
    ap.add_argument("--temperature", type=float, default=0.1,
                    help="low by default: this is used for extraction, not writing")
    ap.add_argument("--num-ctx", type=int, default=32768)
    ap.add_argument("--timeout", type=float, default=600.0)
    ap.add_argument("--json", action="store_true", help="print the raw response object")
    a = ap.parse_args()

    parts = []
    for f in a.files:
        parts.append(read_slice(Path(f), a.head, a.tail))
    if not sys.stdin.isatty():
        piped = sys.stdin.read().strip()
        if piped:
            parts.append("===== stdin =====\n" + piped)
    context = "\n\n".join(parts)

    system = ("You are assisting on a robotics research codebase. Answer only from "
              "the material given. Quote exact lines, file paths and numbers where "
              "they support the answer. If the material does not contain the answer, "
              "say so plainly instead of guessing -- a confident wrong answer is far "
              "more costly here than an admission of uncertainty.")
    prompt = f"{context}\n\n----\n{a.prompt}" if context else a.prompt

    body = json.dumps({
        "model": a.model, "prompt": prompt, "system": system, "stream": False,
        "options": {"temperature": a.temperature, "num_ctx": a.num_ctx},
    }).encode()
    req = urllib.request.Request(f"{HOST}/api/generate", data=body,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=a.timeout) as r:
            out = json.loads(r.read())
    except urllib.error.URLError as exc:
        raise SystemExit(f"cannot reach Ollama at {HOST}: {exc}\n"
                         f"start it with:  ~/.local/ollama/bin/ollama serve")
    if a.json:
        print(json.dumps(out, indent=2)); return 0
    print(out.get("response", "").strip())
    d = out.get("eval_count"), out.get("prompt_eval_count")
    if all(x is not None for x in d):
        dur = out.get("total_duration", 0) / 1e9
        print(f"\n[local {a.model}: {d[1]} prompt + {d[0]} generated tokens, {dur:.1f}s]",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
