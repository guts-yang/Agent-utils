#!/usr/bin/env python3
"""补齐抖音搜索样本的公开互动指标与作者粉丝数据，并计算选题客观评估指标。

仅依赖 Python 3.9+ 标准库与系统 curl，无需第三方包。
注意：抖音公开接口不对外返回播放量，本脚本绝不估算或伪造播放量。
"""

from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import re
import statistics
import subprocess
import sys
import time
from typing import Any, Optional

APP_UA = "Aweme 350101 rv:350101 (iPhone; iOS 17.0; zh_CN) Cronet"
MOBILE_UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
    "AppleWebKit/605.1.15 Mobile/15E148"
)
FEED_URL = "https://aweme.snssdk.com/aweme/v1/feed/?aweme_id={video_id}&aid=1128"
SHARE_VIDEO_URL = "https://www.iesdouyin.com/share/video/{video_id}/"
USER_INFO_URL = "https://www.iesdouyin.com/web/api/v2/user/info/?sec_uid={sec_uid}"


def curl_get(url: str, user_agent: str, timeout: int = 12) -> str:
    cmd = [
        "curl",
        "-sL",
        "--compressed",
        "--connect-timeout",
        "6",
        "--max-time",
        str(timeout),
        "-A",
        user_agent,
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return res.stdout or ""


def parse_cn_count(text: Optional[str]) -> Optional[int]:
    if not text:
        return None
    s = str(text).strip().replace(",", "")
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([万亿wW])?", s)
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2)
    if unit in ("万", "w", "W"):
        val *= 10000
    elif unit == "亿":
        val *= 100000000
    return int(round(val))


def extract_video_id(value: str) -> Optional[str]:
    if not value:
        return None
    s = str(value).strip()
    if re.fullmatch(r"\d{16,22}", s):
        return s
    m = re.search(r"/(?:video|note)/(\d{16,22})", s)
    return m.group(1) if m else None


def fetch_video_detail(video_id: str) -> dict[str, Any]:
    """先走 aweme/v1/feed，未命中则走 iesdouyin 分享页兜底。"""
    item = None
    source = None

    raw = curl_get(FEED_URL.format(video_id=video_id), APP_UA)
    if raw:
        try:
            data = json.loads(raw)
            for cand in data.get("aweme_list") or []:
                if str(cand.get("aweme_id") or "") == video_id:
                    item = cand
                    source = "aweme_feed"
                    break
        except json.JSONDecodeError:
            pass

    if item is None:
        html = curl_get(SHARE_VIDEO_URL.format(video_id=video_id), MOBILE_UA)
        m = re.search(r"window\._ROUTER_DATA\s*=\s*(\{.*?\})\s*</script>", html, re.S)
        if m:
            try:
                rd = json.loads(m.group(1))
                for val in (rd.get("loaderData") or {}).values():
                    if isinstance(val, dict) and isinstance(val.get("videoInfoRes"), dict):
                        il = val["videoInfoRes"].get("item_list") or []
                        for cand in il:
                            if str(cand.get("aweme_id") or "") == video_id:
                                item = cand
                                source = "iesdouyin_share"
                                break
                    if item is not None:
                        break
            except json.JSONDecodeError:
                pass

    if item is None:
        return {"video_id": video_id, "detail_ok": False, "detail_source": "miss"}

    st = item.get("statistics") or {}
    au = item.get("author") or {}
    video = item.get("video") or {}
    create_time = item.get("create_time")
    duration_ms = video.get("duration") or item.get("duration")

    def to_int(v: Any) -> Optional[int]:
        if v is None or isinstance(v, bool):
            return None
        try:
            return int(v)
        except (TypeError, ValueError):
            return None

    return {
        "video_id": video_id,
        "detail_ok": True,
        "detail_source": source,
        "desc": (item.get("desc") or "").strip(),
        "create_time": to_int(create_time),
        "duration_sec": round(duration_ms / 1000.0, 1) if to_int(duration_ms) else None,
        "digg_count": to_int(st.get("digg_count")),
        "comment_count": to_int(st.get("comment_count")),
        "collect_count": to_int(st.get("collect_count")),
        "share_count": to_int(st.get("share_count")),
        "author_sec_uid": (au.get("sec_uid") or "").strip() or None,
        "author_nickname": (au.get("nickname") or "").strip() or None,
    }


def fetch_author_info(sec_uid: str) -> dict[str, Any]:
    raw = curl_get(USER_INFO_URL.format(sec_uid=sec_uid), MOBILE_UA)
    if not raw:
        return {"sec_uid": sec_uid, "author_ok": False}
    try:
        data = json.loads(raw)
        ui = data.get("user_info") or {}
        if not ui:
            return {"sec_uid": sec_uid, "author_ok": False}

        def to_int(v: Any) -> Optional[int]:
            if v is None or isinstance(v, bool):
                return None
            try:
                return int(v)
            except (TypeError, ValueError):
                return None

        fans = to_int(ui.get("mplatform_followers_count"))
        if fans is None:
            fans = to_int(ui.get("follower_count"))
        aweme_count = to_int(ui.get("aweme_count"))
        total_favorited = to_int(ui.get("total_favorited"))
        avg_digg = (
            round(total_favorited / aweme_count, 1)
            if (total_favorited is not None and aweme_count and aweme_count > 0)
            else None
        )
        return {
            "sec_uid": sec_uid,
            "author_ok": True,
            "nickname": (ui.get("nickname") or "").strip() or None,
            "follower_count": fans,
            "aweme_count": aweme_count,
            "total_favorited": total_favorited,
            "author_avg_digg": avg_digg,
        }
    except json.JSONDecodeError:
        return {"sec_uid": sec_uid, "author_ok": False}


def fmt_num(v: Optional[float]) -> str:
    if v is None:
        return "未获取"
    if abs(v) >= 10000:
        return f"{v / 10000:.2f}万"
    if isinstance(v, float) and not v.is_integer():
        return f"{v:.1f}"
    return str(int(v))


def fmt_pct(v: Optional[float]) -> str:
    if v is None:
        return "未获取"
    return f"{v * 100:.1f}%"


def fmt_date(ts: Optional[int]) -> str:
    if not ts:
        return "未获取"
    return datetime.fromtimestamp(ts, tz=timezone.utc).astimezone().strftime("%Y-%m-%d")


def load_input(path: Optional[Path], urls: list[str], topic_override: Optional[str]) -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    topic = topic_override or ""
    keywords: list[str] = []

    if path is not None:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            items.extend(data)
        elif isinstance(data, dict):
            topic = topic or str(data.get("topic") or "")
            keywords = list(data.get("keywords") or [])
            items.extend(data.get("items") or [])

    for u in urls:
        vid = extract_video_id(u)
        if vid:
            items.append({"video_id": vid, "url": f"https://www.douyin.com/video/{vid}"})

    # 按 video_id 去重，保留首次出现的信息并合并 sort_tab / keyword
    dedup: dict[str, dict[str, Any]] = {}
    for row in items:
        vid = extract_video_id(row.get("video_id") or row.get("url") or "")
        if not vid:
            continue
        if vid not in dedup:
            dedup[vid] = {
                "video_id": vid,
                "url": f"https://www.douyin.com/video/{vid}",
                "keywords": [row["keyword"]] if row.get("keyword") else [],
                "sort_tabs": [row["sort_tab"]] if row.get("sort_tab") else [],
                "card_title": (row.get("card_title") or row.get("desc") or "").strip(),
                "card_author": (row.get("card_author") or row.get("author_name") or "").strip(),
                "card_like_text": (row.get("card_like_text") or "").strip(),
                "card_time_text": (row.get("card_time_text") or "").strip(),
                # 浏览器 React Fiber 预取字段（存在时可免去重复视频接口请求并达到 100% 覆盖）
                "prefetched_desc": (row.get("desc") or "").strip() or None,
                "prefetched_create_time": row.get("create_time") or None,
                "prefetched_duration_sec": row.get("duration_sec"),
                "prefetched_aweme_type": row.get("aweme_type"),
                "prefetched_digg": row.get("digg_count"),
                "prefetched_comment": row.get("comment_count"),
                "prefetched_collect": row.get("collect_count"),
                "prefetched_share": row.get("share_count"),
                "prefetched_sec_uid": (row.get("author_sec_uid") or "").strip() or None,
                "prefetched_author": (row.get("author_name") or "").strip() or None,
            }
        else:
            existing = dedup[vid]
            if row.get("keyword") and row["keyword"] not in existing["keywords"]:
                existing["keywords"].append(row["keyword"])
            if row.get("sort_tab") and row["sort_tab"] not in existing["sort_tabs"]:
                existing["sort_tabs"].append(row["sort_tab"])

    return {"topic": topic, "keywords": keywords, "items": list(dedup.values())}


def compute_metrics(records: list[dict[str, Any]], now_ts: int) -> dict[str, Any]:
    total = len(records)
    detail_ok = [r for r in records if r.get("detail_ok")]
    author_ok = [r for r in records if r.get("author_ok")]
    with_digg = [r for r in records if r.get("effective_digg") is not None]

    ranked = sorted(with_digg, key=lambda r: r["effective_digg"], reverse=True)
    top10 = ranked[:10]

    # 1. 低粉爆款统计
    low_fan_1w = [r for r in author_ok if (r.get("follower_count") or 0) < 10000]
    low_fan_hits_1w = [
        r
        for r in low_fan_1w
        if (r.get("effective_digg") or 0) >= 3000
        or ((r.get("effective_digg") or 0) >= 1000 and (r.get("like_to_fan_ratio") or 0) >= 5.0)
    ]
    low_fan_strong_5w = [
        r
        for r in author_ok
        if (r.get("follower_count") or 0) < 50000 and (r.get("effective_digg") or 0) >= 10000
    ]
    unique_low_fan_hit_authors = len(
        {r.get("author_sec_uid") or r.get("effective_author") for r in low_fan_hits_1w if r.get("author_sec_uid") or r.get("effective_author")}
    )

    # 2. 独立作者集中度（Top10）
    top10_authors = [
        r.get("author_sec_uid") or r.get("effective_author")
        for r in top10
        if (r.get("author_sec_uid") or r.get("effective_author"))
    ]
    author_counter = Counter(top10_authors)
    unique_authors_top10 = len(author_counter)
    top1_author_count = author_counter.most_common(1)[0][1] if author_counter else 0
    top1_author_share = (
        round(top1_author_count / len(top10_authors), 3) if top10_authors else None
    )

    # 3. 异动倍数（Outlier Score）
    outliers = [r["outlier_score"] for r in author_ok if r.get("outlier_score") is not None]
    strong_outliers = [r for r in author_ok if (r.get("outlier_score") or 0) >= 5.0]
    median_outlier = round(statistics.median(outliers), 2) if outliers else None

    # 4. 互动传播结构（仅对有完整四维互动且点赞 >= 50 的样本算中位数）
    valid_eng = [r for r in detail_ok if (r.get("digg_count") or 0) >= 50]
    share_ratios = [
        r["share_count"] / r["digg_count"]
        for r in valid_eng
        if r.get("share_count") is not None
    ]
    collect_ratios = [
        r["collect_count"] / r["digg_count"]
        for r in valid_eng
        if r.get("collect_count") is not None
    ]
    comment_ratios = [
        r["comment_count"] / r["digg_count"]
        for r in valid_eng
        if r.get("comment_count") is not None
    ]

    # 5. 生命周期（近 30 天 / 30~90 天 / 90 天以上）
    timed = [r for r in detail_ok if r.get("create_time")]
    recent_30d = [r for r in timed if (now_ts - r["create_time"]) <= 30 * 86400]
    mid_90d = [r for r in timed if 30 * 86400 < (now_ts - r["create_time"]) <= 90 * 86400]
    older_90d = [r for r in timed if (now_ts - r["create_time"]) > 90 * 86400]
    recent_30d_hits = [r for r in recent_30d if (r.get("effective_digg") or 0) >= 3000]
    recent_30d_low_fan_hits = [
        r
        for r in recent_30d
        if r.get("author_ok")
        and (r.get("follower_count") or 0) < 10000
        and ((r.get("effective_digg") or 0) >= 1000 and (r.get("like_to_fan_ratio") or 0) >= 5.0)
    ]

    diggs = [r["effective_digg"] for r in with_digg]
    fans_list = [r["follower_count"] for r in author_ok if r.get("follower_count") is not None]

    # 6. 客观信号初筛（仅供参考，Agent 仍须结合公式与红队分析下最终结论）
    signals = []
    if unique_low_fan_hit_authors >= 3:
        signals.append("低粉验证通过：存在≥3个独立低粉账号跑出起量/爆款作品")
    elif unique_low_fan_hit_authors >= 1:
        signals.append(f"低粉验证偏弱：仅发现 {unique_low_fan_hit_authors} 个独立低粉起量账号")
    else:
        signals.append("低粉验证未通过：样本中未发现粉丝<1万的起量爆款")

    if top1_author_share is not None and top1_author_share >= 0.5 and len(top10_authors) >= 4:
        signals.append("单作者垄断警告：Top10 中半数以上来自同一账号")
    elif unique_authors_top10 >= 6:
        signals.append(f"作者分散良好：Top10 来自 {unique_authors_top10} 个独立账号")

    if median_outlier is not None:
        if median_outlier >= 3.0:
            signals.append(f"选题拉动强：作者异动倍数中位数达 {median_outlier}×")
        elif median_outlier < 1.0:
            signals.append(f"选题拉动弱：作者异动倍数中位数仅 {median_outlier}×（低于作者平时均值）")

    if timed and len(recent_30d_hits) == 0 and len(older_90d) >= 3:
        signals.append("衰退/红海预警：高赞样本主要集中在 90 天前，近 30 天缺乏高赞新样本")

    return {
        "total_samples": total,
        "detail_ok_count": len(detail_ok),
        "author_ok_count": len(author_ok),
        "play_count_available": False,
        "digg_median": int(round(statistics.median(diggs))) if diggs else None,
        "digg_max": max(diggs) if diggs else None,
        "fans_median": int(round(statistics.median(fans_list))) if fans_list else None,
        "low_fan_1w_total": len(low_fan_1w),
        "low_fan_1w_hit_count": len(low_fan_hits_1w),
        "low_fan_1w_hit_rate": round(len(low_fan_hits_1w) / len(author_ok), 3) if author_ok else None,
        "unique_low_fan_hit_authors": unique_low_fan_hit_authors,
        "low_fan_5w_10k_like_count": len(low_fan_strong_5w),
        "top10_sample_count": len(top10),
        "unique_authors_in_top10": unique_authors_top10,
        "top1_author_count_in_top10": top1_author_count,
        "top1_author_share_in_top10": top1_author_share,
        "median_outlier_score": median_outlier,
        "strong_outlier_5x_count": len(strong_outliers),
        "median_share_to_like": round(statistics.median(share_ratios), 4) if share_ratios else None,
        "median_collect_to_like": round(statistics.median(collect_ratios), 4) if collect_ratios else None,
        "median_comment_to_like": round(statistics.median(comment_ratios), 4) if comment_ratios else None,
        "timed_sample_count": len(timed),
        "recent_30d_count": len(recent_30d),
        "recent_30d_hit_count": len(recent_30d_hits),
        "recent_30d_low_fan_hit_count": len(recent_30d_low_fan_hits),
        "mid_30_90d_count": len(mid_90d),
        "older_90d_count": len(older_90d),
        "signals": signals,
    }


def render_markdown(payload: dict[str, Any]) -> str:
    m = payload["metrics"]
    lines = [
        f"# 抖音选题数据证据表：{payload.get('topic') or '未命名选题'}",
        "",
        f"- 采集时间：{payload['observed_at']}",
        f"- 搜索词：{', '.join(payload.get('keywords') or ['手动指定链接'])}",
        f"- 样本统计：去重共 **{m['total_samples']}** 条，视频详情补齐 **{m['detail_ok_count']}** 条，作者粉丝补齐 **{m['author_ok_count']}** 条",
        "- 数据边界：抖音公开接口不提供播放量，以下均基于公开互动指标与作者主页指标实测。",
        "",
        "## 核心量化指标",
        "",
        "| 维度 | 指标 | 实测值 |",
        "| --- | --- | --- |",
        f"| 热度概览 | 样本点赞中位数 / 最高赞 | {fmt_num(m['digg_median'])} / {fmt_num(m['digg_max'])} |",
        f"| 低粉爆款 | 粉丝<1万起量样本数（独立作者数） | {m['low_fan_1w_hit_count']} 条（{m['unique_low_fan_hit_authors']} 个作者） |",
        f"| 低粉爆款 | 低粉起量占已补齐作者样本比 | {fmt_pct(m['low_fan_1w_hit_rate'])} |",
        f"| 低粉爆款 | 粉丝<5万且点赞≥1万样本数 | {m['low_fan_5w_10k_like_count']} 条 |",
        f"| 作者集中度 | Top{m['top10_sample_count']} 独立作者数 / 头号作者占比 | {m['unique_authors_in_top10']} 个 / {fmt_pct(m['top1_author_share_in_top10'])} |",
        f"| 选题带飞度 | 作者异动倍数中位数（≥5×样本数） | {fmt_num(m['median_outlier_score'])}×（{m['strong_outlier_5x_count']} 条） |",
        f"| 传播结构 | 转发/赞 · 收藏/赞 · 评论/赞（中位数） | {fmt_pct(m['median_share_to_like'])} · {fmt_pct(m['median_collect_to_like'])} · {fmt_pct(m['median_comment_to_like'])} |",
        f"| 生命周期 | 近30天 / 30-90天 / >90天 样本数 | {m['recent_30d_count']}（高赞{m['recent_30d_hit_count']}） / {m['mid_30_90d_count']} / {m['older_90d_count']} |",
        "",
        "## 客观信号提示",
        "",
    ]
    for sig in m["signals"]:
        lines.append(f"- {sig}")

    lines.extend(
        [
            "",
            "## 样本明细（按点赞降序）",
            "",
            "| # | 文案/标题 | 点赞 | 评论 | 收藏 | 转发 | 作者 | 粉丝 | 作品数 | 场均赞 | 赞粉比 | 异动倍数 | 发布日期 | 链接 |",
            "| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |",
        ]
    )

    records = sorted(
        payload["records"],
        key=lambda r: r["effective_digg"] if r.get("effective_digg") is not None else -1,
        reverse=True,
    )
    for idx, r in enumerate(records, 1):
        title = (r.get("effective_title") or "未获取").replace("|", "｜").replace("\n", " ")[:28]
        author = (r.get("effective_author") or "未获取").replace("|", "｜")[:14]
        ratio = f"{r['like_to_fan_ratio']:.1f}×" if r.get("like_to_fan_ratio") is not None else "未获取"
        outlier = f"{r['outlier_score']:.1f}×" if r.get("outlier_score") is not None else "未获取"
        date_str = fmt_date(r.get("create_time"))
        if date_str == "未获取" and r.get("card_time_text"):
            date_str = r["card_time_text"]
        lines.append(
            f"| {idx} | {title} | {fmt_num(r.get('effective_digg'))} | {fmt_num(r.get('comment_count'))} | "
            f"{fmt_num(r.get('collect_count'))} | {fmt_num(r.get('share_count'))} | {author} | "
            f"{fmt_num(r.get('follower_count'))} | {fmt_num(r.get('aweme_count'))} | "
            f"{fmt_num(r.get('author_avg_digg'))} | {ratio} | {outlier} | {date_str} | [原片]({r['url']}) |"
        )

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="抖音选题真实样本补齐与量化分析脚本")
    parser.add_argument("--input", type=Path, help="浏览器采集的原始 JSON 文件路径")
    parser.add_argument("--urls", nargs="*", default=[], help="可选：直接传入的抖音视频链接或视频 ID")
    parser.add_argument("--topic", help="选题名称（可覆盖输入文件中的 topic）")
    parser.add_argument("--workers", type=int, default=6, help="并发拉取线程数，默认 6")
    parser.add_argument("--output-json", type=Path, help="输出完整 JSON 路径")
    parser.add_argument("--output-md", type=Path, help="输出 Markdown 证据表路径")
    args = parser.parse_args()

    if not args.input and not args.urls:
        parser.error("必须提供 --input 或 --urls")

    loaded = load_input(args.input, args.urls, args.topic)
    items = loaded["items"]
    if not items:
        print("错误：未解析到任何有效抖音视频 ID", file=sys.stderr)
        return 1

    # 1. 并发拉取视频详情（若浏览器已从 React Fiber 预取四维互动与 sec_uid，直接复用）
    details: dict[str, dict[str, Any]] = {}
    need_fetch_vids: list[str] = []
    for row in items:
        vid = row["video_id"]
        if row.get("prefetched_digg") is not None and row.get("prefetched_sec_uid"):
            details[vid] = {
                "video_id": vid,
                "detail_ok": True,
                "detail_source": "browser_fiber",
                "desc": row.get("prefetched_desc") or row.get("card_title") or "",
                "create_time": int(row["prefetched_create_time"]) if row.get("prefetched_create_time") else None,
                "duration_sec": row.get("prefetched_duration_sec"),
                "aweme_type": row.get("prefetched_aweme_type"),
                "digg_count": int(row["prefetched_digg"]),
                "comment_count": int(row["prefetched_comment"]) if row.get("prefetched_comment") is not None else None,
                "collect_count": int(row["prefetched_collect"]) if row.get("prefetched_collect") is not None else None,
                "share_count": int(row["prefetched_share"]) if row.get("prefetched_share") is not None else None,
                "author_sec_uid": row["prefetched_sec_uid"],
                "author_nickname": row.get("prefetched_author") or row.get("card_author") or None,
            }
        else:
            need_fetch_vids.append(vid)

    if need_fetch_vids:
        with ThreadPoolExecutor(max_workers=max(1, min(args.workers, 10))) as pool:
            futs = {pool.submit(fetch_video_detail, vid): vid for vid in need_fetch_vids}
            for fut in as_completed(futs):
                vid = futs[fut]
                try:
                    details[vid] = fut.result()
                except Exception as exc:
                    details[vid] = {"video_id": vid, "detail_ok": False, "error": str(exc)}

    # 2. 按 sec_uid 去重并发拉取作者真实粉丝与历史数据
    sec_uids = sorted(
        {d["author_sec_uid"] for d in details.values() if d.get("author_sec_uid")}
    )
    authors: dict[str, dict[str, Any]] = {}
    with ThreadPoolExecutor(max_workers=max(1, min(args.workers, 10))) as pool:
        futs = {pool.submit(fetch_author_info, uid): uid for uid in sec_uids}
        for fut in as_completed(futs):
            uid = futs[fut]
            try:
                authors[uid] = fut.result()
            except Exception as exc:
                authors[uid] = {"sec_uid": uid, "author_ok": False, "error": str(exc)}

    # 3. 合并并计算单条衍生指标
    now_ts = int(time.time())
    records: list[dict[str, Any]] = []
    for row in items:
        vid = row["video_id"]
        det = details.get(vid, {})
        sec_uid = det.get("author_sec_uid")
        au = authors.get(sec_uid, {}) if sec_uid else {}

        card_digg = parse_cn_count(row.get("card_like_text"))
        effective_digg = det.get("digg_count") if det.get("digg_count") is not None else card_digg
        fans = au.get("follower_count")
        aweme_count = au.get("aweme_count")
        avg_digg = au.get("author_avg_digg")

        like_to_fan = None
        if effective_digg is not None and fans is not None:
            like_to_fan = round(effective_digg / max(fans, 1), 2)

        outlier_score = None
        if (
            effective_digg is not None
            and avg_digg is not None
            and avg_digg > 0
            and (aweme_count or 0) >= 3
        ):
            outlier_score = round(effective_digg / avg_digg, 2)

        records.append(
            {
                **row,
                **det,
                "author_ok": bool(au.get("author_ok")),
                "follower_count": fans,
                "aweme_count": aweme_count,
                "total_favorited": au.get("total_favorited"),
                "author_avg_digg": avg_digg,
                "effective_title": det.get("desc") or row.get("card_title") or None,
                "effective_author": au.get("nickname") or det.get("author_nickname") or row.get("card_author") or None,
                "effective_digg": effective_digg,
                "like_to_fan_ratio": like_to_fan,
                "outlier_score": outlier_score,
            }
        )

    metrics = compute_metrics(records, now_ts)
    payload = {
        "topic": loaded["topic"],
        "keywords": loaded["keywords"],
        "observed_at": datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "metrics": metrics,
        "records": records,
    }
    md = render_markdown(payload)

    if args.output_json:
        args.output_json.parent.mkdir(parents=True, exist_ok=True)
        args.output_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.output_md:
        args.output_md.parent.mkdir(parents=True, exist_ok=True)
        args.output_md.write_text(md, encoding="utf-8")

    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
