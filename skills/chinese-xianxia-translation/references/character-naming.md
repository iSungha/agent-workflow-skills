# Character naming

## Use the novel glossary

Choose the novel's established glossary and read its policies first. Use the same file for translation, name-only localization, and review. A project with an existing localization profile uses that profile as the authority for names. Keep any preexisting translation glossary entries synchronized for per-chapter context and checkpointing. Do not create a new cast tracker.

- For a translation glossary with `terms`, use the `character` category, put the full approved name in `target`, and record the approved given name in `narrative_name`. Record the original surname in `family_name` when established. Use the existing `gender`, alias, and evidence fields. If two character terms represent the same proven identity, they may share a `character_id` for review.
- For an existing localization glossary with a `characters` array, keep its schema and established entries. The helper accepts `localized_given_name` or `narrative_name`, explicit localized aliases, and monastic names recorded in `preserved_religious_and_alias_forms`. Repeated references to the same identity do not count as duplicates.
- Optionally record a committed candidate's `name_tradition` and entry URL in `name_source` on the same record. The tradition describes the naming source. Keep unresolved names, identities, and gender unresolved.

## Suggest and review

Run these commands with the installed skill's `scripts` directory. Use the workspace copy when working on the skill itself.

~~~text
python scripts/medieval_names.py review path/to/glossary.json
python scripts/medieval_names.py suggest path/to/glossary.json --gender female --count 6
~~~

The helper samples the local [DMNES name pool](../data/README.md) and favors traditions less represented in the known cast. It checks given names against the whole supplied glossary, including minor characters and explicit localized personal aliases. It screens duplicates, related forms, similar sounds and spellings, crowded openings, and a small list of identifiable franchise names. A glossary may also supply a top-level `blocked_given_names` array for project-specific exclusions. The commands return JSON to stdout. Use `--seed` for a repeatable draw.

Review any `unclassified_character_targets` before approving suggestions. The helper needs an explicit narration name or surname to resolve the given-name boundary in a multiword legacy target. Use narrative evidence to supply missing boundaries for established localized names. Leave pinyin-only targets and unresolved cases as recorded. Read similar names aloud and reject names strongly associated with existing fictional characters. The pool groups are editorial, and the heuristics will miss some variants across languages. If the filters return too few suggestions, use another documented historical candidate and run review again.

Check gender and identity against the source before choosing a candidate. Use the gender filter where the evidence supports it. Keep the current name when its gender or boundary is unresolved. Favor memorable names across traditions with different opening sounds and rhythms. Preserve the Chinese family name after the localized given name. Use the given name in ordinary narration and informal dialogue, and the full name where a formal introduction or recognition warrants it. Preserve titles, honorifics, religious identities, aliases, and surnames. Where a novel's policy explicitly localizes a Dharma name, keep the monastic identity and apply its existing mapping.

Check the complete proposed cast before accepting additions. In **naming review**, report findings without writing to the glossary or chapters. In **full translation** and **naming only**, save approved new mappings to the same glossary. Established mappings require explicit authorization to change. Reconcile the associated aliases and chapter context when a revision is authorized. In a translation run, use `run_state.py plan` for glossary target changes and inspect affected chapters directly when only the narration field changed.

## Apply by chapter

**Full translation.** Follow the [translation workflow](workflow.md). Read the relevant original Chinese evidence and glossary records, including narration names where the per-chapter term table displays only the full target. Compare the finished text with Chinese, run the existing structure and manifest checks, and record accepted chapters as usual.

**Naming only.** Use the provided English text and authorized range. Capture the original chapter order, headings, and body paragraphs from the text or PDF text layer. Resolve each occurrence from context, especially ambiguous short forms, surname-only address, titles, and names shared with sects or other terms. Apply the approved forms to a separate reading copy. Preserve the chapter titles, credits, dialogue, punctuation, paragraphs, and all unrelated wording. Check the text diff against the reviewed name spans and verify the chapter count and order. With a PDF, compare the rebuilt text layer against the edited text with layout whitespace normalized, then render representative pages. Use the project's existing chapter or reading edition procedure for export.

**Original names.** Follow the regular translation workflow with stable pinyin or the source convention specified by the user.
