# CMU 11-768 AI Agents: study notes and assignments

Personal study repo for [CMU 11-768 AI Agents (Fall 2026)](https://www.cmu-agents.com/). It holds visual lecture notes and my assignment work. It is not affiliated with CMU or the course staff.

## Lecture notes

| # | Lecture | Notes | Recording |
|---|---|---|---|
| 1 | What are agents and how do they work? | [Open notes](https://srinugsr2020.github.io/cmu-11-768-ai-agents/lecture-01-what-is-an-agent.html) · [term guide](https://srinugsr2020.github.io/cmu-11-768-ai-agents/lecture-01-terms.html) · [review](lectures/lecture-01-review.md) | [YouTube](https://www.youtube.com/watch?v=UwfjzyLnvMg) |
| 2 | Agent Capabilities 1: Tool use for language model agents | [Open notes](https://srinugsr2020.github.io/cmu-11-768-ai-agents/lecture-02-tool-use.html) · [term guide](https://srinugsr2020.github.io/cmu-11-768-ai-agents/lecture-02-terms.html) | [YouTube](https://www.youtube.com/watch?v=jXChFB4JSyw) |
| 3 | Context Management for Long-Context Agents | [Open notes](https://srinugsr2020.github.io/cmu-11-768-ai-agents/lecture-03-long-context.html) · [term guide](https://srinugsr2020.github.io/cmu-11-768-ai-agents/lecture-03-terms.html) | [YouTube](https://www.youtube.com/watch?v=AiwCCvFW1uE) |

The notes are published to GitHub Pages, where the ▶ timestamp buttons play inline. Opened from disk, they open YouTube in a new tab instead.

## Assignments

- [Assignment 1: Harness](assignment-1/): a ReAct coding agent, context compaction, and a chess agent with programmatic tool calling.

## Environments

- **Codespaces**: click **Code → Codespaces → Create**. `.devcontainer/` installs uv, the submodules and dependencies.
- **CI** (`assignment-1-tests`): runs the free offline tests on every push.
- **`agent-runs` environment**: holds the LLM and Modal secrets for the manual, billable `assignment-1-live` workflow.
- **`github-pages` environment**: publishes `lectures/`.
