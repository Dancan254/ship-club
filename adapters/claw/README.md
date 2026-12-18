# Ship Club Garden for Kimi Claw

`ship-club-garden/SKILL.md` is a portable custom Skill for Kimi Claw. It teaches the reproduce, change, prove, prevent, and remember workflow. It does **not** claim that Kimi Claw supports Kimi Code plugins, `/ship-club-kimi:*` commands, or arbitrary native custom subagents.

The official Kimi help center says custom Skills added in Kimi Agent mode can sync to supported Kimi Claw surfaces:

1. Open Kimi Agent mode on the web and add a custom Skill using the contents of `ship-club-garden/SKILL.md`.
2. Open the Kimi-hosted Claw web or mobile interface's **Skills** panel and sync the Skill. If versions differ, choose **Needs update**.
3. Invoke it from that supported Claw input box with `/ship-club-garden`, the Skills menu, or a natural-language proof request.

The official documentation says Skill entry points are unavailable in **third-party OpenClaw, local Claw, and desktop Claw**. These instructions and the current support claim do not cover those variants. Record the exact Claw surface and version during acceptance.

To use the executable proof records and Garden Wall, make a Ship Club checkout available to Claw and ask it to use the repository's `garden` CLI. Without that checkout, the Skill still enforces honest baseline/final reporting but must not claim that JSON records or a dashboard were created.

For a safe first exercise, ask Claw to inspect `examples/idempotency-api/README.md` and follow its baseline, final proof, proposal, and wall commands. Human approval is still required before activating a learning, modifying CI or project instructions, deploying, or publishing.

Official references:

- [Use Skills in Agent Mode](https://www.kimi.com/en/help/plugins-and-skills/use-skills-in-agent)
- [Use Skills in Kimi Claw](https://www.kimi.com/en/help/plugins-and-skills/use-skills-in-claw)

The packaged Skill's actual Kimi Claw sync and invocation remain host-acceptance steps; repository tests validate its structure and portable instructions, not a remote Claw run.
