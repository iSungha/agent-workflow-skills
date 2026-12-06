# Local Codex translation workflow

## Prepare the chapters and state

1. Use the locally available Chinese source and the reader's authorized range. Stage one UTF-8 file per chapter in a work directory, with its source title if present and blank-line-separated paragraphs. Name the staged copies `chunkNNNN.md` with unique, consistently padded numbers. Keep the original source chapter number and title for the output heading.
2. Build the manifest with `manifest.create_manifest(work_dir, chunk_filenames, source_md_path)` from [manifest.py](../scripts/manifest.py). Supply filenames in source order. Pass the source document path for a single input file or an empty string for separate chapter files. The manifest stores each staged chapter's SHA-256 hash.
3. Keep `glossary.json` and `run_state.json` alongside the staged chapters and outputs. Initialize a new glossary with `{"version": 2, "terms": []}`, or load the existing glossary for this book.
4. From the skill folder, run `python scripts/run_state.py plan "<work-dir>"`. Process only chapters in the authorized range. An output marked `record` needs source review before recording it. An `unchanged` result means the saved fingerprints still match.

## Maintain the glossary

Apply the [terminology localization policy](terminology-localization.md) when classifying arts, individual forms, teachings, rituals, and cultivation concepts. Check existing approved terms and variants before proposing a new target.

Codex reads the authorized Chinese text and saves a term once its form and meaning are supported. Use a stable `id`, Chinese `source`, canonical English `target`, and `category`. Add `aliases` when the source ties them to the same identity. Record `gender` as `male`, `female`, `nonbinary`, or `unknown` from explicit evidence. Add `confidence` (`low`, `medium`, or `high`), `frequency`, `evidence_refs` with chapter and paragraph cues, and `notes` for unresolved distinctions.

Track recurring characters, places, organizations, cultivation ranks, techniques, rituals, spells, artifacts, creatures, and titles. Use stable descriptive English for terms. Use pinyin for original names mode and see [character naming](character-naming.md) for localized given names. Record the approved rendering against the original Chinese identity in the same glossary. Keep ambiguous surface forms unresolved until the Chinese supports a distinction.

After glossary changes, run `python scripts/glossary.py count-frequencies "<work-dir>"`. Before a chapter, run `python scripts/glossary.py print-terms-for-chunk "<work-dir>" chunk0001.md`, substituting its staged filename. Use the selected source matches and frequent terms in the translation. Inspect the glossary directly when a relevant term is missing from the printed selection. If context is needed, run `python scripts/chunk_context.py "<work-dir>" chunk0001.md` for adjacent staged excerpts within the authorized work directory. Use them to understand references and speakers.

## Translate and review one chapter

1. Read all of the current Chinese chapter and its glossary terms. Translate in the active Codex session in source order. Keep paragraph and dialogue boundaries and preserve the source's meaning, pacing, ambiguity, and register.
2. Start the Markdown output with `# Chapter N: English title` when the source has a title, followed by a blank line and blank-line-separated paragraphs. For a titleless chapter, use `# Chapter N`. Keep source chapter numbers. For a plain-text export, place each chapter heading in its own paragraph without the Markdown marker.
3. Compare each English paragraph with the Chinese. Check omissions, additions, speakers, viewpoint, negation, quantities, gender, pronouns, names, terminology, and setting details. Correct errors before acceptance. For named abilities, check each learning, invocation, or activation against the policy's bracket examples. Flag conflicts in meaning or hierarchy with a chapter and paragraph cue.
4. Write `output_chunkNNNN.md`. Use the project's structural checks if available. Call `manifest.validate_for_merge(work_dir)` before assembling a collection to check staged sources and translated files and obtain the outputs in manifest order.
5. After semantic review, run `python scripts/run_state.py record "<work-dir>" chunk0001` for the accepted chunk ID. Run `plan` again before continuing or resuming.

## Resume or revise

Preserve prior outputs until their replacements pass review. If the source changes, restage the authorized chapter and rebuild the manifest in source order. If a glossary rendering or alias changes, check the resume plan for chapters whose term selection or term fingerprints changed. Search the authorized source for other uses of terms that were outside a chapter's printed selection. Revisit affected chapters, validate their wording against the Chinese, and record the reviewed versions.

See the [upstream code notice](../scripts/UPSTREAM.md) for the origin and license of the local helpers.
