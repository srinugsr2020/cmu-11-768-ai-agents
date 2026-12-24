"""Run the Assignment 1 CodeAgent on a local repository, without Modal.

Works with any OpenAI-compatible endpoint, for example:
  Hugging Face:  OPENAI_BASE_URL=https://router.huggingface.co/v1  OPENAI_API_KEY=$HF_TOKEN
                 OPENAI_MODEL=deepseek-ai/DeepSeek-V3.2
  Ollama:        OPENAI_BASE_URL=http://localhost:11434/v1  OPENAI_API_KEY=ollama
                 OPENAI_MODEL=qwen2.5-coder:7b

Example (from assignment-1/upstream, after `make apply`):
  uv run python ../bonus/run_local.py --repo ../bonus/tasks/dsa-min-window/repo \
      --task-file ../bonus/tasks/dsa-min-window/problem_statement.md
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from assignment.agent import CodeAgent  # noqa: E402
from local_env import LocalEnvironment  # noqa: E402

UPSTREAM = Path(__file__).resolve().parents[1] / "upstream"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", required=True, help="Repository to copy and work on")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--task")
    group.add_argument("--task-file")
    parser.add_argument("--model", default=None, help="Defaults to $OPENAI_MODEL")
    parser.add_argument("--steps", type=int, default=40)
    parser.add_argument("--compact-threshold", type=int, default=None)
    parser.add_argument("--skills", default=str(UPSTREAM / "tasks" / "code-skills"))
    parser.add_argument("--trajectory", default="artifacts/bonus-trajectory.json")
    parser.add_argument("--patch", default="artifacts/bonus.patch")
    args = parser.parse_args()

    task = args.task or Path(args.task_file).read_text()
    env = LocalEnvironment(args.repo)
    agent = CodeAgent(task, env, model=args.model, logs_save_path=args.trajectory,
                      step_limit=args.steps, skills_path=args.skills,
                      compact_threshold_tokens=args.compact_threshold,
                      auto_stop_environment=False)
    try:
        agent.run()
        patch = env.execute("cat patch.txt")["output"]
        Path(args.patch).parent.mkdir(parents=True, exist_ok=True)
        Path(args.patch).write_text(patch)
        print(f"[bonus] finished in {agent.steps_taken} steps; patch saved to {args.patch}")
    finally:
        env.stop()


if __name__ == "__main__":
    main()
