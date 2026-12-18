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

## Findings exercised by the native assemblies

The advisory agents did not merely agree with the implementation. They identified the weak fixed-demo oracle and payload semantics. In the final Claude assembly, one agent performed an in-memory lock-bypass mutation: the ordinary concurrent-retry test passed 10/10 without the lock, while `test_fixed_lock_blocks_second_check_and_create` failed 10/10. This supported changing the documented Garden final proof to the complete test suite containing the discriminating lock-contention regression. Agent agreement itself was not used as verification.

## Remaining host acceptance and limits

- Kimi interactive plugin installation, command discovery, upgrade, and removal remain separate TUI acceptance steps; the native Skill delegation itself passed.
- Kimi Claw custom Skill creation, sync, and invocation are recorded separately only if observed. Do not infer them from this document.
- These controlled assemblies do not establish production readiness, safe autonomous deployment, complete high-risk Strict delivery, or reliability across larger repositories.
- The idempotency example remains single-process and in-memory. It does not prove distributed idempotency, durable replay, crash recovery, authentication, or exactly-once external side effects.
