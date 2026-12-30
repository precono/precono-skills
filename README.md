# precono-skills

Agent Skills for [Precono](https://www.precono.org/) — the shared diagnostics
and logging-channel contract.

## Contents

- [`skills/precono/SKILL.md`](skills/precono/SKILL.md) — teaches coding agents
  to use the `precono` CLI (including `run`, `collect --from`, `report`,
  baseline/delta scoping, classification redaction, `fix --diff/--verify` and
  `profile`), the `precono-mcp` MCP server (including workspace checks,
  budgeted context and consent-gated safe repair), the `precono-lsp` language
  server, `preconod`, SARIF import/export and CI-native outputs.

## Install

Install with your agent's skill manager (for example
`npx skills add precono/precono-skills`), or copy `skills/precono/SKILL.md`
into your agent's skills directory.

For the MCP server, install `precono-mcp` from
[precono-rs releases](https://github.com/precono/precono-rs/releases)
(`precono-mcp-<version>.mcpb` bundle or platform archives),
`cargo binstall precono`, or the MCP Registry entry
`io.github.precono/precono-mcp`, and point your MCP client at it:

```json
{
  "mcpServers": {
    "precono": {
      "command": "precono-mcp",
      "args": ["--workspace", ".", "--config", ".precono/config.json"]
    }
  }
}
```

Add `--allow-write` only when the agent should be able to apply safe fixes
after user confirmation; preview tools stay read-only. Workspace tools run
only named checks from `.precono/config.json` (argv arrays, no shell) and are
confined to the workspace root. Workflow CLI commands and MCP workspace tools
require the Rust reference runtime 0.1.5+.

## Validation

```sh
python3 scripts/check_skill.py
```

## License

MIT
