---
name: assemble
description: Assemble all available native subagents for a coordinator-mediated advisory round with recorded handoffs
whenToUse: When the user says agents assemble, asks to assemble the agent team, or requests perspectives from all available agents
---

Coordinate this agent assembly:

$ARGUMENTS

Read `${KIMI_SKILL_DIR}/../../../../core/assembly.md` and follow it exactly. This request explicitly authorizes native delegation, but not Git mutations, publishing, deployment, or other high-impact actions.

1. Use the actual `Agent` tool's available `subagent_type` catalog as the roster. With no names supplied, include every delegatable built-in and custom agent exposed in this session, de-duplicated. If the user names agents, use exactly those available names and record unavailable names as `not_run`. Do not treat Skills as agents or scan private configuration.
2. Run `"${KIMI_SKILL_DIR}/../../../../garden" init "<project>"` if no verification map exists. Create `.ship-club/garden/assemblies/<assembly-id>.json` with every roster member `pending`, using the assembly schema. Use file tools rather than shell heredocs.
3. Give every agent the same task and relevant readable artifact paths. Ask for its specialized perspective, concrete claims, and limitations. The advisory round must not edit files, run state-changing commands, or dispatch more agents. Custom profiles retain their configured tool permissions.
4. Dispatch independent agents in parallel with separate native `Agent` calls so each receives its correct `subagent_type`. Do not replace heterogeneous dispatch with a single-profile swarm. Record real agent IDs in each handoff's `agent_id` field when available so clarification can resume the same agent.
5. Record each returned handoff as `completed` with its actual summary, artifacts, claims, and limitations. Record failures or unavailable agents as `failed` or `not_run`; never invent agreement. Set the assembly `ready` only after every roster entry settles and at least one completed handoff exists; otherwise use `blocked`.
6. Validate with `python3 "${KIMI_SKILL_DIR}/../../../../scripts/validate.py" --garden "<project>/.ship-club/garden"` when the state is complete. Garden schema validation requires `jsonschema`; if it is unavailable, report validation `not_run` rather than claiming valid state.

Synthesize agreements, disagreements, unique findings, claims awaiting executable evidence, and the smallest recommended plan. Majority opinion is not verification. If the user requested only the assembly, stop after the synthesis. Otherwise continue through the normal Ship Club lane with the minimum relevant agents, one coherent writer, independent review where required, and all human gates. Quick work never assembles automatically.

Open the round with "Agents, assemble." When every handoff has settled and the assembly is `ready`, finish with "I finally rest, and watch the sunset." That line ends the round; it does not mean the work is verified. Skip it when the assembly is `blocked`.
