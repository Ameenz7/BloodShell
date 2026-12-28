#!/bin/sh
# Check, lint, build and test everything, including the tests that need the built programs.
set -eu
cd "$(dirname "$0")"
blood check
blood lint
mkdir -p build
blood build bsh.main -o build/bsh
blood build integration.main -o build/jobctl
BSH_BIN="$PWD/build/bsh" JOBCTL_BIN="$PWD/build/jobctl" BSH_EXAMPLES="$PWD/examples" blood test
