import json
import subprocess
import tempfile
from pathlib import Path


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["dagger", "api", "call", *args],
        capture_output=True,
        text=True,
        check=False,
    )


def parse_report(output: str) -> dict[str, object]:
    decoded = json.loads(output)
    if isinstance(decoded, str):
        decoded = json.loads(decoded)
    return decoded[0]


clean = run(
    "lintlang",
    "gate",
    "--source=clean",
    "--path=AGENTS.md",
    "--fail-on=review",
)
assert clean.returncode == 0, clean.stderr
assert parse_report(clean.stdout)["verdict"] == "PASS"

bad_scan = run(
    "lintlang",
    "scan",
    "--source=bad",
    "--path=tool.yaml",
)
assert bad_scan.returncode == 0, bad_scan.stderr
report = parse_report(bad_scan.stdout)
assert report["verdict"] == "FAIL"
assert any(item["code"] == "H1.1" for item in report["structural_findings"])

option_looking_path = run(
    "lintlang",
    "scan",
    "--source=clean",
    "--path=--help",
)
assert option_looking_path.returncode != 0, option_looking_path.stdout

bad_gate = run(
    "lintlang",
    "gate",
    "--source=bad",
    "--path=tool.yaml",
    "--fail-on=fail",
)
assert bad_gate.returncode != 0, bad_gate.stdout
# A valid instruction file must not mask an unreadable Python tool.
with tempfile.TemporaryDirectory(dir=".") as directory:
    source = Path(directory)
    (source / "AGENTS.md").write_bytes(Path("clean/AGENTS.md").read_bytes())
    tool = source / "tools.py"
    tool.write_bytes(b"# caf\xc3\xa9\n")
    args = (f"--source={source}", "--path=.")
    valid = run("lintlang", "gate", *args, "--fail-on=fail")
    assert valid.returncode == 0, valid.stderr

    tool.write_bytes(b"# coding: latin-1\n# caf\xe9\n")
    for function in ("scan", "gate"):
        invalid = run("lintlang", function, *args)
        assert invalid.returncode != 0, invalid.stdout
        diagnostic = invalid.stderr + invalid.stdout
        assert "UTF-8" in diagnostic and "tools.py" in diagnostic, diagnostic

print("PASS: clean, H1.1, option-looking path and mixed encoding checks")
