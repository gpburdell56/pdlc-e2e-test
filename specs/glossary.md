# Glossary

Every domain term, actor and component, defined once. Specs use these terms exactly as written and never define their own; `/spec` proposes new entries and adds them once a person confirms. Keep entries to one line, in alphabetical order. A component's entry links to its spec in `specs/components/`.

Types: **domain term** (a concept in the problem space), **actor** (a person, role or external system that acts), **component** (a shared part of the system, used by more than one capability).

| Term | Type | Definition | Owning spec |
| --- | --- | --- | --- |
| Library user | actor | A Python developer who imports textkit and calls its functions. | |
| Text | domain term | The string a textkit function takes as input. | |
| Word | domain term | A maximal run of non-whitespace characters in a *Text*. | |

<!-- Synonyms: add a row such as | Customer | — | See *Account holder*. | | -->
