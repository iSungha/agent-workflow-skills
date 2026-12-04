"""Exercise the packaged translation bookkeeping on fictional chapters."""

import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = (
    Path(__file__).resolve().parents[1]
    / "skills" / "chinese-xianxia-translation" / "scripts"
)


class ChineseXianxiaTranslationTests(unittest.TestCase):
    def run_script(self, script, *args):
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(SCRIPTS / script), *args],
            check=True,
            capture_output=True,
            encoding="utf-8",
        )
        return result.stdout

    def test_resume_flags_chapter_with_revised_glossary_term(self):
        manifest = runpy.run_path(str(SCRIPTS / "manifest.py"))
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            chapters = ("chunk0001.md", "chunk0002.md")
            (work / chapters[0]).write_text("石桥\n\n小雁走过石桥。\n", encoding="utf-8")
            (work / chapters[1]).write_text("山雨\n\n山雨落在屋檐上。\n", encoding="utf-8")
            manifest["create_manifest"](directory, chapters, "")

            glossary_file = work / "glossary.json"
            glossary = {
                "version": 2,
                "high_frequency_top_n": 0,
                "terms": [{
                    "id": "shen-yan",
                    "source": "沈雁",
                    "target": "Shen Yan",
                    "category": "character",
                    "aliases": ["小雁"],
                    "gender": "unknown",
                    "confidence": "high",
                    "evidence_refs": ["Fictional chapter 1, paragraph 1"],
                }],
            }
            glossary_file.write_text(json.dumps(glossary, ensure_ascii=False), encoding="utf-8")

            terms = self.run_script("glossary.py", "print-terms-for-chunk", directory, chapters[0])
            self.assertIn("| 沈雁 | 小雁 | Shen Yan |", terms)
            plan = json.loads(self.run_script("run_state.py", "plan", directory))
            self.assertEqual(plan["translation_chunk_ids"], ["chunk0001", "chunk0002"])

            (work / "output_chunk0001.md").write_text(
                "# Chapter 1: The Stone Bridge\n\nShen Yan crossed the stone bridge.\n",
                encoding="utf-8",
            )
            (work / "output_chunk0002.md").write_text(
                "# Chapter 2: Mountain Rain\n\nMountain rain fell on the eaves.\n",
                encoding="utf-8",
            )
            self.run_script("run_state.py", "record", directory, "chunk0001", "chunk0002")
            resumed = json.loads(self.run_script("run_state.py", "plan", directory))
            self.assertEqual(resumed["unchanged_chunk_ids"], ["chunk0001", "chunk0002"])

            glossary["terms"][0]["target"] = "Robin Shen"
            glossary_file.write_text(json.dumps(glossary, ensure_ascii=False), encoding="utf-8")
            revised = json.loads(self.run_script("run_state.py", "plan", directory))
            self.assertEqual(revised["translation_chunk_ids"], ["chunk0001"])
            self.assertEqual(revised["unchanged_chunk_ids"], ["chunk0002"])


if __name__ == "__main__":
    unittest.main()
