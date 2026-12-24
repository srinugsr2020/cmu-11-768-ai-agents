# Assignment 1: Build an agent harness

The starter code is pinned as a submodule in [`upstream/`](upstream) ([cmu-agents/assignment-1](https://github.com/cmu-agents/assignment-1)). Only my changed files live in [`solution/`](solution), the same layout as the submission ZIP.

```bash
make setup     # uv sync + chess_app submodule (inside upstream/)
make test      # overlay solution/ onto upstream/, then run all offline tests (free)
make collect   # copy files edited inside upstream/src back into solution/
make reset     # discard overlay edits inside upstream/
make bonus     # live run of the bonus DSA task (needs an LLM endpoint)
```

## What's implemented

| Part | TODO | Where | Idea |
|---|---|---|---|
| 1.1 | Prompt and agent state | `base.py` `build_prompt`, `code_agent.py` | `[system, task, (working memory), ...history]`. The history holds each assistant action followed by its linked `tool` observations. The system prompt includes the verbatim `<system_information>` block. |
| 1.2 | ReAct loop | `base.py` `run` | Check the step limit, maybe compact, query the model, append the action, execute its tool calls, repeat until `finished`. A reply with no tool call is kept and followed by a short nudge. |
| 1.3 | Coding tools | `code_agent.py` `execute_tool_calls` | `execute` and `send_message` (which sets `finished`), plus `invoke_skill`. Bad JSON, wrong types and unknown tools become `<error>` observations. Every call gets its own linked observation, even with repeated ids like `call_0`. |
| 1.4 | Skills | `base.py` `load_skills` | One `SKILL.md` per folder. Frontmatter is validated; duplicate or malformed skills raise `ValueError`. Only `name` and `description` go into the system prompt (progressive disclosure). |
| 2 | Context compaction | `base.py` `compact_context` | The model summarizes an old prefix of the history into working memory. The system and task messages stay verbatim, and the latest action stays with all its tool results. Earlier memory is folded into each new summary. |
| 3.1 | `play_move` | `tools.py`, `chess_tools.py`, `chess_agent.py` | Strict schema. At most one board-changing call per response; extra parallel moves are rejected without failing the run. |
| 3.3 | `simulate_move` | same | Takes a FEN and an optional move, and calls `/api/simulate`. |
| 3.4 | `run_python` | same | The code is base64-encoded and run by the sandbox runner. A non-zero exit becomes `<chess_error>`. The live board is re-read after every snippet. |
| 3.5 | Chess skill | `chess_tools.py` `_invoke_skill` | Returns the named skill's full content. |

## Testing

- **Public offline tests:** 15/15 pass.
- **My edge-case tests** ([`tests/`](tests)): 28 more. They cover malformed or duplicate skills, parallel and unknown tool calls, transport errors, a compaction that keeps multi-call actions intact, strict schemas, and `run_python` running the real sandbox runner against a live local chess server.
- **Bonus:** an end-to-end local run (see below).

**Not done: the agent's own task results.** The code above is the harness. The bug fixes themselves must be produced by the agent during a live run; the rules forbid hand-writing the intended fix. These runs need Modal plus an LLM key, so none have run yet:

| Part | What the agent must produce | Workflow target | Graded by |
|---|---|---|---|
| 1 | Chess-app repair: `artifacts/fix.patch` + trajectory | `run-code-agent` | `check-part1` (runs automatically) |
| 2 | Django `django__django-15368` fix with compaction: patch + trajectory | `run-swebench-agent`, `compact_threshold=6000` | `check-swebench` (runs automatically) |
| 2 | Full-context baseline for the token-usage comparison | `run-swebench-agent`, `compact_threshold=0` | then write `artifacts/token-usage-analysis.md` |
| 3 | Games, observation A/B experiment, `run_python` skill run | `run-chess-agent` | game results + `artifacts/observation-experiment.md` |

To run them, add `OPENAI_BASE_URL`, `OPENAI_API_KEY`, `OPENAI_MODEL`, `MODAL_TOKEN_ID` and `MODAL_TOKEN_SECRET` as secrets in the `agent-runs` environment, then start **assignment-1 live agent run** from the Actions tab. Each run uploads its `artifacts/` files.

## Bonus: a DSA practice repair agent

[`bonus/`](bonus) runs the unchanged `CodeAgent` on any local repository, without Modal. It has:

- **`LocalEnvironment`:** runs `subprocess` in a throwaway git copy of the repo. It isn't a security sandbox.
- **`run_local.py`:** works with any OpenAI-compatible endpoint (Hugging Face router, Ollama, OpenRouter).
- **A sample task:** a buggy sliding-window `min_window` in the style of `dsa_problems`.

`test_bonus_offline.py` drives the real loop with scripted model replies. It runs real shell commands: pytest fails, the agent inspects and edits the file, pytest passes, it invokes the `submit-task` skill and writes `patch.txt`. The test then checks that the patch applies to a fresh copy and that its tests pass.
