# LintLang Dagger module

Run [LintLang](https://github.com/hermes-labs-ai/lintlang), the deterministic
static scanner for agent instructions, tool definitions, and prompts, inside a
Dagger container. The module provides reusable `scan` and `gate` functions for
consumer repositories.

## Run a scan

Initialize a Dagger workspace, then install the released module:

```sh
dagger init
dagger install github.com/hermes-labs-ai/lintlang-dagger@v0.1.0
dagger api call lintlang scan --source=. --path=AGENTS.md
```

The `scan` function returns LintLang's JSON report. It defaults to released
LintLang `0.9.0` from PyPI; set `--version` to select another released version.
The scan itself runs offline after the container installs the CLI.
Use `dagger api call lintlang gate --source=. --path=AGENTS.md --fail-on=fail`
to fail the Dagger call on CRITICAL or HIGH findings; `--fail-on=review` also
gates MEDIUM findings. The `gate` function also accepts `--version`.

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

The module requires Dagger CLI and engine `v1.0.0-beta.31` or newer.

## Stable Dagger 0.x client

The `stable/` submodule uses the engine-managed legacy Python SDK and requires
Dagger engine `v0.21.10` or newer. Hosted stable CI pins the Dagger CLI and
engine to `v0.21.10`; the SDK package follows that engine's canonical runtime
template. It runs the same LintLang `0.9.0` scan and severity gate, including
the `--help` path check. The root beta module remains available as the default
Dagger 1 path.

Run the stable module from its clean consumer fixture:

```sh
cd stable/tests/consumer
dagger -m ../../ call gate --source=clean --path=AGENTS.md --fail-on=review
```

After a separate stable subpath release, a consumer can call the remote module
using `dagger -m github.com/hermes-labs-ai/lintlang-dagger/stable@<version>`.
The `stable/v*` tag workflow cold-calls the exact remote tag and verifies the
clean pass, H1.1 failure, gate exit, and option-looking path failure. The beta
module's existing hosted regression remains a separate CI job.

## Scope

LintLang reports static findings in recognized content. A clean report does not
establish runtime model behavior, semantic correctness, or production safety.
Installation needs network access to PyPI; the scan itself makes no model or
network calls.
