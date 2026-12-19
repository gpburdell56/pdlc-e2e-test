# Glossary

Every domain term, actor and component, defined once. Specs use these terms exactly as written and never define their own; `/spec` proposes new entries and adds them once a person confirms. Keep entries to one line, in alphabetical order. A component's entry links to its spec in `specs/components/`.

Types: **domain term** (a concept in the problem space), **actor** (a person, role or external system that acts), **component** (a shared part of the system, used by more than one capability).

| Term | Type | Definition | Owning spec |
| --- | --- | --- | --- |
| Caller | actor | Code, or the developer writing it, that calls a public textkit function. | — |
| Slug | domain term | The URL-safe form of a **Title**: lowercase ASCII letters and digits, joined by single hyphens. | [001](001-slugs/spec.md) |
| Slug word | domain term | A run of ASCII letters and digits in a **Slug**, between hyphens or the ends of the **Slug**. | [001](001-slugs/spec.md) |
| Text | domain term | The string a **Caller** passes to a textkit function. | — |
| Title | domain term | The **Text** a **Caller** wants a **Slug** for, such as a page heading. | [001](001-slugs/spec.md) |
| Word | domain term | A run of non-whitespace characters in a **Text**, separated from the next by whitespace. | — |

<!-- Synonyms: add a row such as | Customer | — | See *Account holder*. | | -->
