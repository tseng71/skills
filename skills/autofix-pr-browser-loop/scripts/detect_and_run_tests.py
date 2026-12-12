#!/usr/bin/env python3
"""Detect common project test commands and run them with logs.

This script is intentionally conservative and explicit:
- It detects JavaScript/TypeScript projects via package.json and runs known scripts
  in a safe order (lint -> typecheck -> test -> build) when present.
- It detects Python projects and attempts to run pytest if available.
- It writes per-step logs into an artifacts directory to support iterative fixing.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple


@dataclass
class StepResult:
    name: str
    command: Sequence[str]
    exit_code: int
    log_path: Path

    @property
    def ok(self) -> bool:
        return self.exit_code == 0


def _run_command(command: Sequence[str], cwd: Path, log_path: Path) -> StepResult:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("w", encoding="utf-8") as log_file:
        log_file.write(f"$ {' '.join(command)}\n\n")
        log_file.flush()
        proc = subprocess.run(
            list(command),
            cwd=str(cwd),
            stdout=log_file,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
        )
    return StepResult(name=log_path.stem, command=command, exit_code=proc.returncode, log_path=log_path)


def _detect_package_manager(repo: Path) -> Tuple[str, List[str]]:
    pnpm_lock = repo / "pnpm-lock.yaml"
    yarn_lock = repo / "yarn.lock"
    npm_lock = repo / "package-lock.json"

    if pnpm_lock.exists() and shutil.which("pnpm"):
        return "pnpm", ["pnpm"]
    if yarn_lock.exists() and shutil.which("yarn"):
        return "yarn", ["yarn"]
    if npm_lock.exists() and shutil.which("npm"):
        return "npm", ["npm"]

    # Fallback: prefer pnpm/yarn/npm if installed, otherwise npm by name.
    for candidate in ("pnpm", "yarn", "npm"):
        if shutil.which(candidate):
            return candidate, [candidate]

    return "npm", ["npm"]


def _load_package_json(repo: Path) -> dict:
    package_json = repo / "package.json"
    if not package_json.exists():
        return {}
    try:
        return json.loads(package_json.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def _js_steps(repo: Path, artifacts: Path) -> Iterable[StepResult]:
    package_json = repo / "package.json"
    if not package_json.exists():
        return []

    pkg = _load_package_json(repo)
    scripts = pkg.get("scripts", {}) if isinstance(pkg, dict) else {}
    if not isinstance(scripts, dict):
        scripts = {}

    manager_name, manager_cmd = _detect_package_manager(repo)

    # Map canonical step names to acceptable script keys.
    step_candidates = [
        ("lint", ["lint"]),
        ("typecheck", ["typecheck", "check", "tsc", "types"]),
        ("test", ["test", "test:unit", "test:ci"]),
        ("build", ["build"]),
    ]

    results: List[StepResult] = []
    for step_name, keys in step_candidates:
        chosen_key = next((k for k in keys if k in scripts), None)
        if not chosen_key:
            continue
        log_path = artifacts / f"js-{step_name}.log"
        command = [*manager_cmd, "run", chosen_key]
        result = _run_command(command, cwd=repo, log_path=log_path)
        # Ensure the result name is human-meaningful.
        result.name = f"js-{step_name}"
        results.append(result)
        if not result.ok:
            break

    # If no scripts were run, leave a hint.
    if not results:
        hint_log = artifacts / "js-none.log"
        hint_log.parent.mkdir(parents=True, exist_ok=True)
        hint_log.write_text(
            "package.json detected but no known scripts were found.\n"
            f"Package manager preference: {manager_name}.\n",
            encoding="utf-8",
        )
        results.append(
            StepResult(name="js-none", command=[manager_name], exit_code=0, log_path=hint_log)
        )

    return results


def _python_steps(repo: Path, artifacts: Path) -> Iterable[StepResult]:
    has_pyproject = (repo / "pyproject.toml").exists()
    has_requirements = (repo / "requirements.txt").exists()
    has_tests_dir = (repo / "tests").exists()

    if not (has_pyproject or has_requirements or has_tests_dir):
        return []

    pytest_cmd = shutil.which("pytest")
    if not pytest_cmd:
        log_path = artifacts / "py-pytest-missing.log"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(
            "Python project detected but pytest is not installed on PATH.\n",
            encoding="utf-8",
        )
        return [StepResult(name="py-pytest-missing", command=["pytest"], exit_code=0, log_path=log_path)]

    log_path = artifacts / "py-pytest.log"
    command = [pytest_cmd, "-q"]
    return [_run_command(command, cwd=repo, log_path=log_path)]


def _summarize(results: Sequence[StepResult]) -> str:
    lines = []
    for result in results:
        status = "PASS" if result.ok else "FAIL"
        lines.append(f"[{status}] {result.name} -> {result.log_path}")
    return "\n".join(lines)


def main(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(description="Detect and run common test/lint commands.")
    parser.add_argument("--repo", default=".", help="Path to the repository (default: current directory)")
    parser.add_argument(
        "--artifacts",
        default=".codex/artifacts/autofix-pr-browser-loop",
        help="Directory where logs will be written",
    )
    args = parser.parse_args(argv)

    repo = Path(args.repo).resolve()
    artifacts = Path(args.artifacts)
    if not artifacts.is_absolute():
        artifacts = repo / artifacts
    artifacts.mkdir(parents=True, exist_ok=True)

    all_results: List[StepResult] = []
    all_results.extend(_js_steps(repo, artifacts))
    if all_results and not all_results[-1].ok:
        print(_summarize(all_results))
        return 1

    py_results = list(_python_steps(repo, artifacts))
    all_results.extend(py_results)
    if all_results and not all_results[-1].ok:
        print(_summarize(all_results))
        return 1

    if not all_results:
        no_tests_log = artifacts / "no-tests-detected.log"
        no_tests_log.write_text(
            "No recognizable test or lint workflows were detected.\n",
            encoding="utf-8",
        )
        all_results.append(
            StepResult(name="no-tests-detected", command=["true"], exit_code=0, log_path=no_tests_log)
        )

    print(_summarize(all_results))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
