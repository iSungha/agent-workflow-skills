# Character naming

## Resolve occurrences before replacement

Use surrounding narrative, speaker, identity, grammar and glossary evidence to identify each occurrence. A standalone name can also be an ordinary word, cultivation term, organization or another person's name. String matching is a candidate search only; never replace an ambiguous occurrence solely because its spelling matches. Preserve distinct secular names, Dharma names and aliases, and do not collapse identities without evidence. Leave uncertain occurrences unchanged and record them for review. Compare every edited span with its source context.

## Use the novel glossary

Choose the novel's established glossary and read its policies first. Use the same file for translation, name-only localization, and review. A project with an existing localization profile uses that profile as the authority for names. Keep any preexisting translation glossary entries synchronized for per-chapter context and checkpointing. Do not create a new cast tracker.

- For a translation glossary with `terms`, use the `character` category, put the full approved name in `target`, and record the approved given name in `narrative_name`. Record the original surname in `family_name` when established. Use the existing `gender`, alias, and evidence fields. If two character terms represent the same proven identity, they may share a `character_id` for review.
- For an existing localization glossary with a `characters` array, keep its schema and established entries. The helper accepts `localized_given_name` or `narrative_name`, explicit localized aliases, and monastic names recorded in `preserved_religious_and_alias_forms`. Repeated references to the same identity do not count as duplicates.
- Optionally record a committed candidate's `name_tradition` and entry URL in `name_source` on the same record. The tradition describes the naming source. Keep unresolved names, identities, and gender unresolved.

## Suggest and review

Handle new characters in order of first appearance in the source, including their order within a chapter. Resolve aliases to an established identity before proposing any new name. Run the helper for one character at a time against the current cast and record each approved choice in the same glossary before choosing the next. Previously approved mappings reserve their names and initials regardless of when those characters appear.

Run these commands with the installed skill's `scripts` directory. Use the workspace copy when working on the skill itself.

~~~text
python scripts/medieval_names.py review path/to/glossary.json
python scripts/medieval_names.py suggest path/to/glossary.json --gender female --original-given-name "Ai-da" --novel-salt "fictional-book" --character-id "Yan Aida" --count 6
~~~

Use the same `--novel-salt` for every character in the book, such as a stable project slug. Use the character's canonical original full name or established source ID as `--character-id`. When two characters share a spelling, use their separate stable IDs. Keep both values independent of paths, chapter numbers, and localized spellings. The pair seeds the draw without writing to the glossary. With the same inputs and eligible pool, the draw repeats. Earlier accepted names can change eligibility for later characters.

Pass the source-supported Mandarin pinyin of the **given name alone**. Joined pinyin, tone marks, tone numbers, and syllables separated by spaces, hyphens or apostrophes are accepted. For example, `Xi'an` has two syllables and `Xian` has one. If the reading is unknown, omit the option for a tradition-balanced shortlist and record the uncertainty for review.

The helper filters the local [DMNES name pool](../data/README.md) against the entire supplied cast before ranking. It screens duplicates, related spellings, similar consonant sounds, repeated openings, and known franchise associations. Use `blocked_given_names` for additional exclusions. Each character's localized personal aliases and Dharma names also reserve their sounds. Source-only aliases establish identity links. Supply a shared `character_id` only for proven identities. Explicit given names or known surnames resolve multiword targets. Check unresolved boundaries manually before approving any candidate.

1. Try the first letter of the pinyin as the European name's initial. If the initial is occupied or has no eligible candidate, continue through the later letters. Ignore tones and separators. Try repeated letters once. For a fictional character with the given name `Ai-da`, try A, then I, then D.
2. After those letters run out, prefer the initials used by the fewest characters across the cast. An initial may be reused if the proposed name passes all collision checks. A localized alias or Dharma name reserves its initial. Each identity counts once for each initial it uses.
3. Draw among the candidates at the best available letter priority or fallback count. Give more weight to closer phonetic matches and less-represented traditions. A weak match remains eligible when it is readable and distinctive. For a vetted shortlist, repeat `--readable-name NAME` for each readable candidate in the historical pool. Apply the same initial and collision checks to that list.

Use the first suitable draw and record it when approved. An optional `--seed` varies the draw reproducibly for review. Older calls that omit both identity options still use deterministic ranking, with `--seed` ordering otherwise tied names.

The shortlist includes the candidate's `initial`, `initial_uses` across the cast, and `pinyin_letter_position` counting from 1, or `null` for a letter absent from the given name. The phonetic score estimates resemblance under an English reading. Read the shortlist aloud and check historical pronunciation where it affects distinguishability.

Both commands report existing cross-character collisions. Review suggestions marked `weak_phonetic_match` manually. For approved entries that already declare `original_given_name`, review also reports weak matches and unusable readings. An absent source reading remains unscored. These read-only reports never revise an approved mapping.

Review any `unclassified_character_targets` before approving suggestions. The helper needs an explicit narration name or surname to resolve the given-name boundary in a multiword legacy target. Use narrative evidence to supply missing boundaries for established localized names. Leave pinyin-only targets and unresolved cases as recorded. Read similar names aloud and reject names strongly associated with existing fictional characters. The pool groups are editorial, and the heuristics will miss some variants across languages. If the filters return too few suggestions, use another documented historical candidate and run review again.

Check gender and identity against the source before choosing a candidate. Use the gender filter where the evidence supports it. Keep the current name when its gender or boundary is unresolved. Favor memorable names across traditions with different opening sounds and rhythms. Preserve the Chinese family name after the localized given name. Use the given name in ordinary narration and informal dialogue, and the full name where a formal introduction or recognition warrants it. Preserve titles, honorifics, religious identities, aliases, and surnames. Where a novel's policy explicitly localizes a Dharma name, keep the monastic identity and apply its existing mapping.

Check the complete proposed cast before accepting additions. In **naming review**, report findings without writing to the glossary or chapters. In **full translation** and **naming only**, save approved new mappings to the same glossary. Established mappings require explicit authorization to change. Reconcile the associated aliases and chapter context when a revision is authorized. In a translation run, use `run_state.py plan` for glossary target changes and inspect affected chapters directly when only the narration field changed.

## Apply by chapter

**Full translation.** Follow the [translation workflow](workflow.md). Read the relevant original Chinese evidence and glossary records, including narration names where the per-chapter term table displays only the full target. Compare the finished text with Chinese, run the existing structure and manifest checks, and record accepted chapters as usual.

**Naming only.** Use the provided English text and authorized range. Capture the original chapter order, headings, and body paragraphs from the text or PDF text layer. Resolve each occurrence from context, especially ambiguous short forms, surname-only address, titles, and names shared with sects or other terms. Apply the approved forms to a separate reading copy. Preserve the chapter titles, credits, dialogue, punctuation, paragraphs, and all unrelated wording. Check the text diff against the reviewed name spans and verify the chapter count and order. With a PDF, compare the rebuilt text layer against the edited text with layout whitespace normalized, then render representative pages. Use the project's existing chapter or reading edition procedure for export.

**Original names.** Follow the regular translation workflow with stable pinyin or the source convention specified by the user.
