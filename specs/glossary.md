# Glossary

Every domain term, actor and component, defined once. Specs use these terms exactly as written and never define their own; `/spec` proposes new entries and adds them once a person confirms. Keep entries to one line, in alphabetical order. A component's entry links to its spec in `specs/components/`.

Types: **domain term** (a concept in the problem space), **actor** (a person, role or external system that acts), **component** (a shared part of the system, used by more than one capability).

| Term | Type | Definition | Owning spec |
| --- | --- | --- | --- |
| Existing file names | domain term | The names already in the folder a *File name* is made for, as the *Library user* gives them. | [002-filenames](002-filenames/spec.md) |
| File name | domain term | A name for a file made from a *Title*: ASCII letters and digits in the *Title*'s case, in runs joined by single underscores, plus an optional extension. | [002-filenames](002-filenames/spec.md) |
| Library user | actor | A Python developer who imports textkit and calls its functions. | |
| Name cleaner | component | Shared rules that split a *Text* into runs of ASCII letters and digits, keeping case, and join as many whole runs as fit in a length. | [name-cleaner](components/name-cleaner.md) |
| Slug | domain term | A URL-safe identifier made from a *Title*: lowercase ASCII letters and digits, in runs joined by single hyphens. | [001-slugs](001-slugs/spec.md) |
| Slug part | domain term | A run of lowercase ASCII letters and digits in a *Slug*, with a hyphen, the start or the end of the *Slug* on each side. | [001-slugs](001-slugs/spec.md) |
| Text | domain term | The string a textkit function takes as input. | |
| Title | domain term | A *Text* written for people, from which a *Slug* or a *File name* is made. | [001-slugs](001-slugs/spec.md) |
| Word | domain term | A maximal run of non-whitespace characters in a *Text*. | |

<!-- Synonyms: add a row such as | Customer | — | See *Account holder*. | | -->
