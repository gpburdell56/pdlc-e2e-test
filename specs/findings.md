# Findings

- no spec (`apm.yml`): the `bootstrap` dependency is an absolute path on one person's computer, so nobody else can install it — read `dependencies.apm` in `apm.yml`, or run `apm install` on a computer without that folder
- 001-slugs: an invisible character inside a word, such as a soft hyphen or the joiner that Persian spelling uses, splits the word with a hyphen, and no decision says whether it should — `slugify("co\u00adoperate")` gives `co-operate`, and `slugify("می\u200cخواهم")` gives `می-خواهم`
