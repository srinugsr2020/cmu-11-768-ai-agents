# AI usage

- **GitHub Copilot (agent mode):** I asked it to implement this assignment.
  - It read `ASSIGNMENT.md`, the starter code and the public tests.
  - It implemented the TODOs in `src/assignment/agent/` (`base.py`, `code_agent.py`, `tools.py`, `chess_tools.py`, `chess_agent.py`).
  - It wrote the extra offline tests in `tests/` and the bonus local runner in `bonus/`.
  - It ran the offline tests, and a separate Copilot code-review agent reviewed the diff.
- **My role:** I reviewed the code, so that I can explain each design choice (prompt layout, loop, compaction split, parallel-move policy, `run_python` flow).
- **Not yet done:** no live LLM or Modal runs yet, so the `artifacts/` files have not been generated.
