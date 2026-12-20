# vaultcraft

Public plugin repo: the same files feed the Claude, Codex and ChatGPT listings.

## Cloud sessions

- Test command: `bash scripts/check.sh`. It runs shellcheck and the regression tests in tests/.
- Done means check.sh passes and a PR is open. Claude never merges, tags, releases or pushes to main.
- Do not run scripts/package.sh: it builds the release zip and the owner publishes it.
- The marketplace manifests use source "./", so a git install takes the whole repo. Do not add private info or large files anywhere, because everything is public.
- Manifests (.claude-plugin, .codex-plugin, .agents, openai/) and tests/ are owner-only: they decide what passes and what ships.
