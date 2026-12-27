# CMU 11-768 AI Agents: study notes and assignments

Personal study repo for [CMU 11-768 AI Agents (Fall 2026)](https://www.cmu-agents.com/). It holds visual lecture notes and my assignment work. It is not affiliated with CMU or the course staff.

## Lecture notes

Start at the [study dashboard](https://srinugsr2020.github.io/cmu-11-768-ai-agents/): it lists each lecture with your saved progress, a search across every term, and the lectures still to come.

| # | Lecture | Notes | Recording |
|---|---|---|---|
| 1 | Course Overview: What Is an Agent? | [Open notes](https://srinugsr2020.github.io/cmu-11-768-ai-agents/01-what-is-an-agent/) · [term guide](https://srinugsr2020.github.io/cmu-11-768-ai-agents/01-what-is-an-agent/terms.html) · [review](lectures/01-what-is-an-agent/review.md) | [YouTube](https://www.youtube.com/watch?v=UwfjzyLnvMg) |
| 2 | Agent Capabilities 1: Tool Use | [Open notes](https://srinugsr2020.github.io/cmu-11-768-ai-agents/02-tool-use/) · [term guide](https://srinugsr2020.github.io/cmu-11-768-ai-agents/02-tool-use/terms.html) | [YouTube](https://www.youtube.com/watch?v=jXChFB4JSyw) |
| 3 | Agent Capabilities 2: Context Management for Long-Context Agents | [Open notes](https://srinugsr2020.github.io/cmu-11-768-ai-agents/03-long-context/) · [term guide](https://srinugsr2020.github.io/cmu-11-768-ai-agents/03-long-context/terms.html) | [YouTube](https://www.youtube.com/watch?v=AiwCCvFW1uE) |
| 4 | Agent Capabilities 3: Skills and Memory | [Open notes](https://srinugsr2020.github.io/cmu-11-768-ai-agents/04-skills-and-memory/) · [term guide](https://srinugsr2020.github.io/cmu-11-768-ai-agents/04-skills-and-memory/terms.html) | [YouTube](https://www.youtube.com/watch?v=6zigF2a-2Pw) |

The notes are published to GitHub Pages, where the ▶ timestamp buttons play inline. Opened from disk, they open YouTube in a new tab instead.

### Adding a lecture

Each lecture gets its own folder, `lectures/NN-slug/`, holding:

- `index.html`: the step-by-step notes. Cards are reachable as `#card-N`.
- `terms.html`: the term guide. Copy the shared style and script blocks from an existing guide and change only `CONFIG`. Each term is an `<article class="term" id data-title data-keywords>`, reachable as `terms.html#<id>`.
- `review.md` (optional): the fact-check report.

Link between pages with relative paths (`terms.html`, `../index.html` for the dashboard). Then add the lecture to `LECTURES` in `scripts/build_dashboard.py` (title, summary, key ideas, video, slides and progress keys), remove it from `UPCOMING`, and run `python3 scripts/build_dashboard.py`. It rebuilds `lectures/index.html`, including the term search index and card counts, from the lecture folders.

The old flat URLs (`lecture-01-what-is-an-agent.html`, `lecture-01-terms.html`, …) are kept as redirect stubs that preserve the `#` fragment, so older links still work.

## Assignments

- [Assignment 1: Harness](assignment-1/): a ReAct coding agent, context compaction, and a chess agent with programmatic tool calling.

## Environments

- **Codespaces**: click **Code → Codespaces → Create**. `.devcontainer/` installs uv, the submodules and dependencies.
- **CI** (`assignment-1-tests`): runs the free offline tests on every push.
- **`agent-runs` environment**: holds the LLM and Modal secrets for the manual, billable `assignment-1-live` workflow.
- **`github-pages` environment**: publishes `lectures/`.
