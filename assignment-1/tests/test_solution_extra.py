"""Extra offline checks for edge cases the public tests do not cover.

Run from assignment-1/upstream after `make apply` (``make test-extra``).
"""

from __future__ import annotations

import json
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import httpx
import pytest
import uvicorn
from openai.types.chat import ChatCompletion

from assignment.agent import ChessAgent, CodeAgent, StepLimitError
from assignment.agent.chess_tools import _run_python, _simulate_move
from assignment.agent.tools import (
    INVOKE_SKILL_TOOL,
    PLAY_MOVE_TOOL,
    RUN_PYTHON_TOOL,
    SIMULATE_MOVE_TOOL,
)

UPSTREAM = Path(__file__).resolve().parents[1] / "upstream"


class FakeEnv:
    cwd = "/testbed"
    system, release, version, machine = "Linux", "6.1", "#1 SMP", "x86_64"

    def __init__(self, outputs=None):
        self.commands, self.kwargs, self.outputs = [], [], outputs or {}

    def execute(self, command, **kwargs):
        self.commands.append(command)
        self.kwargs.append(kwargs)
        return {"output": self.outputs.get(command, "") if isinstance(command, str) else "", "returncode": 0, "exception_info": ""}


@pytest.fixture(autouse=True)
def creds(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "k")
    monkeypatch.setenv("OPENAI_BASE_URL", "http://localhost:0/v1")


def completion(message):
    return ChatCompletion.model_validate(
        {"id": "x", "object": "chat.completion", "created": 0, "model": "m",
         "choices": [{"index": 0, "finish_reason": "stop", "message": message}]}
    )


def call(call_id, name, args):
    raw = args if isinstance(args, str) else json.dumps(args)
    return {"id": call_id, "type": "function", "function": {"name": name, "arguments": raw}}


def write_skill(root: Path, folder: str, text: str):
    (root / folder).mkdir(parents=True)
    (root / folder / "SKILL.md").write_text(text)


# ---------------------------------------------------------------- Part 1 ---

def test_system_prompt_has_verbatim_system_information_and_no_submission_hints():
    agent = CodeAgent("t", FakeEnv(), model="m")
    expected = (
        "<system_information>\n{\n"
        '  "machine": "x86_64",\n  "release": "6.1",\n'
        '  "system": "Linux",\n  "version": "#1 SMP"\n'
        "}\n</system_information>"
    )
    assert expected in agent.system_prompt
    prompt = json.dumps(agent.build_prompt())
    assert "patch.txt" not in prompt and "invoke_skill" not in prompt
    assert [t["function"]["name"] for t in agent.tools] == ["execute", "send_message"]


def test_parallel_calls_each_get_linked_observation_and_send_message_finishes():
    env = FakeEnv({"ls": "a.py\n"})
    agent = CodeAgent("t", env, model="m")
    out = agent.execute_tool_calls([
        call("call_0", "execute", {"command": "ls"}),
        call("call_0", "execute", {"command": ["echo", "hi"]}),
        call("c2", "send_message", {"summary": "done"}),
        call("c3", "execute", {"command": "rm -rf /"}),
    ])
    assert [m["tool_call_id"] for m in out] == ["call_0", "call_0", "c2", "c3"]
    assert "a.py" in out[0]["content"] and "<returncode>0</returncode>" in out[0]["content"]
    assert env.kwargs[1] == {"shell": False}, "argv lists run without a shell"
    assert agent.finished and "<error>" in out[3]["content"]
    assert env.commands == ["ls", ["echo", "hi"]]


@pytest.mark.parametrize("args", ['["ls"]', '{"command": 5}', '{"command": "ls", "timeout": "x"}',
                                  '{"command": "ls", "bogus": 1}', '{"command": ""}'])
def test_bad_execute_arguments_are_recoverable(args):
    env = FakeEnv()
    agent = CodeAgent("t", env, model="m")
    out = agent.execute_tool_calls([call("c", "execute", args)])
    assert out[0]["content"].startswith("<error>") and env.commands == []


def test_invoke_skill_only_when_registered_and_returns_full_body(tmp_path):
    write_skill(tmp_path, "s", "---\nname: hello\ndescription: say hi\n---\n\nRun echo hi\n")
    agent = CodeAgent("t", FakeEnv(), model="m", skills_path=str(tmp_path))
    assert agent.tools[0] == INVOKE_SKILL_TOOL
    assert "name: hello\ndescription: say hi" in agent.system_prompt
    assert "Run echo hi" not in agent.system_prompt
    good, bad = agent.execute_tool_calls([call("a", "invoke_skill", {"name": "hello"}),
                                          call("b", "invoke_skill", {"name": "nope"})])
    assert "Run echo hi" in good["content"] and bad["content"].startswith("<error>")

    plain = CodeAgent("t", FakeEnv(), model="m")
    assert plain.execute_tool_calls([call("a", "invoke_skill", {"name": "hello"})])[0][
        "content"].startswith("<error>")


@pytest.mark.parametrize("files", [
    {"a": "---\nname: x\ndescription: one\n---\n", "b": "---\nname: x\ndescription: two\n---\n"},
    {"a": "no frontmatter here"},
    {"a": "---\nname: x\n"},
    {"a": "---\nname: [unclosed\ndescription: d\n---\n"},
    {"a": "---\ndescription: missing name\n---\n"},
    {"a": "---\nname: x\ndescription: ''\n---\n"},
])
def test_duplicate_or_malformed_skills_raise(tmp_path, files):
    for folder, text in files.items():
        write_skill(tmp_path, folder, text)
    with pytest.raises(ValueError):
        CodeAgent("t", FakeEnv(), model="m", skills_path=str(tmp_path))


def test_missing_skills_path_raises(tmp_path):
    with pytest.raises(ValueError):
        CodeAgent("t", FakeEnv(), model="m", skills_path=str(tmp_path / "missing"))


def test_text_only_reply_is_kept_and_nudged_then_send_message_finishes(tmp_path):
    agent = CodeAgent("t", FakeEnv(), model="m", logs_save_path=str(tmp_path / "t.json"))
    replies = [{"role": "assistant", "content": "thinking out loud"},
               {"role": "assistant", "content": None,
                "tool_calls": [call("c", "send_message", {"summary": "ok"})]}]
    seen = []
    agent.client.chat.completions.create = lambda **kw: (seen.append(kw), completion(replies[len(seen) - 1]))[1]
    agent.run()
    assert agent.finished and agent.steps_taken == 2
    roles = [m["role"] for m in seen[1]["messages"]]
    assert roles == ["system", "user", "assistant", "user"]
    assert json.loads((tmp_path / "t.json").read_text())["responses"]


# ---------------------------------------------------------------- Part 2 ---

def test_compaction_keeps_every_tool_result_of_the_recent_action():
    agent = CodeAgent("t", FakeEnv(), model="m", compact_threshold_tokens=1)
    actions = [
        {"role": "assistant", "content": None, "tool_calls": [call("old", "execute", {"command": "cat big"})]},
        {"role": "assistant", "content": None, "tool_calls": [call("r1", "execute", {"command": "ls"}),
                                                              call("r2", "execute", {"command": "pwd"})]},
        {"role": "assistant", "content": None, "tool_calls": [call("n", "execute", {"command": "true"})]},
    ]
    i = 0
    def create(**kw):
        nonlocal i
        if "tools" not in kw:
            return completion({"role": "assistant", "content": "MEMORY"})
        i += 1
        return completion(actions[i - 1])
    agent.client.chat.completions.create = create
    agent.step_limit = 3
    with pytest.raises(StepLimitError):
        agent.run()
    prompt = agent.build_prompt()
    ids = [m.get("tool_call_id") for m in prompt if m["role"] == "tool"]
    assert "old" not in json.dumps(prompt) and "MEMORY" in json.dumps(prompt)
    assert {"r1", "r2"} <= set(ids)
    assert prompt[0]["content"] == agent.system_prompt and prompt[1]["content"] == agent.task_prompt


# ---------------------------------------------------------------- Part 3 ---

STATE = {"status": "White to move", "turn": "white", "in_check": False, "game_over": False,
         "fen": "f0", "squares": {}, "history": [], "legal_moves": ["e2e4", "d2d4"]}


def chess_agent(handler, **kw):
    client = httpx.Client(base_url="http://c", transport=httpx.MockTransport(handler))
    env = type("E", (FakeEnv,), {"server_url": "http://c"})()
    return ChessAgent(env, model="m", http_client=client, auto_stop_environment=False, **kw), client


def test_only_one_parallel_move_is_played():
    played = []
    def handler(req):
        if req.url.path == "/api/move":
            played.append(json.loads(req.content)["move"])
            return httpx.Response(200, json={**STATE, "fen": "f1"})
        return httpx.Response(200, json=STATE)
    agent, _ = chess_agent(handler)
    out = agent.execute_tool_calls([call("a", "play_move", {"move": "e2e4"}),
                                    call("b", "play_move", {"move": "d2d4"})])
    assert played == ["e2e4"] and "<chess_error>" in out[1]["content"]
    assert [m["tool_call_id"] for m in out] == ["a", "b"]


def test_transport_failure_and_unregistered_tools_are_recoverable():
    def handler(req):
        if req.url.path == "/api/move":
            raise httpx.ConnectError("boom")
        return httpx.Response(200, json=STATE)
    agent, _ = chess_agent(handler)
    out = agent.execute_tool_calls([call("a", "play_move", {"move": "e2e4"}),
                                    call("b", "simulate_move", {"fen": "f0", "move": None}),
                                    call("c", "play_move", '{"move": 4}')])
    assert all("<chess_error>" in m["content"] for m in out)
    assert agent.last_state == STATE and not agent.finished


def test_game_over_sets_finished():
    def handler(req):
        if req.url.path == "/api/move":
            return httpx.Response(200, json={**STATE, "game_over": True, "status": "White wins"})
        return httpx.Response(200, json=STATE)
    agent, _ = chess_agent(handler)
    agent.execute_tool_calls([call("a", "play_move", {"move": "e2e4"})])
    assert agent.finished


def test_programmatic_tools_are_registered_and_schemas_are_strict():
    agent, _ = chess_agent(lambda req: httpx.Response(200, json=STATE), programmatic_tools=True)
    assert agent.tools == [PLAY_MOVE_TOOL, SIMULATE_MOVE_TOOL, RUN_PYTHON_TOOL]
    for tool in (PLAY_MOVE_TOOL, SIMULATE_MOVE_TOOL, RUN_PYTHON_TOOL):
        params = tool["function"]["parameters"]
        assert tool["function"]["strict"] is True and params["additionalProperties"] is False
        assert sorted(params["required"]) == sorted(params["properties"])


@pytest.mark.parametrize("args", ['{"fen": 1}', '[]', '{bad', '{"fen": "x", "move": 3}', '{}'])
def test_simulate_move_argument_errors(args):
    client = httpx.Client(base_url="http://c", transport=httpx.MockTransport(
        lambda req: httpx.Response(200, json=STATE)))
    assert _simulate_move(client, args).startswith("<chess_error>")


def test_run_python_reports_sandbox_failure_and_passes_runner_json():
    class Env:
        def __init__(self, result):
            self.result, self.commands = result, []
        def execute(self, command, **kwargs):
            self.commands.append(command)
            return self.result
    ok = Env({"stdout": '{"stdout": "hi", "stderr": "", "error": null}', "output": "", "returncode": 0})
    assert _run_python(ok, 8000, json.dumps({"code": "print('hi')"})) == ok.result["stdout"]
    assert ok.commands[0].startswith("python /opt/assignment/sandbox_python.py 8000 ")
    bad = Env({"stdout": "", "stderr": "No such file", "output": "", "returncode": 2, "exception_info": ""})
    assert _run_python(bad, 8000, json.dumps({"code": "x"})).startswith("<chess_error>")
    assert _run_python(ok, 8000, '{"code": 5}').startswith("<chess_error>")


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def live_server():
    sys.path.insert(0, str(UPSTREAM / "chess_app" / "src"))
    from assignment.chess_server import create_app
    port = free_port()
    server = uvicorn.Server(uvicorn.Config(create_app(), host="127.0.0.1", port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    for _ in range(100):
        if server.started:
            break
        time.sleep(0.05)
    yield port
    server.should_exit = True
    thread.join(5)


class LocalSandbox:
    """Runs the real sandbox runner locally, pointing it at the local chess_tools."""

    def __init__(self, port):
        self.server_url = f"http://127.0.0.1:{port}"
        self.cwd = "/"
        self.system = self.release = self.version = self.machine = "x"

    def execute(self, command, **kwargs):
        runner = UPSTREAM / "src" / "assignment" / "sandbox_python.py"
        tools_dir = UPSTREAM / "src" / "assignment" / "agent"
        _, _, port, code = command.split(" ")
        proc = subprocess.run(
            [sys.executable, "-c",
             f"import sys; sys.path.insert(0, {str(tools_dir)!r}); sys.argv={['x', port, code]!r}; "
             f"exec(open({str(runner)!r}).read())"],
            capture_output=True, text=True, timeout=60,
        )
        return {"stdout": proc.stdout, "stderr": proc.stderr, "output": proc.stdout + proc.stderr,
                "returncode": proc.returncode, "exception_info": ""}


def test_run_python_end_to_end_with_real_server(live_server):
    env = LocalSandbox(live_server)
    client = httpx.Client(base_url=env.server_url, timeout=10)
    agent = ChessAgent(env, model="m", http_client=client, auto_stop_environment=False,
                       programmatic_tools=True, python_sandbox_port=live_server)
    start_fen = agent.last_state["fen"]
    code = (
        "s = simulate_move(" + json.dumps(start_fen) + ")\n"
        "best = sorted(s['legal_moves'])[0]\n"
        "after = simulate_move(s['fen'], best)\n"
        "print('candidates', len(s['legal_moves']), 'turn after', after['turn'])\n"
        "play_move(best)\n"
    )
    out = agent.execute_tool_calls([call("p", "run_python", {"code": code}),
                                    call("q", "play_move", {"move": "e2e4"})])
    runner = json.loads(out[0]["content"].split("\n<chess_state>")[0])
    assert runner["error"] is None and "candidates 20 turn after black" in runner["stdout"]
    assert agent.last_state["fen"] != start_fen and "<chess_state>" in out[0]["content"]
    assert "<chess_error>" in out[1]["content"], "a second move in the same response is rejected"

    crash = agent.execute_tool_calls([call("r", "run_python", {"code": "play_move('a1a1')"})])
    assert json.loads(crash[0]["content"].split("\n<chess_state>")[0])["error"].startswith("RuntimeError")


def test_compaction_keeps_latest_tool_step_even_after_a_text_only_reply():
    agent = CodeAgent("t", FakeEnv(), model="m", compact_threshold_tokens=1)
    agent.history = [
        {"role": "assistant", "content": None, "tool_calls": [call("a", "execute", {"command": "ls"})]},
        {"role": "tool", "tool_call_id": "a", "content": "old"},
        {"role": "assistant", "content": None, "tool_calls": [call("b", "execute", {"command": "pwd"})]},
        {"role": "tool", "tool_call_id": "b", "content": "recent"},
        {"role": "assistant", "content": "thinking"},
        {"role": "user", "content": "nudge"},
    ]
    agent.client.chat.completions.create = lambda **kw: completion({"role": "assistant", "content": "MEM"})
    assert agent.maybe_compact_context()
    text = json.dumps(agent.build_prompt())
    assert '"tool_call_id": "b"' in text and "recent" in text and '"tool_call_id": "a"' not in text


def test_failed_reread_after_run_python_blocks_further_moves():
    moves = []
    def handler(req):
        if req.url.path == "/api/state":
            raise httpx.ConnectError("down")
        if req.url.path == "/api/move":
            moves.append(1)
        return httpx.Response(200, json=STATE)
    agent, _ = chess_agent(handler, programmatic_tools=True)
    class Env(FakeEnv):
        def execute(self, command, **kw):
            return {"stdout": '{"stdout": "", "stderr": "", "error": null}', "returncode": 0}
    agent.env = Env()
    out = agent.execute_tool_calls([call("a", "run_python", {"code": "play_move('e2e4')"}),
                                    call("b", "play_move", {"move": "d2d4"})])
    assert moves == [] and "<chess_error>" in out[1]["content"]
