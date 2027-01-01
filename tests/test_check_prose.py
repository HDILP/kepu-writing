from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def find_skill_dir() -> Path:
    """仓库布局和本机开发布局都认。"""

    for candidate in (ROOT / "kepu-writing", ROOT / ".skills" / "kepu-writing"):
        if (candidate / "SKILL.md").is_file():
            return candidate
    raise AssertionError("找不到技能目录")


CHECKER = find_skill_dir() / "scripts" / "check_prose.py"


def run_checker(text: str, topic: str = "") -> subprocess.CompletedProcess[str]:
    command = [sys.executable, str(CHECKER), "-"]
    if topic:
        command += ["--topic", topic]
    return subprocess.run(
        command,
        input=text,
        text=True,
        capture_output=True,
        check=False,
    )


CLEAN_SCIENCE = (
    "缓存把常用的数据先放在手边，下次要的时候不用回源站取。"
    "回源站的意思是数据原本存放的那台机器。\n\n"
    "这套办法就像在图书馆找书，先看索引再走过去。"
    "这个类比到这里就不管用了，真实情况是缓存不认书名，它认的是键。\n\n"
    "命中率写成 $h = n/N$ 算下来就是命中的次数占全部请求的比例。\n"
)


class BaseRuleTests(unittest.TestCase):
    def test_clean_text_passes(self) -> None:
        result = run_checker("写作先得有东西可写。事实和心意站得住，句子朴素一点也没关系。")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("未发现这份检查器覆盖的问题", result.stdout)

    def test_forbidden_shapes_fail_with_actionable_labels(self) -> None:
        result = run_checker(
            "先说结论：写作不是堆砌漂亮句子，而是完成认知跃迁的关键抓手。\n"
            "更微妙的是，它还能形成内容闭环——让观点沉淀下来。\n"
        )

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        for label in ("中文冒号", "破折号", "硬停词", "黑话", "模型路标", "禁用翻案句"):
            with self.subTest(label=label):
                self.assertIn(label, result.stdout)

    def test_metadata_code_and_urls_are_ignored(self) -> None:
        result = run_checker(
            "---\n"
            "title: 先说结论\n"
            "---\n\n"
            "正文没有问题。\n\n"
            "`先说结论：认知跃迁`\n\n"
            "```text\n"
            "不是旧办法，而是新办法。\n"
            "```\n\n"
            "资料见 https://example.com/a:b。\n"
        )

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("未发现这份检查器覆盖的问题", result.stdout)

    def test_context_jargon_warns_without_failing(self) -> None:
        result = run_checker("把溶液静置片刻，可以看到杯底出现沉淀。")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("需要结合语境判断", result.stdout)
        self.assertIn("沉淀", result.stdout)


class ScienceRuleTests(unittest.TestCase):
    def test_satisfied_science_text_passes(self) -> None:
        result = run_checker(CLEAN_SCIENCE)

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("未发现这份检查器覆盖的问题", result.stdout)

    def test_term_pileup_fails(self) -> None:
        result = run_checker("这一段讲的是 Transformer 的 Attention 机制和 Token 化处理。\n")

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("术语堆砌，第", result.stdout)

    def test_terms_with_gloss_pass(self) -> None:
        result = run_checker(
            "Transformer 指的是把一句话拆成若干 Token 再逐个读进去的那套结构，"
            "Attention 说的是每个 Token 回头看其他 Token 的那一步。\n"
        )

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("术语堆砌，第", result.stdout)

    def test_units_do_not_count_as_terms(self) -> None:
        result = run_checker("这块材料厚 5 mm，宽 12 cm，重 3 kg。\n")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("术语堆砌，第", result.stdout)

    def test_dangling_analogy_fails(self) -> None:
        result = run_checker("这套办法就像在图书馆找书，先看索引再走过去。\n")

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("悬空类比，第", result.stdout)

    def test_analogy_inside_quote_is_ignored(self) -> None:
        result = run_checker("他在会上说“这就像在图书馆找书”，然后就散会了。\n")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("悬空类比，第", result.stdout)

    def test_bare_formula_fails(self) -> None:
        result = run_checker("命中率写成 $h = n/N$ ，这个数越高越好。\n")

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("裸公式，第", result.stdout)

    def test_formula_with_gloss_passes(self) -> None:
        result = run_checker("命中率写成 $h = n/N$ ，算下来就是命中的次数占全部请求的比例。\n")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("裸公式，第", result.stdout)


class StructureAndRhythmTests(unittest.TestCase):
    def test_comparative_pileup_fails(self) -> None:
        result = run_checker("这个改动让同样的面积能塞进更多晶粒，位可以写得更近，热稳定性也更好。\n")

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("比较级堆叠，第", result.stdout)

    def test_single_comparative_passes(self) -> None:
        result = run_checker("盘上的位越写越小，读头必须换一种更灵敏的测法。\n")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_hearing_pivot_fails(self) -> None:
        result = run_checker("名字听着玄，功能只有一件，在写磁头正下方造一个几十纳米宽的热点。\n")

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("听感翻案，第", result.stdout)

    def test_conversion_overload_fails(self) -> None:
        result = run_checker(
            "先用激光把盘面加热到 800 华氏度以上，也就是 400 多摄氏度，"
            "时间不到 2 纳秒，也就是十亿分之二秒。\n"
        )

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("一句多换算，第", result.stdout)

    def test_attribution_overload_fails(self) -> None:
        result = run_checker(
            "华盛顿大学一份课程材料给出的例子是每圈 300 个伺服扇区。"
            "加州大学伯克利分校 2004 年的一篇伺服论文提到，行业通常把跟踪误差控制在道宽的 10% 以内。\n"
        )

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("来源过密，第", result.stdout)

    def test_adjacent_attribution_counts_once(self) -> None:
        result = run_checker(
            "Exos M 30TB 的规格表写着平均延迟 4.16 毫秒，按 7200 转算就是等半圈的平均时间。\n"
        )

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("来源过密，第", result.stdout)

    def test_repeated_quantity_warns(self) -> None:
        result = run_checker("开头说单盘容量 44TB。中间再说 44TB。结尾还说 44TB。\n")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("带单位的数字重复三次以上", result.stdout)

    def test_research_trace_warns(self) -> None:
        result = run_checker(
            "动笔前，我翻了希捷和西部数据最近一年的公告。\n\n## 盘片\n\n盘片是一块铝合金做的圆片。\n"
        )

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("检索痕迹出现在第一个小标题之前", result.stdout)


class TopicScopeTests(unittest.TestCase):
    VENDOR_HEAVY = (
        "希捷的盘片用铝合金。希捷的磁头浮在盘面上方。希捷的写磁头是电磁铁。"
        "希捷的读磁头用隧穿磁阻。希捷的音圈电机带动摆臂。希捷的盘腔充氦气。\n"
    )

    def test_trailing_source_fails_without_topic(self) -> None:
        result = run_checker(
            "7200 转的盘，转半圈的时间是 4.16 毫秒，这个数写在希捷 Exos 系列的数据表里。\n"
        )

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("追述来源，第", result.stdout)

    def test_vendor_overload_fails_with_generic_topic(self) -> None:
        result = run_checker(self.VENDOR_HEAVY, topic="机械硬盘的原理")

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("厂商出现过多，第", result.stdout)

    def test_industry_move_fails_with_generic_topic(self) -> None:
        result = run_checker(
            "2026 年 3 月，希捷开始向两家大型云服务商批量出货容量 44TB 的机械硬盘。\n",
            topic="机械硬盘的原理",
        )

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("行业动态句，第", result.stdout)

    def test_specific_topic_skips_vendor_checks(self) -> None:
        result = run_checker(self.VENDOR_HEAVY, topic="希捷的机械硬盘")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("厂商出现过多，第", result.stdout)
        self.assertNotIn("行业动态句，第", result.stdout)

    def test_missing_topic_downgrades_to_warning(self) -> None:
        result = run_checker(self.VENDOR_HEAVY)

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("只做提醒", result.stdout)


if __name__ == "__main__":
    unittest.main()
