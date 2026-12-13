"""Run the assignment checks in order and write their unabridged output."""

import os
import platform
import shlex
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "static-analysis-report.md"


def black_commands() -> list[list[str]]:
    files = sorted(
        file.relative_to(ROOT).as_posix()
        for directory in ("src", "tests", "scripts")
        for file in (ROOT / directory).rglob("*.py")
        if "__pycache__" not in file.parts
    )
    files.append("vulture_whitelist.py")
    return [["black", "--check", "--diff", file] for file in files]


def run_check(title: str, commands: list[list[str]]) -> tuple[int, str]:
    sections = [f"## {title}\n"]
    exit_code = 0

    for command in commands:
        display = shlex.join(command).replace(sys.executable, "python", 1)
        print(f"$ {display}", flush=True)
        result = subprocess.run(
            command,
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        output = result.stdout.rstrip().replace(str(ROOT), ".")
        output = output or "(no console output)"
        print(output, flush=True)
        print(f"Exit code {result.returncode}", flush=True)
        exit_code = exit_code or result.returncode
        sections.append(f"\n`{display}` · exit {result.returncode}\n\n")
        sections.append(f"````text\n{output}\n````\n")

    return exit_code, "".join(sections)


def main() -> int:
    checks = [
        ("1. Black", black_commands()),
        ("2. Flake8", [["flake8", "src", "--extend-ignore=CCR001"]]),
        (
            "3. Cognitive complexity",
            [["flake8", "src", "--select=CCR001", "--max-cognitive-complexity=7"]],
        ),
        ("4. Pyrefly", [["pyrefly", "check", "--config", "pyrefly.toml"]]),
        ("5. Vulture", [["vulture", "src", "vulture_whitelist.py"]]),
        ("6. Bandit", [["bandit", "-r", "src"]]),
        ("7. Pytest", [[sys.executable, "-m", "pytest", "-q"]]),
    ]

    results = [(title, *run_check(title, commands)) for title, commands in checks]
    rows = [f"| {title} | {status} |" for title, status, _ in results]
    report = "\n".join(
        [
            "# Static analysis and tests",
            "",
            f"Python {platform.python_version()} · {platform.system()}",
            "",
            "| Check | Exit code |",
            "| --- | ---: |",
            *rows,
            "",
            *(section for _, _, section in results),
        ]
    )
    REPORT.write_text(report, encoding="utf-8")

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with Path(summary).open("a", encoding="utf-8") as file:
            file.write(report)

    return next((status for _, status, _ in results if status), 0)


if __name__ == "__main__":
    sys.exit(main())
