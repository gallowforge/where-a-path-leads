#!/usr/bin/env bash
# the tests, in the same sandbox as the run
cd "$(dirname "$0")/.."; mkdir -p work/t; exec harness/sandbox.sh work/t python3 -B tests/test_harness.py
