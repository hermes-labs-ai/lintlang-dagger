#!/usr/bin/env bash
set -euo pipefail

module_source="${1:-}"
cd "$(dirname "$0")/consumer"
if [[ -n "$module_source" ]]; then
  dagger install --here "$module_source" --name lintlang
else
  dagger install --here ../.. --name lintlang
fi
python3 assert_gate.py
