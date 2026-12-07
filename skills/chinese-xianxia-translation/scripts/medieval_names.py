"""Read-only suggestions and cast review for an existing novel glossary.

Sampling and collision checks are adapted from jwynia's MIT character-naming
skill. See ../data/README.md and LICENSE.character-naming.txt.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import re
import unicodedata


POOL = Path(__file__).resolve().parent.parent / "data" / "medieval-names.tsv"
DMNES = "https://dmnes.org/2023/1/name/"
VOWELS = re.compile(r"[aeiouy]+")
TRANSLITERATE = str.maketrans({"æ": "ae", "œ": "oe", "ø": "o", "ł": "l", "ð": "d", "þ": "th"})
FRANCHISE_NAMES = frozenset("""
    aldia aragorn artorias blaidd elminster ganondorf gandalf geralt godrick
    godwyn gwyndolin havel lucatiel malenia margit miquella morgott ornstein
    radahn ranni sephiroth siegmeyer siegward smough solaire sylvanas voldemort
    yennefer
""".split())

# Selected cross-language variants. Common stems are also checked separately.
VARIANT_GROUPS = (
    "anne anna hannah ann anais",
    "catherine katherine katharina caterina catalina",
    "charles carl karl carlo carlos",
    "clement clemens clemente clemence clemency",
    "edmund edmond edmondo",
    "elizabeth elisabeth isabel isabella isabeau elisabet",
    "george giorgio jorge georg",
    "henry henri heinrich enrique",
    "isold isolda isolde iseult esyllt",
    "john jean johann johannes giovanni juan ivan",
    "margaret marguerite margareta margherita margarita",
    "matilda mathilda mathildis mechtild mechtilda",
    "mary marie maria",
    "michael michel miguel michele mikhail",
    "peter pierre pedro pietro petr",
    "william guillaume wilhelm guglielmo guillermo",
)
VARIANT_ROOT = {name: group.split()[0] for group in VARIANT_GROUPS for name in group.split()}


@dataclass(frozen=True)
class CastName:
    identity: str
    given: str
    tradition: str = ""
    original_given: str = ""


def normalize(name: str) -> str:
    ascii_form = unicodedata.normalize("NFKD", name.casefold().translate(TRANSLITERATE))
    return re.sub(r"[^a-z]", "", ascii_form)


def sound_key(name: str) -> str:
    """Approximate consonant pattern for English reading and audio."""
    name = re.sub(r"ph", "f", name)
    name = re.sub(r"c(?=[eiy])", "s", name)
    name = re.sub(r"ck|qu|c|q", "k", name)
    return re.sub(r"(.)\1+", r"\1", VOWELS.sub("", name.replace("h", "")))


def edit_distance(left: str, right: str) -> int:
    # Standard Levenshtein check used by character-naming's cast tracker.
    previous = list(range(len(right) + 1))
    for row, a in enumerate(left, 1):
        current = [row]
        for col, b in enumerate(right, 1):
            current.append(min(current[-1] + 1, previous[col] + 1, previous[col - 1] + (a != b)))
        previous = current
    return previous[-1]


# A reading approximation for comparing names aloud, independent of the
# stricter collision rules. Pinyin compound finals occupy one syllable.
PINYIN_SYLLABLE = re.compile(
    r"(?:zh|ch|sh|[bpmfdtnlgkhjqxrzcswy])?"
    r"(?:ang?|eng?|ong|er|ai|ao|ei|ou|iang?|iao|ie|in|ing|iong|iu|ian|"
    r"uang?|uai|ui|un|uo|ue|uan|ua|ve|van|vn|[aeiouv])|ng|hm|hng|m|n"
)


def pinyin_syllables(given: str) -> list[str]:
    marked = unicodedata.normalize("NFD", given.strip().casefold().replace("u:", "ü"))
    plain = marked.replace("u\u0308", "v")
    plain = re.sub("[\u0300\u0301\u0304\u030c]", "", plain)
    if len(plain) > 80 or not re.fullmatch(r"[a-z]+(?:[0-5][\s'’-]*[a-z]+|[\s'’-]+[a-z]+)*[0-5]?", plain):
        raise ValueError("Supply only the original given name in Mandarin pinyin.")
    result = []
    for part in re.split(r"[0-5\s'’-]+", plain.rstrip("012345")):
        # Resolve joined syllables using the fewest valid pieces. Prefer the
        # longer initial syllable on ties; explicit separators take precedence.
        tails = {len(part): []}
        for start in reversed(range(len(part))):
            options = [[part[start:end], *tails[end]]
                       for end in range(min(start + 6, len(part)), start, -1)
                       if end in tails and PINYIN_SYLLABLE.fullmatch(part[start:end])]
            if options:
                tails[start] = min(options, key=len)
        if 0 not in tails:
            raise ValueError("Unrecognized pinyin. Check the reading and separate its syllables.")
        result.extend(tails[0])
    return result


def pinyin_sound(syllable: str) -> str:
    for onset, sound in (("zh", "j"), ("ch", "ch"), ("sh", "sh"),
                         ("q", "ch"), ("x", "sh"), ("c", "ts"), ("z", "dz")):
        if syllable.startswith(onset):
            syllable = sound + syllable[len(onset):]
            break
    return syllable.replace("v", "u").replace("ao", "au").replace("ou", "o")


def phonetic_match(syllables: list[str], name: str) -> dict:
    source = "".join(map(pinyin_sound, syllables))
    target = normalize(name)
    target = re.sub(r"c(?=[eiy])", "s", target)
    target = re.sub(r"ck|qu|c(?!h)", "k", target)
    target = target.replace("sch", "sh").replace("ph", "f").replace("x", "ks")
    target = re.sub(r"(.)\1+", r"\1", target)
    beats = max(1, len(VOWELS.findall(target)))
    segmental = 1 - edit_distance(source, target) / max(len(source), len(target))
    rhythm = min(len(syllables), beats) / max(len(syllables), beats)
    source_onset = re.match(r"[^aeiou]*", source)[0]
    target_onset = re.match(r"[^aeiou]*", target)[0]
    score = round(100 * (0.70 * segmental + 0.20 * rhythm + 0.10 * (source_onset == target_onset)))
    return {"phonetic_score": score, "weak_phonetic_match": score < 65 or segmental < 0.5}


def collision(left: str, right: str) -> str | None:
    a, b = normalize(left), normalize(right)
    if not a or not b:
        return None
    if a == b:
        return "duplicate"
    if a in VARIANT_ROOT and VARIANT_ROOT[a] == VARIANT_ROOT.get(b):
        return "related variants"
    if len(a) >= 4 and len(b) >= 4 and a[:4] == b[:4]:
        return "shared opening"
    phonetic = sound_key(a)
    if len(phonetic) >= 3 and phonetic == sound_key(b):
        return "similar consonant sounds"
    similar_length = abs(len(VOWELS.findall(a)) - len(VOWELS.findall(b))) <= 1
    if similar_length and edit_distance(a, b) <= (2 if min(len(a), len(b)) >= 5 else 1):
        return "small spelling distance"
    return None


def term_given_name(term: dict) -> str | None:
    explicit = term.get("localized_given_name") or term.get("narrative_name")
    if explicit:
        return explicit
    target = term.get("localized") or term.get("localized_full_name") or term.get("target", "")
    surname = term.get("family_name")
    if surname and target.endswith(" " + surname):
        return target.removesuffix(" " + surname)
    if len(target.split()) == 1:
        return target
    return None


def load_cast(path: Path) -> tuple[list[CastName], list[str], set[str]]:
    """Use existing glossary formats without rewriting or migrating files."""
    raw = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(raw, dict):
        raise ValueError("Expected a glossary JSON object.")
    cast, unclassified, seen = [], [], set()

    def add(identity: str, given: str | None, tradition: str = "", original: str = "") -> None:
        if not given:
            return
        key = identity, given.casefold()
        if key not in seen:
            seen.add(key)
            cast.append(CastName(identity, given, tradition or "", original or ""))

    if "terms" not in raw and "characters" not in raw:
        raise ValueError("Expected the novel glossary to contain terms or characters.")
    owners = defaultdict(set)

    def record(identity: str, row: dict, label: str) -> None:
        given = term_given_name(row)
        if given:
            add(identity, given, row.get("name_tradition"), row.get("original_given_name"))
        else:
            unclassified.append(label)

    people = [row for row in raw.get("terms", []) if row.get("category") == "character"]
    for person in [*raw.get("characters", []), *people]:
        source = person.get("source_transliterated_name") or person["source"]
        identity = person.get("character_id") or person.get("id") or source
        owners[source].add(identity)
        record(identity, person, source)
        for field in ("aliases", "localized_aliases", "localized_dharma_name", "localized_dharma_names"):
            forms = person.get(field) or []
            if isinstance(forms, (str, dict)):
                forms = [forms]
            for alias in forms:
                if isinstance(alias, str):
                    if field == "aliases":  # Source spellings in the translation glossary.
                        owners[alias].add(identity)
                        continue
                    alias = {"localized": alias}
                label = alias.get("source") or source
                if alias.get("source"):
                    owners[label].add(identity)
                has_target = any(alias.get(k) for k in (
                    "localized", "localized_given_name", "localized_full_name", "narrative_name", "target"
                ))
                if field != "aliases" or has_target:
                    record(identity, {"family_name": person.get("family_name"), **alias}, label)

    for group in raw.get("preserved_religious_and_alias_forms", []):
        for alias in group.get("localized_mappings", []):
            source = alias["source"]
            linked = owners[source]
            identity = alias.get("character_id")
            if not identity and len(linked) > 1:
                unclassified.append(source)
            identity = identity or (next(iter(linked)) if len(linked) == 1 else source)
            record(identity, alias, source)

    blocked = {normalize(name) for name in raw.get("blocked_given_names", [])}
    return cast, unclassified, blocked | FRANCHISE_NAMES


def load_pool() -> list[dict[str, str]]:
    with POOL.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def tradition_counts(cast: list[CastName], pool: list[dict[str, str]]) -> Counter:
    known = {normalize(row["name"]): row["tradition"] for row in pool}
    # Aliases can reserve sounds, but one identity contributes one tradition.
    identities = {}
    for entry in cast:
        tradition = entry.tradition or known.get(normalize(entry.given))
        if tradition:
            identities.setdefault(entry.identity, tradition)
    return Counter(identities.values())


def opening(name: str) -> str:
    return normalize(name)[:3]


def review(cast: list[CastName], blocked: set[str]) -> dict:
    pairs = []
    for left, right in combinations(cast, 2):
        if left.identity == right.identity:
            continue
        reason = collision(left.given, right.given)
        if reason:
            pairs.append({"names": [left.given, right.given],
                          "identities": [left.identity, right.identity], "reason": reason})
    prefixes = defaultdict(set)
    for entry in cast:
        prefix = opening(entry.given)
        if len(prefix) == 3:
            prefixes[prefix].add(entry.identity)
    weak, unreadable = [], []
    for entry in cast:
        if entry.original_given:
            try:
                match = phonetic_match(pinyin_syllables(entry.original_given), entry.given)
            except ValueError:
                unreadable.append(entry.identity)
                continue
            if match["weak_phonetic_match"]:
                weak.append({"identity": entry.identity, "name": entry.given, **match})
    return {
        "collisions": pairs,
        "weak_phonetic_matches": weak,
        "unscored_original_readings": sorted(set(unreadable)),
        "crowded_openings": {key: sorted(ids) for key, ids in sorted(prefixes.items()) if len(ids) >= 3},
        "association_flags": sorted({n.given for n in cast if normalize(n.given) in blocked}),
    }


def identity_rng(novel_salt: str, character_id: str, seed: int | None = None) -> random.Random:
    parts = [unicodedata.normalize("NFC", value.strip()) for value in (novel_salt, character_id)]
    if not all(parts):
        raise ValueError("Provide a nonempty novel salt and original character identity.")
    payload = json.dumps(["character-naming", *parts, seed], ensure_ascii=False)
    return random.Random(int.from_bytes(hashlib.sha256(payload.encode("utf-8")).digest(), "big"))


def suggest(cast: list[CastName], pool: list[dict[str, str]], blocked: set[str],
            gender: str, count: int, rng: random.Random | None = None,
            original_given_name: str | None = None, *, draw_rng: random.Random | None = None,
            readable_names: set[str] | None = None) -> list[dict]:
    syllables = pinyin_syllables(original_given_name) if original_given_name is not None else []
    letter_positions = {}
    for position, letter in enumerate("".join(syllables).replace("v", "u"), start=1):
        letter_positions.setdefault(letter, position)

    distribution = tradition_counts(cast, pool)
    used_openings = defaultdict(set)
    used_initials = defaultdict(set)
    for entry in cast:
        prefix = opening(entry.given)
        if prefix:
            used_openings[prefix].add(entry.identity)
            used_initials[prefix[0]].add(entry.identity)

    candidates = []
    for row in pool:
        given = row["name"]
        normalized = normalize(given)
        if row["gender"] != gender or not normalized or normalized in blocked:
            continue
        if readable_names is not None and given not in readable_names:
            continue
        if len(used_openings[opening(given)]) >= 2 or any(collision(given, n.given) for n in cast):
            continue
        candidate = {"name": given, "tradition": row["tradition"], "source": DMNES + row["entry"]}
        if syllables:
            initial = normalized[0]
            candidate.update(phonetic_match(syllables, given))
            candidate.update(initial=initial, initial_uses=len(used_initials[initial]),
                             pinyin_letter_position=letter_positions.get(initial))
        candidates.append(candidate)
    candidates.sort(key=lambda row: (normalize(row["name"]), row["name"], row["tradition"], row["source"]))
    if rng is not None:
        rng.shuffle(candidates)

    choices, picked = [], Counter()

    def initial_priority(row: dict) -> tuple:
        initial_uses = row.get("initial_uses", 0)
        position = row.get("pinyin_letter_position")
        # Unused pinyin letters come first in source order. If none qualify,
        # any initial is eligible in order of representation in the cast.
        return (0, position) if initial_uses == 0 and position is not None else (1, initial_uses)

    def rank(row: dict) -> tuple:
        tradition = row["tradition"]
        return (*initial_priority(row), -row.get("phonetic_score", 0), picked[tradition], distribution[tradition])

    def draw_weight(row: dict) -> float:
        # Better phonetic fits get more chances. Every eligible name keeps
        # a nonzero weight, including candidates with weak sound resemblance.
        phonetics = 1 + row.get("phonetic_score", 0) / 25
        tradition = row["tradition"]
        representation = 1 + (picked[tradition] + distribution[tradition]) / 4
        return phonetics / representation

    while candidates and len(choices) < count:
        if draw_rng is None:
            choice = min(candidates, key=rank)
        else:
            best_priority = min(map(initial_priority, candidates))
            eligible = [row for row in candidates if initial_priority(row) == best_priority]
            choice = draw_rng.choices(eligible, weights=[draw_weight(row) for row in eligible])[0]
        candidates.remove(choice)
        choices.append(choice)
        picked[choice["tradition"]] += 1
        candidates = [row for row in candidates if not collision(row["name"], choice["name"])]
    return choices


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("review", help="Find collision and association risks")
    generate = commands.add_parser("suggest", help="Rank historical given names without editing the glossary")
    generate.add_argument("--gender", required=True, choices=("male", "female"))
    generate.add_argument("--count", type=int, default=6)
    generate.add_argument("--seed", type=int, help="Vary a seeded draw or order otherwise tied names in legacy mode")
    generate.add_argument("--original-given-name", help="Try unused initials in the order of the pinyin given name")
    generate.add_argument("--novel-salt", help="Stable novel identifier for a seeded draw")
    generate.add_argument("--character-id", help="Stable original character identity for a seeded draw")
    generate.add_argument("--readable-name", action="append", metavar="NAME",
                          help="Restrict the draw to a vetted name in the historical pool (repeatable)")
    for command in commands.choices.values():
        command.add_argument("glossary", type=Path)
    args = parser.parse_args()

    try:
        cast, unclassified, blocked = load_cast(args.glossary)
        pool = load_pool()
        report = {"unclassified_character_targets": sorted(set(unclassified)),
                  "known_traditions": dict(sorted(tradition_counts(cast, pool).items()))}
        report.update(review(cast, blocked))
        if args.command == "suggest":
            if args.count < 1:
                parser.error("--count must be positive")
            if (args.novel_salt is None) != (args.character_id is None):
                generate.error("--novel-salt and --character-id must be supplied together")
            draw_rng = None
            rng = None
            if args.novel_salt is not None:
                draw_rng = identity_rng(args.novel_salt, args.character_id, args.seed)
            elif args.seed is not None:
                rng = random.Random(args.seed)
            readable = set(args.readable_name) if args.readable_name else None
            if readable is not None and readable - {row["name"] for row in pool}:
                raise ValueError("Each --readable-name must match a name in the historical pool.")
            gender = {"male": "m", "female": "f"}[args.gender]
            report["suggestions"] = suggest(cast, pool, blocked, gender, args.count, rng,
                                            args.original_given_name, draw_rng=draw_rng,
                                            readable_names=readable)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, f"Naming error: {error}\n")
    print(json.dumps(report, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
