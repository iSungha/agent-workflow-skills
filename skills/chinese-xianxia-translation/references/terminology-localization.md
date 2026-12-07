# Terminology localization

Use this policy during translation and source-to-English chapter review, whether character names are localized or kept in pinyin. A terminology review returns findings and source cues. Naming-only work stays limited to personal names.

## Choose the English term from the scene

Treat surface matching as candidate discovery only. Resolve ambiguous terms using the sentence, narrative referent, grammar and glossary evidence before replacing them. Retain the source when the sense remains uncertain. Check articles, number and hierarchy so a target containing a number does not repeat a source quantity; for example, avoid “72 kinds of 72 Ultimate Arts.” Preserve the original quantity and meaning.

Identify what the source describes, who can use it, and how it relates to other teachings. Prefer clear English for martial and Taoist arts, skills, supernatural abilities, rituals, and cultivation concepts. Keep an established English name when it reads clearly. Preserve imagery, allusions, lineage, ranks, prerequisites, and limits. Retain meaningful concepts such as Dao, Dharma, Karma, and Samsara. A reference to Taoist practice alone does not establish a spell or an activation.

| Word | Use when the source describes |
| --- | --- |
| Art | A whole discipline or coherent supernatural practice. Preserve distinctions such as supreme, divine, secret, or forbidden when the source makes them. Reserve *martial arts* for the collective discipline. |
| Technique | A particular application of an art, such as a specific way of directing force. |
| Skill | A learned proficiency, or a skill category the setting explicitly recognizes. Ordinary proficiency can be expressed in lowercase prose. |
| Form | A move, posture, or sequence within an art. Keep its number and parent art when given. |
| Method | A repeatable process of training, meditation, or cultivation. |
| Scripture | Canonical or profound teachings. Preserve their religious status and the imagery of the title. |
| Manual | A text that instructs someone in an art. Reading or owning the book does not establish mastery. |
| Ritual | A prescribed rite or ceremony. Preserve the participants, order, conditions, and significance given in the scene. |
| Ability | A capacity or power, including an innate gift. Describe its acquisition or activation only when supported. |

These words describe function. Append one to a name only when it carries meaning. *Golden Bell Shield* can stand alone. For a new mapping, *Lightness Art* can render *qinggong* (轻功) when it denotes the movement discipline. *Energy Center* can render *dantian* (丹田) when it denotes a locus of cultivation. Keep the book's established spelling, including *Centre* where approved. Preserve distinctions among multiple centers, channels, points, and any core formed through cultivation.

## Bracket the occurrence

Place one pair of square brackets around the exact approved name when the scene shows someone **learning, invoking, or activating a named ability**. Apply this to a named art, technique, form, or ritual when it functions as the ability in that event. Keep articles, verbs, possessives, and sentence punctuation outside unless they belong to the name. Mentions, comparisons, generic actions, ordinary ceremonies, passive descriptions, titles of books, and cultivation concepts take ordinary typography. A named form can be invoked without invoking every name in its lineage.

| Fictional scene | English rendering |
| --- | --- |
| The student acquires the named protective art. | She learned [Golden Bell Shield]. |
| The student invokes it. | She raised [Golden Bell Shield]. |
| A teacher mentions the same art while handing her a book. | “Tomorrow we discuss Golden Bell Shield.” He gave her the Golden Bell Manual. |
| A named form is used and its parent art is identified. | He used [Returning Swallow], the third form of the Reed Sword Art. |
| The source describes movement and the circulation of qi. | She crossed the stream using lightness arts, then guided qi to her Energy Center. |
| A Taoist officiant presides over an ordinary rite. | The priest began the purification ritual. |

## Glossary and review

1. Load the novel's glossary and any existing approved terminology profile before choosing a rendering. Reuse the approved wording, spelling, and scope. In a v2 glossary, store new canonical names as plain text in `target`. Apply brackets in prose so the same target works for activation and discussion. Reuse the current schema and chapter term selector.
2. Record source-attested variants as `aliases` only when the scenes establish the same referent. Use `category` for its role, `evidence_refs` for chapter and paragraph cues, and `notes` for parent art, form number, or competing senses. Keep existing profile entries and their review status intact. The chapter term table shows selected surfaces and targets. Consult the underlying record for evidence and usage notes.
3. Compare proposed targets and variants with the whole glossary. Check one source with competing renderings, distinct arts given the same or confusingly similar English names, and a manual or form mistaken for its parent art. For example, the romanization *dao fa* can mask 刀法 (saber arts) or 道法 (Taoist arts). Resolve it from the characters and the scene. A shared epithet or similar effect alone does not establish an alias.
4. If evidence is insufficient, preserve the current rendering. Report the competing readings, chapter cue, and what evidence would resolve them. Use existing confidence and notes fields when glossary edits are in scope. In review-only work, report the finding without editing. An approved mapping requires explicit authorization to revise.
5. Before accepting a chapter, compare each relevant occurrence with the source for sense, rank, mechanics, and bracket use. Search earlier authorized chapters for inconsistent usage. The glossary loader detects duplicate source and alias surfaces. English-name collisions, semantic equivalence, and bracket placement need contextual review. After an authorized mapping change, follow the existing [resume workflow](workflow.md) for affected chapters.
