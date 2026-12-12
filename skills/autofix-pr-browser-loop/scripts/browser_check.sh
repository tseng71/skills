#!/usr/bin/env bash
set -u

URL="${1:-}"
ARTIFACTS_DIR="${2:-.codex/artifacts/autofix-pr-browser-loop}"
SESSION_NAME="autofix-pr-browser-loop"

if [[ -z "$URL" ]]; then
  echo "Usage: $(basename "$0") <url> [artifacts-dir]" >&2
  exit 2
fi

if ! command -v agent-browser >/dev/null 2>&1; then
  echo "agent-browser CLI not found on PATH. Install it before running browser checks." >&2
  exit 3
fi

mkdir -p "$ARTIFACTS_DIR"
ERRORS_LOG="$ARTIFACTS_DIR/browser-errors.txt"
CONSOLE_LOG="$ARTIFACTS_DIR/browser-console.txt"
SNAPSHOT_LOG="$ARTIFACTS_DIR/browser-snapshot.txt"
SCREENSHOT_PATH="$ARTIFACTS_DIR/browser.png"

# Always attempt to close the session cleanly.
cleanup() {
  agent-browser --session "$SESSION_NAME" close >/dev/null 2>&1 || true
}
trap cleanup EXIT

set -e

agent-browser --session "$SESSION_NAME" set viewport 1440 900 >/dev/null
agent-browser --session "$SESSION_NAME" open "$URL" >/dev/null
agent-browser --session "$SESSION_NAME" wait --load networkidle >/dev/null

# Capture page state for debugging.
agent-browser --session "$SESSION_NAME" snapshot -i >"$SNAPSHOT_LOG" 2>&1 || true
agent-browser --session "$SESSION_NAME" errors >"$ERRORS_LOG" 2>&1 || true
agent-browser --session "$SESSION_NAME" console >"$CONSOLE_LOG" 2>&1 || true
agent-browser --session "$SESSION_NAME" screenshot --full "$SCREENSHOT_PATH" >/dev/null 2>&1 || true

set +e

# Heuristic failure detection: flag common runtime/network errors.
FAIL_PATTERNS='TypeError|ReferenceError|Unhandled|Failed to load|ERR_| 4[0-9]{2} | 5[0-9]{2} |\bError\b'

FAIL=0
if rg -n -i -e "$FAIL_PATTERNS" "$ERRORS_LOG" "$CONSOLE_LOG" >/dev/null 2>&1; then
  echo "Browser check detected potential errors. See:"
  echo "- $ERRORS_LOG"
  echo "- $CONSOLE_LOG"
  FAIL=1
else
  echo "Browser check did not detect obvious errors."
  echo "- Screenshot: $SCREENSHOT_PATH"
  echo "- Snapshot:   $SNAPSHOT_LOG"
fi

exit "$FAIL"
