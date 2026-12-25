<p align="center">
  <img src="docs/art/hero.png" alt="Ship Club. No way slop. Four dockyard robots load checked crates onto a ship while a person in a captain's cap waves from the deck. A pink blob holding a sign that says DONE! tries to sneak aboard, and the reviewer robot has spotted it." width="100%">
</p>

<h3 align="center">Give a coding agent an issue. Get back a branch with proof. You decide what ships.</h3>

<p align="center">
  <a href="https://github.com/Dancan254/ship-club/actions/workflows/ci.yml"><img src="https://github.com/Dancan254/ship-club/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-315F46.svg" alt="MIT license"></a>
</p>

<p align="center">
  <a href="#get-started">Get started</a> ·
  <a href="#why-you-can-trust-verified">Why trust it</a> ·
  <a href="#does-it-help">Does it help?</a> ·
  <a href="docs/factory.md">How it works inside</a>
</p>

Coding agents are quick to say "done". Ship Club doesn't take their word for it. One agent writes the code, the factory runs the checks, and a second agent reviews the diff. Neither agent gets to write the evidence.

## How it works

<picture>
  <source media="(max-width: 600px)" srcset="docs/art/the-line-phone.png">
  <img src="docs/art/the-line.png" alt="Five steps. 1, Brief: an issue becomes a spec you can read and edit. 2, Build: an agent works on its own copy of your repo. 3, Check: the factory runs the checks and keeps score. 4, Review: a second agent hunts for what is wrong. 5, You decide: you get a branch with proof, and nothing merges. If checks or review fail, the work goes back to Build." width="100%">
</picture>

```bash
ship-club brief --issue 42              # draft a spec from a GitHub issue
ship-club run specs/my-feature.json     # build, check, review, commit to a branch
ship-club audit specs/my-feature.json   # rerun the proof on any checkout
```

## Get started

You need Git, Python 3 with `jsonschema`, and [Claude Code](https://code.claude.com/docs/en/cli-reference) signed in. `--issue` and `--pr` also need the GitHub CLI.

```bash
git clone https://github.com/Dancan254/ship-club.git
python3 -m pip install jsonschema
export PATH="$PWD/ship-club:$PATH"
ship-club --version
```

Then, inside your own repository:

**1. Write the brief.** Use an issue number or plain words.

```bash
ship-club brief "Add a restock method to Inventory. Reject non-positive quantities."
```

**2. Read the spec.** This is your most important step. An agent drafted the checks, and the proof is only as good as they are. The spec also lists the exact commands the factory will run on your machine, so edit anything you don't like.

**3. Run it.** Use the path that `brief` printed.

```bash
ship-club run specs/inventory-restock.json --budget-usd 5
```

The work lands on its own branch, such as `ship-club/inventory-restock`. Add `--pr` to push it and open a pull request. Ship Club never merges.

> [!WARNING]
> The building agent can run shell commands with your permissions. A worktree keeps its changes apart from yours, but it is not a sandbox. Use repositories and issues you trust.

<details>
<summary><b>See the output of a real run</b></summary>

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

Trimmed. Prefer it without the movie quotes? Set `SHIP_CLUB_PLAIN=1`.

</details>

## Why you can trust "verified"

<p align="center">
  <img src="docs/art/caught.png" alt="A nervous pink blob says: Done! All tests pass. Trust me. The reviewer robot shines a light on it while the checking robot holds up a receipt that reads exit 1." width="100%">
</p>

| An agent might... | So the factory... |
| --- | --- |
| Say the tests pass | Runs them itself and records the exit codes |
| Pick a check that proves nothing | Needs at least one check that fails before the change and passes after |
| Edit the tests or the spec | Blocks changes to the spec and to the paths you protect |
| Review its own work | Starts a separate reviewer that can only read files |
| Hand-write the evidence | Ties evidence to the exact content, so `audit` can rerun it and catch a fake |
| Keep trying forever | Stops at your rework and budget limits, then hands it to you |

## Pick your lane

<p align="center">
  <img src="docs/art/lanes.png" alt="Three boats. Quick is a rowboat, for small fixes you can undo, and reports Tested. Standard is a tugboat, for new behavior, and reports Verified. Strict is a cargo ship with a padlock, for money, security and production, and reports Verified after you approve." width="100%">
</p>

| Lane | Use it for | What it takes |
| --- | --- | --- |
| **Quick** | Small fixes you can undo | Focused checks and no paperwork. Plugin only |
| **Standard** | New behavior | A spec, factory-run checks and a separate review |
| **Strict** | Money, security, data, production | Everything in Standard, plus a plan, rollout, rollback and your approval |

Strict work won't start until you type the spec's name at a terminal with `ship-club approve`. If the spec changes afterwards, the approval no longer counts. [More on choosing a lane](docs/proportional-delivery.md)

## Prefer to stay in your agent?

Install the plugin and the same gates apply to work you do interactively.

| | Claude Code | Kimi Code |
| --- | --- | --- |
| Install | `/plugin install ship-club --marketplace Dancan254/ship-club` | `/plugins install /path/to/ship-club` |
| Write a spec | `/ship-club:spec` | `/ship-club-kimi:spec` |
| Build it | `/ship-club:ship` | `/ship-club-kimi:ship` |
| Final gate | `/ship-club:endgame` | `/ship-club-kimi:endgame` |

Setup details: [Claude Code](adapters/claude/README.md) · [Kimi Code](adapters/kimi/README.md)

## Does it help?

It's too early to say. We gave the same task to plain Claude Code and to the factory, then scored both with 13 hidden tests:

| | Hidden tests passed | Time | Cost |
| --- | ---: | ---: | ---: |
| Plain Claude Code | 13 of 13 | 47s | $0.45 |
| Ship Club | 13 of 13 | 88s | $0.85 |

That's one run each, and the factory's numbers leave out writing the spec. It cost more here and caught nothing extra. What it added was proof you can rerun. Whether it prevents real defects needs harder tasks and more runs. [Try the benchmark yourself](conformance/benchmark/README.md).

**Know the limits**

- Version 0.7.0 is in development. It works end to end on small projects and hasn't been proven on production codebases.
- `ship-club run` builds with Claude Code only. Kimi Code can review, and has its own plugin.
- `audit` reruns the checks, not the review.
- Approval needs an interactive terminal. That stops an agent from approving by accident, not a determined one from faking a terminal.

## More to explore

- **[Garden](docs/garden.md):** turn a bug you fixed into a guardrail that stays fixed.
- **[Agents, assemble](docs/garden.md#agents-assemble):** ask every agent your host offers for an opinion before you build.
- **[Idempotency demo](examples/idempotency-api/README.md):** watch two concurrent retries charge twice, then once.
- **[Spring Boot reference](examples/task-api-java/README.md):** Java 25, PostgreSQL and Testcontainers.
- **Under the hood:** [the factory](docs/factory.md) · [CI proof](docs/verification.md) · [conformance runs](conformance/README.md)

## Contribute

Start with the [contributor guide](AGENTS.md), then run the tests from the repository root:

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m unittest discover -s tests -v
python3 scripts/validate.py
```

<p align="center">
  <img src="docs/art/shipped.png" alt="The crew waves from the dock as the ship sails into the sunset. The pink blob is sealed in a jar. Caption: Shipped, with proof." width="100%">
</p>

<p align="center"><sub>
MIT licensed. An independent community project by a Kimi Ambassador, not an official Kimi, Moonshot AI, or Anthropic product.<br>
The movie quotes in the terminal are affectionate parody. The artwork is original. Not affiliated with or endorsed by Marvel, Disney, or any studio.
</sub></p>
