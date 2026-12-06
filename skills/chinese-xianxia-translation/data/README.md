# Medieval name pool

`medieval-names.tsv` is a curated set of given name facts verified against S. L. Uckelman (ed.), [*The Dictionary of Medieval Names from European Sources*, edition 2023, no. 1](https://dmnes.org/2023/1/). The `entry` column identifies the published reference for each headword and its masculine (`m`) or feminine (`f`) label. See [the dictionary's guide](https://dmnes.org/guide) for how its editors distinguish standardized headwords from attested spellings.

The `tradition` column is an editorial grouping for balancing suggestions. A name can occur in several languages or regions. The group does not assert exclusive origin or medieval pronunciation. The pool selects a limited set of headwords and records their factual names and labels. Dictionary entries, etymologies, citations, and the database itself are excluded. The dictionary retains its copyright. Consult its editors for permission before distributing their entry text or a bulk extraction.

To extend the pool, select distinct names from the published entries, confirm their gender labels, add each entry slug and an editorial tradition, and check for overlapping forms. Keep one row per display name. Naming runs use this file offline.

## Naming tool attribution

`medieval_names.py` adapts [jwynia's character-naming skill](https://github.com/jwynia/agent-skills/tree/main/skills/creative/fiction/character/character-naming), which declares the MIT license. It ports the curated list sampling, vowel group and edit distance checks from the TypeScript generator and cast tracker to the existing Python workflow. It extends those checks for given name families, prefix and consonant collisions, and source tradition balance. The script reads the novel glossary directly. It requires only Python and the bundled pool.
