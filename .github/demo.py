"""Run the built-in report example and record the result for AI Coordinator."""

import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess


TARGET = "report/demo_report.py"
REPORT_SHA256 = "c0dbb721b02301ca87f5e5cd4aa5d92cb9243403c214d62ea6965288d6c5f089"
OLD_TITLE = "Демо сделки общо"
NEW_TITLE = "Общ брой демо сделки"
INSTRUCTION = f"Преименувай колоната „{OLD_TITLE}“ на „{NEW_TITLE}“."


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def main():
    raw = base64.b64decode(os.environ["COORDINATOR_TASK_B64"], validate=True)
    approval = hashlib.sha256(raw).hexdigest()
    pilot = approval[:20]
    if approval != os.environ["COORDINATOR_APPROVAL"] or pilot != os.environ["COORDINATOR_PILOT_ID"]:
        raise SystemExit("Invalid approval")

    task = json.loads(raw)
    repo = os.environ["GITHUB_REPOSITORY"]
    head = git("rev-parse", "HEAD")
    expected = {
        "schema": "coordinator_task.v3", "kind": "demo_rename_column",
        "target": TARGET, "mode": "simulated", "instruction": INSTRUCTION,
        "max_cycles": 1, "repo": repo, "base_commit": head,
    }
    if any(task.get(key) != value for key, value in expected.items()):
        raise SystemExit("This workflow only runs the built-in demo on the approved commit")

    branch = f"refs/heads/ai-coordinator/task-{pilot}"
    if git("ls-remote", "--refs", "origin", branch):
        return

    report = Path(TARGET)
    if hashlib.sha256(report.read_bytes()).hexdigest() != REPORT_SHA256:
        raise SystemExit("Unexpected sample report version")
    report.write_text(report.read_text(encoding="utf-8").replace(OLD_TITLE, NEW_TITLE, 1), encoding="utf-8")
    result = {
        **expected, "schema": "coordinator_result.v1", "status": "done",
        "task_id": task["task_id"], "pilot_id": pilot, "approval_sha256": approval,
        "models": task["models"], "old_title": OLD_TITLE, "new_title": NEW_TITLE,
        "change_summary": f"„{OLD_TITLE}“ → „{NEW_TITLE}“",
        "review": {"verdict": "approve", "checks": [{"name": "Проверен примерен отчет", "ok": True}],
                   "reason": "Преименувана е една колона в примерния отчет."},
        "cost": {"units": 0, "eur": "0.0000", "basis": "симулирано"},
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "run_url": f"{os.environ['GITHUB_SERVER_URL']}/{repo}/actions/runs/{os.environ['GITHUB_RUN_ID']}",
    }
    output = Path(f"ai-coordinator/results/{pilot}.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    git("add", "--", TARGET, str(output))
    git("-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
        "commit", "-m", f"AI Coordinator demo {pilot}")
    git("push", "origin", f"HEAD:{branch}")


if __name__ == "__main__":
    main()
