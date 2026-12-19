# Glossary

Every domain term, actor and component, defined once. Specs use these terms exactly as written and never define their own; `/spec` proposes new entries and adds them once a person confirms. Keep entries to one line, in alphabetical order. A component's entry links to its spec in `specs/components/`.

Types: **domain term** (a concept in the problem space), **actor** (a person, role or external system that acts), **component** (a shared part of the system, used by more than one capability).

| Term | Type | Definition | Owning spec |
| --- | --- | --- | --- |
| Caller | actor | A program, or the developer writing it, that calls a textkit function. | — |
| Run | domain term | A longest unbroken sequence of letters and digits in a Title or Slug; single hyphens separate the Runs of a Slug. | [001-slugs](001-slugs/spec.md) |
| Slug | domain term | A lowercase form of a Title, at most 50 characters long, made of the Title's leading Runs joined by single hyphens, for use in URLs. | [001-slugs](001-slugs/spec.md) |
| Text | domain term | The string a Caller passes to a textkit function. | — |
| Title | domain term | The Text a Caller wants to turn into a Slug. | [001-slugs](001-slugs/spec.md) |
| Word | domain term | A longest sequence of non-whitespace characters in a Text, separated from other Words by whitespace. | — |

<!-- Synonyms: add a row such as | Customer | — | See *Account holder*. | | -->
