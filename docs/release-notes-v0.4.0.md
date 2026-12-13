# Ship Club v0.4.0

**Ship Club: No Way Slop.** Proportional delivery with evidence before completion claims.

Ship Club is an independent community project created by a Kimi Ambassador. It is not an official Kimi or Moonshot AI product, and no official endorsement is implied.

## Highlights

- **Quick, Standard, and Strict lanes** match process to uncertainty, reversibility, and blast radius. Quick reports **Tested** without creating formal artifacts; Standard and Strict retain independent review, structured evidence, and Endgame.
- Natural-language `/ship-club-kimi:ship` requests and `/ship-club-kimi:spec` specification intake with an implementation stop for requester review.
- Lane escalation when security, migrations, production impact, expanding scope, or unclear verification makes the original lane insufficient.
- Run-linked CI verification JSON for contracts and Java, uploaded on passing and failing runs, with GitHub artifact attestations on eligible successful runs.
- Shared deterministic walking-skeleton, bug-fix, brownfield, and greenfield conformance fixtures. The runner independently protects acceptance contracts, checks real behavior, rejects delivery commits, preserves an unrelated brownfield edit, and emits the common run-record format.
- Editable Excalidraw diagrams, an honest cost table, comparisons with Spec Kit, BMAD, and Superpowers, and a clean-checkout acceptance guide.
- The Java 25, Spring Boot 4.2, PostgreSQL, Flyway, and Testcontainers reference remains included alongside the dependency-free Python example.

## Verification

The [v0.4 evidence pack](https://github.com/Dancan254/ship-club/tree/v0.4.0/conformance/runs/v0.4) records actual Quick, specification-intake, Standard, escalation, and shared-scenario outcomes with limitations. Token totals are marked unavailable where Kimi print mode did not expose them; they are not estimated.

[PR #12](https://github.com/Dancan254/ship-club/pull/12) and [run 49021037643](https://github.com/Dancan254/ship-club/actions/runs/49021037643) passed both CI jobs and both artifact-attestation steps. [Unmerged draft PR #13](https://github.com/Dancan254/ship-club/pull/13), [run 49098717051](https://github.com/Dancan254/ship-club/actions/runs/49098717051), demonstrated failure-artifact upload without weakening the real checks: the failed contracts report remained unsigned, while the independent Java report passed.

Local release verification included the root contract suite, repository validation, Python unit and standalone HTTP smoke checks, and Java tests, packaging, and live PostgreSQL-backed HTTP requests. The [acceptance guide](https://github.com/Dancan254/ship-club/blob/v0.4.0/docs/acceptance.md) is the human installation and end-to-end test path.

## Known boundaries

- Kimi Code is the only native coding-agent adapter. Other agents can inspect the portable core, but native support is not claimed.
- Strict requires actual human plan approval and a separate release decision. A complete high-risk production implementation and rollout have not been conformance-tested.
- Controlled fixtures do not establish production readiness, universal reliability, escaped-defect rates, or broad productivity gains.
- Parallel delivery remains deferred because measured sequential runs do not justify its coordination cost.
- The Java example intentionally has no frontend, authentication, production deployment, Lombok, or OpenTelemetry. Its tests and local application entry point require Docker.
- Local plugin installs use a managed copy; reinstall after changing the source. Removal retains managed files and the original source.

## Installation

From Kimi Code:

```text
/plugins install https://github.com/Dancan254/ship-club/releases/tag/v0.4.0
/reload
```

Review the third-party source before choosing **Trust and install**. Run `/plugins info ship-club-kimi` to inspect version `0.4.0` and diagnostics, then follow the [acceptance guide](https://github.com/Dancan254/ship-club/blob/v0.4.0/docs/acceptance.md).
