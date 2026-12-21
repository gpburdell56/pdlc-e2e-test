# Glossary

Every domain term, actor and component, defined once. Specs use these terms exactly as written and never define their own; `/spec` proposes new entries and adds them once a person confirms. Keep entries to one line, in alphabetical order. A component's entry links to its spec in `specs/components/`.

Types: **domain term** (a concept in the problem space), **actor** (a person, role or external system that acts), **component** (a shared part of the system, used by more than one capability).

| Term | Type | Definition | Owning spec |
| --- | --- | --- | --- |
| Caller | actor | A program, or the developer writing it, that calls a `textkit` function. | — |
| Slug | domain term | The form of a **Title** for use in a URL: its letters and digits, with the marks written on them, in lower case where the script has cases, with one hyphen between each group of them, cut to at most 50 characters. | [001-slugs](001-slugs/spec.md) |
| Text | domain term | The string a **Caller** passes to a `textkit` function. | — |
| Title | domain term | A **Text** that a **Caller** wants turned into a **Slug**, such as the heading of a page or post. | [001-slugs](001-slugs/spec.md) |
| Word | domain term | A run of one or more characters in a **Text** that contains no whitespace, bounded by whitespace or the ends of the **Text**. | — |
