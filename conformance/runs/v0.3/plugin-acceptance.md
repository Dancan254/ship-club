# Kimi plugin acceptance — v0.3.0

Tested on 2026-12-02 with Kimi Code 2.8.1 and `kimi-code/k3.1-pro`. The manifest and lifecycle were checked against the [official plugin documentation](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/plugins.html).

Ship Club was absent from the initial installation. Five unrelated plugins were present before the test and remained present, with their original enabled states, after removal. No global configuration or skill kit was edited.

## Observed outcomes

| Gate | Commands or action | Observed result |
| --- | --- | --- |
| Install | `/plugins install /home/champez/ship-club`, select **Trust and install**, `/reload` | Installed `ship-club-kimi` 0.3.0 from the local path; enabled, state `ok`, no diagnostics. Kimi 2.8.1 initially selects **Exit**, so **Trust and install** is two rows down. |
| Command discovery | Type `/ship-club-kimi:` | `/ship-club-kimi:ship` and `/ship-club-kimi:endgame` appeared in the command catalog. |
| Skill discovery | Type `/skill:ship-club-kimi:` | `ship-club-kimi:ship-feature`, `ship-club-kimi:incremental-commit`, and `ship-club-kimi:endgame` appeared in the skill catalog. |
| Reviewer discovery | Run the installed ship command | Kimi delegated the complete fixture diff to the plugin-provided `reviewer` agent. No project-level reviewer copy or manual registration was used. |
| Installed-command delivery | `/ship-club-kimi:ship /home/champez/ship-club/.work/manual/is-prime/specs/is-prime.json` | Completed in 312 seconds with verified evidence and a clean independent review. |
| Managed-copy isolation | Edit the source acceptance guide before reinstalling | The managed copy remained unchanged until the local install command was repeated. |
| Upgrade | Repeat `/plugins install /home/champez/ship-club`, trust, `/reload`, `/plugins info ship-club-kimi` | Kimi reported `Updated Ship Club for Kimi Code 0.3.0`; the managed copy contained the source changes and the plugin remained healthy. |
| Removal | `/plugins remove ship-club-kimi`, select **Remove plugin**, `/reload`, `/plugins list` | Removed only Ship Club's installation record. The original five plugins remained, and Ship Club commands and skills were absent in a new session. Original source and managed files remained on disk. |

The delivery observed the expected failing baseline: three unittest methods produced 15 errors because `is_prime` raised `NotImplementedError`. It then changed `src/number_utils.py`, passed all three test methods and the documented import-path assertions, obtained a clean review, and passed Endgame. Independent reruns also passed. The specification and acceptance tests matched the source fixture byte-for-byte, and the disposable Git repository contained zero commits.

See [the sanitized specification and evidence](plugin-is-prime/) for the installed-command run. Its token usage is unavailable; no token total is inferred from the TUI display.

## Boundaries

- Acceptance used a pseudo-terminal to operate the real interactive TUI and approve routine fixture test commands. It was not a clean OS account or a fresh Kimi installation, but Ship Club itself was not previously installed.
- Raw terminal output, model sessions, credentials, and review traces are intentionally excluded.
- This proves the local-path lifecycle and one installed-command fixture on Kimi Code 2.8.1. It does not prove production readiness, other Kimi versions, or another coding-agent adapter.
