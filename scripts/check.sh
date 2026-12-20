#!/usr/bin/env bash
# Single entry point for local, hook and CI checks. Any failure exits non-zero.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

# Shellcheck is the lint gate for every shell script in the repo.
if ! command -v shellcheck >/dev/null 2>&1; then
  if command -v apt-get >/dev/null 2>&1 && command -v sudo >/dev/null 2>&1; then
    sudo apt-get install -y shellcheck
  else
    echo "shellcheck is required: install it and re-run" >&2
    exit 1
  fi
fi
git ls-files -z '*.sh' | xargs -0 shellcheck --severity=error

# The diagram check needs Pele; the version is pinned like in CI.
npm install --silent --prefix skills/vaultcraft/scripts/.pele pele@1.6.0

for t in install-test manifest-test check-vault-test check-diagrams-test review-findings-test; do
  echo "== $t"
  bash "tests/$t.sh"
done
