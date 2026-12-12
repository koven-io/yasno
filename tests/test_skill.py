import graphlib
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = (ROOT / "SKILL.md").read_text(encoding="utf-8")


class SkillTests(unittest.TestCase):
    def test_name(self):
        header = SKILL.split("---\n", 2)[1]
        self.assertEqual(re.findall(r"^name: (.+)$", header, re.M), ["yasno"])

    def test_modes(self):
        self.assertEqual(re.findall(r"^## Режим (.+)$", SKILL, re.M), [
            "Читатель", "Читатель по кускам", "Разбор", "Правка", "Логика",
        ])
        self.assertIn("без уточнения выбери Разбор", SKILL)
        self.assertIn("Для отдельной Логики портрет не нужен", SKILL)
        self.assertIn("сначала примени Логику, затем Правку", SKILL)

    def test_reader(self):
        reader = (ROOT / "references/chitatel.md").read_text(encoding="utf-8")
        self.assertIn("Считай знакомым то, что названо в портрете", reader)
        self.assertIn("При частичном описании отмечай внутри блока", reader)
        self.assertIn("только задание, пост и портрет", reader)
        self.assertIn("---ЧИТАТЕЛЬ---", reader)

    def test_scenarios(self):
        cases = (ROOT / "evals/cases.md").read_text(encoding="utf-8")
        numbers = re.findall(r"^## (\d+)\.", cases, re.M)
        self.assertEqual(numbers, [f"{n:02}" for n in range(1, 16)])

    def test_local_links(self):
        edges = {}
        for path in ROOT.rglob("*.md"):
            edges[path] = set()
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if link.startswith(("https://", "http://")):
                    continue
                name, _, anchor = link.partition("#")
                target = (path.parent / name).resolve() if name else path
                self.assertTrue(target.is_relative_to(ROOT) and target.is_file(), link)
                if anchor:
                    headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.M)
                    self.assertIn(anchor, [h.lower().replace(" ", "-") for h in headings])
                if target != path:
                    edges[path].add(target)
        tuple(graphlib.TopologicalSorter(edges).static_order())
