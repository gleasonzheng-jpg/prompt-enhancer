#!/usr/bin/env python3
"""提示词增强器 · 确定性自检（纯标准库）。

用法:
    python3 validate_output.py --input OUT.txt [--original RAW.txt] [--tier standard] [--mode markdown|json]

从 --input 读取待交付结果（不传则用 stdin）。输出 JSON 报告到 stdout。
退出码: 0 = 全部通过; 1 = 有失败项。

仅检查旧版中文格式和 JSON 结构，不能验证语义:
  1. 三块齐全且顺序正确（markdown）/ 必需字段齐全（json）
  2. 增强版首行为有效任务行（非空、非纯占位、无禁用套话）
  3. 输出格式可判定（增强版含"输出"或"验收"段）
  4. 增强版每一处占位都列进待确认项（无孤立占位）；待确认项可另列默认假设
  5. 变更说明可逐条追溯（有改动时至少一行四列）
  6. 新增未超 config.md 上限（需 --original；按 max(原文×60%, 200字) 计，见 config.md）
"""

import argparse
import json
import re
import sys

PLACEHOLDER = re.compile(r"【待确认[：:]([^】]*)】")
BANNED = [
    "作为一个 AI", "作为一个AI", "请注意以下是增强结果", "希望对你有帮助",
    "根据您的要求", "根据您的要求", "专业一点", "写好一点", "优化一下",
]
TIER_LIMIT = {"light": 0.60, "standard": 0.60, "deep": 1.00}
SHORT_TEXT_BUDGET = 200  # 短文本最低增强预算（字），见 config.md;解决 60% 上限与短原文的矛盾


def read_text(path):
    if path:
        with open(path, encoding="utf-8") as f:
            return f.read()
    return sys.stdin.read()


def split_markdown(text):
    """按块标题切出增强版 / 变更说明 / 待确认项。返回 dict 与标题出现顺序。"""
    pattern = re.compile(r"^#{1,6}\s*(增强版|变更说明|待确认项)\s*$", re.M)
    marks = [(m.group(1), m.start(), m.end()) for m in pattern.finditer(text)]
    order = [name for name, _, _ in marks]
    blocks = {}
    for i, (name, _, end) in enumerate(marks):
        stop = marks[i + 1][1] if i + 1 < len(marks) else len(text)
        blocks[name] = text[end:stop].strip()
    return blocks, order


def first_content_line(s):
    for line in s.splitlines():
        if line.strip():
            return line.strip()
    return ""


def table_rows(s):
    rows = []
    for line in s.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", c or "") for c in cells):
            continue
        rows.append(cells)
    return rows


def run(text, original, tier, mode):
    checks = []

    def add(name, passed, detail):
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    if mode == "json":
        try:
            data = json.loads(text)
        except Exception as e:
            add("JSON 可解析", False, f"解析失败: {e}")
            return checks
        add("JSON 可解析", True, "")
        valid = (
            isinstance(data, dict)
            and isinstance(data.get("enhanced"), str)
            and isinstance(data.get("changes"), list)
            and all(isinstance(row, dict) and
                    all(isinstance(row.get(k), str)
                        for k in ("location", "original", "revised", "basis"))
                    for row in data["changes"])
            and isinstance(data.get("open_questions"), list)
            and all(isinstance(q, str) for q in data["open_questions"])
        )
        add("JSON 字段类型", valid, "enhanced, changes, open_questions")
        if not valid:
            return checks
        required = ["enhanced", "changes", "open_questions"]
        missing = [k for k in required if k not in data]
        add("必需字段齐全", not missing, f"缺失: {missing}" if missing else "enhanced/changes/open_questions 均在")
        enhanced = data.get("enhanced", "")
        changes = data.get("changes", [])
        questions = data.get("open_questions", [])
        block_ok = "三块齐全" if not missing else f"缺块: {missing}"
        add("三块齐全", not missing, block_ok)
        enhanced_text = enhanced
        change_rows = [
            [str(c.get(k, "")) for k in ("location", "original", "revised", "basis")]
            for c in changes if isinstance(c, dict)
        ]
        pending_text = "\n".join(questions)
        pending_items = questions
    else:
        blocks, order = split_markdown(text)
        expected = ["增强版", "变更说明", "待确认项"]
        missing = [b for b in expected if b not in blocks]
        add("三块齐全", not missing, f"缺失: {missing}" if missing else "增强版/变更说明/待确认项 均在")
        add(
            "三块顺序正确",
            order == expected,
            f"实际顺序: {' → '.join(order) if order else '无'}",
        )
        enhanced_text = blocks.get("增强版", "")
        change_rows = table_rows(blocks.get("变更说明", ""))
        pending_text = blocks.get("待确认项", "")
        pending_items = [line for line in pending_text.splitlines() if line.strip()]

    # 检查 2: 任务行 + 禁用套话
    first = first_content_line(enhanced_text)
    # 首行允许含占位(如示例 B 主语未知),但不能是"纯占位句"。
    stripped = PLACEHOLDER.sub("", first).strip(" ，。、：:；;/-")
    task_ok = bool(first) and bool(stripped)
    add("增强版首行为有效任务行", task_ok, f"首行: {first[:80] if first else '(空)'}")

    banned_hit = [b for b in BANNED if b in enhanced_text]
    add("无禁用套话", not banned_hit, f"命中: {banned_hit}" if banned_hit else "")

    # 检查 3: 输出格式可判定
    fmt_ok = bool(re.search(r"(输出|格式|验收|交付物)[:：]", enhanced_text))
    add("输出格式可判定", fmt_ok, "含输出/格式/验收段" if fmt_ok else "未找到可判定的输出说明")

    # 检查 4: 增强版占位逐条列出;待确认项可额外含默认假设条目
    in_enhanced = [m.group(1).strip() for m in PLACEHOLDER.finditer(enhanced_text)]
    in_pending = set()
    for item in pending_items:
        for m in PLACEHOLDER.finditer(item):
            in_pending.add(m.group(1).strip())
        if mode == "json":
            in_pending.add(item.strip())
    orphans = [p for p in in_enhanced if p not in in_pending]
    add(
        "增强版占位逐条列入待确认项",
        not orphans,
        f"孤立占位: {orphans}" if orphans else f"增强版占位 {len(in_enhanced)} 处,均已列出",
    )

    # 检查 5: 变更说明可追溯
    if original and original.strip() != enhanced_text.strip():
        rows = [r for r in change_rows if len(r) >= 4 and r[0] != "位置" and r[0] and r[2] and r[3]]
        add("变更逐条可追溯", bool(rows), f"{len(rows)} 行四列变更" if rows else "有改动但变更说明为空或列数不足")
    else:
        add("变更逐条可追溯", True, "无原文可比或原文一致,跳过")

    # 检查 6: 增幅
    if original and original.strip():
        limit = TIER_LIMIT.get(tier, 0.60)
        base, new = len(original.strip()), len(enhanced_text.strip())
        added = max(new - base, 0)
        budget = max(base * limit, SHORT_TEXT_BUDGET)
        growth = added / base if base else 0.0
        add(
            f"新增未超限({tier}: max(原文×{int(limit * 100)}%, {SHORT_TEXT_BUDGET}字))",
            added <= budget,
            f"原文 {base} 字 → 增强 {new} 字,新增 {added} 字({growth:.0%}),预算 {int(budget)} 字",
        )
    else:
        add(f"新增未超限({tier})", True, "未提供 --original,跳过")

    return checks


def main():
    ap = argparse.ArgumentParser(description="提示词增强器输出自检")
    ap.add_argument("--input", help="待检结果文件;不传则读 stdin")
    ap.add_argument("--original", help="原始提示词文件,用于增幅与变更检查")
    ap.add_argument("--tier", default="standard", choices=list(TIER_LIMIT))
    ap.add_argument("--mode", default="markdown", choices=["markdown", "json"])
    args = ap.parse_args()

    text = read_text(args.input)
    original = read_text(args.original) if args.original else None
    checks = run(text, original, args.tier, args.mode)
    passed = sum(1 for c in checks if c["passed"])
    report = {
        "passed": passed == len(checks),
        "summary": {"passed": passed, "failed": len(checks) - passed, "total": len(checks)},
        "checks": checks,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
