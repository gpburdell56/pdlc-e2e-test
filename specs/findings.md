# Findings

- no spec (`apm.yml`): the `bootstrap` dependency is an absolute path on one person's computer, so nobody else can install it — read `dependencies.apm` in `apm.yml`, or run `apm install` on a computer without that folder
- component title-joiner: an invisible character inside a word, such as a soft hyphen or the joiner that Persian spelling uses, splits the word with a hyphen, and no decision says whether it should — `slugify("co\u00adoperate")` gives `co-operate`, and `slugify("می\u200cخواهم")` gives `می-خواهم`
- 001-slugs: steps 1 and 2 of the user journey both say that the Caller gets back a Slug, so one call reads as if it gave two — read the User journey in `specs/001-slugs/spec.md`
- 001-slugs: the last line of AC3, on two Titles that differ only in how the same accented letter is stored, repeats G3 of the Title Joiner, and a capability spec must not restate a component's behaviour — compare the last line of AC3 in `specs/001-slugs/spec.md` with the last line of G3 in `specs/components/title-joiner.md`
- 002-file-names: the error for a Title with no letters or digits doesn't say how many characters the Title has, so a Caller can't tell an empty Title from a long one made only of symbols, as the error for a Slug lets them do — `file_name("", Path("."))` and `file_name("?" * 80, Path("."))` give the same message
- component title-joiner: every combining mark after a letter or digit is kept, also the marks that make a digit a keycap emoji, and no decision says which marks count — `slugify("Top 5\ufe0f\u20e3 tips")` gives `top-5\ufe0f\u20e3-tips`
- no spec (`word_count` in `textkit/__init__.py`): a dash that stands on its own counts as a word, and the glossary's definition of Word allows it — `word_count("red - green")` gives 3, not 2
