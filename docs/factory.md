# How the factory works

The rule behind everything here: **the agent never writes its own evidence.**

## Commands

| Command | What it does |
| --- | --- |
| `ship-club brief` | A read-only agent drafts a specification from an issue or a request, or asks questions if a decision is missing |
| `ship-club approve` | Shows the plan, commands, rollout, and rollback, then records a person's approval |
| `ship-club run` | Builds, checks, and reviews in a separate worktree, then commits to `ship-club/<id>` |
| `ship-club endgame` | Applies the same gates to work already in your checkout, without committing |
| `ship-club audit` | Confirms the checkout matches the evidence and reruns the baseline and final checks |

Each exits 0 on success and 1 when blocked. `brief` exits 2 when it needs answers.

## What the specification adds

A 1.1 specification has a `lane` and executable `checks`:

```json
{
  "lane": "standard",
  "setup": "npm ci",
  "protected_paths": ["tests/acceptance"],
  "checks": [
    {"id": "new-behavior", "command": "npm test -- restock", "criteria": ["AC-1"], "baseline": "fail"},
    {"id": "regression", "command": "npm test", "criteria": ["AC-2"], "baseline": "pass"}
  ]
}
```

- Checks run from the repository root and must cover every acceptance criterion.
- At least one check must fail before the change. Without it, nothing shows the change did anything.
- `setup` runs once in each fresh baseline or delivery checkout before its checks. `audit` also runs it in the checkout being reproduced.
- `protected_paths` must be identical before and after the work.
- High risk requires the Strict lane, which requires `plan`, risk `areas`, `rollout`, and `rollback`.

## What happens during a run

1. Create a worktree at `.ship-club/worktrees/<id>` from `HEAD`. Your uncommitted changes stay out of it.
2. Run setup and every check in a separate disposable baseline checkout, then compare the results with the declared baseline. Stop if they differ.
3. Run setup again in the untouched delivery worktree. Ask the agent to build there. It is told not to commit, and the run is blocked if `HEAD` moves or the specification changes.
4. Run the checks. Failures go back to the agent with their output. The final tree must stay unchanged while checks and review run.
5. Start a reviewer in a new process with read-only tools. A blocker or major finding goes back to the agent, even if the reviewer called the work clean.
6. Write the evidence and commit it with the work. The committed evidence must be byte-for-byte identical to the validated record. With `--pr`, push and open a pull request.

Strict approval must be recorded from a checkout with no implementation changes and belongs to that starting commit. Both `run` and `endgame` reject a different base. This prevents implementing first and approving afterwards; `endgame` can then verify edits made after approval without approving them retroactively.

`--max-rework` (default 2) and `--budget-usd` (default 5) limit the loop. The budget is passed to each Claude call and can be exceeded slightly by the call in progress. The Kimi reviewer doesn't report its cost, so it isn't counted.

A blocked run keeps its worktree so you can look at it. The next run prints the commands to clear it.

## What the evidence proves

Evidence records the base commit, the specification's hash, every check before and after, the reviewer's findings, the rework count, and `tree_sha`: the Git tree of the delivered content, leaving out the evidence file itself. A tree is used instead of a commit because a file cannot contain the hash of the commit that includes it.

Someone can still type a convincing file by hand. `validate.py` only checks that it is consistent. `ship-club audit` reruns the checks, so a claim that isn't true fails there. It also blocks if those checks change the delivered content or evidence. Run it on the delivered branch; after a squash merge onto newer work the content has changed and the audit will say so.

Limits worth knowing:

- Checks are only as good as the commands in the specification.
- A check for a test file that doesn't exist yet fails at baseline for that reason alone. Prefer at least one check that calls the behavior directly.
- Files ignored by Git can affect local checks but aren't part of the delivery. Auditing a clean clone catches that.
- The audit doesn't repeat the review.

## The voice

| Moment | Line |
| --- | --- |
| Brief | "Your mission, should you choose to accept it." |
| Build | "Agents, assemble." |
| Checks | "No way slop." |
| Review | "I'm going to need you to defend that diff." |
| Rework | "I can do this all day." |
| Blocked | "This build doesn't feel so good." |
| Approval | "With great power comes human approval." |
| Audit | "Trust, but rerun." |
| Verified | "I finally rest, and watch the sunset." |

Quotes belong in moments people see. Statuses, schemas, field names, and error causes stay literal, so nobody has to know a film to understand a failure. Artwork is original: no studio logos, characters, or likenesses. `SHIP_CLUB_PLAIN=1` turns the quotes off.
