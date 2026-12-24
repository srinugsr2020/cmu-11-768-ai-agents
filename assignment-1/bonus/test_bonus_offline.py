"""End-to-end offline run of the bonus: the real CodeAgent loop, real shell
commands in a LocalEnvironment, and a scripted model standing in for the LLM."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from openai.types.chat import ChatCompletion

sys.path.insert(0, str(Path(__file__).resolve().parent))

from assignment.agent import CodeAgent  # noqa: E402
from local_env import LocalEnvironment  # noqa: E402

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE / "tasks" / "dsa-min-window"
SKILLS = HERE.parent / "upstream" / "tasks" / "code-skills"

FIX = """import re, pathlib
p = pathlib.Path('min_window.py')
s = p.read_text()
s = s.replace('    missing = len(need)\\n', '    missing = len(t)\\n')
s = s.replace('            if need[ch] == 0:\\n                missing -= 1', '            if need[ch] >= 0:\\n                missing -= 1')
s = s.replace('            left += 1\\n            break\\n', '            left += 1\\n')
p.write_text(s)
"""

SCRIPT = [
    ("execute", {"command": "python -m pytest -q 2>&1 | tail -5"}),
    ("execute", {"command": "nl -ba min_window.py | sed -n '1,40p'"}),
    ("execute", {"command": ["python", "-c", FIX], "shell": False}),
    ("execute", {"command": "python -m pytest -q 2>&1 | tail -3"}),
    ("invoke_skill", {"name": "submit-task"}),
    ("execute", {"command": "git diff -- min_window.py > patch.txt"}),
    ("execute", {"command": "cat patch.txt"}),
    ("send_message", {"summary": "Fixed min_window: count every required char, and keep shrinking."}),
]


def completion(name, arguments, i):
    return ChatCompletion.model_validate({
        "id": f"s{i}", "object": "chat.completion", "created": 0, "model": "scripted",
        "choices": [{"index": 0, "finish_reason": "tool_calls", "message": {
            "role": "assistant", "content": f"Step {i}: {name}",
            "tool_calls": [{"id": f"call_{i}", "type": "function",
                            "function": {"name": name, "arguments": json.dumps(arguments)}}]}}],
    })


def test_agent_repairs_dsa_problem_locally(monkeypatch, tmp_path):
    monkeypatch.setenv("OPENAI_API_KEY", "offline")
    monkeypatch.setenv("OPENAI_BASE_URL", "http://localhost:0/v1")
    env = LocalEnvironment(TASK_DIR / "repo")
    agent = CodeAgent((TASK_DIR / "problem_statement.md").read_text(), env, model="scripted",
                      skills_path=str(SKILLS), logs_save_path=str(tmp_path / "t.json"),
                      auto_stop_environment=False, step_limit=len(SCRIPT))
    calls = []
    agent.client.chat.completions.create = lambda **kw: (
        calls.append(kw), completion(*SCRIPT[len(calls) - 1], len(calls)))[1]
    try:
        agent.run()
        assert agent.finished and agent.steps_taken == len(SCRIPT)

        observations = [m["content"] for m in agent.build_prompt() if m["role"] == "tool"]
        assert "failed" in observations[0] and "passed" in observations[3]
        assert "patch.txt" not in calls[0]["messages"][0]["content"]
        assert "Create the patch file" in observations[4]

        patch = env.execute("cat patch.txt")["output"]
        assert patch.startswith("diff --git a/min_window.py b/min_window.py")
        fresh = tmp_path / "fresh"
        subprocess.run(["cp", "-R", str(TASK_DIR / "repo"), str(fresh)], check=True)
        subprocess.run(["git", "apply", "-"], input=patch, text=True, cwd=fresh, check=True)
        result = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                                cwd=fresh, capture_output=True, text=True)
        assert result.returncode == 0, result.stdout
    finally:
        env.stop()
