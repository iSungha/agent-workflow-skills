# Chinese Xianxia Translation

> **For agents:** Follow the adjacent [SKILL.md](SKILL.md) for task instructions.

## What it helps you do

Translate Chinese raw chapters into faithful English, localize character given names in an existing English edition, or review a proposed cast. The skill keeps naming and terminology decisions in the novel's glossary so Codex can reuse them across modes and sessions.

## How it keeps translations consistent

- A per-book glossary ties character names, aliases, titles, sects, cultivation ranks, techniques, and artifacts to the original Chinese and a canonical English rendering.
- Before each chapter, Codex reloads matching terms and recurring terms from the glossary. It can consult nearby authorized chapters to resolve who is speaking or being referred to.
- A manifest preserves chapter order and source hashes. After a side-by-side review, a checkpoint records the source, translated output, and selected glossary terms. If the source or a selected term changes, the resume plan flags chapters that need another pass.

## Install and invoke

Copy the full **chinese-xianxia-translation** folder into your Codex skills directory. Invoke `$chinese-xianxia-translation` with your mode, source files, and chapter range. The scripts use the Python 3.10+ standard library. The naming tool runs offline using the [bundled medieval name pool](data/README.md).

## What to provide

| Mode | Provide |
| --- | --- |
| Full translation | Local UTF-8 Chinese chapters, authorized range, and any saved glossary or checkpoints |
| Naming only | Existing English edition, authorized range, and the novel glossary when available |
| Naming review | The existing glossary and any source evidence needed to resolve identities |
| Original names | Local UTF-8 Chinese chapters, authorized range, and the preferred romanization if applicable |

## What you get

Translation produces English chapter files and checkpoints. Naming only produces an edited reading copy and reuses the same glossary. Naming review reports possible collisions without updating files. Use [the translation workflow](references/workflow.md) or the [character naming guide](references/character-naming.md).

Choose names in first-appearance order. The helper tries unused initials in pinyin letter order, then favors initials used by the fewest characters. It checks the full cast for collisions and draws among eligible historical names at the best priority. The novel identifier and original character identity seed the draw, and closer phonetic matches get more weight.

## Pro tip: Western first names

If pinyin given names are hard to tell apart, add this prompt to your request. This example is fictional.

```text
Use $chinese-xianxia-translation in full translation mode for chapters [range] from [local Chinese files].

Draw distinctive medieval European given names from the bundled pool and check them against the cast. Retain Chinese surnames in pinyin. Write full names given-name first, as in Clara Lin. Save approved mappings and source-supported aliases to the book glossary and reuse them when resuming.

Keep established names unless I approve a glossary change. Preserve titles and kinship terms, and flag uncertain identities or surnames before choosing a name.
```

## Limits

The workflow uses local source chapters and Codex's available session usage. File checks cover structure and whether an output is current. Semantic review requires reading the English against the Chinese. Spelling, sound, and franchise checks are heuristic and underrepresented traditions may have fewer candidates after screening.

## Credits

The glossary, manifest, chapter-context, and run-state helpers are adapted from [deusyu/translate-book](https://github.com/deusyu/translate-book), copyright © 2025 Rainman. The [upstream code notice](scripts/UPSTREAM.md) and [original MIT license](scripts/LICENSE.translate-book.txt) accompany the scripts.

The naming helper adapts [jwynia's character-naming skill](https://github.com/jwynia/agent-skills/tree/main/skills/creative/fiction/character/character-naming) ([MIT notice](scripts/LICENSE.character-naming.txt)). The pool records selected name facts from the [Dictionary of Medieval Names from European Sources](https://dmnes.org/2023/1/).
