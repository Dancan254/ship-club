# v0.6 implementation acceptance results

These are sanitized observations from the v0.6 delivery, not a production-readiness claim. Raw prompts, session traces, and local log files remain in ignored `.work/` directories.

## Reviewed implementation

- Initial feature commit: `0a397b7`.
- Hardened candidate used by the final native assemblies: `26acfca87c33fa111b174a92c6b5e72ad548522e`.
- Three independent read-only reviewers inspected the CLI/contracts, native adapters, and example/documentation. Their blocker and major findings were fixed and re-reviewed. Final re-review verdicts were clean for all three scopes.
- Repository verification after hardening: **65 root tests**, repository contract validation, both runner syntax checks, and `git diff --check` passed. The idempotency example separately passed **five tests** and both real HTTP demo modes.

## Native Kimi Code assembly

- Host: Kimi Code **2.10.1**.
- Loading path: native `assemble` Skill through `--skills-dir`, with the plugin reviewer registered in the disposable fixture. This proves the native delegation workflow, not interactive plugin installation or slash-command discovery.
- Final record: `kimi-native-assembly-final`.
- Roster: `plan`, `coder`, `explore`, and `reviewer`, each with a real recorded agent ID.
- Outcome: all four handoffs `completed`; assembly `ready`; Garden schema validation passed with two assemblies in the fixture, including the earlier run.
- Source integrity: `app.py`, `demo.py`, and `tests/test_idempotency.py` hashes matched the reviewed example after the advisory run.
- Token usage: unavailable from the captured host output. No usage is invented.

## Native Claude Code assembly

- Host: Claude Code **2.1.352**.
- Loading path: `/ship-club:assemble` through `--plugin-dir` with unrelated user setting sources disabled in the disposable fixture.
- The first run dispatched seven agents but noninteractive `acceptEdits` denied the assembly-file write. It was **not** counted as a passing assembly and no record was fabricated afterward.
- Final record: `claude-native-assembly-final` using the host's documented `auto` permission mode in the isolated fixture.
- Roster: `claude`, `Explore`, `general-purpose`, `Plan`, `ship-club:reviewer`, `statusline-setup`, and `web-fetch`.
- Outcome: all seven handoffs `completed`; assembly `ready`; Garden schema validation passed. Claude reported seven completed subagents and no failures.
- Source integrity: `app.py`, `demo.py`, and `tests/test_idempotency.py` hashes matched the reviewed example after the advisory run.
- Host-reported final-run cost: approximately **USD 1.94**, including all seven agents and repeated checks. This is host telemetry, not an independent billing statement.

## Installed Claude Garden command

- `claude plugin install ship-club --marketplace /home/champez/ship-club --scope user` installed version **0.6.0** from the local checkout.
- `/ship-club:garden wall` completed in a separate disposable fixture.
- The installed command generated `.ship-club/garden/wall.html` and ran Garden schema validation successfully.
- The response explicitly distinguished detected commands from executed checks and reported zero proofs, learnings, and assemblies.

## Installed interactive Kimi plugin lifecycle

- Installing the **v0.6.0 release** in the interactive host exposed the Ship Club skills and native `reviewer` agent. The installed Garden `wall` workflow generated its Wall in a disposable fixture, and the managed-copy validator passed with `verification_maps=1, proofs=0, learnings=0, assemblies=0`.
- The first unquoted v0.6.0 Skill invocation forwarded only `wall` and dropped the fixture path. Quoting the complete argument string preserved it. The cause was traced to all six Kimi skills using single named captures instead of the documented complete `$ARGUMENTS` value.
- The local **0.6.1 candidate** corrected all six skills and added a regression test for complete argument preservation. Its **66 root tests**, repository contract validation, and `git diff --check` passed before this acceptance write-up.
- Upgrading from the local source produced managed plugin version **0.6.1**, reported as enabled with state `ok`. The same unquoted Skill invocation then preserved `wall` and the complete fixture path. The managed Wall and validation passed again with the same record counts.
- Native slash-command discovery was exercised separately. Unquoted command forwarding still supplied only `wall`; quoting the complete argument string supplied both `wall` and the fixture path. Only the quoted multiword TUI command form is accepted as passing evidence.
- The host confirmed plugin removal and withdrew the `reviewer` profile. Reinstalling from the local source and reloading restored all six Ship Club skills and the reviewer. `/plugins info` confirmed the `local-path` source, managed plugin root, and original source; the restored managed manifest was **0.6.1**. Installation, upgrade, Garden Wall generation, removal, and restoration therefore passed interactively.

## Findings exercised by the native assemblies

The advisory agents did not merely agree with the implementation. They identified the weak fixed-demo oracle and payload semantics. In the final Claude assembly, one agent performed an in-memory lock-bypass mutation: the ordinary concurrent-retry test passed 10/10 without the lock, while `test_fixed_lock_blocks_second_check_and_create` failed 10/10. This supported changing the documented Garden final proof to the complete test suite containing the discriminating lock-contention regression. Agent agreement itself was not used as verification.

## Kimi-hosted Claw Skill

- Kimi Agent's skill creator produced an exact copy of the supplied `SKILL.md`, and **Add to my skills** succeeded. That did not make the Skill appear in Claw's installed list after refresh, so automatic Agent-to-Claw sync is not claimed.
- Claw's own **Create with Kimi** route installed `ship-club-garden` under its host's OpenClaw skills directory and reported it ready.
- The distributable-package validator rejected the nonstandard `whenToUse` key. The repository Skill was corrected to standard `name` and `description` frontmatter, with a regression test preventing that key from returning. OpenClaw's loader had accepted the initial file; packaging and loader behavior are distinguished rather than conflated.
- The installed Claw copy was then updated to the same standard frontmatter. Claw verified that the body remained unchanged, OpenClaw still reported the Skill ready, its packaging validator returned `Skill is valid!`, and no Garden records were created.
- `/ship-club-garden` returned a response explicitly confirming that the Skill had loaded.
- A full named request then produced an in-chat verification map. It stated that no repository was available, no commands ran, no files changed, no proof records were created, and no Garden Wall was generated. This is the expected honest no-CLI behavior.

## Remaining host acceptance and limits

- Automatic Agent-to-Claw sync was not observed and remains unproven; host-local Claw installation and invocation passed.
- Quote the complete argument string for multiword Kimi TUI slash commands. That form passed; the tested unquoted command form dropped the path and is not claimed as passing. The 0.6.1 native Skill invocation itself accepted the unquoted complete string.
- The 0.6.1 argument-forwarding fix and its interactive acceptance are local and unreleased at the time of this record.
- These controlled assemblies and plugin lifecycle checks do not establish production readiness, safe autonomous deployment, complete high-risk Strict delivery, or reliability across larger repositories.
- The idempotency example remains single-process and in-memory. It does not prove distributed idempotency, durable replay, crash recovery, authentication, or exactly-once external side effects.
