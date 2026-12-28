"""Cross-check working text, cards and dictionary lookup data."""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "references"


def read(name):
    return (root / name).read_text(encoding="utf-8")


def check(condition, label):
    if not condition:
        raise SystemExit(f"不一致：{label}")


lines = read("source.txt").splitlines()
records = json.loads(read("prosody-ledger.json"))
cards = re.findall(r"^## (T\d+) (.+)$", read("tengwang-cards.md"), re.M)
sizes = re.findall(r"^\*\*分句字数\*\*　([\d·]+)", read("tengwang-cards.md"), re.M)
feet = read("feet.md").splitlines()
check(len(lines) == len(records) == len(cards) == len(sizes), "单元总数")
scans = re.findall(r"^\*\*依义试读\*\*　(.+)$", read("tengwang-cards.md"), re.M)
ids = re.findall(r"^- (T\d+)　", read("methods.md"), re.M)
check(len(scans) == len(lines) and ids == [k for k, _ in cards], "试读或写法编号")
steps = re.findall(r"^\*\*独立生成步骤与适用边界：\*\* (.+)$", read("tengwang-cards.md"), re.M)
check(steps == re.findall(r"^- T\d+　(.+)$", read("methods.md"), re.M), "写法内容")
count = selected = 0
for i, line in enumerate(lines):
    key = f"T{i + 1:02}"
    row = records[i]
    check(cards[i] == (key, line) and row["id"] == key and row["text"] == line, key)
    parts = [s for s in re.split("[，。；！？]", line) if s]
    check(len(parts) == len(row["clauses"]), key + "分句")
    check(scans[i].replace("／", "").split("　") == parts, key + "试读")
    size = "·".join(str(len(s)) for s in parts)
    check(size == sizes[i], key + "字数")
    endings = []
    for part, clause in zip(parts, row["clauses"]):
        chars = clause["characters"]
        check(part == clause["text"] and len(part) == clause["length"], key + part)
        check(part == "".join(c["char"] for c in chars), key + "字序")
        for c in chars:
            check(c["lookup"] and c["candidates"], key + c["char"] + "字头")
            count += 1
            if c["tone"]:
                selected += 1
                check(c["evidence"] and any(r[3] == c["historical_reading"]
                      and r[3][-1] == c["tone"] for r in c["candidates"]), key + c["char"])
        last = chars[-1]
        tones = last["tone"] or "、".join(dict.fromkeys(r[3][-1] for r in last["candidates"]))
        endings.append(f"{part[-1]}（{tones or '？'}）")
    check(f"- {key}　{size}　" + " / ".join(endings) in feet, key + "句脚")
print(f"{len(lines)} 组，{count} 字次，初选 {selected}，待辨 {count - selected}")
