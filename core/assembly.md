# Agent assembly

`Agents, assemble` requests a coordinator-mediated advisory round. It is explicit user authorization to delegate to the subagents exposed by the current host; it is not authorization for Git mutations, publishing, deployment, or unlimited autonomous work.

## Roster and dispatch

Use the host's actual delegation catalog as the roster. Do not scan private configuration, invent agents, or claim that a Skill is an agent. With no names supplied, address every delegatable agent exposed by the host, including built-ins and the Ship Club reviewer, de-duplicated by name. With names supplied, use exactly the requested available agents and report unavailable names as `not_run`.

The initial round is advisory: give every agent the same task, relevant specification or artifact paths, and a focused request for its perspective. Ask agents not to edit, run state-changing commands, or dispatch more agents. Their configured tool permissions still apply; Ship Club cannot turn a mutating custom profile into a read-only one. Do not place secrets or unrelated repository content in prompts.

Use native parallel calls when the assignments are independent. A swarm API that accepts only one profile per call is not a substitute for heterogeneous agent dispatch. Remain the coordinator: subagents return to the caller rather than communicating directly with the user.

## Handoffs and decisions

Record each observed outcome in `.ship-club/garden/assemblies/<assembly-id>.json` using `core/schemas/assembly.schema.json`. A `completed` handoff needs the agent's actual summary; failed, unavailable, or incomplete agents stay `failed` or `not_run`. Never convert a missing handoff into agreement.

Return a concise synthesis containing:

- roster and observed completion status;
- agreements, disagreements, and unique findings;
- claims that still require executable evidence;
- the smallest recommended plan and its verification gates.

Consensus does not establish correctness. Resume a specific agent for clarification when useful, then send the resulting work back through independent checks. After the advisory round, implement through the normal Ship Club lane with the minimum relevant agents rather than letting every agent write concurrently. Quick tasks do not assemble agents automatically.
