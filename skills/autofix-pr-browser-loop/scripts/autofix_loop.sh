#!/usr/bin/env bash
set -euo pipefail

REPO_PATH="${1:-.}"
SITE_URL="${2:-}"
MAX_ITERATIONS="${3:-3}"
ARTIFACTS_REL=".codex/artifacts/autofix-pr-browser-loop"

if [[ -z "$SITE_URL" ]]; then
  echo "Usage: $(basename "$0") <repo-path> <site-url> [max-iterations]" >&2
  exit 2
fi

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TEST_SCRIPT="$SKILL_DIR/scripts/detect_and_run_tests.py"
BROWSER_SCRIPT="$SKILL_DIR/scripts/browser_check.sh"

if [[ ! -x "$TEST_SCRIPT" ]]; then
  echo "Missing test script: $TEST_SCRIPT" >&2
  exit 2
fi

if [[ ! -x "$BROWSER_SCRIPT" ]]; then
  echo "Missing browser script: $BROWSER_SCRIPT" >&2
  exit 2
fi

REPO_PATH="$(cd "$REPO_PATH" && pwd)"
if [[ ! -d "$REPO_PATH/.git" ]]; then
  echo "Not a git repository: $REPO_PATH" >&2
  exit 2
fi

ARTIFACTS_DIR="$REPO_PATH/$ARTIFACTS_REL"
mkdir -p "$ARTIFACTS_DIR"

iteration=1
while [[ "$iteration" -le "$MAX_ITERATIONS" ]]; do
  echo "=== Autofix Loop Iteration $iteration/$MAX_ITERATIONS ==="

  echo "[1/2] Running repo tests and linters..."
  if ! python3 "$TEST_SCRIPT" --repo "$REPO_PATH" --artifacts "$ARTIFACTS_DIR"; then
    echo "Tests or linters failed. Inspect logs in: $ARTIFACTS_DIR" >&2
    exit 1
  fi

  echo "[2/2] Running browser verification on $SITE_URL ..."
  set +e
  "$BROWSER_SCRIPT" "$SITE_URL" "$ARTIFACTS_DIR"
  browser_exit=$?
  set -e

  if [[ "$browser_exit" -eq 0 ]]; then
    echo "All checks passed on iteration $iteration."
    exit 0
  fi

  if [[ "$browser_exit" -eq 3 ]]; then
    echo "Browser check could not run because agent-browser is missing." >&2
    exit 3
  fi

  echo "Browser verification failed. Inspect artifacts in: $ARTIFACTS_DIR" >&2
  echo "After making code fixes, rerun this script to continue the loop." >&2

  iteration=$((iteration + 1))
done

echo "Reached max iterations ($MAX_ITERATIONS) without a green browser check." >&2
exit 2
