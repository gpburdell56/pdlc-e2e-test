# 002-safe-file-names: Safe, unique file names from a Title

<!-- specs/plans/002-safe-file-names.md, on branch spec/002-safe-file-names. This plan hands the work from /spec to
     /build; the spec on the same branch says what the behaviour is. /build ticks the boxes as it goes and deletes
     this file in its last commit. -->

## Goal
**Callers** that save a document under its **Title** need a **File name** that is safe on common file systems, keeps the **Title**'s case and doesn't clash with names already in the folder. Today each **Caller** writes its own version. This change adds `safe_file_name` and moves the accent and cut rule it shares with `slugify` into one component, so the two can't drift apart.

## Context
- **Size:** full — a new capability (002 File names), new glossary entries and a new shared component, **Title folding**, that 001 Slugs also uses.
- **Capability spec:** `specs/002-file-names/spec.md` on this branch (the spec wins if it and this plan ever disagree). `specs/001-slugs/spec.md` changes to use the component: its criteria name the guarantees instead of restating them, its rule decisions move to the component, and its Implementation section uses the component. `slugify` behaves the same.
- **Component specs:** `specs/components/title-folding.md` (new)
- **Glossary:** `specs/glossary.md`; use its names in code and tests. Entries added: **Existing name**, **Extension**, **File name**, **Title folding**, **Title word**; **Title** widened to cover **File names**.
- **Stacks on:** none
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- <this file>` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria
Title folding (`specs/components/title-folding.md`):
- **G1 — Title words** (added)
- **G2 — Nothing to keep is an error** (added)
- **G3 — Join within a limit** (added)

002 File names (`specs/002-file-names/spec.md`):
- **AC1 — File name rule** (added)
- **AC2 — Extension** (added)
- **AC3 — A bad Extension is an error** (added)
- **AC4 — A taken name gets the lowest free suffix** (added)
- **AC5 — The suffix fits in the limit** (added)
- **AC6 — Nothing to keep is an error** (added)

001 Slugs (`specs/001-slugs/spec.md`):
- **AC1 — Slug rule**, **AC2 — Accents are folded**, **AC3 — Nothing to keep is an error**, **AC4 — A Slug is at most 50 characters** (changed, wording only): they now name Title folding G1, G2 and G3 instead of restating them. The behaviour of `slugify` does not change, so every test in `tests/test_slugify.py` stays as it is and must stay green after `slugify` moves onto the component.

## Decisions
- Title folding **D1–D6** (D1–D4 moved from 001 D1, D2, D3 and D5, with the same choices)
- 002 **D1–D6**
- 001 **D4 — a fixed limit of 50 characters** (changed: its cut rule is now Title folding D4); 001 D1, D2, D3 and D5 are removed; their choices are Title folding D1–D4

## Where to work
- New private module `textkit/_title_folding.py` with `title_words(title: str) -> list[str]` and `join_within(words: list[str], joiner: str, limit: int) -> str`, as the component's Implementation section says. Move the NFD and cut logic out of `textkit/slug.py` `slugify` into it. Don't export it from `textkit/__init__.py`.
- `textkit/slug.py` `slugify`: becomes `join_within([w.lower() for w in title_words(title)], "-", MAX_SLUG_LENGTH)`. Keep its docstring accurate.
- New module `textkit/file_name.py` with `safe_file_name(title: str, existing_names: Iterable[str] = (), extension: str = "") -> str` and `MAX_FILE_NAME_LENGTH = 50`, following the flow in 002's Implementation section. Type hints and a docstring, as the constitution requires.
- `textkit/__init__.py`: import `safe_file_name` and add it to `__all__`.
- `README.md` under **Public functions**: one line for `safe_file_name(title, existing_names, extension)`.
- Tests follow the style of `tests/test_slugify.py`: one `unittest.TestCase` per file, test names start with the criterion id (`test_g1_...`, `test_ac4_...`).

| AC / G | Test location | Code |
| --- | --- | --- |
| G1, G2, G3 | `tests/test_title_folding.py` | `textkit/_title_folding.py` |
| 001 AC1–AC4 | `tests/test_slugify.py` (existing, unchanged) | `textkit/slug.py` `slugify` |
| 002 AC1–AC6 | `tests/test_safe_file_name.py` | `textkit/file_name.py` `safe_file_name` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. Don't change the specs or work outside this plan's scope: if the spec looks wrong or a decision gets in the way, stop and tell the user. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
- [ ] (G1, G2) Add `tests/test_title_folding.py` for `title_words`: accents folded and case kept (`"Café Menü!"` → `["Cafe", "Menu"]`), `日`, `ß`, `ﬁ`, `²` and apostrophes are separators, digits kept, and the `ValueError` message for `""`, `"   "`, `"!?"` and `"日本"` quotes the **Title** with `repr`. Then write `textkit/_title_folding.py` `title_words`.
- [ ] (G3) Add tests for `join_within`: fits unchanged, cut after the last whole word, a word ending exactly at the limit is kept, a first word longer than the limit is cut to `limit` characters. Then write `join_within`.
- [ ] (001 AC1–AC4) Rewrite `slugify` on top of `title_words` and `join_within`, as a refactor with the suite green; `tests/test_slugify.py` passes unchanged.
- [ ] (AC1, AC6) Add `tests/test_safe_file_name.py`: `"Q3 Report"` → `"Q3_Report"`, `"Café Menü!"` → `"Cafe_Menu"`, a long **Title** is cut to at most 50 characters after a whole word, and a **Title** with nothing to keep raises the G2 `ValueError`. Then write `textkit/file_name.py` `safe_file_name`.
- [ ] (AC2, AC3) Tests for the **Extension**: with **Title** `"Q3 Report"`, `"pdf"` and `".pdf"` both give `"Q3_Report.pdf"`, case is kept (`"PDF"`), the **Extension** is not counted in the 50, and `"tar.gz"`, `"."`, `"p df"`, `"..pdf"` and `"é"` raise `ValueError` whose message shows the **Extension** with `repr`.
- [ ] (AC4) Tests for clashes: base taken → `_2`; base, `_2` and `_3` taken → `_4`; a gap (`_2` free while `_3` taken) → `_2`; clash ignoring case (`"q3_report.PDF"` blocks `"Q3_Report.pdf"`); an **Existing name** with another **Extension** or none doesn't clash; `existing_names` given as a list, a set or a generator.
- [ ] (AC5) Tests for the limit with a suffix: **Title** `"Alpha Beta Gamma Delta Epsilon Zeta Eta Theta Iota"` gives `"Alpha_Beta_Gamma_Delta_Epsilon_Zeta_Eta_Theta_Iota"` (50 characters); with that name as an **Existing name** it gives `"Alpha_Beta_Gamma_Delta_Epsilon_Zeta_Eta_Theta_2"` (the words that fit in 48, plus `_2`). As its own test, a **Title** of one 60-letter word `"A" * 60`, taken as `"A" * 50`, gives `"A" * 48 + "_2"`.
- [ ] Export `safe_file_name` from `textkit/__init__.py` (`__all__`) and add its line to `README.md`.

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion and guarantee above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] The acceptance review is done and its BLOCKERs are fixed
- [ ] Every public function is listed in `README.md` with a one-line description

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, workarounds and findings. The pull request `/spec` opened as a draft gets the record and is marked ready.

## Out of scope
- Windows reserved names (`CON`, `NUL`, `COM1`, …) and multi-part **Extensions** (`tar.gz`): non-goals in 002.
- A **Caller**-chosen length limit, for either `slugify` or `safe_file_name`.
- Any change to how `slugify` behaves.
- Exporting `title_words` or `join_within` (Title folding D6).
