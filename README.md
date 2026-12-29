# LintLang Dagger module

Run [LintLang](https://github.com/hermes-labs-ai/lintlang), the deterministic
static scanner for agent instructions, tool definitions, and prompts, inside a
Dagger container. The module provides reusable `scan` and `gate` functions for
consumer repositories.

## Run a scan

These commands require Dagger CLI and engine `v1.0.0-beta.31` or newer.
For Dagger `v0.21.10`, use the [stable module](#stable-dagger-0x-client).

Start in a project containing `AGENTS.md`. Setup needs a working container
backend and network access to fetch the module and Python image, then
install LintLang from PyPI. Skip `dagger init` in an existing workspace.

```sh
dagger init
dagger install github.com/hermes-labs-ai/lintlang-dagger@v0.2.0
dagger api call lintlang scan --source=. --path=AGENTS.md
```

Both `scan` and `gate` install LintLang in the container before running it.
Once installed, LintLang analyzes files offline. `scan` returns a JSON report. The
[Hermes Labs guide to LintLang reports](https://lintlang.ai/docs/outputs#understand-the-result)
explains each verdict, including `SKIPPED` and `ERROR`. The module defaults
to LintLang `0.10.0`. Set `--version` to select another released version.

Use `dagger api call lintlang gate --source=. --path=AGENTS.md --fail-on=fail`
to fail the Dagger call on CRITICAL or HIGH findings; `--fail-on=review` also
gates MEDIUM findings. The `gate` function also accepts `--version`.

### Upgrading from 0.1.x

Both modules now require UTF-8 Python input with an optional leading BOM by
default. A directory containing valid instructions and a non-UTF-8 Python
file could previously pass with that file skipped. For mixed input, `scan` now returns both the
valid report and an `ERROR` record with an `input_error` description. The
`gate` call fails on this input error even at the `fail` threshold.
Convert the file to UTF-8 and update any encoding declaration before retrying.
For a temporary comparison with the earlier scanner, pass `--version=0.9.0`.

### Tests

CI verifies the module from a separate consumer workspace:

```sh
tests/consumer-smoke.sh
```

The smoke test installs the local module into that workspace, checks a clean
fixture with the `review` threshold, confirms the bad fixture reports H1.1, and
then confirms the same bad fixture fails the `fail` gate. It also checks that an
option-looking path is treated as a path and fails instead of being parsed as a
successful CLI help request. GitHub Actions runs it with Dagger's official
action and the pinned Dagger engine. On a version tag, CI installs that public
Git tag into the clean consumer before running the same checks.

## Stable Dagger 0.x client

The `stable/` submodule uses the engine-managed legacy Python SDK and requires
Dagger engine `v0.21.10` or newer. Hosted stable CI pins the Dagger CLI and
engine to `v0.21.10`; the SDK package follows that engine's canonical runtime
template. It runs the same LintLang `0.10.0` scan and severity gate, including
the `--help` path check. The root beta module remains available as the default
Dagger 1 path.

From your own project containing `AGENTS.md`, run the released stable gate.
It uses the same container and network prerequisites as the beta module.

```sh
dagger -m github.com/hermes-labs-ai/lintlang-dagger/stable@v0.2.0 call gate --source=. --path=AGENTS.md
```

To test a local checkout of this module, run the clean consumer fixture.

```sh
cd stable/tests/consumer
dagger -m ../../ call gate --source=clean --path=AGENTS.md --fail-on=review
```

The `stable/v*` tag workflow cold-calls the exact remote tag and verifies the
clean pass, H1.1 failure, gate exit, and option-looking path failure. The beta
module's existing hosted regression remains a separate CI job.

## Scope

LintLang reports static findings in recognized content. A clean report does not
establish runtime model behavior, semantic correctness, or production safety.
Installation needs network access to PyPI; the scan itself makes no model or
network calls.
