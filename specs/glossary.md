# Glossary

Every domain term, actor and component, defined once. Specs use these terms exactly as written and never define their own; `/spec` proposes new entries and adds them once a person confirms. Keep entries to one line, in alphabetical order. A component's entry links to its spec in `specs/components/`.

Types: **domain term** (a concept in the problem space), **actor** (a person, role or external system that acts), **component** (a shared part of the system, used by more than one capability).

| Term | Type | Definition | Owning spec |
| --- | --- | --- | --- |
| ASCII part | domain term | A run of ASCII letters and digits, with case kept, in a Text once each character is replaced by its Plain ASCII form; every other character ends the run. | [Name builder](components/name-builder.md) |
| Caller | actor | Python code, written by a developer, that imports textkit and calls its public functions. | |
| Existing names | domain term | The names, as `str` values, that a Caller says are already taken in the folder a File name is for. | [002-file-names](002-file-names/spec.md) |
| Extension | domain term | The end of a File name that says the file's type: empty, or one or more groups of a `.` followed by ASCII letters and digits (`.pdf`, `.tar.gz`). | [002-file-names](002-file-names/spec.md) |
| File name | domain term | A `str` safe on common file systems: ASCII parts joined by single underscores, an optional `_N` suffix, then an Extension. | [002-file-names](002-file-names/spec.md) |
| Name builder | component | Shared rules that split a Text into its ASCII parts and join them within a length limit. | [Name builder](components/name-builder.md) |
| Plain ASCII form | domain term | The ASCII characters a character becomes under Unicode compatibility decomposition once accent marks are removed (`é` → `e`, `ﬁ` → `fi`, `²` → `2`); a character that gives no ASCII has none. | [Name builder](components/name-builder.md) |
| Slug | domain term | A non-empty `str` of lowercase ASCII letters and digits in runs joined by single hyphens, with no hyphen at the start or end. | [001-slugs](001-slugs/spec.md) |
| Slug part | domain term | A run of letters and digits in a Slug, between hyphens or at either end. | [001-slugs](001-slugs/spec.md) |
| Text | domain term | The `str` value a textkit function takes as input. | |
| Title | domain term | A human-readable `str` that a Caller wants to turn into a Slug or a File name. | [001-slugs](001-slugs/spec.md) |
| Word | domain term | A maximal run of non-whitespace characters in a Text. | |
| Word count | domain term | The number of Words in a Text; 0 for an empty or all-whitespace Text. | |

<!-- Synonyms: add a row such as | Customer | — | See *Account holder*. | | -->
