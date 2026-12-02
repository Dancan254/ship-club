# Ship Club v0.3.0

**Ship Club: No Way Slop.** From specification to verified release, one increment at a time.

Ship Club is an independent community project created by a Kimi Ambassador. It is not an official Kimi or Moonshot AI product, and no official endorsement is implied.

## Highlights

- A Java 25 and Spring Boot 4.2 reference application with PostgreSQL persistence, Flyway migrations, real HTTP integration tests, Testcontainers, a non-root Docker build, and a dedicated CI job.
- A repeatable Kimi plugin path covering installation, capability discovery, managed-copy upgrades, removal, and an installed-command delivery.
- A clean-checkout [acceptance guide](https://github.com/Dancan254/ship-club/blob/v0.3.0/docs/acceptance.md) for testing the complete workflow.
- Stronger package validation for Kimi plugin identifiers and semantic versions.
- Schema identifiers now use the project's real GitHub location rather than an unverified custom domain.

## Verification

See the [sanitized v0.3 evidence](https://github.com/Dancan254/ship-club/tree/v0.3.0/conformance/runs/v0.3) for actual checks, elapsed time, token usage, review results, and limitations. A clean source copy passed all documented automated suites, and a separate reviewer covering the complete v0.3 diff returned CLEAN. The [interactive plugin acceptance](https://github.com/Dancan254/ship-club/blob/v0.3.0/conformance/runs/v0.3/plugin-acceptance.md) passed installation, discovery, a 312-second installed-command delivery with a clean review, managed-copy upgrade, and removal on Kimi Code 2.8.1. [PR #11](https://github.com/Dancan254/ship-club/pull/11) and its [initial two-job CI run](https://github.com/Dancan254/ship-club/actions/runs/46883772083) provide real remote publication evidence.

The existing Python example remains available as a small, dependency-free greenfield scenario. Java reference support does not imply a second coding-agent adapter.

## Known boundaries

- Kimi Code is the only native agent adapter.
- The Java application intentionally has no frontend, authentication, production deployment, Lombok, or OpenTelemetry.
- Java tests and the documented local application entry point require Docker.
- Local plugin installs use a managed copy; reinstall after changing the source. Removal retains the managed files and original source.
- Plugin-management commands must be accepted through the interactive Kimi TUI. On Kimi Code 2.8.1, `kimi -p` sends those commands to the model instead of executing them as controls.
- Parallel execution, hosted services, production deployment, and broad productivity claims remain out of scope.

## Installation

```text
/plugins install https://github.com/Dancan254/ship-club/releases/tag/v0.3.0
/reload
```

Review the third-party source before choosing **Trust and install**. Run `/plugins info ship-club-kimi` to inspect version `0.3.0` and diagnostics.
