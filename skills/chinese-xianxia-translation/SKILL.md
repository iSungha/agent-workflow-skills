---
name: chinese-xianxia-translation
description: Translate locally supplied Chinese raw chapters into faithful English for xianxia, wuxia, and related fantasy webnovels. Use a persistent glossary and resumable chapter review to keep names, titles, and cultivation terms consistent.
---

# Chinese Xianxia Translation

## Inputs

- Locally available Chinese chapters and the chapter range the reader authorizes.
- The book's existing glossary and reviewed chapters when resuming.
- Any approved naming or terminology preferences. Default to pinyin for personal names.

## Workflow

Use the active Codex session and its available allowance for translation and semantic review. Use the bundled standard-library Python helpers for local bookkeeping. Pause and resume from the saved state if the allowance runs out.

1. Follow the [local workflow](references/workflow.md) to stage the requested chapters and check which ones need work. Keep the source files intact.
2. Build or update the book's glossary from Chinese evidence. Save canonical English renderings, source-supported aliases, identity evidence, and unresolved distinctions. Treat earlier English versions as tentative terminology hints and use the Chinese to establish meaning, identity, gender, and continuity.
3. Translate one chapter at a time in source order. Load its glossary terms and use adjacent authorized chapters for context as needed. Follow the reader's [Western given name preference](README.md#pro-tip-western-first-names) only when explicitly requested.
4. Compare each English paragraph against the Chinese before accepting it. Check every event, speaker, viewpoint, negation, quantity, pronoun, and term. Preserve paragraph and dialogue boundaries, deliberate repetition, ambiguity, and the tone and rules of the setting.
5. Save each accepted chapter separately and record it. Use the source, output, and glossary term fingerprints to resume or identify chapters that need review after a revision.

## Output

English chapter files in source order, a reusable per-book glossary, and a record of reviewed chapters. Flag unresolved names or meanings with the relevant chapter evidence.

## Example

Fictional request. “Translate chapters 1–3 from these local Chinese files. Keep Shen Yan in pinyin and use Frost Vein Seal for 霜脉印. Record both renderings in the glossary before continuing.”

## Verification and limits

Mechanical checks can flag missing, blank, or stale files. Establish translation fidelity by reviewing the English alongside the Chinese. Apply approved glossary changes consistently to affected chapters within the authorized range.
