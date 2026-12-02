# v0.3 launch readiness

This checklist records launch decisions and evidence. A checked documentation item does not override a failed or unrun technical gate.

## Naming and ownership

Checked on 2026-12-01:

- An exact-name web search for “Ship Club” with software-delivery and developer-tool terms found no obvious competing software-delivery framework.
- A [GitHub repository search](https://github.com/search?q=ship-club&type=repositories) found unrelated small projects and this repository, but no established delivery framework with the same name.
- No registered-trademark clearance or legal opinion is claimed. Reassess before a commercial launch or paid brand campaign.
- Control of `shipclub.dev` was not established. JSON Schema `$id` values therefore use this repository's GitHub URLs and do not require or imply ownership of that domain.
- `ship-club-kimi` is the Kimi plugin identifier. `com.shipclub.taskapi` is local example source, not a claim to a published Maven group or a domain registration.
- “No Way Slop” is used as a descriptive tagline without movie artwork, logos, character names, or implied affiliation.
- Public messaging must retain the independent-community and no-official-endorsement statement.

## Gates

| Gate | Evidence required | Status |
| --- | --- | --- |
| Portable contracts | Root unit tests and validator | Passed locally with 20 tests |
| Existing Python example | Six tests and standalone real HTTP smoke check | Passed during the Java dogfood run |
| Java reference | Maven tests/package, real HTTP exercise, Docker build, clean independent review | Passed locally: 15 tests, live HTTP, digest-pinned image, clean final review |
| Interactive plugin | Install, discovery, installed-command delivery, upgrade, and removal | [Passed on Kimi Code 2.8.1](../conformance/runs/v0.3/plugin-acceptance.md); clean review, verified delivery, zero commits, unrelated plugins unchanged |
| Clean README path | Fresh source copy and documented commands | Passed from a [fresh GitHub clone](https://github.com/Dancan254/ship-club/tree/7cd9708495965c02391d3ccc580f18e5f53b1edf): 20 contract tests, validator, six Python tests plus smoke, 15 Java tests, and Maven packaging |
| Full-project independent review | Separate Kimi reviewer covering the complete v0.3 diff | CLEAN; raw session excluded |
| Remote CI and PR | Real pull request, passed checks, review evidence, and sanitized links | [PR #11](https://github.com/Dancan254/ship-club/pull/11) merged with two-job CI; [initial run](https://github.com/Dancan254/ship-club/actions/runs/46883772083) and final-commit workflow passed |
| Release | Versioned notes, tag, GitHub release, and final acceptance | [v0.3.0](https://github.com/Dancan254/ship-club/releases/tag/v0.3.0) tagged and published with the final notes and sanitized evidence |

## Post-launch boundaries

Do not represent the Java reference as a second agent adapter. Do not claim production readiness, universal reliability, autonomous deployment, parallel execution, or broad productivity gains from a small set of controlled examples.
