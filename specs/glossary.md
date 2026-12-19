# Glossary

Every domain term, actor and component, defined once. Specs use these terms exactly as written and never define their own; `/spec` proposes new entries and adds them once a person confirms. Keep entries to one line, in alphabetical order. A component's entry links to its spec in `specs/components/`.

Types: **domain term** (a concept in the problem space), **actor** (a person, role or external system that acts), **component** (a shared part of the system, used by more than one capability).

| Term | Type | Definition | Owning spec |
| --- | --- | --- | --- |
| Caller | actor | Code written by a developer that imports `textkit` and calls its public functions. *(Assumed (headless))* | — |
| Existing names | domain term | The file names already in the folder a Caller will write to, as the Caller passes them to `textkit`; may be empty. *(Assumed (headless))* | [002-file-names](002-file-names/spec.md) |
| File name | domain term | A non-empty `str` of ASCII letters, case kept, and digits, in Groups joined by single underscores, made from a Title and optionally followed by an extension such as `.md`. *(Assumed (headless))* | [002-file-names](002-file-names/spec.md) |
| Group | domain term | One run of ASCII letters and digits in a Title, case kept, after accented letters are folded and apostrophes dropped, as the Title groups component finds it. *(Assumed (headless))* | [title-groups](components/title-groups.md) |
| Slug | domain term | A non-empty `str` of lowercase ASCII letters and digits, in Groups joined by single hyphens, made from a Title for use in URLs or identifiers. *(Assumed (headless))* | [001-slugs](001-slugs/spec.md) |
| Text | domain term | A Python `str` passed to a `textkit` function as input; may be empty. *(Assumed (headless))* | — |
| Title | domain term | A Text that a Caller wants to turn into a Slug or a File name, typically a heading, such as one a person typed or one taken from content metadata. *(Assumed (headless))* | [001-slugs](001-slugs/spec.md) |
| Title groups | component | The shared part that splits a Title into its Groups and shortens Groups, joined by a separator, to a maximum length. *(Assumed (headless))* | [title-groups](components/title-groups.md) |
| Word | domain term | A maximal run of non-whitespace characters in a Text, as split by `str.split()`. *(Assumed (headless))* | — |
