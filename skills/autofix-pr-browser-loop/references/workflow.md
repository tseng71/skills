# Autofix Review-Fix-Test-PR Workflow

Use this workflow when a user wants a tight loop that:
1. Reviews the repo state
2. Fixes failures
3. Verifies with repo tests
4. Verifies with a live browser check
5. Opens a PR

## Preconditions

- Work inside a git repo with a clean or intentionally-dirty worktree.
- Ensure dependencies are installed before running tests.
- Ensure the live site URL is known (for example: `https://playtrait.com/`).
- Ensure `agent-browser` is installed and on PATH for live browser checks.
- Ensure `gh` is installed and authenticated before opening PRs.

## Loop Driver

Run the loop driver script from the repo root:

```bash
"$CODEX_HOME/skills/autofix-pr-browser-loop/scripts/autofix_loop.sh" \
  . \
  "https://playtrait.com/" \
  3
```

Artifacts go to:

- `.codex/artifacts/autofix-pr-browser-loop`

## When the loop fails

If tests fail:
- Read the failing log file(s) in `.codex/artifacts/autofix-pr-browser-loop`.
- Fix the root cause, not the symptom.
- Re-run the loop script.

If the browser check fails:
- Inspect `browser-errors.txt`, `browser-console.txt`, and `browser.png`.
- Look for runtime errors, missing assets, and HTTP failures.
- Fix the issue and re-run the loop script.

## Review Heuristics

Before changing code, quickly review:

- Recent git diff: `git status` and `git diff`
- Test and lint outputs in the artifacts directory
- The feature path related to the errors

Prefer minimal, targeted changes and re-verify often.
