# Glossary

Every domain term, actor and component, defined once. Specs use these terms exactly as written and never define their own; `/spec` proposes new entries and adds them once a person confirms. Keep entries to one line, in alphabetical order. A component's entry links to its spec in `specs/components/`.

Types: **domain term** (a concept in the problem space), **actor** (a person, role or external system that acts), **component** (a shared part of the system, used by more than one capability).

| Term | Type | Definition | Owning spec |
| --- | --- | --- | --- |
| Caller | actor | A developer whose Python code calls a `textkit` function. **Assumed (headless)** | — |
| Dash | domain term | A character that Unicode lists as dash punctuation, such as a hyphen, an en dash or an em dash. **Assumed (headless)** | [003-word-count](003-word-count/spec.md) |
| File Name | domain term | The name for a document's file in a folder, without an extension such as `.pdf`, made from the document's Title. **Assumed (headless)** | [002-file-names](002-file-names/spec.md) |
| Slug | domain term | The part of a web address that names one page in a readable way, made from the page's Title. **Assumed (headless)** | [001-slugs](001-slugs/spec.md) |
| Text | domain term | The string a Caller passes to a `textkit` function. **Assumed (headless)** | — |
| Title | domain term | A Text that names a page or a document, such as an article's headline. **Assumed (headless)** | — |
| Title Joiner | component | Joins the letters and digits of a Title into one name, with a separator in place of everything else and a length limit. **Assumed (headless)** | [title-joiner](components/title-joiner.md) |
| Word | domain term | An unbroken run of characters in a Text with no whitespace in it, unless the run is made only of Dashes. **Assumed (headless)** | [003-word-count](003-word-count/spec.md) |

<!-- Synonyms: add a row such as | Customer | — | See *Account holder*. | | -->
