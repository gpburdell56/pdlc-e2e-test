# Glossary

Every domain term, actor and component, defined once. Specs use these terms exactly as written and never define their own; `/spec` proposes new entries and adds them once a person confirms. Keep entries to one line, in alphabetical order. A component's entry links to its spec in `specs/components/`.

Types: **domain term** (a concept in the problem space), **actor** (a person, role or external system that acts), **component** (a shared part of the system, used by more than one capability).

| Term | Type | Definition | Owning spec |
| --- | --- | --- | --- |
| Caller | actor | Python code, written by a developer, that imports textkit and calls its public functions. | |
| Extension | domain term | One or more groups of a `.` followed by ASCII letters and digits, such as `.pdf` or `.tar.gz`, at the end of a File name. | [002-file-names](002-file-names/spec.md) |
| File name | domain term | A non-empty `str` of ASCII letters and digits in runs joined by single underscores, with no underscore at the start or end, optionally followed by an Extension. | [002-file-names](002-file-names/spec.md) |
| Reserved device name | domain term | A name that Windows keeps for a device and that can't name a file: `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9` or `LPT1`–`LPT9`, letter case ignored. | [002-file-names](002-file-names/spec.md) |
| Slug | domain term | A non-empty `str` of lowercase ASCII letters and digits in runs joined by single hyphens, with no hyphen at the start or end. | [001-slugs](001-slugs/spec.md) |
| Slug part | domain term | A run of letters and digits in a Slug, between hyphens or at either end. | [001-slugs](001-slugs/spec.md) |
| Taken name | domain term | A `str` the Caller says is the name of a file already in the folder where the new file will go. | [002-file-names](002-file-names/spec.md) |
| Text | domain term | The `str` value a textkit function takes as input. | |
| Title | domain term | A human-readable `str` that a Caller wants to turn into a Slug or a File name. | [001-slugs](001-slugs/spec.md) |
| Title part | domain term | A run of ASCII letters and digits, letter case kept, that a Title gives once its characters are replaced by their plain ASCII form. | [Title splitting](components/title-splitting.md) |
| Title splitting | component | Shared code that splits a Title into Title parts and joins Title parts within a length limit. | [Title splitting](components/title-splitting.md) |
| Word | domain term | A maximal run of non-whitespace characters in a Text. | |
| Word count | domain term | The number of Words in a Text; 0 for an empty or all-whitespace Text. | |

<!-- Synonyms: add a row such as | Customer | — | See *Account holder*. | | -->
