# precono-skills

Agent Skills for [Precono](https://www.precono.org/) — the shared diagnostics
and logging-channel contract.

## Contents

- [`skills/precono/SKILL.md`](skills/precono/SKILL.md) — teaches coding agents
  to use the `precono` CLI, the `precono-mcp` MCP server, the `precono-lsp`
  language server, SARIF import/export and CI-native outputs.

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
      "command": "precono-mcp"
    }
  }
}
```

## Validation

```sh
python3 scripts/check_skill.py
```

## License

MIT
