#!/usr/bin/env python3
"""门到门交通方案对比表生成器。

用法:
    python3 door_to_door.py options.json            # 输出 Markdown 对比表 + 结论
    python3 door_to_door.py options.json --json     # 输出结构化 JSON

输入 JSON 结构:
{
  "origin": "深圳",
  "destination": "厦门",
  "options": [
    {
      "name": "高铁 G3007",
      "mode": "train",
      "fare": 520,
      "extra_cost": 60,
      "outbound": {"home_to_station_min": 35, "buffer_min": 25,
                   "ride_min": 230, "station_to_hotel_min": 30},
      "return":   {"home_to_hotel_min": 30, "buffer_min": 25,
                   "ride_min": 235, "station_to_home_min": 40},
      "earliest_depart": "07:10",
      "arrive_time": "13:05",
      "notes": "市区直达，班次密"
    }
  ]
}

时间字段均为分钟；extra_cost 用于接驳费、行李费、餐食等加项。
未提供 return 时，默认按 outbound 对称估算（标注为估算）。
"""
import argparse
import json
import sys

SEG_LABELS = {
    "home_to_station_min": "家→站/机场",
    "home_to_airport_min": "家→机场",
    "buffer_min": "值机/安检/检票",
    "ride_min": "在途",
    "station_to_hotel_min": "站→酒店",
    "airport_to_hotel_min": "机场→酒店",
    "home_to_hotel_min": "酒店→站/机场",
    "station_to_home_min": "站/机场→家",
}


def total_minutes(seg):
    if not seg:
        return None
    return sum(int(v) for v in seg.values())


def fmt_min(m):
    if m is None:
        return "—"
    h, mm = divmod(int(m), 60)
    return f"{h}h{mm:02d}m" if h else f"{mm}m"


def parse_hhmm(s):
    if not s or ":" not in str(s):
        return None
    try:
        h, m = str(s).split(":")[:2]
        return int(h) * 60 + int(m)
    except ValueError:
        return None


def analyze(opt, symmetric_return=True):
    out_seg = opt.get("outbound") or {}
    ret_seg = opt.get("return")
    estimated_return = False
    if not ret_seg and symmetric_return:
        # 无回程数据时按去程对称估算：酒店→站≈站→酒店，末段为站→家
        ret_seg = {
            "home_to_hotel_min": out_seg.get("station_to_hotel_min")
            or out_seg.get("airport_to_hotel_min") or 0,
            "buffer_min": out_seg.get("buffer_min", 0),
            "ride_min": out_seg.get("ride_min", 0),
            "station_to_home_min": out_seg.get("home_to_station_min")
            or out_seg.get("home_to_airport_min") or 0,
        }
        estimated_return = True

    out_total = total_minutes(out_seg)
    ret_total = total_minutes(ret_seg) if ret_seg else None
    fare = float(opt.get("fare", 0) or 0)
    extra = float(opt.get("extra_cost", 0) or 0)
    round_trip = bool(opt.get("round_trip_fare", False))

    total_cost = fare * (1 if round_trip else 2) + extra * 2
    depart = parse_hhmm(opt.get("earliest_depart"))
    arrive = parse_hhmm(opt.get("arrive_time"))

    penalties = []
    if depart is not None and depart < 6 * 60 + 30:
        penalties.append("需 06:30 前出门")
    if arrive is not None and arrive >= 22 * 60 + 30:
        penalties.append("22:30 后落地")
    if (out_seg.get("buffer_min") or 0) >= 90:
        penalties.append("值机/安检耗时长")
    if opt.get("transfers", 0) >= 1:
        penalties.append(f"含 {opt['transfers']} 次中转")

    return {
        "name": opt.get("name", "未命名"),
        "mode": opt.get("mode", ""),
        "fare": fare,
        "extra_cost": extra,
        "total_cost": total_cost,
        "outbound_min": out_total,
        "return_min": ret_total,
        "return_estimated": estimated_return,
        "door_to_door_min": (out_total or 0) + (ret_total or 0),
        "earliest_depart": opt.get("earliest_depart"),
        "arrive_time": opt.get("arrive_time"),
        "penalties": penalties,
        "notes": opt.get("notes", ""),
        "segments_outbound": out_seg,
        "segments_return": ret_seg,
    }


def recommend(rows):
    if not rows:
        return [], ""
    valid = [r for r in rows if r["outbound_min"]]
    fastest = min(valid, key=lambda r: r["outbound_min"]) if valid else None
    cheapest = min(rows, key=lambda r: r["total_cost"])
    lines = []
    if fastest:
        lines.append(f"- 最省时：{fastest['name']}（去程门到门 {fmt_min(fastest['outbound_min'])}）")
    lines.append(f"- 最省钱：{cheapest['name']}（往返总成本 ¥{cheapest['total_cost']:.0f}）")

    best = None
    if fastest and cheapest:
        if fastest is cheapest:
            best = fastest
            lines.append(f"- ✅ 结论：{fastest['name']} 同时最省时最省钱，直接选。")
        else:
            diff_min = cheapest["outbound_min"] - fastest["outbound_min"]
            diff_cost = fastest["total_cost"] - cheapest["total_cost"]
            if diff_min >= 120:
                best = fastest
                lines.append(
                    f"- ✅ 结论：选 {fastest['name']}。比 {cheapest['name']} 贵 ¥{diff_cost:.0f}，"
                    f"但单程省 {diff_min} 分钟，时间差已超过 2 小时阈值。"
                )
            elif diff_cost >= 500:
                best = cheapest
                lines.append(
                    f"- ✅ 结论：选 {cheapest['name']}。只多花 {diff_min} 分钟，省 ¥{diff_cost:.0f}，"
                    f"差额已超过人均 500 元阈值。"
                )
            else:
                best = fastest
                lines.append(
                    f"- ✅ 结论：优先 {fastest['name']}（省 {diff_min} 分钟，多 ¥{diff_cost:.0f}）；"
                    f"预算紧时 {cheapest['name']} 也可接受。"
                )
    for r in rows:
        if r["penalties"]:
            lines.append(f"- ⚠️ {r['name']}：" + "、".join(r["penalties"]))
    return lines, (best["name"] if best else "")


def to_markdown(rows, origin, destination):
    out = []
    title = f"### {origin} → {destination} 门到门交通对比\n" if origin or destination else "### 门到门交通对比\n"
    out.append(title)
    out.append("| 方案 | 票面价 | 加项/单程 | 往返总成本 | 去程门到门 | 回程门到门 | 最早出门 | 落地 | 代价 | 备注 |")
    out.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in rows:
        ret = fmt_min(r["return_min"]) + ("（估）" if r["return_estimated"] else "")
        out.append(
            "| {name} | ¥{fare:.0f} | ¥{extra:.0f} | ¥{tc:.0f} | {o} | {ret} | {dep} | {arr} | {pen} | {note} |".format(
                name=r["name"], fare=r["fare"], extra=r["extra_cost"], tc=r["total_cost"],
                o=fmt_min(r["outbound_min"]), ret=ret,
                dep=r["earliest_depart"] or "—", arr=r["arrive_time"] or "—",
                pen="、".join(r["penalties"]) or "—", note=r["notes"] or "—",
            )
        )
    out.append("")
    lines, _ = recommend(rows)
    if lines:
        out.append("**判定：**")
        out.extend(lines)
    out.append("")
    out.append("> 口径：总耗时 = 起点→站/机场 + 值机安检缓冲 + 在途 + 落地→酒店；总成本 = 往返票价 + 往返加项。")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="门到门交通方案对比")
    ap.add_argument("input", help="方案 JSON 文件路径，- 表示 stdin")
    ap.add_argument("--json", action="store_true", help="输出结构化 JSON")
    args = ap.parse_args()

    raw = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
    data = json.loads(raw)
    options = data.get("options") or []
    if not options:
        sys.exit("错误：options 为空")
    rows = [analyze(o, data.get("symmetric_return", True)) for o in options]

    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        print(to_markdown(rows, data.get("origin", ""), data.get("destination", "")))


if __name__ == "__main__":
    main()
