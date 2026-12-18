# Ship Club Garden for Kimi Claw

`ship-club-garden/SKILL.md` is a portable custom Skill for supported Kimi-hosted Claw surfaces. It teaches the reproduce, change, prove, prevent, and remember workflow. It does **not** claim that Kimi Claw supports Kimi Code plugins, `/ship-club-kimi:*` commands, or arbitrary native custom subagents.

The Skill uses standard packaging frontmatter with `name` and `description`. Its actual OpenClaw installation and invocation were exercised during v0.6 acceptance.

## Install through Kimi-hosted Claw

The verified host-local route is:

1. Open the Claw composer and choose **+ → Skills → Manage skills**.
2. Choose **Customize → Create with Kimi** and review the credit-use confirmation.
3. Provide the contents of `ship-club-garden/SKILL.md` and ask Kimi to install that Skill for the current Claw without adding dependencies.
4. Confirm that Claw reports `ship-club-garden` ready in its OpenClaw skills catalog.
5. Invoke `/ship-club-garden` or ask for it by name with a concrete software-proof task.

During acceptance, Claw installed the Skill under its host's OpenClaw skills directory. `/ship-club-garden` loaded the workflow, and a named follow-up request produced a verification map. Because that request explicitly had no Ship Club checkout or Garden CLI, the response correctly stated that no commands ran and no proof records or Garden Wall were created.

## Agent-to-Claw sync status

The official help center says custom Skills added in Kimi Agent mode can sync to Claw. In the observed acceptance environment, adding the Skill to Kimi Agent's **My Skills** did **not** make it appear in Claw's installed list, even after refresh. Use the host-local route above for the verified behavior; do not treat Agent sync as proven by this repository.

If your supported Claw shows a synced Skill or **Needs update** prompt, you can use the official sync flow instead. Record the actual host surface and result rather than assuming synchronization.

To use executable proof records and the Garden Wall, make a Ship Club checkout available to Claw and ask it to use the repository's `garden` CLI. Without that checkout, the Skill still enforces honest baseline/final reporting but must not claim that JSON records or a dashboard were created.

For a safe first exercise, ask Claw to inspect `examples/idempotency-api/README.md` and follow its baseline, final proof, proposal, and wall commands. Human approval is still required before activating a learning, modifying CI or project instructions, deploying, or publishing.

Official references:

- [Use Skills in Agent Mode](https://www.kimi.com/en/help/plugins-and-skills/use-skills-in-agent)
- [Use Skills in Kimi Claw](https://www.kimi.com/en/help/plugins-and-skills/use-skills-in-claw)

The official documentation says Skill entry points are unavailable in **third-party OpenClaw, local Claw, and desktop Claw**. These instructions and the current support claim cover only the Kimi-hosted web/mobile surface actually exercised, not those variants.
