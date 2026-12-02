# Adapter conformance

Conformance scenarios prove that an adapter can execute the delivery contract with real tools. A valid evidence file alone is insufficient.

Every supported adapter must eventually demonstrate:

1. A bug fix with regression evidence.
2. A brownfield feature without unrelated changes.
3. A greenfield vertical slice with real end-to-end verification.

The initial `is-prime` case covers the walking skeleton only. It starts with failing tests and checks specification loading, bounded implementation, test execution, independent review, and evidence consistency. Passing this case does not make an adapter production-ready or prove the complete support matrix.

See the [v0.2 dogfood evidence](runs/v0.2/README.md) for real bug-fix, brownfield, and Python greenfield runs, and the [v0.3 evidence](runs/v0.3/README.md) for the Java/Spring Boot delivery and installed-plugin `is-prime` run. They include sanitized specifications, observed outcomes, measurements, and limitations. The [interactive lifecycle record](runs/v0.3/plugin-acceptance.md) covers installation, discovery, upgrade, and removal.

Run the Kimi scenario explicitly:

```bash
scripts/kimi-conformance.sh
```

The script uses the configured Kimi account and model quota. It copies the fixture into `.work/`, initializes an isolated Git project root so Kimi discovers the project reviewer, registers that reviewer in the copy, runs a real non-interactive Kimi delivery, executes the checks independently, and validates the resulting evidence.
