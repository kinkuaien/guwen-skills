"""在仓库根目录运行 python3 -m unittest discover -s tests -v。"""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "qilv-writing"
sys.path.insert(0, str(ROOT / "scripts"))
import check_qilv as q

READINGS = (ROOT / "references/readings.md").read_text(encoding="utf-8")
TRIAL = (ROOT / "references/revision.md").read_text(encoding="utf-8")
NIGHT = "\n".join(re.findall(r"^> (.+)$", TRIAL, re.M))


def run_cli(*args, text=NIGHT):
    return subprocess.run([sys.executable, str(ROOT / "scripts/check_qilv.py"), *args],
                          input=text, text=True, capture_output=True)


class QilvTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups, cls.index = q.load_index()

    def inspect(self, poem, form=None, rhyme=None, issue=False):
        report, flagged = q.check(q.parse(poem), self.index, form, rhyme)
        self.assertEqual(flagged, issue, report)
        return "\n".join(report)

    def test_data(self):
        self.assertEqual(len(self.groups), 106)
        self.assertEqual(len(set("".join(self.groups.values()))), 36890)
        for label, chars in self.groups.items():
            self.assertIn(label[-1], chars)
            self.assertEqual(len(chars), len(set(chars)))
        for char, group in zip("讲講堤扫掃樽", ["上声三讲"]*2 + ["上平八齐"] + ["上声十九皓"]*2 + ["上平十三元"]):
            self.assertIn(group, self.index[char])
        self.assertEqual([q.tone(self.index[c]) for c in "白一月行"], list("仄仄仄两"))
        self.assertTrue(set(self.index["东"]).isdisjoint(self.index["冬"]))

    def test_four_forms(self):
        for tag, form, rhyme in [("A", "平起入韵", "上平八齐"), ("B", "平起不入韵", "上平十灰"),
                                 ("C", "仄起不入韵", "下平七阳")]:
            with self.subTest(tag=tag):
                rows = re.findall(rf"^\| {tag}(\d+)–(\d+) \| (.+?) \|", READINGS, re.M)
                self.assertEqual([(int(a), int(b)) for a, b, _ in rows], [(1,2),(3,4),(5,6),(7,8)])
                report = self.inspect("".join(s for _, _, s in rows))
                self.assertIn("暂比" + form, report)
                self.assertIn("同部候选 " + rhyme, report)
                if tag == "A":
                    self.assertIn("第五字用平", report)
        # 柳宗元《登柳州城楼寄漳汀封连四州》，用《诗词格律十讲》第五讲所举文本。
        liu = ("城上高楼接大荒，海天愁思正茫茫。惊风乱飐芙蓉水，密雨斜侵薜荔墙。"
               "岭树重遮千里目，江流曲似九回肠。共来百越文身地，犹自音书滞一乡。")
        report = self.inspect(liu)
        self.assertIn("暂比仄起入韵", report)
        self.assertIn("韵脚 1荒", report)
        self.assertIn("同部候选 下平七阳", report)

    def test_trial(self):
        report = self.inspect(NIGHT, "仄起不入韵", "上平七虞")
        self.assertEqual(re.findall(r"韵脚 \d(.) ", report), list("孤珠梧无"))
        self.assertIn("4传(", report)
        self.assertEqual(q.parse(NIGHT), q.parse("".join(q.parse(NIGHT))))

    def test_rhyme(self):
        self.assertIn("无共同", self.inspect(NIGHT.replace("梧", "槐"), issue=True))
        self.assertIn("重韵", self.inspect(NIGHT.replace("梧", "珠"), issue=True))
        self.assertIn("未列入", self.inspect(NIGHT, rhyme="上平一东", issue=True))
        self.assertIn("未见平声", self.inspect(NIGHT.replace("梧", "月"), issue=True))

    def test_unknown(self):
        report = self.inspect(NIGHT.replace("梧", "𠮷"))
        self.assertIn("押韵待核", report)
        self.assertNotIn("同部候选", report)

    def test_tone(self):
        for before, after, expected in [("桥", "月", "失对"), ("针", "日", "失粘"),
                                        ("一灯孤", "春灯孤", "三平尾"), ("今宵", "昨宵", "孤平")]:
            report = self.inspect(NIGHT.replace(before, after), "仄起不入韵", issue=True)
            self.assertIn(expected, report)
        self.assertIn("变格候选", self.inspect(NIGHT.replace("今宵已", "昨宵新")))
        self.assertEqual(q.compare("仄仄平平仄平仄", "丙")[0], [])
        self.assertTrue(q.compare("仄仄仄平仄平仄", "丙")[0])

    def test_inputs(self):
        for body in ["", "夜归\n" + NIGHT, NIGHT.replace("针", ""), NIGHT.replace("针", "X"),
                     NIGHT.replace("针", "针针"), "\n".join(NIGHT.splitlines()[:2])]:
            with self.assertRaises(ValueError):
                q.parse(body)

    def test_cli(self):
        self.assertEqual(run_cli("--shape-only").returncode, 0)
        self.assertEqual(run_cli("--shape-only", "--form", "平起入韵").returncode, 2)
        self.assertIn("入声", run_cli("--lookup", "白").stdout)
        self.assertEqual(run_cli("--rhyme", "入声六月").returncode, 2)
        self.assertEqual(run_cli(text=NIGHT.replace("梧", "槐")).returncode, 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "诗稿.txt"
            self.assertEqual(run_cli(str(path)).returncode, 2)
            path.write_text(NIGHT, encoding="utf-8-sig")
            self.assertEqual(run_cli(str(path)).returncode, 0)


if __name__ == "__main__":
    unittest.main()
