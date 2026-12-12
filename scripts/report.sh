#!/usr/bin/env bash
# Kirim log penuh sebagai komentar di Issue "runner-logs" repo PRIVAT (hanya Anda yang bisa baca).
# Env: PRIVATE_REPO, PRIVATE_REPO_TOKEN, TITLE
set -uo pipefail
body="### ${TITLE:-run} — $(date -u +%FT%TZ)\n\`\`\`\n$(tail -c 50000 "$RUNNER_TEMP"/logs/*.log 2>/dev/null | sed -E 's/[A-Za-z0-9+\/=_-]{60,}/[REDACTED]/g' | sed 's/\\/\\\\/g; s/"/\\"/g' | awk '{printf "%s\\n",$0}')\n\`\`\`"
curl -sS -X POST -H "Authorization: Bearer $PRIVATE_REPO_TOKEN" -H "Accept: application/vnd.github+json" \
  "https://api.github.com/repos/$PRIVATE_REPO/issues/${LOG_ISSUE:-9}/comments" -d "{\"body\":\"$body\"}" >/dev/null || true
