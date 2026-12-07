import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import check_skills  # noqa: E402


class CheckToolReferencesTest(unittest.TestCase):
    def check(self, text: str) -> list[str]:
        with tempfile.TemporaryDirectory(dir=check_skills.ROOT) as directory:
            path = Path(directory) / "sample.md"
            path.write_text(text, encoding="utf-8")
            return check_skills.check_tool_references([path], {"create_project"})

    def test_reports_unknown_tool(self):
        self.assertEqual(len(self.check("`create_project` の後に `upload_local_image` を呼ぶ")), 1)

    def test_ignores_argument_names(self):
        self.assertEqual(self.check("`upload_id` を控えて `create_project` を呼ぶ"), [])


class CheckSkillDirTest(unittest.TestCase):
    def test_rejects_name_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            skill_dir = Path(directory) / "sample-skill"
            skill_dir.mkdir()
            (skill_dir / "SKILL.md").write_text("---\nname: other\ndescription: x\n---\n", encoding="utf-8")
            self.assertTrue(check_skills.check_skill_dir(skill_dir))


if __name__ == "__main__":
    unittest.main()
