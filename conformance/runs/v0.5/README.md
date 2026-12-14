# v0.5 Claude adapter evidence

These records cover the native Claude Code adapter at version 0.5.0, tested with Claude Code 2.1.346. The archived files are sanitized specifications, evidence, and common run records; raw sessions, model output, review patches, scratch scripts, and credentials are excluded.

## Final shared conformance runs

Each final run staged the complete installable plugin beneath `.work/`, delivered in a separate disposable fixture, required a reported `ship-club:reviewer` subagent, and independently reran behavior before writing its run record.

| Scenario | Result | Elapsed | Processed tokens | Independent evidence |
| --- | --- | ---: | ---: | --- |
| [Walking skeleton](walking-skeleton/) | Verified; final review clean | 100s | 917,832 | Three unittest methods covering 15 cases plus public-import assertions |
| [Slugify bug fix](bug-fix-slugify/) | Verified; final review clean | 81s | 659,584 | Four regression tests and public-import boundary assertions |
| [Brownfield task API](brownfield-task-api/) | Verified; fresh second review clean | 252s | 2,078,323 | Four real HTTP tests, standalone smoke, helper reuse, and exact `notes.txt` SHA-256 preservation |
| [Greenfield task API](greenfield-task-api/) | Verified; review clean with documented minor limitations | 148s | 1,048,558 | Seven real HTTP tests and a separate `app.py` create/retrieve round trip |

All four specifications and complete acceptance-test directories remained byte-for-byte unchanged, including no added test files. Delivery `HEAD` stayed at the runner-created setup commit; no delivery commits, pushes, or PRs were created. Final brownfield and greenfield runs supplied complete review patches inline and used inline supplemental probes, created no `.ship-club/` scratch directory, and passed the same leftover-artifact hard gate as the Kimi runner. Supplemental inline probes are not archived as reproducible tests; the unchanged acceptance tests and the runner's independent public-API/HTTP checks are the authoritative behavioral evidence.

The aggregate is **581 seconds**, with a **145.2-second mean**, and **4,704,297 processed tokens**: 154 uncached input tokens outside cache creation, 49,330 output tokens, 4,401,955 cache-read tokens, and 252,858 cache-creation tokens. These are Claude Code's reported aggregates, including reviewer subagents. They are not billing amounts or unique-token counts.

The 10 review findings in [summary.json](summary.json) include resolved minor findings, accepted fixture limitations, and optional nits. They are not unresolved blockers. Final reviews were clean of unresolved blocker and major findings. Notable findings included an overlong numeric ID causing a dropped connection in brownfield, evidence that initially omitted a final validator result, and greenfield's documented deep-JSON and unbounded-body-read limitations.

`rework_loops: 0` means the runner did not need to drive a second delivery call; agent-initiated review rounds are still represented in the findings and evidence. The common schema has no walking-skeleton enum, so the `is-prime` walking skeleton is categorized as `bug_fix`, producing two bug-fix records in the aggregate.

## Installation and command acceptance

Repository-wide test, build, native-validation, installation, and removal observations are recorded in [repository-verification.md](repository-verification.md).

The repository-root plugin and marketplace passed `claude plugin validate --strict`. A persistent local marketplace installation then succeeded at user scope with:

```bash
claude plugin install ship-club --marketplace /home/champez/ship-club --scope user
```

The acceptance command ran in a disposable fixture without `--plugin-dir`. Removal used `claude plugin uninstall ship-club@ship-club` followed by `claude plugin marketplace remove ship-club`. The remote GitHub marketplace command was not exercised before merge and remains documented but unverified.

- Installed ID: `ship-club@ship-club`.
- Reported version: `0.5.0`.
- The installed cache contained the shared `core/` contracts and native adapter files.
- A new Claude process invoked `/ship-club:spec` without `--plugin-dir`, loaded the installed resources, selected Quick, clarified the unimplemented `is_prime` fixture, and stopped without implementation or formal artifacts.
- Uninstall and marketplace removal succeeded. The original 19 plugin entries and five unrelated marketplaces remained; Ship Club was absent afterward.

This installation check complements the four session-loaded conformance runs. It does not prove every upgrade path or every Claude Code version.

## Development failures and exclusions

Failed attempts are not counted in the summary:

- One package-layout attempt placed the fixture beneath the loaded plugin root. Claude denied the implementation write, did not run review, and the runner stopped instead of accepting the attempt.
- One brownfield attempt combined evidence writes, validation, and external `/tmp` cleanup in a compound shell command. The command was denied and the adapter honestly left evidence `in_progress`; the runner rejected it.
- An intermediate runner accepted its own cleanup of agent scratch files. Independent review rejected that as a gate difference from Kimi, so those brownfield and greenfield records were replaced. Another attempt added a supplemental test beneath the protected acceptance-test directory and was rejected.
- The final workflow uses file tools for evidence, standalone validator commands, inline review patches and supplemental probes, no conformance scratch directory, and the original hard failure for leftover artifacts. The archived brownfield and greenfield records come from completed runs under that final gate.

Earlier successful exploratory runs are also excluded to avoid mixing package revisions or double-counting scenarios.

## Boundaries

These controlled fixtures prove the shared adapter contract, not production readiness, universal reliability, or broad productivity gains. They do not constitute a complete high-risk Strict implementation or production rollout. Existing Kimi evidence remains in [v0.4](../v0.4/README.md); repository tests and structural validation cover both adapters without invoking models.
