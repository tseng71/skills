# Summary

- [Describe the user-facing fix]
- [Describe root cause briefly]

# Changes

- [Key change 1]
- [Key change 2]

# Verification

Repo verification:

```bash
python3 "$CODEX_HOME/skills/autofix-pr-browser-loop/scripts/detect_and_run_tests.py" --repo .
```

Browser verification:

```bash
"$CODEX_HOME/skills/autofix-pr-browser-loop/scripts/browser_check.sh" "https://playtrait.com/"
```

Artifacts:

- `.codex/artifacts/autofix-pr-browser-loop/js-*.log`
- `.codex/artifacts/autofix-pr-browser-loop/py-*.log`
- `.codex/artifacts/autofix-pr-browser-loop/browser-errors.txt`
- `.codex/artifacts/autofix-pr-browser-loop/browser-console.txt`
- `.codex/artifacts/autofix-pr-browser-loop/browser.png`
