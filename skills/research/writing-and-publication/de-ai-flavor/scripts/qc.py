#!/usr/bin/env python3
"""Deterministic QC for de-ai-flavor: pattern scan, copy-form overlap, consistency.

All checks are advisory detectors, not automatic rewriters. Print JSON to stdout.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
WORD_RE = re.compile(r"[A-Za-z][A-Za-z'’-]*")
NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)?%?")


def read_text_arg(value: str) -> str:
    p = Path(value)
    if not p.exists():
        raise SystemExit(f"文件不存在: {value}")
    return p.read_text(encoding="utf-8", errors="ignore")


def load_patterns(path: str | None) -> dict:
    target = Path(path) if path else ASSETS / "flavor_patterns.json"
    return json.loads(target.read_text(encoding="utf-8"))


def en_ngrams(text: str, n: int) -> list[str]:
    words = [w.lower() for w in WORD_RE.findall(text)]
    return [" ".join(words[i : i + n]) for i in range(len(words) - n + 1)]


def zh_ngrams(text: str, n: int) -> list[str]:
    chars = re.findall(r"[\u4e00-\u9fff]", text)
    return ["".join(chars[i : i + n]) for i in range(len(chars) - n + 1)]


def find_overlaps(draft: str, refs: list[tuple[str, str]], en_n: int, zh_n: int) -> dict:
    en_map: dict[str, str] = {}
    zh_map: dict[str, str] = {}
    for ref_name, ref_text in refs:
        for gram in en_ngrams(ref_text, en_n):
            en_map.setdefault(gram, ref_name)
        for gram in zh_ngrams(ref_text, zh_n):
            zh_map.setdefault(gram, ref_name)

    hits: list[dict] = []
    for lang, n, table in (("en", en_n, en_map), ("zh", zh_n, zh_map)):
        if lang == "en":
            units = [w.lower() for w in WORD_RE.findall(draft)]
            grams = [" ".join(units[i : i + n]) for i in range(len(units) - n + 1)]
        else:
            units = re.findall(r"[\u4e00-\u9fff]", draft)
            grams = ["".join(units[i : i + n]) for i in range(len(units) - n + 1)]

        def emit(start: int, end: int, sources: set[str]) -> None:
            span = units[start : end + n]
            hits.append(
                {
                    "lang": lang,
                    "source": ", ".join(sorted(sources)),
                    "text": (" ".join(span) if lang == "en" else "".join(span)),
                    "length": len(span),
                }
            )

        run_start: int | None = None
        run_end = 0
        run_sources: set[str] = set()
        for i, gram in enumerate(grams):
            source = table.get(gram)
            if source:
                if run_start is None:
                    run_start = i
                run_end = i
                run_sources.add(source)
                continue
            if run_start is not None:
                emit(run_start, run_end, run_sources)
                run_start, run_sources = None, set()
        if run_start is not None:
            emit(run_start, run_end, run_sources)
    return {
        "thresholds": {"en_words": en_n, "zh_chars": zh_n},
        "overlap_count": len(hits),
        "passed": len(hits) == 0,
        "hits": hits,
    }


def scan_flavor(draft: str, patterns_path: str | None) -> dict:
    patterns = load_patterns(patterns_path)
    hits: list[dict] = []
    seen: set[tuple[int, str]] = set()
    lines = draft.splitlines() or [draft]
    for word in patterns.get("en_lexical", []):
        rx = re.compile(r"\b" + re.escape(word) + r"\b", re.I)
        for idx, line in enumerate(lines, 1):
            for m in rx.finditer(line):
                key = (idx, m.group(0).lower())
                if key in seen:
                    continue
                seen.add(key)
                hits.append({"category": "en_lexical", "line": idx, "matched": m.group(0)})
    for category in ("en_structural_regex", "zh_structural_regex"):
        for expr in patterns.get(category, []):
            rx = re.compile(expr, re.I | re.M)
            for idx, line in enumerate(lines, 1):
                m = rx.search(line)
                if m:
                    key = (idx, m.group(0).strip().lower())
                    if key in seen:
                        continue
                    seen.add(key)
                    hits.append({"category": category, "line": idx, "matched": m.group(0).strip()})
    for word in patterns.get("zh_vague", []):
        for idx, line in enumerate(lines, 1):
            key = (idx, word)
            if word in line and key not in seen:
                seen.add(key)
                hits.append({"category": "zh_vague", "line": idx, "matched": word})
    return {
        "note": "命中为提示而非禁令；逐条回锚点库核实，禁止靠禁词表机械替换。",
        "hit_count": len(hits),
        "hits": hits,
    }


def normalize_num(value: str) -> str:
    return value.replace(",", "")


def check_consistency(draft: str, skeleton: str, terms_path: str | None) -> dict:
    terms_file = Path(terms_path) if terms_path else ASSETS / "terms_template.json"
    terms = json.loads(terms_file.read_text(encoding="utf-8")) if terms_file.exists() else {}
    conflicts: list[dict] = []
    missing_terms: list[str] = []
    for zh, spec in terms.items():
        if zh.startswith("_"):
            continue
        if isinstance(spec, str):
            expected, aliases = spec, []
        else:
            expected = spec.get("en", "")
            aliases = spec.get("aliases", [])
        variants = [v for v in [expected, *aliases] if v]
        found = []
        for v in variants:
            if re.search(r"\b" + re.escape(v) + r"\b", draft, re.I):
                found.append(v)
        if len(found) > 1:
            conflicts.append({"term": zh, "variants": found})
        if zh in skeleton and not found:
            missing_terms.append(zh)

    sk_nums = {normalize_num(m.group(0)) for m in NUM_RE.finditer(skeleton)}
    dr_nums = {normalize_num(m.group(0)) for m in NUM_RE.finditer(draft)}
    missing_nums = sorted(sk_nums - dr_nums)
    return {
        "term_conflicts": conflicts,
        "missing_terms": missing_terms,
        "missing_numbers": missing_nums,
        "passed": not conflicts and not missing_terms and not missing_nums,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("all", help="跑全部检查")
    p.add_argument("--draft", required=True)
    p.add_argument("--skeleton", help="人写骨架原文，用于数字/术语漏译核查")
    p.add_argument("--anchors", help="anchors.json，用于抄形检测")
    p.add_argument("--ref", action="append", default=[], help="额外参考文本文件，可重复")
    p.add_argument("--terms")
    p.add_argument("--patterns")
    p.add_argument("--en-n", type=int, default=8)
    p.add_argument("--zh-n", type=int, default=16)
    p.add_argument("--out", help="把报告写入指定 JSON 文件")

    for name in ("flavor", "overlap", "consistency"):
        q = sub.add_parser(name, help=f"仅跑 {name} 检查")
        q.add_argument("--draft", required=True)
        if name == "flavor":
            q.add_argument("--patterns")
        if name == "overlap":
            q.add_argument("--anchors")
            q.add_argument("--ref", action="append", default=[])
            q.add_argument("--en-n", type=int, default=8)
            q.add_argument("--zh-n", type=int, default=16)
        if name == "consistency":
            q.add_argument("--skeleton", required=True)
            q.add_argument("--terms")

    args = parser.parse_args()
    draft = read_text_arg(args.draft)

    refs: list[tuple[str, str]] = []
    if getattr(args, "anchors", None):
        data = json.loads(Path(args.anchors).read_text(encoding="utf-8"))
        refs.extend((f"{a['id']}@{a['source']}", a["text"]) for a in data.get("anchors", []))
    for ref in getattr(args, "ref", []):
        refs.append((ref, read_text_arg(ref)))

    report: dict = {}
    if args.cmd in ("all", "flavor"):
        report["flavor"] = scan_flavor(draft, getattr(args, "patterns", None))
    if args.cmd in ("all", "overlap"):
        report["overlap"] = find_overlaps(draft, refs, getattr(args, "en_n", 8), getattr(args, "zh_n", 16))
    if args.cmd in ("all", "consistency"):
        skeleton = read_text_arg(args.skeleton) if getattr(args, "skeleton", None) else ""
        report["consistency"] = check_consistency(draft, skeleton, getattr(args, "terms", None))

    text = json.dumps(report, ensure_ascii=False, indent=2)
    print(text)
    if getattr(args, "out", None):
        Path(args.out).write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"错误: {exc}", file=sys.stderr)
        raise SystemExit(2)
