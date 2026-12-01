---
name: incremental-commit
description: Create an authorized atomic Git commit only after verifying a coherent Ship Club delivery slice
type: prompt
whenToUse: When the user explicitly asks Ship Club to commit a verified implementation slice
arguments:
  - summary
---

Create an atomic commit for the current verified slice. The requested summary is: `$summary`.

1. Confirm that the user explicitly authorized a Git commit. If not, do not commit; provide a proposed message only.
2. Read applicable `AGENTS.md` files and inspect `git status`, the unstaged diff, the staged diff, and recent commit-message style.
3. Confirm that the slice's relevant checks passed on the current content. Do not commit known-broken or unverified work.
4. Include only files belonging to this coherent behavior, including relevant tests and documentation. Preserve unrelated staged and unstaged user changes. Stage explicit paths rather than using blanket staging.
5. Reject secrets, generated output, local configuration, session traces, and unrelated cleanup.
6. Use a concise message matching repository convention and describing the actual behavior. Do not claim verification that did not occur.
7. Create the commit, read back its real SHA and summary, and report them. Do not amend, rebase, reset, push, or create a PR unless separately authorized.

A skill invocation alone is not a reason to commit. One slice may use several skills, and a skill may be used without producing a commit.
