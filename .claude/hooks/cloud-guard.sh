#!/bin/bash
# .claude/hooks/cloud-guard.sh
# Blocks deploy, publish, merge and server commands in cloud sessions only.
# Locally they stay allowed, so the owner can still approve them in a session.
# Patterns live in .claude/cloud-deny.txt (bash globs, one per line).
[ "$CLAUDE_CODE_REMOTE" = "true" ] || exit 0
list="$CLAUDE_PROJECT_DIR/.claude/cloud-deny.txt"
[ -f "$list" ] || exit 0
cmd=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("command",""))') || exit 2

segs=()
while IFS= read -r seg; do
  seg="${seg#"${seg%%[![:space:]]*}"}"
  [ -n "$seg" ] && segs+=("$seg")
done < <(printf '%s\n' "$cmd" | sed -E 's/(&&|\|\||;|\|)/\n/g')

while IFS= read -r pat || [ -n "$pat" ]; do
  case "$pat" in ''|'#'*) continue ;; esac
  for seg in "${segs[@]}"; do
    # shellcheck disable=SC2053
    if [[ $seg == $pat ]]; then
      echo "Blocked in cloud sessions: '$seg' matches '$pat' in .claude/cloud-deny.txt. Deploys, publishes, merges and server access stay with the owner. Say what you need instead of working around it." >&2
      exit 2
    fi
  done
done < "$list"
exit 0
