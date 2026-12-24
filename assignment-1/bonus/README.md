# Bonus: the harness on a local DSA practice repo

Runs the Assignment 1 `CodeAgent` with no changes, using `LocalEnvironment` instead of Modal. The agent works on a throwaway git copy of a repo and returns a patch.

```bash
cd assignment-1 && make apply && cd upstream
# Hugging Face Inference Providers (free monthly credits with an HF token):
export OPENAI_BASE_URL=https://router.huggingface.co/v1 OPENAI_API_KEY=$HF_TOKEN OPENAI_MODEL=deepseek-ai/DeepSeek-V3.2
uv run python ../bonus/run_local.py --repo ../bonus/tasks/dsa-min-window/repo \
    --task-file ../bonus/tasks/dsa-min-window/problem_statement.md
```

To work on your own code, point `--repo` at a folder (for example a `dsa_problems` chapter) and pass `--task "Write tests for X and fix any bugs"`.

`LocalEnvironment` runs commands on your machine, inside a temporary copy of the repo. Use it only with models and code you trust.
