#!/usr/bin/env bash
set -euo pipefail

REPO_PATH="${1:-.}"
TITLE="${2:-}"
BODY_FILE="${3:-}"
BASE_BRANCH="${4:-}"

if [[ -z "$TITLE" || -z "$BODY_FILE" ]]; then
  echo "Usage: $(basename "$0") <repo-path> <title> <body-file> [base-branch]" >&2
  exit 2
fi

if ! command -v gh >/dev/null 2>&1; then
  echo "gh CLI is required to open a pull request." >&2
  exit 3
fi

REPO_PATH="$(cd "$REPO_PATH" && pwd)"
if [[ ! -d "$REPO_PATH/.git" ]]; then
  echo "Not a git repository: $REPO_PATH" >&2
  exit 2
fi

if [[ ! -f "$BODY_FILE" ]]; then
  echo "Body file not found: $BODY_FILE" >&2
  exit 2
fi

pushd "$REPO_PATH" >/dev/null

CURRENT_BRANCH="$(git rev-parse --abbrev-ref HEAD)"
if [[ -z "$BASE_BRANCH" ]]; then
  # Use gh defaults when base is not specified.
  gh auth status >/dev/null
  gh pr create --title "$TITLE" --body-file "$BODY_FILE"
else
  gh auth status >/dev/null
  gh pr create --base "$BASE_BRANCH" --head "$CURRENT_BRANCH" --title "$TITLE" --body-file "$BODY_FILE"
fi

popd >/dev/null

echo "PR creation command completed for branch: $CURRENT_BRANCH"
