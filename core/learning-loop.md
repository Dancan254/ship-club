# Proof and learning loop

Ship Club can leave a repository harder to break without turning every delivery into a memory exercise. The loop is **Reproduce → Change → Prove → Prevent → Remember**. Quick fixes retain their normal focused verification; create Garden artifacts when the user asks, when a correction should become durable, or when a measured journey is worth keeping.

## Verification map

`garden init` detects plausible project commands without executing them. Detected commands are leads, not passing checks. The delivering agent must inspect them, add important user journeys, and run the real interfaces that support the requested behavior.

## Runtime proof

`garden prove` executes an explicitly supplied command in the target repository and records its actual exit code and duration. The baseline must fail: a command that passes while the defect exists does not reproduce it. For a wrong count, latency, or response, assert the correct value. The final phase reruns that same command, and the record becomes `proved` only when it exits zero. A passing command is not proof of unrelated acceptance criteria.

Keep secrets and raw session traces out of Garden records. Commands and concise observed summaries belong in the report; sensitive output does not.

## Durable prevention

Prefer the strongest practical constraint:

1. Architecture or type/schema constraint that makes the defect unrepresentable.
2. Lint, static analysis, CI, or runtime assertion that rejects the broken assumption.
3. Automated regression test that exercises the original behavior.
4. Documentation only when an executable constraint is impractical; record why.

A learning starts as `proposed`. It becomes `active` only when a person approves it by typing its ID at an interactive terminal, the referenced proof is `proved`, the artifact exists inside the repository, and its prevention check passes. Documentation-only prevention requires a reason. Agents must not silently rewrite project instructions, CI, or their own skills and call that learning.

A learning record is a reviewable claim about a correction, not a guarantee that a whole defect class is impossible. Repeated occurrences are recorded separately so rework remains visible.

## Garden Wall

`garden wall` renders local proof, failure, agent assembly, approval, and guardrail records into a static HTML file. It reads only the project's `.ship-club/garden/` state and does not start a server. Generated evidence remains subordinate to reproducible commands, CI, and human judgment.
