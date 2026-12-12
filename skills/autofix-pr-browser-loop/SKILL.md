---
name: autofix-pr-browser-loop
description: Run a tight review-fix-test-verify-PR loop for a git repo, including live browser verification of a deployed site. Use when the user asks for “one-click auto review + fix + test + open PR”, wants iterative repair until green, or requires browser checks against a real URL (for example https://playtrait.com/).
---

# Autofix PR Browser Loop

Follow this workflow to drive an iterative “review → fix → test → browser verify → PR” loop.

Use the bundled scripts instead of re-deriving commands each time.

## Preconditions

Verify the environment before running the loop:

1. Work inside the target repo.
2. Ensure dependencies are installed.
3. Ensure `agent-browser` is installed for live browser checks.
4. Ensure `gh` is installed and authenticated before opening a PR.

If `agent-browser` is missing, stop and ask the user to install it. The browser step is required by this skill’s contract.

## Quick Start (Playtrait Example)

From the repo root, run:

```bash
"$CODEX_HOME/skills/autofix-pr-browser-loop/scripts/autofix_loop.sh" \
  . \
  "https://playtrait.com/" \
  3
```

Artifacts will be written to:

- `.codex/artifacts/autofix-pr-browser-loop`

## Core Loop

Run the loop driver, then repair based on artifacts until it is green.

1. Run the loop driver.

```bash
"$CODEX_HOME/skills/autofix-pr-browser-loop/scripts/autofix_loop.sh" \
  . \
  "<site-url>" \
  3
```

2. If tests fail, inspect logs and fix the root cause.

```bash
ls -la .codex/artifacts/autofix-pr-browser-loop
```

3. If the browser check fails, inspect browser artifacts and fix the root cause.

Focus on these files:

- `.codex/artifacts/autofix-pr-browser-loop/browser-errors.txt`
- `.codex/artifacts/autofix-pr-browser-loop/browser-console.txt`
- `.codex/artifacts/autofix-pr-browser-loop/browser.png`

4. Re-run the loop driver after each fix.

Do not open a PR until both repo checks and browser verification pass.

## Repo Checks Only (When Iterating Fast)

Run repo checks without the browser step:

```bash
python3 "$CODEX_HOME/skills/autofix-pr-browser-loop/scripts/detect_and_run_tests.py" --repo .
```

Use this for quick iteration, then finish with the full loop driver.

## Browser Check Only

Run the browser verification directly:

```bash
"$CODEX_HOME/skills/autofix-pr-browser-loop/scripts/browser_check.sh" "<site-url>"
```

The script flags common runtime and network errors using heuristics. Always confirm using the screenshot and logs.

## Open the PR (After Green)

Prepare a PR body using the template:

- See `references/pr-body-template.md`.

Then open the PR:

```bash
"$CODEX_HOME/skills/autofix-pr-browser-loop/scripts/open_pr.sh" \
  . \
  "fix: <short summary>" \
  "./PR_BODY.md" \
  "<base-branch>"
```

If sandboxing blocks `gh` network access, rerun the PR command with escalated permissions.

## References

Load these only when needed:

- `references/workflow.md` for the full decision process.
- `references/pr-body-template.md` for PR body structure.
