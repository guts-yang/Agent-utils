#!/usr/bin/env python3
"""Re-apply the local `hunyuan` model-family mapping after an ARIS re-sync.

This is a repository-local file, not an upstream ARIS artifact. Upstream
classifies reviewer models by provider family and fails closed on anything it
does not recognise; `hy4` / `hunyuan` are absent there, so both reviewer
transports reject a Hy4 verdict with "unknown family".

The project reviewer is `hy4` (family `hunyuan`, executor family `deepseek`),
declared in
`skills/research/workflows/unlearning-reproduction/references/reviewer-override.md`.
The five classifiers below must agree, otherwise `run_state.py` /
`idea_discovery_gate.py` disagree with the MCP transport and the gate blocks
even a genuine cross-family verdict.

A fresh sync of `guts-yang/Auto-claude-code-research-in-sleep` overwrites these
files, so run this script afterwards. It is idempotent: a file that already
knows `hunyuan` is skipped.

Usage:
    python3 tools/patch_hunyuan_family.py            # apply
    python3 tools/patch_hunyuan_family.py --check    # report only, exit 1 if any file is unpatched
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

REGEX_BLOCK = (
    '    if re.search(r"(^|[^a-z0-9])(hy4|hunyuan)([^a-z0-9]|$)", name):\n'
    '        families.add("hunyuan")\n'
)

# (relative path, anchor, anchor + insertion)
PATCHES = [
    (
        "tools/provenance.py",
        '    ("mistral", ("mistral", "mixtral")),\n]',
        '    ("mistral", ("mistral", "mixtral")),\n'
        '    ("hunyuan", ("hy4", "hunyuan")),\n]',
    ),
    (
        "mcp-servers/llm-chat/server.py",
        '    ("mistral", ("mistral", "mixtral")),\n]',
        '    ("mistral", ("mistral", "mixtral")),\n'
        '    ("hunyuan", ("hy4", "hunyuan")),\n]',
    ),
    (
        "tools/review_gate.py",
        '    if re.search(r"(^|[^a-z0-9])(mistral|mixtral)[0-9.]*([^a-z0-9]|$)", name):\n'
        '        families.add("mistral")\n',
        '    if re.search(r"(^|[^a-z0-9])(mistral|mixtral)[0-9.]*([^a-z0-9]|$)", name):\n'
        '        families.add("mistral")\n' + REGEX_BLOCK,
    ),
    (
        "tools/copilot_native_evidence.py",
        '    if re.search(r"(^|[^a-z0-9])(gemini|google)([^a-z0-9]|$)", name):\n'
        '        families.add("google")\n',
        '    if re.search(r"(^|[^a-z0-9])(gemini|google)([^a-z0-9]|$)", name):\n'
        '        families.add("google")\n' + REGEX_BLOCK,
    ),
    (
        "mcp-servers/manual-review/server.py",
        '    if re.search(r"(^|[^a-z0-9])(qwen|tongyi)[0-9.]*([^a-z0-9]|$)", name):\n'
        '        families.add("qwen")\n',
        '    if re.search(r"(^|[^a-z0-9])(qwen|tongyi)[0-9.]*([^a-z0-9]|$)", name):\n'
        '        families.add("qwen")\n' + REGEX_BLOCK,
    ),
]


def main(check_only: bool) -> int:
    status = 0
    for rel, anchor, replacement in PATCHES:
        path = REPO / rel
        if not path.is_file():
            print(f"MISSING  {rel}")
            status = 1
            continue

        text = path.read_text(encoding="utf-8")
        if "hunyuan" in text:
            print(f"OK       {rel}")
            continue

        if check_only:
            print(f"UNPATCHED {rel}")
            status = 1
            continue

        marker = anchor.count("\n")
        if text.count(anchor) != 1:
            print(f"ERROR    {rel}  anchor matched {text.count(anchor)} times")
            status = 1
            continue

        path.write_text(text.replace(anchor, replacement, 1), encoding="utf-8")
        print(f"PATCHED  {rel}  (+{marker + 1} lines)")

    return status


if __name__ == "__main__":
    raise SystemExit(main("--check" in sys.argv[1:]))
