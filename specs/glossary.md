# Glossary

Every domain term, actor and component, defined once. Specs use these terms exactly as written and never define their own; `/spec` proposes new entries and adds them once a person confirms. Keep entries to one line, in alphabetical order. A component's entry links to its spec in `specs/components/`.

Types: **domain term** (a concept in the problem space), **actor** (a person, role or external system that acts), **component** (a shared part of the system, used by more than one capability).

| Term | Type | Definition | Owning spec |
| --- | --- | --- | --- |
| Developer | actor | A Python programmer who imports `textkit` and calls its functions. *(Assumed (headless))* | |
| Text | domain term | A Python `str` passed to a `textkit` function as input; may be empty. *(Assumed (headless))* | |
| Word | domain term | A maximal run of non-whitespace characters in a *Text*, as split by `str.split()`. *(Assumed (headless))* | |
| Word count | domain term | The number of *Words* in a *Text*; 0 for an empty or all-whitespace *Text*. *(Assumed (headless))* | |
