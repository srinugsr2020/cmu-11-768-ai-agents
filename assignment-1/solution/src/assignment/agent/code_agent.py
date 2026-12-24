"""The Part 1 coding agent: fix a software issue and submit a git patch."""

from __future__ import annotations

import json
from typing import Any

from assignment.agent.base import (
    DEFAULT_COMPACTION_KEEP_RECENT_STEPS,
    DEFAULT_COMPACTION_MAX_TOKENS,
    Agent,
    format_tool_output,
)
from assignment.agent.tools import EXECUTE_TOOL, SEND_MESSAGE_TOOL
from assignment.env import Environment

class CodeAgent(Agent):
    """An agent that fixes a software issue and submits a git patch."""

    def __init__(
        self,
        task: str,
        environment: Environment,
        model: str | None = None,
        logs_save_path: str | None = None,
        step_limit: int = 100,
        skills_path: str | None = None,
        auto_stop_environment: bool = True,
        compact_threshold_tokens: int | None = None,
        compaction_keep_recent_steps: int = DEFAULT_COMPACTION_KEEP_RECENT_STEPS,
        compaction_max_tokens: int = DEFAULT_COMPACTION_MAX_TOKENS,
    ):
        super().__init__(
            environment=environment,
            model=model,
            logs_save_path=logs_save_path,
            step_limit=step_limit,
            skills_path=skills_path,
            auto_stop_environment=auto_stop_environment,
            compact_threshold_tokens=compact_threshold_tokens,
            compaction_keep_recent_steps=compaction_keep_recent_steps,
            compaction_max_tokens=compaction_max_tokens,
        )
        self.task = task
        self.submitted_patch = ""

        self.tools.extend([EXECUTE_TOOL, SEND_MESSAGE_TOOL])

        system_information = json.dumps(
            {
                "machine": environment.machine,
                "release": environment.release,
                "system": environment.system,
                "version": environment.version,
            },
            indent=2,
        )
        cwd = getattr(environment, "cwd", None) or "the sandbox working directory"
        self.system_prompt = (
            "You are an autonomous software engineering agent. You solve the "
            "user's task by acting in a sandboxed terminal through tool calls, "
            "one step at a time.\n\n"
            "How to work:\n"
            "1. Explore before editing: locate the relevant code with `ls`, "
            "`grep -rn`, and narrow reads such as `sed -n '1,80p' file`.\n"
            "2. Reproduce the problem with a small script or the existing tests "
            "before changing anything.\n"
            "3. Make the smallest correct change to the source files, keeping "
            "the existing code style.\n"
            "4. Verify the fix by rerunning the reproduction and the relevant "
            "tests. Check edge cases.\n"
            "5. Before each tool call, briefly state what you learned and why "
            "this is the next step.\n\n"
            "Rules:\n"
            "- Every response must contain a tool call until the task is done.\n"
            "- Do not modify existing tests to make them pass.\n"
            "- Commands are non-interactive; keep their output short.\n"
            "- `send_message` ends the session, so use it only once, when the "
            "task is completely finished.\n\n"
            f"The repository is at `{cwd}`.\n\n"
            f"<system_information>\n{system_information}\n</system_information>"
        )
        if self.skills:
            catalog = "\n\n".join(skill["metadata"] for skill in self.skills.values())
            self.system_prompt += (
                "\n\nReusable skills are available. Call `invoke_skill` with a "
                "skill's name to load its full instructions before doing the "
                "work it describes, and follow them in place of your default "
                f"approach.\n\n<skills>\n{catalog}\n</skills>"
            )
        self.task_prompt = (
            "Resolve the following task in the repository.\n\n"
            f"<task>\n{task}\n</task>"
        )

    def execute_tool_calls(
        self, tool_calls: list[dict[str, Any]]
    ) -> list[dict[str, str]]:
        """Execute ``execute`` and ``send_message`` calls in the code sandbox."""

        registered = {tool["function"]["name"] for tool in self.tools}
        observations: list[dict[str, str]] = []
        for call in tool_calls:
            call_id = str(call.get("id", ""))
            function = call.get("function") or {}
            name = function.get("name")

            if self.finished:
                content = _error(
                    "The session already ended with send_message; this call "
                    "was not executed."
                )
            elif name not in registered:
                content = _error(
                    f"Unknown tool {name!r}. Available tools: "
                    f"{', '.join(sorted(registered))}."
                )
            else:
                try:
                    arguments = _parse_arguments(function.get("arguments"))
                    content = self._dispatch(name, arguments)
                except ToolArgumentError as exc:
                    content = _error(str(exc))
            observations.append(
                {"role": "tool", "tool_call_id": call_id, "content": content}
            )
        return observations

    def _dispatch(self, name: str, arguments: dict[str, Any]) -> str:
        if name == "execute":
            return self._execute(arguments)
        if name == "send_message":
            summary = arguments.get("summary")
            if not isinstance(summary, str) or not summary.strip():
                raise ToolArgumentError("send_message needs a non-empty string 'summary'.")
            self.finished = True
            return "Message delivered. The session is complete."
        if name == "invoke_skill":
            skill_name = arguments.get("name")
            if not isinstance(skill_name, str):
                raise ToolArgumentError("invoke_skill needs a string 'name'.")
            skill = self.skills.get(skill_name.strip())
            if skill is None:
                raise ToolArgumentError(
                    f"No skill named {skill_name!r}. Available skills: "
                    f"{', '.join(sorted(self.skills)) or '(none)'}."
                )
            return skill["content"]
        raise ToolArgumentError(f"Tool {name!r} has no executor.")

    def _execute(self, arguments: dict[str, Any]) -> str:
        unexpected = set(arguments) - {"command", "shell", "cwd", "timeout", "env"}
        if unexpected:
            raise ToolArgumentError(
                f"execute got unexpected argument(s): {', '.join(sorted(unexpected))}."
            )
        command = arguments.get("command")
        is_argv = isinstance(command, list) and all(isinstance(a, str) for a in command)
        if not (isinstance(command, str) and command.strip()) and not (is_argv and command):
            raise ToolArgumentError(
                "execute needs 'command' as a non-empty string or a list of strings."
            )

        overrides: dict[str, Any] = {}
        shell = arguments.get("shell")
        if shell is not None:
            if not isinstance(shell, bool):
                raise ToolArgumentError("'shell' must be a boolean.")
            overrides["shell"] = shell
        elif is_argv:
            overrides["shell"] = False
        cwd = arguments.get("cwd")
        if cwd is not None:
            if not isinstance(cwd, str):
                raise ToolArgumentError("'cwd' must be a string path.")
            overrides["cwd"] = cwd
        timeout = arguments.get("timeout")
        if timeout is not None:
            if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
                raise ToolArgumentError("'timeout' must be a positive number of seconds.")
            overrides["timeout"] = timeout
        env = arguments.get("env")
        if env is not None:
            if not isinstance(env, dict) or not all(
                isinstance(k, str) and isinstance(v, str) for k, v in env.items()
            ):
                raise ToolArgumentError("'env' must map variable names to string values.")
            overrides["env"] = env

        result = self.env.execute(command, **overrides)
        observation = {
            "output": result.get("output", ""),
            "returncode": result.get("returncode"),
        }
        if result.get("exception_info"):
            observation["exception_info"] = result["exception_info"]
        return format_tool_output(observation)


class ToolArgumentError(ValueError):
    """A tool call the agent can fix: bad JSON, wrong types, unknown names."""


def _parse_arguments(raw: Any) -> dict[str, Any]:
    if isinstance(raw, dict):
        return raw
    if not isinstance(raw, str):
        raise ToolArgumentError("Tool arguments must be a JSON object string.")
    try:
        arguments = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError as exc:
        raise ToolArgumentError(
            f"Tool arguments are not valid JSON ({exc.msg} at position {exc.pos}). "
            "Resend the call with a JSON object."
        ) from None
    if not isinstance(arguments, dict):
        raise ToolArgumentError("Tool arguments must be a JSON object.")
    return arguments


def _error(message: str) -> str:
    return f"<error>{message}</error>"
