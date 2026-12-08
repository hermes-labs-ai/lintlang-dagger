import json
import subprocess
import sys


module_ref = sys.argv[1]


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["dagger", "-m", module_ref, "call", *args],
        capture_output=True,
        text=True,
        check=False,
    )


def parse_report(output: str) -> dict[str, object]:
    decoded = json.loads(output)
    if isinstance(decoded, str):
        decoded = json.loads(decoded)
    return decoded[0] if isinstance(decoded, list) else decoded


clean = run("gate", "--source=clean", "--path=AGENTS.md", "--fail-on=review")
assert clean.returncode == 0, clean.stderr
assert parse_report(clean.stdout)["verdict"] == "PASS"

bad_scan = run("scan", "--source=bad", "--path=tool.yaml")
assert bad_scan.returncode == 0, bad_scan.stderr
report = parse_report(bad_scan.stdout)
assert report["verdict"] == "FAIL"
assert any(item["code"] == "H1.1" for item in report["structural_findings"])

option_looking_path = run("scan", "--source=clean", "--path=--help")
assert option_looking_path.returncode != 0, option_looking_path.stdout

bad_gate = run(
    "gate",
    "--source=bad",
    "--path=tool.yaml",
    "--fail-on=fail",
)
assert bad_gate.returncode != 0, bad_gate.stdout
print("PASS: stable consumer gate, bad H1.1 failure, and option-looking path checks")
