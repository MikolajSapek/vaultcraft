---
name: verify
description: Run the vaultcraft repo checks and see the skill working on a sample vault.
---

# Verify vaultcraft

1. Run `bash scripts/check.sh`. It runs shellcheck (errors only), then tests/install-test.sh, manifest-test.sh, check-vault-test.sh, check-diagrams-test.sh and review-findings-test.sh. It installs Pele 1.6.0 into the gitignored skills/vaultcraft/scripts/.pele.
2. Working means exit code 0 and every test prints its "all checks passed" or "OK" line.
3. To see the vault checker on real input, make a small folder of Markdown notes in a temp directory (outside the repo) and run `python3 skills/vaultcraft/scripts/check_vault.py <that folder>`. Read the report; it should list no errors for well-formed notes.
4. Diagram check by hand: `node skills/vaultcraft/scripts/check_diagrams.mjs <vault folder>`.
5. If you change a manifest, run `bash tests/manifest-test.sh` alone first: it compares versions across all manifests.

Do not run scripts/package.sh. Do not install the plugin into your own Claude or Codex config to test it.
