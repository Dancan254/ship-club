<p align="center">
  <img src="docs/art/hero.png" alt="Ship Club: No Way Slop. Five robot crew members stand on a rooftop in front of a comic-book sunburst." width="100%">
</p>

<p align="center">
  <strong>A software factory for coding agents.</strong><br>
  Give it an issue. Get back a branch with proof. You decide what ships.
</p>

<p align="center">
  <a href="https://github.com/Dancan254/ship-club/actions/workflows/ci.yml"><img src="https://github.com/Dancan254/ship-club/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT license"></a>
</p>

Coding agents are quick to say "done". Ship Club doesn't take their word for it. The agent writes the code, but the factory runs the checks, a second agent reviews the diff, and the evidence is written by neither of them.

## How it works

<p align="center">
  <img src="docs/art/the-line.png" alt="Five comic panels. The brief: an issue becomes a spec you can read. Agents, assemble: a coding agent builds in its own worktree. No way slop: the factory runs the checks. The trial: a second agent looks for what's wrong. You ship it: a branch or pull request, and you decide what merges. Failed checks and reviews go back to the build." width="100%">
</p>

```bash
ship-club brief --issue 42              # draft a spec from a GitHub issue
ship-club run specs/my-feature.json     # build, check, review, commit to a branch
ship-club audit specs/my-feature.json   # rerun the proof on any checkout
```

From a real run, trimmed:

```text
[build]  "Agents, assemble."
    attempt 1 of 3, $4.00 left
[verify]  "No way slop."
    2 check(s) run by the factory, not the agent
[review]  "I'm going to need you to defend that diff."
    separate claude process with read-only tools

  main: "I finally rest, and watch the sunset."
    Branch: ship-club/stock-reservations
    87s, $0.85, 0 rework loop(s). You decide what ships.
```

## Why you can trust "verified"

| An agent might... | So the factory... |
| --- | --- |
| Say the tests pass | Runs them itself and records the exit codes |
| Pick a check that proves nothing | Needs at least one check that fails before the change and passes after |
| Edit the tests or the spec | Blocks changes to the spec and to the paths you protect |
| Review its own work | Starts a separate reviewer that can only read files |
| Hand-write the evidence | Ties evidence to the exact content, so `audit` can rerun it and catch a fake |
| Keep trying forever | Stops at your rework and budget limits, then hands it to you |

## Get started

You need Git, Python 3 with `jsonschema`, and [Claude Code](https://code.claude.com/docs/en/cli-reference) signed in. `--issue` and `--pr` also need the GitHub CLI.

```bash
git clone https://github.com/Dancan254/ship-club.git
python3 -m pip install jsonschema
export PATH="$PWD:$PATH"
```

Then, inside your own repository:

1. **Write the brief.** Use an issue number or plain words.

   ```bash
   ship-club brief "Add a restock method to Inventory. Reject non-positive quantities."
   ```

2. **Read the spec.** It lists the exact commands the factory will run on your machine. Edit anything you don't like.

3. **Run the line.**

   ```bash
   ship-club run specs/inventory-restock.json --budget-usd 5
   ```

   The work lands on `ship-club/inventory-restock`. Add `--pr` to push it and open a pull request. Ship Club never merges.

> [!WARNING]
> The building agent can run shell commands with your permissions. A worktree keeps its changes apart from yours, but it is not a sandbox. Use repositories and issues you trust.

### Prefer to stay in your agent?

Install the plugin and the same gates apply to work you do interactively.

| | Claude Code | Kimi Code |
| --- | --- | --- |
| Install | `/plugin install ship-club --marketplace Dancan254/ship-club` | `/plugins install /path/to/ship-club` |
| Write a spec | `/ship-club:spec` | `/ship-club-kimi:spec` |
| Build it | `/ship-club:ship` | `/ship-club-kimi:ship` |
| Final gate | `/ship-club:endgame` | `/ship-club-kimi:endgame` |

Setup details: [Claude Code](adapters/claude/README.md) · [Kimi Code](adapters/kimi/README.md)

## Pick your lane

| Lane | Use it for | What it takes |
| --- | --- | --- |
| **Quick** | Small fixes you can undo | Focused checks. Reports **Tested**, with no paperwork. Plugin only |
| **Standard** | New behavior | Spec, factory-run checks, separate review. Reports **Verified** |
| **Strict** | Money, security, data, production | Everything above, plus a plan, rollout, rollback, and your approval |

*With great power comes human approval.* Strict work won't start until you type the spec's name at a terminal with `ship-club approve`. If the spec changes afterwards, the approval no longer counts.

## Bonus scenes

- **[Agents, assemble](docs/garden.md#agents-assemble):** ask every agent your host offers for an opinion before you build.
- **[Garden](docs/garden.md):** turn a bug you fixed into a guardrail that stays fixed.
- **[Idempotency demo](examples/idempotency-api/README.md):** watch two concurrent retries charge twice, then once.
- **[Spring Boot reference](examples/task-api-java/README.md):** Java 25, PostgreSQL, and Testcontainers.

Prefer fewer quotes? Set `SHIP_CLUB_PLAIN=1`.

## Where it stands

Version 0.7.0 is in development. It works end to end on small projects, and it hasn't been proven on production codebases.

We gave the same task to plain Claude Code and to the factory, then scored both with 13 hidden tests:

| | Hidden tests passed | Time | Cost |
| --- | ---: | ---: | ---: |
| Plain Claude Code | 13 of 13 | 47s | $0.45 |
| Ship Club | 13 of 13 | 88s | $0.85 |

That's one run each. On this task the factory cost more and didn't catch anything extra; what it added was proof you can rerun. Whether it prevents real defects needs harder tasks and more runs. [Try the benchmark yourself](conformance/benchmark/README.md).

- `ship-club run` builds with Claude Code only. Kimi Code can review, and has its own plugin.
- `audit` reruns the checks, not the review.
- Approval needs an interactive terminal. That stops an agent from approving by accident, not a determined one from faking a terminal.

## Go deeper

[How the factory works](docs/factory.md) · [Choosing a lane](docs/proportional-delivery.md) · [CI proof](docs/verification.md) · [Conformance runs](conformance/README.md) · [Contributor guide](AGENTS.md)

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m unittest discover -s tests -v
python3 scripts/validate.py
```

<p align="center">
  <img src="docs/art/sunset.png" alt="A robot sits on a porch step and watches the sun go down. Caption: I finally rest, and watch the sunset." width="100%">
</p>

<p align="center"><sub>
MIT licensed. An independent community project by a Kimi Ambassador, not an official Kimi, Moonshot AI, or Anthropic product.<br>
The movie nods are affectionate parody with original artwork. Ship Club is not affiliated with or endorsed by Marvel, Disney, or any studio.
</sub></p>
