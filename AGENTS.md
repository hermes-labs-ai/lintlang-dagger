# Prompt v0.1 — 2026-12-08

# LintLang Dagger module

## Instruction priority

1. Follow user and developer instructions, including their authorization limits.
2. Follow this repository guidance and preserve the module's documented scope.
3. Prefer small changes with direct verification.

When instructions conflict, follow the earlier item.

## Response format

For implementation work, use this short format and cite evidence for review
results:

```text
Change: [summary]
Verification: [checks and results]
Blocker: [none or remaining issue]
```

This repository is the source for a standalone Dagger module that runs the
published LintLang CLI. Keep the module independent of the LintLang product
release cycle: its default runner stays pinned to released PyPI `0.10.0` until a
reviewed update explicitly changes it.

## Native verification

- The hosted beta regression is `tests/consumer-smoke.sh` with Dagger
  CLI/engine `v1.0.0-beta.31`. The stable-client check is
  `stable/tests/consumer-smoke.sh` with Dagger CLI/engine `v0.21.10`; the
  legacy Python SDK is supplied by that engine. GitHub Actions installs both
  exact tested engine versions through Dagger's official action.
- The smoke test creates a clean Dagger consumer workspace, installs this local
  module for branch and pull request checks, then verifies an agent-instruction
  fixture passes and a bad tool definition reports H1.1 and fails the gate. It
  also proves an option-looking path cannot be mistaken for a successful CLI
  help request. Both clients must reject a non-UTF-8 Python file alongside
  clean instructions. On version tags, CI cold-installs the matching public Git tag.
- The stable smoke test calls the separate `stable/` Python SDK module from a
  clean consumer directory. On `stable/v*` tags, it cold-calls the matching
  public subpath version; branch and pull request checks use local source.
- The module takes the consumer's `Directory` as an explicit argument, so
  checks never assume that fixture files live in the module checkout.
- This repository has no `.hermes/gate.toml`; do not run Hermes Gate. The
  Dagger hosted check is the native project gate.

## Product and catalog claims

The module reports static LintLang findings. It does not evaluate runtime model
behavior or establish production safety. Do not claim a Daggerverse placement,
installation, or downstream adoption until the public catalog page and a cold
install/run have both been read back.
