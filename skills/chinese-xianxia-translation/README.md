# Chinese Xianxia Translation

> **For agents:** Follow the adjacent [SKILL.md](SKILL.md) for task instructions.

## What it helps you do

Translate Chinese raw chapters into fluent, source-faithful English for xianxia, wuxia, and related fantasy webnovels. Long translations can drift across chat turns as earlier naming and terminology decisions fall out of context. The skill keeps those choices in local files that Codex can read again in a later session.

## How it keeps translations consistent

- A per-book glossary ties character names, aliases, titles, sects, cultivation ranks, techniques, and artifacts to the original Chinese and a canonical English rendering.
- Before each chapter, Codex reloads matching terms and recurring terms from the glossary. It can consult nearby authorized chapters to resolve who is speaking or being referred to.
- A manifest preserves chapter order and source hashes. After a side-by-side review, a checkpoint records the source, translated output, and selected glossary terms. If the source or a selected term changes, the resume plan flags chapters that need another pass.

## Install and invoke

Copy the full **chinese-xianxia-translation** folder into your Codex skills directory. Invoke `$chinese-xianxia-translation` with your source files and chapter range. The local scripts need Python 3 and use its standard library.

## What to provide

Provide local UTF-8 Chinese chapters and the range you want translated. For a book already in progress, include the saved glossary and working directory so Codex can resume from your reviewed chapters.

## What you get

One English file per chapter, a persistent glossary, and a record of reviewed chapters. Use the [workflow reference](references/workflow.md) for setup and resuming.

## Pro tip: Western first names

If pinyin given names are hard to tell apart, add this prompt to your request. This example is fictional.

```text
Use $chinese-xianxia-translation to translate chapters [range] from [local Chinese files] into English.

For this book, use Western-style given names and retain Chinese family names in pinyin. Write full names given-name first, as in Clara Lin. Save each new character's original Chinese name, English rendering, and source-supported aliases in the book glossary. Reuse that rendering in later chapters and when resuming.

Keep established names unless I approve a glossary change. Preserve titles and kinship terms, and flag uncertain identities or surnames before choosing a name.
```

## Limits

The workflow uses local source chapters and Codex's available session usage. File checks cover structure and whether an output is current. Semantic review still requires reading the English against the Chinese.

## Credits

The glossary, manifest, chapter-context, and run-state helpers are adapted from [deusyu/translate-book](https://github.com/deusyu/translate-book), copyright © 2025 Rainman. The [upstream code notice](scripts/UPSTREAM.md) and [original MIT license](scripts/LICENSE.translate-book.txt) accompany the scripts.
