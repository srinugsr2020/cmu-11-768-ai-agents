# Assignment 1: Build an agent harness

The starter code is pinned as a submodule in [`upstream/`](upstream) ([cmu-agents/assignment-1](https://github.com/cmu-agents/assignment-1)). Only my changed files live in [`solution/`](solution), the same layout as the submission ZIP.

```bash
make setup     # uv sync + chess_app submodule (inside upstream/)
make test      # overlay solution/ onto upstream/, then run the free offline tests
make collect   # copy files edited inside upstream/src back into solution/
make reset     # discard overlay edits inside upstream/
```

Live agent runs need Modal plus an OpenAI-compatible LLM key, and cost money. Add them as secrets in the `agent-runs` environment and run the **assignment-1 live agent run** workflow manually.

See [`bonus/`](bonus) for the harness pointed at a custom task.
