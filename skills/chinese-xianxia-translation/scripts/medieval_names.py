"""Read-only suggestions and cast review for an existing novel glossary.

Sampling and collision checks are adapted from jwynia's MIT character-naming
skill. See ../data/README.md and LICENSE.character-naming.txt.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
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
    explicit = term.get("narrative_name")
    if explicit:
        return explicit
    target, surname = term.get("target", ""), term.get("family_name")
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

    def add(identity: str, given: str | None, tradition: str = "") -> None:
        if not given:
            return
        key = identity, given.casefold()
        if key not in seen:
            seen.add(key)
            cast.append(CastName(identity, given, tradition or ""))

    if "terms" in raw:
        for term in raw["terms"]:
            if term.get("category") != "character":
                continue
            identity = term.get("character_id") or term.get("id") or term["source"]
            given = term_given_name(term)
            if not given:
                unclassified.append(term["source"])
            add(identity, given, term.get("name_tradition"))
    elif "characters" in raw:
        identity_by_alias = {}
        for person in raw["characters"]:
            identity = person.get("source_transliterated_name") or person["source"]
            given = person.get("localized_given_name") or person.get("narrative_name")
            add(identity, given, person.get("name_tradition"))
            aliases = person.get("localized_aliases") or person.get("aliases") or []
            for alias in aliases:
                if isinstance(alias, dict) and alias.get("localized"):
                    identity_by_alias[alias["source"]] = identity
                    add(identity, alias["localized"])
        for group in raw.get("preserved_religious_and_alias_forms", []):
            for alias in group.get("localized_mappings", []):
                identity = identity_by_alias.get(alias["source"], alias["source"])
                add(identity, alias.get("localized_given_name"), alias.get("name_tradition"))
    else:
        raise ValueError("Expected the novel glossary to contain terms or characters.")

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
    return {
        "collisions": pairs,
        "crowded_openings": {key: sorted(ids) for key, ids in sorted(prefixes.items()) if len(ids) >= 3},
        "association_flags": sorted({n.given for n in cast if normalize(n.given) in blocked}),
    }


def suggest(cast: list[CastName], pool: list[dict[str, str]], blocked: set[str],
            gender: str, count: int, rng: random.Random) -> list[dict]:
    distribution = tradition_counts(cast, pool)
    used_openings = defaultdict(set)
    for entry in cast:
        used_openings[opening(entry.given)].add(entry.identity)
    groups = defaultdict(list)
    for row in pool:
        given = row["name"]
        if row["gender"] != gender or normalize(given) in blocked:
            continue
        if len(used_openings[opening(given)]) >= 2 or any(collision(given, n.given) for n in cast):
            continue
        groups[row["tradition"]].append(row)
    for rows in groups.values():
        rng.shuffle(rows)

    choices, picked = [], Counter()
    while groups and len(choices) < count:
        order = sorted(groups)
        rng.shuffle(order)
        tradition = min(order, key=lambda key: (picked[key], distribution[key]))
        row = groups[tradition].pop()
        if not groups[tradition]:
            del groups[tradition]
        if any(collision(row["name"], prior["name"]) for prior in choices):
            continue
        picked[tradition] += 1
        choices.append({"name": row["name"], "tradition": tradition, "source": DMNES + row["entry"]})
    return choices


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("review", help="Find collision and association risks")
    generate = commands.add_parser("suggest", help="Sample historical given names without editing the glossary")
    generate.add_argument("--gender", required=True, choices=("male", "female"))
    generate.add_argument("--count", type=int, default=6)
    generate.add_argument("--seed", type=int, help="Reproduce a sample for review")
    for command in commands.choices.values():
        command.add_argument("glossary", type=Path)
    args = parser.parse_args()

    try:
        cast, unclassified, blocked = load_cast(args.glossary)
        pool = load_pool()
        report = {"unclassified_character_targets": sorted(set(unclassified)),
                  "known_traditions": dict(sorted(tradition_counts(cast, pool).items()))}
        if args.command == "review":
            report.update(review(cast, blocked))
        else:
            if args.count < 1:
                parser.error("--count must be positive")
            rng = random.SystemRandom() if args.seed is None else random.Random(args.seed)
            gender = {"male": "m", "female": "f"}[args.gender]
            report["suggestions"] = suggest(cast, pool, blocked, gender, args.count, rng)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, f"Naming error: {error}\n")
    print(json.dumps(report, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
