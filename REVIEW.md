# Review rules

- A failure here means a published plugin breaks for users: a manifest that disagrees with another, an installer that fails, a skill file that points to a missing path, or a vault check that passes bad notes.
- Every finding needs file:line evidence. No evidence, no finding.
- Skip what scripts/check.sh already checks (shellcheck, manifests, installer, vault and diagram checks).
- Version numbers must agree across all manifests and CHANGELOG.md.
- Plugin directory rules (file limits, no secrets, no private hostnames or home paths) are hard requirements.
- At most 5 nits.
