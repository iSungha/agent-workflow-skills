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

    def test_medieval_naming_reads_glossary_and_screens_candidates(self):
        names = ["Aldric", "Eldric", "Edric", "Theodoric", "Theodgar", "Theodwin", "Ranni"]
        with tempfile.TemporaryDirectory() as directory:
            glossary_file = Path(directory) / "glossary.json"
            glossary = {
                "version": 2,
                "terms": [
                    {
                        "id": f"fictional-{index}",
                        "source": f"Fictional character {index}",
                        "target": f"{name} Lin",
                        "narrative_name": name,
                        "category": "character",
                    }
                    for index, name in enumerate(names)
                ],
            }
            original = json.dumps(glossary).encode("utf-8")
            glossary_file.write_bytes(original)
            review = json.loads(self.run_script("medieval_names.py", "review", str(glossary_file)))
            pairs = {frozenset(item["names"]) for item in review["collisions"]}
            for family in (names[:3], names[3:6]):
                for name in family[1:]:
                    self.assertIn(frozenset((family[0], name)), pairs)
            self.assertEqual(review["association_flags"], ["Ranni"])
            self.assertIn("the", review["crowded_openings"])

            args = ("suggest", str(glossary_file), "--gender", "female", "--count", "7", "--seed", "17")
            result = self.run_script("medieval_names.py", *args)
            self.assertEqual(result, self.run_script("medieval_names.py", *args))
            suggestions = json.loads(result)["suggestions"]
            self.assertEqual(len(suggestions), 7)
            self.assertEqual(len({item["tradition"] for item in suggestions}), 7)
            self.assertTrue(all(item["source"].startswith("https://dmnes.org/2023/1/name/") for item in suggestions))
            self.assertFalse(set(names) & {item["name"] for item in suggestions})
            self.assertEqual(glossary_file.read_bytes(), original)

    def test_medieval_naming_reports_missing_and_malformed_glossaries(self):
        with tempfile.TemporaryDirectory() as directory:
            glossary_file = Path(directory) / "glossary.json"
            for malformed in (False, True):
                if malformed:
                    glossary_file.write_text("[", encoding="utf-8")
                with self.subTest(malformed=malformed), self.assertRaises(subprocess.CalledProcessError) as error:
                    self.run_script("medieval_names.py", "review", str(glossary_file))
                self.assertEqual(error.exception.returncode, 2)
                self.assertIn("Naming error:", error.exception.stderr)


if __name__ == "__main__":
    unittest.main()
