# Glossary

Every domain term, actor and component, defined once. Specs use these terms exactly as written and never define their own; `/spec` proposes new entries and adds them once a person confirms. Keep entries to one line, in alphabetical order. A component's entry links to its spec in `specs/components/`.

Types: **domain term** (a concept in the problem space), **actor** (a person, role or external system that acts), **component** (a shared part of the system, used by more than one capability).

| Term | Type | Definition | Owning spec |
| --- | --- | --- | --- |
| Caller | actor | Code written by a developer that imports `textkit` and calls its public functions. *(Assumed (headless))* | — |
| Slug | domain term | A non-empty `str` of lowercase ASCII letters and digits, in groups joined by single hyphens, made from a Title for use in URLs, file names or identifiers. *(Assumed (headless))* | [001-slugs](001-slugs/spec.md) |
| Text | domain term | A Python `str` passed to a `textkit` function as input; may be empty. *(Assumed (headless))* | — |
| Title | domain term | A Text that a Caller wants to turn into a Slug, typically a heading, such as one a person typed or one taken from content metadata. *(Assumed (headless))* | [001-slugs](001-slugs/spec.md) |
| Word | domain term | A maximal run of non-whitespace characters in a Text, as split by `str.split()`. *(Assumed (headless))* | — |
