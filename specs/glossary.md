# Glossary

Every domain term, actor and component, defined once. Specs use these terms exactly as written and never define their own; `/spec` proposes new entries and adds them once a person confirms. Keep entries to one line, in alphabetical order. A component's entry links to its spec in `specs/components/`.

Types: **domain term** (a concept in the problem space), **actor** (a person, role or external system that acts), **component** (a shared part of the system, used by more than one capability).

| Term | Type | Definition | Owning spec |
| --- | --- | --- | --- |
| Caller | actor | A developer, or their program, that calls a `textkit` function. **Assumed (headless)** | |
| Slug | domain term | A readable text made from a Title, for use as one part of a URL's path. **Assumed (headless)** | [001-slugs](001-slugs/spec.md) |
| Title | domain term | The text a Caller gives to be turned into a Slug, such as the name of an article. **Assumed (headless)** | [001-slugs](001-slugs/spec.md) |
| Word | domain term | A run of characters with no whitespace in it, set apart by whitespace or the ends of the text. **Assumed (headless)** | |

<!-- Synonyms: add a row such as | Customer | — | See *Account holder*. | | -->
