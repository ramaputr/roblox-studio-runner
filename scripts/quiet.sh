#!/usr/bin/env bash
# Jalankan perintah tanpa membocorkan output ke log PUBLIK. Output penuh disimpan di $RUNNER_TEMP/logs
# lalu dikirim ke repo PRIVAT (lihat report.sh). Log publik hanya berisi nama langkah + status.
# Usage: quiet.sh <nama> <perintah...>
set -uo pipefail
name="$1"; shift
mkdir -p "$RUNNER_TEMP/logs"
env -u PROGRESS_WEBHOOK -u DISCORD_WEBHOOK_URL "$@" >"$RUNNER_TEMP/logs/$name.log" 2>&1
rc=$?
echo "[$name] exit=$rc lines=$(wc -l <"$RUNNER_TEMP/logs/$name.log")"
python3 "$(dirname "$0")/progress.py" step "$name" "$rc" || true
exit $rc
