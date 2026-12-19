# Glossary

Every domain term, actor and component, defined once. Specs use these terms exactly as written and never define their own; `/spec` proposes new entries and adds them once a person confirms. Keep entries to one line, in alphabetical order. A component's entry links to its spec in `specs/components/`.

Types: **domain term** (a concept in the problem space), **actor** (a person, role or external system that acts), **component** (a shared part of the system, used by more than one capability).

| Term | Type | Definition | Owning spec |
| --- | --- | --- | --- |
| Caller | actor | Python code, written by a developer, that imports textkit and calls its public functions. | |
| Slug | domain term | A non-empty `str` of lowercase ASCII letters and digits in runs joined by single hyphens, with no hyphen at the start or end. | [001-slugs](001-slugs/spec.md) |
| Slug part | domain term | A run of letters and digits in a Slug, between hyphens or at either end. | [001-slugs](001-slugs/spec.md) |
| Text | domain term | The `str` value a textkit function takes as input. | |
| Title | domain term | A human-readable `str` that a Caller wants to turn into a Slug. | [001-slugs](001-slugs/spec.md) |
| Word | domain term | A maximal run of non-whitespace characters in a Text. | |
| Word count | domain term | The number of Words in a Text; 0 for an empty or all-whitespace Text. | |

<!-- Synonyms: add a row such as | Customer | — | See *Account holder*. | | -->
