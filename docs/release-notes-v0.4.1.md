# Ship Club v0.4.1

This patch release corrects the Kimi installation acceptance instructions discovered while testing the published v0.4.0 release URL. The delivery workflow and conformance contracts are unchanged.

## Fix

- Follow the actual highlighted **Trust and install** option instead of always moving down twice. The observed Kimi Code 2.10.0 release-URL dialog has two options, so one down press selects Trust; dialogs with a separate Cancel option can require two.
- If the first Enter only selects the slash-command autocomplete entry, press Enter again to execute it.
- Update the plugin manifest, release links, and clean-checkout guide to v0.4.1.

The v0.4.0 release-URL installation was exercised successfully after observing the correct selection: `ship-club-kimi` 0.4.0 was enabled with state `ok` at commit `5703a2c1d5ea06646e83e272a16a9ad97a20c349`. All three commands and four skills appeared in the catalogs. Removal restored the original five unrelated plugins.

## Verification

The v0.4 evidence remains available in [conformance/runs/v0.4](https://github.com/Dancan254/ship-club/tree/v0.4.1/conformance/runs/v0.4). The release includes the proportional lanes, shared conformance suite, run-linked CI artifacts, Java and Python references, diagrams, and acceptance guide introduced in v0.4.0.

Use the corrected [acceptance guide](https://github.com/Dancan254/ship-club/blob/v0.4.1/docs/acceptance.md) for end-to-end testing.

## Installation

From Kimi Code:

```text
/plugins install https://github.com/Dancan254/ship-club/releases/tag/v0.4.1
/reload
```

Review the third-party source, highlight **Trust and install**, and press Enter. Run `/plugins info ship-club-kimi` to confirm version `0.4.1` and state `ok`.

Ship Club is an independent community project created by a Kimi Ambassador. It is not an official Kimi or Moonshot AI product, and no official endorsement is implied.
