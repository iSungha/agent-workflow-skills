"""Exercise the packaged translation bookkeeping on fictional chapters."""

import json
import random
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

    def test_suggestions_filter_other_identities_before_ranking(self):
        # Each fixture describes the same fictional cast in one supported schema.
        for key in ("terms", "characters"):
            with self.subTest(schema=key), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "glossary.json"
                first = {"source": "First", "character_id": "one", "narrative_name": "Roderic",
                         "localized_aliases": ["Eadric"], "original_given_name": "Qi"}
                second = {"source": "Second", "character_id": "two", "narrative_name": "Edric",
                          "aliases": [{"source": "Other name", "localized": "Roderick"}],
                          "localized_dharma_name": "Ida"}
                rows = [dict(row, category="character") for row in (first, second)]
                raw = {key: rows, "preserved_religious_and_alias_forms": [
                    {"localized_mappings": [{"source": "Other name", "localized_given_name": "Roderick"}]}]}
                args = ("--gender", "female", "--original-given-name", "I-da")
                path.write_text(json.dumps({key: []}), encoding="utf-8")
                empty = json.loads(self.run_script("medieval_names.py", "suggest", str(path), *args))
                self.assertEqual(empty["suggestions"][0]["name"], "Ida")
                self.assertFalse(empty["suggestions"][0]["weak_phonetic_match"])

                original = json.dumps(raw).encode()
                path.write_bytes(original)
                result = json.loads(self.run_script("medieval_names.py", "suggest", str(path), *args))
                review = json.loads(self.run_script("medieval_names.py", "review", str(path)))
                pairs = [set(item["names"]) for item in review["collisions"]]
                self.assertCountEqual(pairs, [{"Roderic", "Roderick"}, {"Eadric", "Edric"}])
                self.assertEqual(review["collisions"], result["collisions"])
                self.assertEqual([r["identity"] for r in review["weak_phonetic_matches"]], ["one"])
                options = result["suggestions"]
                self.assertNotIn("Ida", [r["name"] for r in options])
                self.assertEqual(options[0]["initial"], "d")
                self.assertEqual(options[0]["pinyin_letter_position"], 2)
                self.assertTrue(any(r["weak_phonetic_match"] for r in options))
                self.assertEqual(path.read_bytes(), original)

    def test_suggestions_try_unused_pinyin_letters_in_order(self):
        names = runpy.run_path(str(SCRIPTS / "medieval_names.py"))
        cast_name = names["CastName"]
        pool = [{"name": name, "entry": name, "gender": "f", "tradition": "synthetic"}
                for name in ("Ida", "Daria", "Hilda", "Alba")]
        occupied = [cast_name("one", "Astrid"), cast_name("one", "Amata"),
                    cast_name("one", "Ione"), cast_name("two", "Dorothea")]
        steps = [
            ([], "Alba", 1),
            (occupied[:2], "Ida", 2),
            (occupied[:3], "Daria", 3),
            (occupied, "Hilda", None),
        ]
        for cast, expected, position in steps:
            with self.subTest(expected=expected):
                suggestions = names["suggest"](cast, pool, set(), "f", 4, original_given_name="Ài-da4")
                self.assertEqual(suggestions[0]["name"], expected)
                self.assertEqual(suggestions[0]["pinyin_letter_position"], position)
                self.assertEqual(suggestions, names["suggest"](
                    cast, list(reversed(pool)), set(), "f", 4, original_given_name="Ai Da"
                ))
        self.assertLess(
            names["phonetic_match"](["ai", "da"], "Alba")["phonetic_score"],
            names["phonetic_match"](["ai", "da"], "Ida")["phonetic_score"],
        )
        missing_first = names["suggest"]([], pool, set(), "f", 1, original_given_name="Qi")
        self.assertEqual(missing_first[0]["name"], "Ida")
        self.assertEqual(missing_first[0]["pinyin_letter_position"], 2)

    def test_suggestions_reuse_the_least_occupied_initial_when_needed(self):
        names = runpy.run_path(str(SCRIPTS / "medieval_names.py"))
        cast_name = names["CastName"]
        cast = [
            cast_name("one", "Astrid"),
            cast_name("one", "Amata"),
            cast_name("two", "Hawise"),
            cast_name("three", "Helen"),
        ]
        pool = [{"name": name, "entry": name, "gender": "f", "tradition": "synthetic"}
                for name in ("Alba", "Hilda")]
        suggestions = names["suggest"](cast, pool, set(), "f", 2, original_given_name="Hua")
        self.assertEqual([(row["name"], row["initial_uses"]) for row in suggestions],
                         [("Alba", 1), ("Hilda", 2)])

    def test_seeded_draw_varies_choices_with_identity_and_novel(self):
        names = runpy.run_path(str(SCRIPTS / "medieval_names.py"))
        pool = [{"name": name, "entry": name, "gender": "f", "tradition": "synthetic"}
                for name in ("Ida", "Ailith", "Alba")]

        def draw(salt, identity, names_pool=pool):
            return names["suggest"](
                [], names_pool, set(), "f", 1, original_given_name="Ai-da",
                draw_rng=names["identity_rng"](salt, identity),
            )[0]

        self.assertEqual(draw("fictional-book", "Yan Aida"),
                         draw("fictional-book", "Yan Aida", list(reversed(pool))))
        by_identity = [draw("fictional-book", f"person-{i}") for i in range(24)]
        by_novel = [draw(f"fictional-book-{i}", "Yan Aida") for i in range(24)]
        for draws in (by_identity, by_novel):
            self.assertEqual({row["name"] for row in draws}, {"Alba", "Ailith"})
            self.assertEqual({row["pinyin_letter_position"] for row in draws}, {1})
            self.assertGreater(len({row["phonetic_score"] for row in draws}), 1)

    def test_seeded_cli_respects_vetted_pool_and_dharma_name(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "glossary.json"
            original = json.dumps({"characters": [
                {"source": "Fictional elder", "narrative_name": "Joan",
                 "localized_dharma_name": "Alba"}],
            }).encode()
            path.write_bytes(original)
            command = ("suggest", str(path), "--gender", "female", "--original-given-name", "Ai-da")
            args = (*command, "--novel-salt", "fictional-book", "--character-id", "Yan Aida",
                    "--readable-name", "Alba", "--readable-name", "Ida")
            result = self.run_script("medieval_names.py", *args)
            self.assertEqual(result, self.run_script("medieval_names.py", *args))
            suggestions = json.loads(result)["suggestions"]
            self.assertEqual([row["name"] for row in suggestions], ["Ida"])
            self.assertEqual(suggestions[0]["pinyin_letter_position"], 2)
            self.assertEqual(path.read_bytes(), original)
            with self.assertRaises(subprocess.CalledProcessError) as missing_identity:
                self.run_script("medieval_names.py", *command, "--novel-salt", "fictional-book")
            self.assertIn("must be supplied together", missing_identity.exception.stderr)

    def test_near_matches_to_localized_aliases_are_ineligible(self):
        names = runpy.run_path(str(SCRIPTS / "medieval_names.py"))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "glossary.json"
            path.write_text(json.dumps({"characters": [
                {"source": "Fictional elder", "narrative_name": "Magnus",
                 "localized_aliases": ["Roderic"]}],
                "preserved_religious_and_alias_forms": [{"localized_mappings": [
                    {"source": "Fictional monk", "localized_given_name": "Eadric"}]}]}))
            cast, _, blocked = names["load_cast"](path)
            pool = [{"name": n, "entry": n, "gender": "m", "tradition": "synthetic"}
                    for n in ("Roderick", "Edric", "Otto")]
            for source in ("Luo-de-li", "Yi-de-li"):
                options = names["suggest"](cast, pool, blocked, "m", 3, random.Random(1), source)
                self.assertEqual([o["name"] for o in options], ["Otto"])

    def test_pinyin_reading_and_rhythm(self):
        names = runpy.run_path(str(SCRIPTS / "medieval_names.py"))
        syllables = names["pinyin_syllables"]
        match = names["phonetic_match"]
        for spelling in ("Zhìwēi", "Zhi4wei1", "Zhi-wei", "zhi wei"):
            self.assertEqual(syllables(spelling), ["zhi", "wei"])
        self.assertEqual(syllables("Xī’ān"), ["xi", "an"])
        self.assertEqual(syllables("Xiān"), ["xian"])
        self.assertEqual(syllables("Lǚ"), syllables("Lu:3"))
        self.assertGreater(match(syllables("Qi"), "Chi")["phonetic_score"],
                           match(syllables("Qi"), "Quentin")["phonetic_score"])
        self.assertGreater(match(syllables("Sai-la"), "Saila")["phonetic_score"],
                           match(syllables("Sa-i-la"), "Saila")["phonetic_score"])
        for invalid in ("", "明", "Li9", "Sa/r", "bbb"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                syllables(invalid)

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
