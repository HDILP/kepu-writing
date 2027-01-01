"""kepu-writing 技能包的一致性检查。运行 python3 -m unittest discover -s tests"""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def find_skill_dir() -> Path:
    """仓库布局和本机开发布局都认。"""

    for candidate in (ROOT / "kepu-writing", ROOT / ".skills" / "kepu-writing"):
        if (candidate / "SKILL.md").is_file():
            return candidate
    raise AssertionError("找不到技能目录")


SKILL_DIR = find_skill_dir()
SKILL = SKILL_DIR / "SKILL.md"
REVISION = SKILL_DIR / "references" / "revision.md"
CHECKER = SKILL_DIR / "scripts" / "check_prose.py"
README = ROOT / "README.md"
CHANGELOG = ROOT / "CHANGELOG.md"
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"


def frontmatter(text: str) -> dict[str, str]:
    """只解析 SKILL.md 用到的 name 和 description，不引入第三方依赖。"""

    match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    assert match, "SKILL.md 缺少 frontmatter"
    fields: dict[str, str] = {}
    key = None
    for line in match.group(1).splitlines():
        if not line.strip():
            continue
        if line[:1] in (" ", "\t") and key:
            fields[key] = (fields[key] + "\n" + line.strip()).strip()
            continue
        key, _, value = line.partition(":")
        fields[key] = value.strip().lstrip("|").strip()
    return fields


def load_checker():
    spec = importlib.util.spec_from_file_location("check_prose", CHECKER)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def quoted_terms(line: str) -> set[str]:
    return set(re.findall(r"“([^”]+)”", line))


def revision_line(prefix: str) -> str:
    for line in REVISION.read_text(encoding="utf-8").splitlines():
        if line.startswith(prefix):
            return line
    raise AssertionError(f"revision.md 里找不到以“{prefix}”开头的段落")


class SkillMetadataTests(unittest.TestCase):
    def test_frontmatter_follows_agent_skills_spec(self) -> None:
        fields = frontmatter(SKILL.read_text(encoding="utf-8"))
        self.assertEqual(fields.get("name"), SKILL_DIR.name)
        description = fields.get("description", "")
        self.assertTrue(0 < len(description) <= 1024, len(description))
        self.assertNotRegex(description, r"[<>]")
        for keyword in ("科普", "知乎", "论文", "hv-analysis"):
            with self.subTest(keyword=keyword):
                self.assertIn(keyword, description)

    def test_version_agrees_with_heading(self) -> None:
        version = (SKILL_DIR / "VERSION").read_text(encoding="utf-8").strip()
        heading = re.search(r"^# 科普写作 (\S+)$", SKILL.read_text(encoding="utf-8"), re.MULTILINE)
        self.assertIsNotNone(heading)
        self.assertEqual(heading.group(1), version)

    @unittest.skipUnless(CHANGELOG.is_file() and MARKETPLACE.is_file(), "只在仓库布局下检查")
    def test_versions_agree_across_repo(self) -> None:
        version = (SKILL_DIR / "VERSION").read_text(encoding="utf-8").strip()
        changelog = re.search(r"^## (\d+\.\d+\.\d+)", CHANGELOG.read_text(encoding="utf-8"), re.MULTILINE)
        marketplace = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
        self.assertEqual(changelog.group(1), version)
        self.assertEqual(marketplace["plugins"][0]["version"], version)

    @unittest.skipUnless(MARKETPLACE.is_file(), "只在仓库布局下检查")
    def test_marketplace_points_at_the_skill(self) -> None:
        plugin = json.loads(MARKETPLACE.read_text(encoding="utf-8"))["plugins"][0]
        self.assertEqual(plugin["source"], "./")
        for path in plugin["skills"]:
            with self.subTest(path=path):
                self.assertTrue((ROOT / path / "SKILL.md").is_file(), path)

    def test_referenced_files_exist(self) -> None:
        text = SKILL.read_text(encoding="utf-8")
        paths = set(re.findall(r"`((?:references|scripts)/[^`\s]+)`", text))
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(path=path):
                self.assertTrue((SKILL_DIR / path).is_file(), path)

    def test_skill_folder_ships_no_test_suite(self) -> None:
        for name in ("tests", "evals", "LICENSE", ".gitignore"):
            with self.subTest(name=name):
                self.assertFalse((SKILL_DIR / name).exists(), name)


class RuleSyncTests(unittest.TestCase):
    """revision.md 写明检查脚本的硬禁词必须和规则完全一致。"""

    def setUp(self) -> None:
        self.checker = load_checker()
        self.revision = REVISION.read_text(encoding="utf-8")

    def test_hard_jargon_matches_revision(self) -> None:
        line = revision_line("下面这些词在本 Skill 中作为绝对禁词处理。")
        words = line.split("处理。", 1)[1].split("。", 1)[0].split("、")
        self.assertEqual(set(words), set(self.checker.HARD_JARGON))

    def test_hard_stops_match_revision(self) -> None:
        terms = quoted_terms(revision_line("搜索“说白了”"))
        self.assertEqual(terms, set(self.checker.HARD_STOPS))

    def test_road_signs_match_revision(self) -> None:
        terms = quoted_terms(revision_line("检查模型常用的洞察路标。"))
        self.assertEqual(terms, set(self.checker.ROAD_SIGNS))

    def test_science_markers_are_documented(self) -> None:
        groups = {
            "术语解释": self.checker.TERM_GLOSS_MARKERS,
            "类比触发词": self.checker.ANALOGY_TRIGGERS,
            "类比失效处": self.checker.ANALOGY_LIMIT_MARKERS,
            "公式人话": self.checker.FORMULA_GLOSS_MARKERS,
            "听感铺垫": self.checker.HEARING_SETUP_WORDS,
            "听感名词": self.checker.HEARING_NOUNS,
            "听感形容词": self.checker.HEARING_NASTY_WORDS,
            "听感推翻": self.checker.HEARING_PAYOFF_WORDS,
            "换算标记": self.checker.CONVERSION_MARKERS,
            "来源归属": self.checker.ATTRIBUTION_MARKERS,
            "行业动态词": self.checker.INDUSTRY_MOVE_MARKERS,
            "追述主语": self.checker.TRAILING_SOURCE_SUBJECTS,
            "追述动词": self.checker.TRAILING_SOURCE_VERBS,
        }
        for label, terms in groups.items():
            for term in terms:
                with self.subTest(group=label, term=term):
                    self.assertIn(term, self.revision)

    def test_brand_limit_is_documented(self) -> None:
        self.assertEqual(self.checker.BRAND_LIMIT, 5)
        self.assertIn("不超过五次", self.revision)

    def test_number_checklist_is_manual(self) -> None:
        self.assertIn("数字核对清单", self.revision)
        self.assertNotIn("数字来源", CHECKER.read_text(encoding="utf-8"))


class ReadmeTests(unittest.TestCase):
    @unittest.skipUnless(README.is_file(), "只在仓库布局下检查")
    def test_readme_passes_its_own_checker(self) -> None:
        # README 会举例写出行业动态词，所以题目按行业话题处理，厂商和行业动态两项跳过。
        result = subprocess.run(
            [sys.executable, "-I", str(CHECKER), str(README), "--topic", "kepu-writing 技能说明，含行业规则举例"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
