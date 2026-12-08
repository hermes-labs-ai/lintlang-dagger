#!/usr/bin/env bash
set -euo pipefail

module_ref="${1:-../../}"
cd "$(dirname "$0")/consumer"
python3 assert_gate.py "$module_ref"
