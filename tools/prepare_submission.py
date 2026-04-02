"""Build a submission bundle from tests, docs, and logs."""

from __future__ import annotations

import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def _run(cmd: list[str], cwd: Path) -> None:
    result = subprocess.run(cmd, cwd=cwd, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(cmd)}")


def _safe_copy(src: Path, dst: Path) -> bool:
    if not src.exists():
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return True


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    docs_dir = root / "docs"
    logs_dir = root / "logs"
    submission_dir = root / "submission"

    # 1) Run tests.
    _run([sys.executable, "-m", "pytest", "-q"], cwd=root)

    # 2) Regenerate report.
    _run([sys.executable, "tools/generate_report.py"], cwd=root)

    # 3) Recreate submission folder.
    if submission_dir.exists():
        shutil.rmtree(submission_dir)
    submission_dir.mkdir(parents=True, exist_ok=True)

    copied: list[str] = []

    # Core docs.
    for rel in [
        "README.md",
        "docs/EVALUATION.md",
        "docs/TEST_CONVERSATIONS.md",
        "docs/ARCHITECTURE.md",
        "docs/SETUP.md",
        "docs/DEPLOYMENT.md",
        "docs/TROUBLESHOOTING.md",
        "docs/FINAL_REPORT.md",
    ]:
        src = root / rel
        dst = submission_dir / rel
        if _safe_copy(src, dst):
            copied.append(rel)

    # Latest logs and summaries.
    summary_files = sorted(logs_dir.glob("*_summary.json"))
    jsonl_files = sorted(logs_dir.glob("*.jsonl"))
    for f in summary_files + jsonl_files:
        rel = f"logs/{f.name}"
        if _safe_copy(f, submission_dir / rel):
            copied.append(rel)

    # Write manifest.
    manifest = submission_dir / "MANIFEST.txt"
    timestamp = datetime.now().isoformat(timespec="seconds")
    manifest_lines = [
        f"Submission bundle generated: {timestamp}",
        "",
        "Included files:",
    ]
    manifest_lines.extend(f"- {x}" for x in copied)
    if not summary_files:
        manifest_lines.append("")
        manifest_lines.append("NOTE: No *_summary.json files found in logs/")
        manifest_lines.append("Run at least one LiveKit session and rerun this script.")
    manifest.write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")

    print(f"Submission bundle ready: {submission_dir}")
    print(f"Manifest: {manifest}")


if __name__ == "__main__":
    main()

