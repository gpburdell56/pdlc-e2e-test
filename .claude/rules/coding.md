# Coding rules

## The spec leads
- `specs/NNN-slug/spec.md` is authoritative for the behaviour of its capability. Specs outrank tests, and tests outrank code (see the order of authority in `.claude/rules/pdlc.md`).
- If code diverges from the spec, or you need behaviour the spec doesn't describe: revise the spec first, then write a failing test for the revised criterion, then change the code. Never change behaviour in code alone.

## Test first
- Every behaviour change starts with a failing test that fails for the expected reason, not on an import: for a function or command that doesn't exist yet, add a stub first that returns a wrong value. Then the smallest change that makes it pass, then refactor with the suite green.
- A new test that passes at once, because the behaviour is already there, needs no new code, but see it fail once too: make one small edit to the code that removes the behaviour, run the test, edit the code back at once and run the suite again. If the test didn't fail, change the test. Write no script and no record of it, and never commit the broken code.
- Name or tag each new test with the capability's number and the criterion id it proves, such as `test_001_ac3_rejects_empty_title`, or the component and guarantee id (`test_title_normaliser_g1_…`), also when the tests around it have none. The link checker finds them by this. Without a spec there is no id to give.
- Never weaken or delete a test to make it pass.

## Keep it simple
- Start with the simplest working implementation. Make it more general only when a criterion or test requires it.
- Don't add features, options, abstractions or error handling for scenarios that can't happen. Trust internal callers and the type system; don't re-check what the code already guarantees.

## Validate at the boundaries
- Treat all external input as untrusted: user input, files, environment, network requests and responses, external APIs, data from other services.
- Validate and normalise it once, at the boundary where it enters the system. Code inside the boundary works with already-validated values.

## Secrets and privileges
- Never commit secrets (keys, tokens, passwords, connection strings). Read them from environment variables or a secret manager, and keep example values obviously fake.
- Apply least privilege to every credential, token, service account and tool the code uses: the narrowest scopes, permissions and access that the task needs.
