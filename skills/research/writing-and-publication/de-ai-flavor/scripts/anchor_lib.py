#!/usr/bin/env python3
"""Build and query an expression-anchor library from real reference texts.

Pure standard library. PDF input is optional and requires pypdf/pdfplumber/fitz;
otherwise convert PDFs to .txt/.md first.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

SECTION_RE = {
    "en": re.compile(
        r"^(abstract|introduction|background|related\s+work|method(s)?|materials\s+and\s+methods|"
        r"result(s)?|discussion|conclusion(s)?|references)\b[:\s.]*$",
        re.I,
    ),
    "zh": re.compile(r"^(摘要|引言|前言|研究背景|背景|相关工作|方法|方法学|结果|讨论|结论|参考文献)[:：\s]*$"),
}

EN_STOP = set(
    """a an the and or but if then than that this these those of in on at to for from by with without
    as is are was were be been being it its we our you your they their he she can may might will would
    should could do does did not no nor so such into about over under between within across during
    after before while which who whom whose what when where why how all any both each few more most
    other some only own same too very just also often still yet ever never""".split()
)

ABBREVS = ("e.g.", "i.e.", "et al.", "vs.", "cf.", "Fig.", "Eq.", "No.", "Dr.", "etc.")


def detect_lang(text: str) -> str:
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    return "zh" if cjk > len(text) * 0.08 else "en"


def read_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in (".txt", ".md", ".markdown", ".text"):
        return path.read_text(encoding="utf-8", errors="ignore")
    if suffix == ".pdf":
        errors = []
        for mod in ("pypdf", "PyPDF2", "pdfplumber", "fitz"):
            try:
                m = __import__(mod)
            except ImportError:
                errors.append(mod)
                continue
            try:
                if mod in ("pypdf", "PyPDF2"):
                    reader = m.PdfReader(str(path))
                    return "\n".join((p.extract_text() or "") for p in reader.pages)
                if mod == "pdfplumber":
                    with m.open(str(path)) as pdf:
                        return "\n".join((p.extract_text() or "") for p in pdf.pages)
                doc = m.open(str(path))
                return "\n".join(p.get_text() for p in doc)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{mod}: {exc}")
        raise RuntimeError(
            "PDF 解析失败。安装 pypdf（pip install pypdf）或先把 PDF 转成 .txt/.md。已尝试: " + ", ".join(errors)
        )
    return ""


def collect_files(input_path: Path) -> list[Path]:
    exts = {".txt", ".md", ".markdown", ".text", ".pdf"}
    if input_path.is_file():
        return [input_path] if input_path.suffix.lower() in exts else []
    return sorted(p for p in input_path.rglob("*") if p.is_file() and p.suffix.lower() in exts)


def section_of(line: str, lang: str) -> str | None:
    stripped = line.strip()
    if not stripped or len(stripped) > 60:
        return None
    m = SECTION_RE[lang].match(stripped)
    return stripped.rstrip(":.： ") if m else None


def split_sentences(text: str, lang: str) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    if lang == "zh":
        parts = re.split(r"(?<=[。！？；])", text)
    else:
        protected = text
        for abbr in ABBREVS:
            protected = protected.replace(abbr, abbr.replace(".", "<DOT>"))
        parts = re.split(r'(?<=[.!?])\s+(?=[A-Z("])', protected)
        parts = [p.replace("<DOT>", ".") for p in parts]
    return [p.strip() for p in parts if p.strip()]


def tokenize(text: str, lang: str) -> list[str]:
    if lang == "zh":
        chars = re.findall(r"[\u4e00-\u9fff]", text)
        return [a + b for a, b in zip(chars, chars[1:])]
    words = re.findall(r"[A-Za-z][A-Za-z'’-]*", text.lower())
    return [w for w in words if len(w) > 2 and w not in EN_STOP]


def build(input_path: Path, output: Path, lang: str) -> int:
    files = collect_files(input_path)
    if not files:
        raise SystemExit(f"未在 {input_path} 找到可用的 .txt/.md/.pdf 文件")
    anchors: list[dict] = []
    for path in files:
        text = read_text(path)
        if not text.strip():
            continue
        use_lang = lang if lang != "auto" else detect_lang(text)
        section = "全文" if use_lang == "zh" else "FullText"
        bucket: list[str] = []
        groups: list[tuple[str, list[str]]] = []

        def flush() -> None:
            if bucket:
                groups.append((section, list(bucket)))
                bucket.clear()

        for line in text.splitlines():
            heading = section_of(line, use_lang)
            if heading:
                flush()
                section = heading
            else:
                bucket.append(line)
        flush()

        for sec, lines in groups:
            for sent in split_sentences(" ".join(lines), use_lang):
                tokens = tokenize(sent, use_lang)
                min_len = 12 if use_lang == "zh" else 8
                if len(tokens) < min_len:
                    continue
                anchors.append(
                    {
                        "id": f"A{len(anchors) + 1:04d}",
                        "source": str(path),
                        "section": sec,
                        "text": sent,
                        "tokens": tokens,
                    }
                )

    payload = {
        "meta": {
            "built_at": datetime.now(timezone.utc).isoformat(),
            "input": str(input_path),
            "files": [str(p) for p in files],
            "anchor_count": len(anchors),
        },
        "anchors": anchors,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"锚点库已写入 {output}：{len(anchors)} 条锚点，来自 {len(files)} 个文件")
    return 0


def retrieve(anchors_path: Path, query: str, topk: int, lang: str) -> int:
    payload = json.loads(anchors_path.read_text(encoding="utf-8"))
    use_lang = lang if lang != "auto" else detect_lang(query)
    q_tokens = set(tokenize(query, use_lang))
    if not q_tokens:
        raise SystemExit("查询没有可用 token，请给出更长的段落或关键词")
    scored = []
    for anchor in payload["anchors"]:
        a_tokens = set(anchor.get("tokens") or tokenize(anchor["text"], use_lang))
        if not a_tokens:
            continue
        inter = len(q_tokens & a_tokens)
        jaccard = inter / len(q_tokens | a_tokens)
        coverage = inter / len(q_tokens)
        scored.append(
            {
                "id": anchor["id"],
                "source": anchor["source"],
                "section": anchor["section"],
                "text": anchor["text"],
                "score": round(0.6 * jaccard + 0.4 * coverage, 4),
            }
        )
    scored.sort(key=lambda x: x["score"], reverse=True)
    result = {
        "query_lang": use_lang,
        "note": (
            "跨语言检索（中文查询 / 英文语料）仅按字符 bigram 词面召回，语义匹配由执行者阅读候选后完成；"
            "必要时先用英文关键词或英文草稿再检索。"
            if use_lang == "zh"
            else "按词汇重合召回，语义匹配由执行者阅读候选后完成。"
        ),
        "candidates": scored[:topk],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_build = sub.add_parser("build", help="从文本/PDF 构建锚点库")
    p_build.add_argument("--input", required=True, help="文件或目录")
    p_build.add_argument("--output", required=True, help="anchors.json 输出路径")
    p_build.add_argument("--lang", default="auto", choices=["auto", "en", "zh"])

    p_ret = sub.add_parser("retrieve", help="检索与当前段落相近的真实表达")
    p_ret.add_argument("--anchors", required=True)
    p_ret.add_argument("--query", required=True)
    p_ret.add_argument("--topk", type=int, default=5)
    p_ret.add_argument("--lang", default="auto", choices=["auto", "en", "zh"])

    args = parser.parse_args()
    try:
        if args.cmd == "build":
            return build(Path(args.input), Path(args.output), args.lang)
        return retrieve(Path(args.anchors), args.query, args.topk, args.lang)
    except (RuntimeError, OSError, json.JSONDecodeError) as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
