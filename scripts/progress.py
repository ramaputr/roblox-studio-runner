#!/usr/bin/env python3
"""Progres 'angka saja' untuk runner publik. TIDAK menerima teks bebas: nama tahap hanya dari PLAN tetap,
lainnya diganti 'other'. Output: bar persen + status + detik, ke (1) log publik, (2) Job Summary, (3) satu pesan Discord yang di-edit.
  progress.py start                -> buat pesan, tulis msg=<id> ke $GITHUB_OUTPUT
  progress.py step <nama> <exit>   -> update (dipanggil otomatis oleh quiet.sh)
  progress.py done <ok|fail>
Env: JOB (agent|gates|staging|production), STAGE (job yang sedang jalan), PROGRESS_WEBHOOK, PROGRESS_MSG
"""
import json
import os
import sys
import time
import urllib.request

PLAN = {
    "agent": ["agent:deps", "agent:agent"],
    "gates": ["gates:gates"],
    "staging": ["gates:gates", "staging:build", "staging:deps", "staging:publish", "staging:bot"],
    "production": ["gates:gates", "staging:build", "staging:deps", "staging:publish", "staging:bot",
                   "production:build", "production:deps", "production:publish"],
}
JOB = os.environ.get("JOB", "agent")
PLAN_J = PLAN.get(JOB, PLAN["agent"])
HOOK = os.environ.get("PROGRESS_WEBHOOK", "")
MSG = os.environ.get("PROGRESS_MSG", "")
T0 = int(os.environ.get("RUN_T0", time.time()))


def render(pct: int, label: str, state: str) -> str:
    filled = pct // 10
    icon = {"running": "🟡", "ok": "🟢", "fail": "🔴"}[state]
    return f"{icon} {JOB} [{'█' * filled}{'░' * (10 - filled)}] {pct}%  tahap: {label}  ({int(time.time()) - T0}s)"


def publish(text: str, create: bool = False) -> None:
    print(text)  # log publik: hanya angka + nama tahap tetap
    s = os.environ.get("GITHUB_STEP_SUMMARY")
    if s:
        open(s, "a").write(text + "\n\n")
    if not HOOK:
        return
    try:
        if create:
            req = urllib.request.Request(HOOK + "?wait=true", json.dumps({"content": text}).encode(),
                                         {"Content-Type": "application/json"}, "POST")
            mid = json.load(urllib.request.urlopen(req, timeout=15))["id"]
            if os.environ.get("GITHUB_OUTPUT"):
                open(os.environ["GITHUB_OUTPUT"], "a").write(f"msg={mid}\n")
        elif MSG.isdigit():
            req = urllib.request.Request(f"{HOOK}/messages/{MSG}", json.dumps({"content": text}).encode(),
                                         {"Content-Type": "application/json"}, "PATCH")
            urllib.request.urlopen(req, timeout=15)
    except Exception:
        print("(discord update skipped)")


cmd = sys.argv[1]
if cmd == "start":
    publish(render(0, "mulai", "running"), create=True)
elif cmd == "step":
    key = f"{os.environ.get('STAGE', '')}:{sys.argv[2]}"
    rc = int(sys.argv[3])
    if key not in PLAN_J:
        key = "other"
    done = PLAN_J.index(key) + 1 if key in PLAN_J else 0
    pct = 100 * (done if rc == 0 else done - 1) // len(PLAN_J)
    publish(render(pct, key.split(":")[-1], "ok" if rc == 0 else "fail"))
elif cmd == "done":
    publish(render(100 if sys.argv[2] == "ok" else 0, "selesai", sys.argv[2]))
