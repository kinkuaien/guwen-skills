#!/usr/bin/env python3
"""用平水韵候选字表对照七律常格。只读本地文件或标准输入。"""
import argparse
from collections import defaultdict
from pathlib import Path
import re
import sys
import unicodedata

# “中”是此处允许两声的宽位。只筛出常见变格，交由读稿人判断。
LINES = {
    "甲": "中平中仄平平仄",
    "乙": "中仄平平仄仄平",
    "丙": "中仄中平平仄仄",
    "丁": "中平中仄仄平平",
}
FORMS = {
    "平起入韵": "丁乙丙丁甲乙丙丁",
    "平起不入韵": "甲乙丙丁甲乙丙丁",
    "仄起入韵": "乙丁甲乙丙丁甲乙",
    "仄起不入韵": "丙丁甲乙丙丁甲乙",
}
TABLE = Path(__file__).resolve().parents[1] / "assets" / "pingshui.txt"


def load_index():
    groups = {}
    index = defaultdict(list)
    for row in TABLE.read_text(encoding="utf-8").splitlines():
        group, chars = row.split()
        groups[group] = chars
        for char in chars:
            index[char].append(group)
    if len(groups) != 106:
        raise ValueError("平水韵表不全，请检查技能目录")
    return groups, index


def parse(text):
    text = re.sub(r"[^\S\r\n]+", "", text.lstrip("\ufeff"))
    text = text.translate(str.maketrans("", "", "“”‘’「」『』"))
    lines = [s for s in re.split(r"[，。！？；、,.!?;\r\n]+", text) if s]
    if len(lines) == 1 and len(lines[0]) == 56:
        lines = [lines[0][i:i + 7] for i in range(0, 56, 7)]
    errors = []
    if len(lines) != 8:
        errors.append(f"共{len(lines)}句，应为8句")
    for n, line in enumerate(lines, 1):
        if len(line) != 7:
            errors.append(f"第{n}句{len(line)}字，应为7字")
        for c in line:
            if c != "〇" and not unicodedata.name(c, "").startswith(("CJK UNIFIED", "CJK COMPATIBILITY IDEOGRAPH")):
                errors.append(f"第{n}句含无法计作汉字的字符 {c!r}")
    if errors:
        raise ValueError("；".join(errors))
    return lines


def tone(groups):
    choices = {"平" if g[1] == "平" else "仄" for g in groups}
    return "?" if not choices else ("两" if len(choices) > 1 else choices.pop())


def compare(actual, kind):
    pattern = LINES[kind]
    note = ""
    if kind == "乙" and actual[4] == "平":
        pattern = "中仄中平平仄平"
        note = "第五字用平，第三字若仄须核本句自救"
    elif kind == "乙" and actual[2] == "仄" and actual[4] in "两?":
        pattern = "中仄仄平平仄平"
        note = "第三字仄，须确认第五字能否读平救孤平"
    elif kind == "丙" and actual[4:6] == "仄平" and actual[2] != "仄":
        pattern = "中仄平平仄平仄"
        note = "五六互换，须核第三字平"
    diff = [i for i, (a, p) in enumerate(zip(actual, pattern), 1)
            if a in "平仄" and p != "中" and p != a]
    return diff, note


def check(lines, index, form=None, rhyme=None):
    tones = ["".join(tone(index[c]) for c in s) for s in lines]
    scores = {name: sum(len(compare(t, k)[0]) for t, k in zip(tones, seq))
              for name, seq in FORMS.items()}
    best = [name for name in scores if scores[name] == min(scores.values())]
    name = form or best[0]
    seq = FORMS[name]
    report = [("指定" if form else "暂比") + name + "（两为平仄两可，? 为未收）"]
    if not form and len(best) > 1:
        report.append("平仄差异数相同，须辨读后指定格局再查：" + "、".join(best))
    issues = []
    for i, (s, t, k) in enumerate(zip(lines, tones, seq), 1):
        pattern = LINES[k]
        diff, note = compare(t, k)
        report.append(f"{i} {s}  {t}  {pattern}")
        if note:
            report.append(f"  变格候选：{note}")
        if diff:
            issues.append(f"第{i}句异于常格：" + "、".join(f"{j}{s[j-1]}宜{pattern[j-1]}" for j in diff))
        if t.endswith("平平平"):
            issues.append(f"第{i}句三平尾")
        if k == "乙" and t[1:] == "仄仄平仄仄平":
            issues.append(f"第{i}句疑孤平，核第三、五字")
        if i > 1:
            prev, now = tones[i-2][1], t[1]
            if prev in "平仄" and now in "平仄" and (prev == now) == (i % 2 == 0):
                issues.append(f"第{i-1}、{i}句第二字失{'对' if i % 2 == 0 else '粘'}")
    feet = [i for i, k in enumerate(seq) if k in "乙丁"]
    common = {rhyme} if rhyme else None
    seen = set()
    missing = False
    for i in feet:
        c = lines[i][-1]
        options = [g for g in index[c] if g[1] == "平"]
        report.append(f"韵脚 {i+1}{c} " + ("、".join(options) or ("未收" if not index[c] else "未见平声")))
        if c in seen:
            issues.append(f"第{i+1}句重韵：{c}")
        seen.add(c)
        if not index[c]:
            missing = True
            continue
        if rhyme and rhyme not in options:
            issues.append(f"第{i+1}句{c}未列入{rhyme}")
        common = set(options) if common is None else common.intersection(options)
    if common == set():
        issues.append("已收韵脚无共同平声韵部" if not rhyme else "已收韵脚与指定韵部不全相合")
    elif common and not missing:
        report.append("同部候选 " + "、".join(sorted(common)))
    if missing:
        report.append("有未收韵脚，全诗押韵待核")
    for i, (s, t) in enumerate(zip(lines, tones), 1):
        pending = [f"{j}{c}({'/'.join(index[c]) or '未收'})"
                   for j, (c, a) in enumerate(zip(s, t), 1) if a in "两?"]
        if pending:
            report.append(f"第{i}句待辨 " + " ".join(pending))
    report.extend(issues or ["未发现确定的常格差异。仍须按字义核音、复核对仗和诗意。"])
    return report, bool(issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", help="UTF-8 纯正文，省略则读标准输入")
    parser.add_argument("--form", choices=FORMS, help="指定格局，省略则按平仄差异数暂比")
    parser.add_argument("--rhyme", help="指定平声韵部，如上平八齐")
    parser.add_argument("--lookup", help="只查单字或一串字的全部候选韵部")
    parser.add_argument("--shape-only", action="store_true", help="只核句数与字数，供其他韵制使用")
    args = parser.parse_args()
    try:
        if args.shape_only:
            if args.form or args.rhyme or args.lookup is not None:
                parser.error("只核句读时不能指定声韵参数")
        else:
            groups, index = load_index()
            if args.lookup is not None:
                if args.file or args.form or args.rhyme or not args.lookup.strip():
                    parser.error("--lookup 须单独使用并提供待查字")
                for c in args.lookup:
                    print(c, "、".join(index[c]) or "未收")
                return 0
            if args.rhyme is not None and (args.rhyme not in groups or args.rhyme[1] != "平"):
                parser.error("请用表中的平声韵部全名，如上平八齐")
        lines = parse(Path(args.file).read_text(encoding="utf-8") if args.file else sys.stdin.read())
        if args.shape_only:
            print("八句，每句七字。未查声韵。")
            return 0
        report, issues = check(lines, index, args.form, args.rhyme)
        print("\n".join(report))
        return int(issues)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    sys.exit(main())
