# Glossary

Every domain term, actor and component, defined once. Specs use these terms exactly as written and never define their own; `/spec` proposes new entries and adds them once a person confirms. Keep entries to one line, in alphabetical order. A component's entry links to its spec in `specs/components/`.

Types: **domain term** (a concept in the problem space), **actor** (a person, role or external system that acts), **component** (a shared part of the system, used by more than one capability).

| Term | Type | Definition | Owning spec |
| --- | --- | --- | --- |
| Caller | actor | A program, or the developer writing it, that calls a `textkit` function. | — |
| Existing name | domain term | The name of a file already in the folder where a **Caller** will make a file, as the **Caller** passes it to `textkit`. | [002-file-names](002-file-names/spec.md) |
| File name | domain term | The form of a **Title** for use as the name of a file: its letters and digits, with the marks written on them, in the **Title**'s own letter case, with one underscore between each group of them, cut to at most 50 characters, then `_2`, `_3`… if needed to differ from every **Existing name**, then the extension the **Caller** gives. | [002-file-names](002-file-names/spec.md) |
| Slug | domain term | The form of a **Title** for use in a URL: its letters and digits, with the marks written on them, in lower case where the script has cases, with one hyphen between each group of them, cut to at most 50 characters. | [001-slugs](001-slugs/spec.md) |
| Text | domain term | The string a **Caller** passes to a `textkit` function. | — |
| Title | domain term | A **Text** that a **Caller** wants turned into a **Slug** or a **File name**, such as the heading of a page, post or document. | [001-slugs](001-slugs/spec.md) |
| Title groups | component | The shared rule that splits a **Text** into its groups of letters and digits, each with its marks, and joins them with a separator, cut to at most 50 characters. | [title-groups](components/title-groups.md) |
| Word | domain term | A run of one or more characters in a **Text** that contains no whitespace, bounded by whitespace or the ends of the **Text**. | — |
