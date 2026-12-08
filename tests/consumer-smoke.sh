#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/consumer"
dagger install --here ../.. --name lintlang
python3 assert_gate.py
