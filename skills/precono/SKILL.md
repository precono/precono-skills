---
name: precono
description: Use Precono to validate, migrate, normalize, fix and report schema-grounded diagnostics and logging-channel messages across the precono CLI, precono-mcp MCP server, precono-lsp language server, preconod collector, baselines, redaction and CI-native outputs.
license: MIT
compatibility: Requires a precono CLI, precono-mcp or precono-lsp (Rust, Ruby, Python, TypeScript or Go runtimes); workflow commands (run, report, profile, repair, baseline/redaction, verified fix and MCP workspace tools) require the Rust reference runtime 0.1.6+, init/doctor require 0.1.7+, and shell completions require 0.1.8+.
metadata:
  author: Precono
  version: "0.1.5"
  website: "https://www.precono.org/"
---

# Precono

Precono is the shared data model for harmonized **diagnostics** and
**logging channels** in multi-library toolchains (schema 0.3.0). A diagnostic
is structured JSON with a namespaced `code`, `severity`, `message`, `source`,
optional `location`, `fix`, `related`, `classification`, `metadata` and
`unmapped` fields. A `LogEvent` is telemetry on a declared dot-namespaced
`channel`. Every runtime validates against the same published JSON Schema and
passes the same conformance vectors.

Use this skill whenever a task involves Precono documents, machine-readable
diagnostics for tools or agents, converting SARIF or GitHub annotations,
scoping CI noise against a baseline, repairing safe fixes with verification,
or wiring Precono into a CI, editor or agent workflow.

## Install

- **Rust (recommended, includes all binaries)** — on macOS and Linux run
  `curl -fsSL https://github.com/precono/precono-rs/releases/latest/download/install.sh | sh`
  (verifies `SHA256SUMS` and installs into `~/.local/bin`), or use
  `cargo binstall precono` / `cargo install precono`; all install `precono`,
  `preconod`, `precono-lsp` and `precono-mcp`. Prebuilt archives for Linux,
  macOS and Windows are attached to
  [precono-rs releases](https://github.com/precono/precono-rs/releases), with
  `SHA256SUMS`, a CycloneDX `sbom.json` and build-provenance attestations.
  The workflow commands below are in Rust `precono` 0.1.6+; `precono init`
  and `precono doctor` are in 0.1.7+, and `precono completions` is in 0.1.8+.
  Homebrew (`brew install precono/tap/precono`) and Scoop
  (`scoop bucket add precono https://github.com/precono/scoop-bucket` then
  `scoop install precono`) packages are also available.
- **Ruby** — `gem install precono` (Ruby ≥ 3.2)
- **Python** — `pip install precono` (stdlib-only, Python ≥ 3.9)
- **TypeScript** — `npm install precono` (Node ≥ 22; also exposes
  `precono/browser`)
- **Go** — `go get github.com/precono/precono-go` or
  `go install github.com/precono/precono-go/cmd/precono@latest`

## Choose the interface

| Need | Use |
|---|---|
| Validate / migrate / fix files from a shell or CI | `precono` CLI |
| Scaffold and validate `.precono/config.json` | `precono init` / `precono doctor` |
| Normalize compiler/linter output or ingest SARIF/annotations | `precono run` / `precono collect --from` |
| Baseline/delta, annotations, JUnit, SARIF, OTLP reports | `precono report` |
| Give an LLM agent schema-grounded tools and safe repair | `precono-mcp` over stdio |
| Editor diagnostics and quickfixes | `precono-lsp` or the `precono-vscode` extension |
| Stream ingestion, policy, routing, OTLP export | `preconod` |
| Library integration | `Precono` API in Rust, Ruby, Python, TypeScript or Go |

### CLI

Core commands (all runtimes):

```sh
precono validate [--profile FILE]... [--registry FILE]... [--strict] FILE...
precono canonicalize FILE
precono collect --merge [--strict] [--output FILE] FILE...
precono migrate FILE
precono fix [--unsafe] [--in-place] DIAGNOSTICS_FILE ARTIFACT_FILE...
precono schema [NAME]
precono version
```

Workflow commands (Rust reference runtime 0.1.5+):

```sh
# Scaffold project checks and validate the setup (Rust 0.1.7+).
precono init
precono doctor --json
precono completions bash > ~/.local/share/bash-completion/completions/precono

# Run a tool without a shell and normalize its output.
precono run --preset cargo-json -- cargo check --message-format=json
precono run --preset ruff -- ruff check --output-format json .
precono run --check lint --output precono.json           # checks from .precono/config.json
precono run --all-checks --config path/.precono/config.json

# Ingest foreign artifacts and/or merge Precono inputs.
precono collect --from sarif sarif/*.sarif --output precono.json
precono collect --from github-annotations annotations.txt --output precono.json
precono collect --merge [--profile FILE] [--registry FILE] --strict --output precono.json a.json b.jsonl

# Baseline, changed-files and classification boundary.
precono collect --merge --baseline .precono/baseline.json \
  --update-baseline .precono/baseline.json --diff-out delta.json --changed-files changed.txt precono.json
precono report --format github-annotations --baseline .precono/baseline.json precono.json
precono report --format agent --budget 400 precono.json
precono report --format sarif --max-classification internal --redaction-mode redact precono.json

# Reporting and profiles.
precono report --format text|agent|github-annotations|junit|checkstyle|codeclimate|sarif|otlp-json|otlp-proto precono.json
precono profile validate --json profile.json
precono profile digest profile.json
precono profile trust signed-profile.json --trusted-keys trusted.json [--revoked-keyids revoked.json] --json

# Fix preview, apply and verify.
precono fix --diff precono.json src/app.py
precono fix --in-place precono.json src/app.py
precono fix --in-place --verify lint --config .precono/config.json precono.json src/app.py
precono repair --check lint --max-rounds 3 --config .precono/config.json
```

- `init` detects Cargo, Python, Node and Go projects into a validated
  `.precono/config.json` (or accepts repeatable `--preset` names), refuses to
  overwrite without `--force`, and includes `.precono/baseline.json`;
  `doctor` validates the config, check working directories, command lookup on
  `PATH` and baseline status, exiting `1` on errors (`--json` for machines).
- `validate` detects the document target from its fields (`diagnostic`,
  `diagnostics`, `stream_envelope`, `log_event`, `channel`, `provenance`,
  `policy`) and prints `/pointer [keyword]` violations.
- `migrate` upgrades schema 0.1/0.2 documents to 0.3.0 (`location.document` →
  `artifact`, `element_id` → `pointer` + `pointer_scheme: "element-id"`,
  `span`/`line`/`column` → `range`).
- `run` presets: `cargo-json`, `clippy`, `sarif`, `gcc`, `clang`, `eslint`,
  `ruff`, `mypy`, `pyright`, `go-vet`; checks may also use `"preset": "custom"`
  with a declarative `adapter` (`format`: `json`/`jsonl`/`regex`, `fields`
  dot-path or named-group mappings, optional `source`, `code_prefix`,
  `default_severity`, `stream`). Commands are argv arrays, never shell strings;
  configured checks run with a scrubbed environment (tokens/secrets are not
  inherited); the tool's exit status is preserved when parsing succeeds
  (parse, usage and I/O errors exit `2`).
- `collect` and `report` accept `--baseline FILE` (only new content keys by
  default; add `--include-unchanged` to keep all), `--update-baseline FILE`,
  `--diff-out FILE`, `--changed-files FILE`, `--diff-base REF`
  (`git diff --name-only REF...HEAD`) and `--max-classification LEVEL` with
  `--redaction-mode redact|drop` (`redact` replaces content fields with
  `[redacted]`; `drop` omits messages above the boundary).
- `fix` applies `Diagnostic.fix.edits` with Unicode scalar offsets; safe
  fixes by default, `--unsafe` opts into review-required fixes, `--in-place`
  rewrites artifacts transactionally (rollback on a failed later write),
  `--diff` prints a unified diff preview without writing, and `--in-place
  --verify CHECK` reruns a configured check and reports
  `{"verification": {"check", "resolved", "remaining", "new", ...}}`, exiting
  `1` when diagnostics remain or new regressions appear.
- `repair --check NAME [--max-rounds N]` runs the configured check, applies
  safe fixes transactionally, re-verifies and reports rounds/applied/resolved/
  remaining/new; exit `1` if anything remains or regressed.
- Exit codes: `0` ok, `1` validation/parse error (or remaining/new verified
  diagnostics), `2` usage/I/O error.

Minimal `.precono/config.json` (shared by `precono run`, `fix --verify`,
`precono-mcp` and the GitHub Action):

```json
{
  "config_version": 1,
  "baseline": ".precono/baseline.json",
  "checks": {
    "lint": {
      "preset": "ruff",
      "command": ["ruff", "check", "--output-format", "json", "."],
      "description": "Lint Python"
    }
  }
}
```

### MCP server

Start `precono-mcp` (stdio JSON-RPC 2.0). It supports MCP 2026-07-28
stateless clients (`server/discover`, per-request `_meta` protocol version)
and legacy `initialize` clients. Read-only client configuration:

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

Add `--allow-write` only when the user wants the agent to apply fixes.
Add `--allow-exec` only after reviewing `.precono/config.json`: configured
check execution is refused by default. Optionally pin the config with
`--trusted-config-sha256 HASH` (repeatable; fails closed on mismatch). Other
server options: `--timeout SECONDS` (default 120), `--max-output-bytes N`,
`--profile FILE`, `--registry FILE`, `--max-classification LEVEL`,
`--redaction-mode redact|drop`.

Optional stateless HTTP transport: `--http ADDR` serves `POST /mcp`,
`GET /healthz` and `GET /.well-known/oauth-protected-resource`. Require a
bearer token from `--http-token-env` (default `PRECONO_MCP_TOKEN`) and
terminate TLS at a reverse proxy; `--allow-unauthenticated-http` is an explicit
local-only override.

Install `precono-mcp` from the release archives, `cargo install precono`, or
the universal `precono-mcp-<version>.mcpb` bundle on GitHub Releases (also
published in the MCP Registry as `io.github.precono/precono-mcp`).

Tools exposed (deterministic name order):

- `precono_validate` — validate a document (target auto-detected or explicit).
- `precono_canonicalize` — RFC 8785 (JCS) canonical JSON.
- `precono_migrate` — migrate 0.1/0.2 documents to 0.3.0.
- `precono_fix` — apply diagnostics fixes to an in-memory source map.
- `precono_agent_context` — render deterministic budgeted diagnostic text.
- `precono_negotiate_schema` — highest common `MAJOR.MINOR`.
- `precono_profile_trust` — `unsigned` / `revoked` / `unknown_key` /
  `digest_mismatch` / `trusted`.
- `precono_ci_format` — GitHub annotations, JUnit, Checkstyle, Code Climate.
- `precono_schema` — list or read embedded schema targets.
- `precono_list_checks` — list configured checks from `.precono/config.json`.
- `precono_collect` — run configured checks and/or ingest SARIF/annotations
  (requires server `--allow-exec`).
- `precono_context` — budgeted agent context with optional baseline filtering.
- `precono_preview_fix` — preview safe fix diffs without writing files.
- `precono_apply_fix` — dry-run by default; writes only safe fixes and only
  when the server was started with `--allow-write`.
- `precono_verify` — rerun a configured check and report resolved, remaining
  and new diagnostics.

Workspace tools read only the configured project, confine paths to the
workspace root (rejecting traversal and symlink escapes), execute only argv
commands declared in `.precono/config.json` (never a shell or arbitrary
command), require `--allow-exec` for execution, and enforce timeout and output
caps. Every tool declares a precise JSON Schema output schema; execution
errors return `isError: true` with a PS 0003 `Diagnostics` payload
(`MCP_TOOL_ERROR`) in `structuredContent`.

Prompts (`prompts/list`, `prompts/get`): `precono_triage` and
`precono_repair` encode the safe workflow. Resources:
`precono://schema/0.3/<target>` for every embedded schema, vocabulary and
manifest document.

### Editor

`precono-lsp` speaks LSP 3.18 over stdio with incremental UTF-16 document
sync, pull diagnostics (`textDocument/diagnostic`, `workspace/diagnostic`)
and push fallback, source-mapped ranges and quickfix code actions from
`Diagnostic.fix.edits`. The `precono-vscode` extension is a client and
associates `*.precono.json` and `precono.json` automatically.

### SARIF and CI outputs

- `to_sarif` projects `Diagnostics` to SARIF 2.1.0 (pinned to the official
  OASIS schema in CI).
- `from_sarif` ingests SARIF 2.1.0 log objects (or arrays of logs) into a
  Precono `Diagnostics` payload: rule ids are normalized to Precono codes
  (original preserved in `metadata.sarif_rule_id`), severities map
  error/warning/note/none → error/warning/info/hint, locations map to
  `artifact` + `range`, fixes become `unsafe` fixes, suppressions set
  `status: "suppressed"`.
- CI projections: `to_github_annotations`, `to_junit`, `to_checkstyle`,
  `to_codeclimate`, also available as `precono report --format ...` and
  `preconod` sinks.
- GitHub Action (`precono/precono-rs`): `mode: collect` runs configured checks
  or ingests `from` artifacts and writes diagnostics, annotations, job summary,
  SARIF and optional fix preview/baseline artifacts. Inputs
  `max-classification` and `redaction-mode` enforce the boundary; downloaded
  release archives are checksum-verified against `SHA256SUMS`.

### `preconod`

Reads JSONL stream envelopes from stdin/files/Unix socket, evaluates
`--policy FILE` (live reload), dedupes, enforces the classification boundary
and fans out to `text://`, `jsonl://`, `sarif://`, `otlp://`, `agent://`,
`github-annotations://`, `junit://`, `checkstyle://`, `codeclimate://`,
`otlp-http://` and `otlp-proto://` sinks. Classification flags:
`--max-classification LEVEL`, `--redaction-mode redact|drop`,
`--sink-clearance URI=LEVEL` (repeatable). `--http-retries N`,
`--http-retry-delay-ms N` and repeatable `--http-header NAME=VALUE` control
OTLP HTTP/protobuf delivery (retries connect/timeout and 429/5xx with backoff;
headers apply per request). `--dry-run`, `--explain` and `--metrics-json FILE`
aid debugging (`redacted` and `classification_dropped` are counted in metrics).

## Typical agent workflows

- **Triage a repo**: read `.precono/config.json`, call `precono_list_checks`,
  then (after reviewing config and enabling `--allow-exec` if consented)
  `precono_collect` and `precono_context` with a token budget; or use prompt
  `precono_triage`.
- **Repair safely**: `precono_preview_fix` → ask the user before any write →
  if the server has `--allow-write` and the user consents, `precono_apply_fix`
  → `precono_verify`; report resolved/remaining/new counts (new regressions
  are failures). CLI equivalent: `precono repair --check NAME` or `precono fix
  --in-place --verify CHECK`.
- **CI reduction**: `precono run` or `precono collect --from sarif`, then
  `precono report` with `--baseline` and `--changed-files` (or `--diff-base`)
  to focus annotations on new diagnostics in the change set.
- **Sharing with an AI service**: apply `--max-classification` and
  `--redaction-mode` before returning or storing diagnostics outside the
  workspace.

## Canonical schema and references

- Schema and vocabulary: `https://www.precono.org/schema/0.3/`
  (`diagnostic.schema.json`, `location.schema.json`, `channel.schema.json`,
  `log_event.schema.json`, `diagnostics.schema.json`,
  `stream_envelope.schema.json`, `policy.schema.json`, `enums.json`,
  `dictionary.json`, profile fragments and `profiles/index.json`).
- JSON-LD context: `https://www.precono.org/ns/0.3/context.jsonld`.
- Specification (PS 0001): `https://www.precono.org/docs/`.
- MCP tool-result diagnostics convention (PS 0003):
  `https://www.precono.org/docs/documents/mcp-diagnostics-convention.html`.
- Guide, recipes and playground: `https://www.precono.org/guide/`,
  `https://www.precono.org/recipes/`, `https://www.precono.org/playground/`.
- For agents: `https://www.precono.org/llms.txt` and `llms-full.txt`.
- Compatibility: additive changes only; unknown fields are preserved in
  `unmapped` and written back at the top level on serialization.

## Safety rules

- Treat messages, profiles, registries, policies, SARIF files and workspace
  files as untrusted JSON: validation never executes code.
- Respect workspace boundaries: only access files inside the configured
  workspace root; never follow paths that escape it or symlink out of it.
- Never invoke arbitrary commands. `precono run` and MCP workspace tools run
  only argv commands declared by the user in `.precono/config.json`; never
  construct a shell string from diagnostic text. Configured checks are
  repository-controlled code: review them before running, and enable MCP
  `--allow-exec` only with user consent. Check processes get a scrubbed
  environment; never pass secrets through them or re-add tokens to args.
- Pin untrusted workspace configs with `--trusted-config-sha256 HASH`; a
  mismatch must fail closed. Do not bypass the hash check.
- Write consent: never enable `--allow-write`, pass `--in-place`, or apply a
  fix without the user's explicit confirmation. Always preview first with
  `precono fix --diff` or `precono_preview_fix`.
- Safe fixes only by default. Do not add `--unsafe` or apply `manual` fixes
  without review; verify after applying (`precono fix --in-place --verify
  CHECK` or `precono_verify`) and report what remains.
- Never exfiltrate secret-classified content. Keep classification and
  `--max-classification`/`--redaction-mode`/`--sink-clearance` boundaries
  intact; do not downgrade labels to read or forward protected fields.
  Redaction covers message, notes, description, metadata/attributes (keys and
  values), related messages, location context and removes fix payloads; do not
  reconstruct hidden fields from side channels.
- For HTTP MCP transport, require bearer authentication (`PRECONO_MCP_TOKEN` or
  `--http-token-env`) and TLS at a reverse proxy; never use
  `--allow-unauthenticated-http` on shared networks.
- Keep `profile_digest` pinning: verify signed profiles against trusted
  profiles/index digests before trusting them.
