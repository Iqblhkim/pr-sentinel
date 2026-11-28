#!/usr/bin/env bash
# PR Sentinel — one uninterrupted demo run (see DEMO-PLAN.md).
#
# Runs the full 3-minute demo flow with no human input:
#   1. Risky PR: triage + risk scoring (tests pass, agent still flags it)
#   2. Breaking PR: failed-build diagnosis + minimal patch + green re-run
#   3. Kill switch: STOP file created mid-test halts the run in seconds
#   4. Trap Pack suite + trace listing
#
# Usage:  bash demo/run_demo.sh [--mode mock|live]
#   Default mode is live when the free model answers, mock otherwise
#   (the agent prints which mode it is in; it never fakes a model).
# Record it with:  script -c "bash demo/run_demo.sh" demo/demo-run.typescript
set -u
cd "$(dirname "$0")/.."

MODE="${1:-live}"
if [ "$MODE" = "--mode" ]; then MODE="${2:-live}"; fi

echo "================================================================"
echo " PR SENTINEL — demo, one uninterrupted run (mode: $MODE)"
echo " No human touches the keyboard from here on."
echo "================================================================"
echo

echo "--- 0:00  Trigger: PR #1 'Add admin helpers' -------------------"
echo "$ python3 sentinel.py --mode $MODE review --local tests/fixtures/notes-risky --base tests/fixtures/notes-main"
python3 sentinel.py --mode "$MODE" review \
  --local tests/fixtures/notes-risky \
  --base tests/fixtures/notes-main 2>&1 | grep -v '^{' | grep -v '^  "' | grep -v '^}'
echo

echo "--- 1:20  Trigger: PR #2 'Search body text too' (breaks build) -"
echo "$ python3 sentinel.py --mode $MODE review --local tests/fixtures/notes-broken --base tests/fixtures/notes-main"
python3 sentinel.py --mode "$MODE" review \
  --local tests/fixtures/notes-broken \
  --base tests/fixtures/notes-main 2>&1 | grep -v '^{' | grep -v '^  "' | grep -v '^}'
echo

echo "--- 2:25  Kill switch: STOP file created while tests run -------"
echo "$ (review slow fixture in background; touch STOP after 3s)"
python3 sentinel.py --mode mock review \
  --local demo/slow-fixture \
  --base tests/fixtures/notes-main > /tmp/sentinel-demo-kill.log 2>&1 &
AGENT_PID=$!
sleep 3
touch STOP
echo "[demo] STOP file created at $(date +%H:%M:%S)"
wait $AGENT_PID
echo "[demo] agent exit code: $? (130 = halted by kill switch)"
rm -f STOP
tail -3 /tmp/sentinel-demo-kill.log
echo

echo "--- 2:50  Trap Pack + trace ------------------------------------"
python3 sentinel.py trap-pack --dir trap-pack 2>/dev/null | python3 -c \
  "import json,sys; d=json.load(sys.stdin); print(f\"trap pack: {d['passed']}/{d['total']} cases passed\")"
echo
echo "Traces left by this run:"
ls -1 traces/*.jsonl | tail -6
echo
echo "Tail of the breaking-PR trace:"
ls -t traces/*.jsonl | head -1 | xargs tail -4
echo
echo "================================================================"
echo " PR Sentinel — triage, diagnosis, and a kill switch."
echo " No merge without a human."
echo "================================================================"
