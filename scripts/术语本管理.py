#!/usr/bin/env python3
"""
AI 沟通升维词典（prompt-lexicon）本地个人术语本管理工具
零外部依赖，支持记录（幂等累加频次）、列表检索、导出 JSON、标记掌握与删除。
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_FILE = DATA_DIR / "我的术语本.json"

VALID_DOMAINS = ["UI与视觉", "动效与视频", "工程与架构", "文案与产品", "通用表达"]


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def load_db() -> dict:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        return {"版本": 1, "更新时间": now_str(), "术语列表": []}
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"版本": 1, "更新时间": now_str(), "术语列表": []}


def save_db(db: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    db["更新时间"] = now_str()
    DATA_FILE.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")


def upsert_entry(db: dict, item: dict) -> dict:
    term = str(item.get("术语", "")).strip()
    if not term:
        raise ValueError("缺少必填字段：术语")

    domain = str(item.get("领域", "通用表达")).strip() or "通用表达"
    colloquial = str(item.get("口语", "")).strip()
    english = str(item.get("英文", "")).strip()
    explanation = str(item.get("释义", "")).strip()
    prompt = str(item.get("话术", "")).strip()
    ts = now_str()

    for existing in db["术语列表"]:
        if existing["术语"].lower() == term.lower():
            existing["次数"] = int(existing.get("次数", 1)) + 1
            existing["最近时间"] = ts
            if colloquial and colloquial not in existing.get("口语列表", []):
                existing.setdefault("口语列表", []).append(colloquial)
                existing["口语"] = colloquial
            if english:
                existing["英文"] = english
            if explanation:
                existing["释义"] = explanation
            if prompt:
                existing["话术"] = prompt
            if domain:
                existing["领域"] = domain
            return existing

    record = {
        "术语": term,
        "英文": english,
        "领域": domain,
        "口语": colloquial,
        "口语列表": [colloquial] if colloquial else [],
        "释义": explanation,
        "话术": prompt,
        "次数": 1,
        "已掌握": False,
        "首次时间": ts,
        "最近时间": ts,
    }
    db["术语列表"].append(record)
    return record


def build_summary(db: dict) -> dict:
    entries = db.get("术语列表", [])
    domain_counts: dict[str, int] = {}
    for e in entries:
        d = e.get("领域", "通用表达")
        domain_counts[d] = domain_counts.get(d, 0) + 1
    sorted_entries = sorted(
        entries, key=lambda x: (int(x.get("次数", 1)), x.get("最近时间", "")), reverse=True
    )
    return {
        "总数": len(entries),
        "已掌握数": sum(1 for e in entries if e.get("已掌握")),
        "更新时间": db.get("更新时间", ""),
        "领域分布": domain_counts,
        "术语列表": sorted_entries,
    }


def cmd_record(args: argparse.Namespace) -> None:
    db = load_db()
    updated = []
    if args.json_stdin:
        payload = json.loads(sys.stdin.read())
        items = payload if isinstance(payload, list) else [payload]
        for item in items:
            updated.append(upsert_entry(db, item))
    else:
        updated.append(
            upsert_entry(
                db,
                {
                    "领域": args.领域,
                    "口语": args.口语,
                    "术语": args.术语,
                    "英文": args.英文,
                    "释义": args.释义,
                    "话术": args.话术,
                },
            )
        )
    save_db(db)
    print(
        json.dumps(
            {"状态": "已收录", "本次处理": len(updated), "词库总数": len(db["术语列表"]), "条目": updated},
            ensure_ascii=False,
            indent=2,
        )
    )


def cmd_list(args: argparse.Namespace) -> None:
    db = load_db()
    entries = db.get("术语列表", [])
    if args.领域:
        entries = [e for e in entries if e.get("领域") == args.领域]
    if args.关键词:
        kw = args.关键词.lower()
        entries = [
            e
            for e in entries
            if kw in e.get("术语", "").lower()
            or kw in e.get("英文", "").lower()
            or kw in e.get("口语", "").lower()
            or kw in e.get("释义", "").lower()
        ]
    key_fn = (
        (lambda x: x.get("最近时间", ""))
        if args.排序 == "时间"
        else (lambda x: (int(x.get("次数", 1)), x.get("最近时间", "")))
    )
    entries = sorted(entries, key=key_fn, reverse=True)
    print(json.dumps({"命中数": len(entries), "总数": len(db["术语列表"]), "术语列表": entries}, ensure_ascii=False, indent=2))


def cmd_export(_args: argparse.Namespace) -> None:
    db = load_db()
    print(json.dumps(build_summary(db), ensure_ascii=False, indent=2))


def cmd_master(args: argparse.Namespace) -> None:
    db = load_db()
    for e in db["术语列表"]:
        if e["术语"].lower() == args.术语.strip().lower():
            e["已掌握"] = not bool(e.get("已掌握"))
            save_db(db)
            print(json.dumps({"状态": "已更新", "术语": e["术语"], "已掌握": e["已掌握"]}, ensure_ascii=False))
            return
    print(json.dumps({"状态": "未找到", "术语": args.术语}, ensure_ascii=False), file=sys.stderr)
    sys.exit(1)


def cmd_delete(args: argparse.Namespace) -> None:
    db = load_db()
    before = len(db["术语列表"])
    db["术语列表"] = [e for e in db["术语列表"] if e["术语"].lower() != args.术语.strip().lower()]
    save_db(db)
    print(json.dumps({"状态": "已删除" if len(db["术语列表"]) < before else "未找到", "词库总数": len(db["术语列表"])}, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser(description="AI 沟通升维词典 · 本地术语本管理")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_rec = sub.add_parser("记录", help="记录或更新术语（幂等累加频次）")
    p_rec.add_argument("--领域", default="通用表达")
    p_rec.add_argument("--口语", default="")
    p_rec.add_argument("--术语", default="")
    p_rec.add_argument("--英文", default="")
    p_rec.add_argument("--释义", default="")
    p_rec.add_argument("--话术", default="")
    p_rec.add_argument("--json-stdin", action="store_true", help="从标准输入读取 JSON 数组批量收录")
    p_rec.set_defaults(func=cmd_record)

    p_ls = sub.add_parser("列表", help="按领域或关键词检索术语")
    p_ls.add_argument("--领域", default="")
    p_ls.add_argument("--关键词", default="")
    p_ls.add_argument("--排序", choices=["频次", "时间"], default="频次")
    p_ls.set_defaults(func=cmd_list)

    p_ex = sub.add_parser("导出", help="导出完整词库与统计信息 JSON")
    p_ex.set_defaults(func=cmd_export)

    p_ms = sub.add_parser("标记掌握", help="切换指定术语的已掌握状态")
    p_ms.add_argument("--术语", required=True)
    p_ms.set_defaults(func=cmd_master)

    p_rm = sub.add_parser("删除", help="删除指定术语")
    p_rm.add_argument("--术语", required=True)
    p_rm.set_defaults(func=cmd_delete)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
