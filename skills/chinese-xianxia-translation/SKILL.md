---
name: chinese-xianxia-translation
description: Translate Chinese fantasy novels with original or medieval European given names, localize names in an existing English edition, or review a cast. Use a persistent glossary and resumable chapter review.
---

# Chinese Xianxia Translation

## Inputs

- Locally available Chinese or English chapters and the chapter range the reader authorizes. For naming review, use the novel glossary and any context needed to resolve identities.
- The book's existing glossary and reviewed chapters when resuming.
- Any approved naming or terminology preferences. Default to pinyin for personal names.

## Workflow

Use the active Codex session and its available allowance for translation and semantic review. Use the bundled standard-library Python helpers for local bookkeeping. Pause and resume from the saved state if the allowance runs out.

Select the requested mode. If unspecified, follow the novel's established naming policy or use pinyin for a new translation.

- **Full translation:** Translate from Chinese with localized given names. Use [character naming](references/character-naming.md) to select names, then follow the translation steps below.
- **Naming only:** Apply approved character names to a separate copy of an English edition. Follow [character naming](references/character-naming.md) to verify the name edits and preserve the surrounding prose.
- **Naming review:** Review the existing character mappings and report collisions or suggestions without editing files. See [character naming](references/character-naming.md).
- **Original names:** Follow the translation steps below with stable pinyin names in source order, or the source convention the reader specifies.

Choose localized given names in order of first appearance. Use the naming helper to try unused initials in pinyin letter order, then favor the least-used eligible initials. After screening the whole cast, draw from readable historical candidates at the best available priority. Use a stable novel identifier and the original character identity to seed the draw. Give better phonetic matches more weight. Include localized aliases and Dharma names in collision checks, preserve Chinese surnames and approved mappings, and flag weak matches and collisions for review.

Use the same novel glossary across modes.

Resolve standalone personal names and ambiguous terms using grammatical and narrative context before each replacement. String matching finds candidates; it cannot authorize an edit. Preserve distinct secular names, Dharma names, aliases, surnames and titles, and leave uncertain occurrences unchanged for review. Check quantities and surrounding grammar when applying terminology.

For translation with either naming convention, use [terminology localization](references/terminology-localization.md) to choose English terms and format named abilities in context. Use the same policy for chapter review or a requested terminology review. In review-only work, report uncertain meanings and conflicts with their source evidence.

1. Follow the [local workflow](references/workflow.md) to stage the requested chapters and check which ones need work. Keep the source files intact.
2. Build or update the book's glossary from Chinese evidence. Save canonical English renderings, source-supported aliases, identity evidence, and unresolved distinctions. Treat earlier English versions as tentative terminology hints and use the Chinese to establish meaning, identity, gender, and continuity.
3. Translate one chapter at a time in source order. Load its glossary terms and use adjacent authorized chapters for context as needed. For localized names, use the approved given name in ordinary narration and the given name plus Chinese surname where the context warrants a full name.
4. Compare each English paragraph against the Chinese before accepting it. Check every event, speaker, viewpoint, negation, quantity, pronoun, and term. Preserve paragraph and dialogue boundaries, deliberate repetition, ambiguity, and the tone and rules of the setting.
5. Save each accepted chapter separately and record it. Use the source, output, and glossary term fingerprints to resume or identify chapters that need review after a revision.

## Output

Return English chapter files and checkpoints for translation, an edited reading copy for naming only, or findings for naming review. Use the per-book glossary for mappings and flag unresolved names or meanings with the relevant evidence.

## Example

Fictional request. “Translate chapters 1–3 from these local Chinese files. Keep Shen Yan in pinyin and use Frost Vein Seal for 霜脉印. Record both renderings in the glossary before continuing.”

## Verification and limits

Mechanical checks can flag missing, blank, or stale files. Establish translation fidelity by reviewing the English alongside the Chinese. In naming only, compare against the supplied English text and confirm each changed span is an approved name. Review pronunciation and fictional associations in context.
