"""Chess tool implementations, decoupled from the agent that registers them.

Every function here takes the HTTP client explicitly instead of reading it off
an agent, so the same code can run in the agent process or inside the sandbox
beside the server it talks to.
"""

from __future__ import annotations

import base64
import json
from typing import Any

import httpx

CHESS_PORT = 8000
SANDBOX_RUNNER = "/opt/assignment/sandbox_python.py"
RUN_PYTHON_TIMEOUT_SECONDS = 300


def _parse_arguments(arguments: Any) -> dict[str, Any]:
    """Decode one tool call's raw JSON arguments into an object."""

    if isinstance(arguments, dict):
        return arguments
    if not isinstance(arguments, str):
        raise ValueError("Tool arguments must be a JSON object string.")
    try:
        parsed = json.loads(arguments)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Tool arguments are not valid JSON: {exc.msg}.") from None
    if not isinstance(parsed, dict):
        raise ValueError("Tool arguments must be a JSON object.")
    return parsed


def _chess_error(exc: Exception) -> str:
    """Format a failed tool call as a recoverable observation for the model."""

    if isinstance(exc, httpx.HTTPError):
        message = f"Could not reach the chess server ({type(exc).__name__}: {exc})."
    else:
        message = str(exc) or type(exc).__name__
    return f"<chess_error>{message}</chess_error>"


def _request_state(
    client: httpx.Client, method: str, endpoint: str, **kwargs: Any
) -> dict[str, Any]:
    """Make one chess API request and validate its JSON response."""

    response = client.request(method, endpoint, **kwargs)
    try:
        payload = response.json()
    except ValueError as exc:
        raise RuntimeError(
            f"Chess server returned non-JSON ({response.status_code})."
        ) from exc
    if response.status_code >= 400:
        detail = (
            payload.get("detail", payload) if isinstance(payload, dict) else payload
        )
        raise ValueError(str(detail))
    if not isinstance(payload, dict):
        raise RuntimeError("Chess server response must be a JSON object.")
    return payload


def _simulate_move(client: httpx.Client, arguments: str) -> str:
    """New tool: inspect FEN or simulate one ply without changing the game.

    Takes the raw JSON arguments of one tool call and returns the observation
    to send back, so a bad argument or a server error reaches the model as a
    recoverable ``<chess_error>`` instead of ending the run.
    """
    try:
        args = _parse_arguments(arguments)
        fen = args.get("fen")
        if not isinstance(fen, str) or not fen.strip():
            raise ValueError("simulate_move needs 'fen' as a non-empty string.")
        move = args.get("move")
        if move is not None and not isinstance(move, str):
            raise ValueError("'move' must be a UCI string or null.")
        payload = {"fen": fen.strip(), "move": move.strip() if move else None}
        state = _request_state(client, "POST", "/api/simulate", json=payload)
    except Exception as exc:
        return _chess_error(exc)
    return json.dumps(state)


def _play_move(client: httpx.Client, arguments: str) -> str:
    """Existing tool: play one move as White and return the resulting state.

    Takes the raw JSON arguments of one tool call. Returns the new state, or a
    `<chess_error>` observation if the move could not be played.
    """
    try:
        args = _parse_arguments(arguments)
        move = args.get("move")
        if not isinstance(move, str) or not move.strip():
            raise ValueError("play_move needs 'move' as a non-empty UCI string, e.g. e2e4.")
        state = _request_state(client, "POST", "/api/move", json={"move": move.strip()})
    except Exception as exc:
        return _chess_error(exc)
    return json.dumps(state)


def _run_python(env: Any, port: int, arguments: str) -> str:
    """New tool: run Python with access to the existing registered tools.

    The snippet runs inside the sandbox, which already has the tool
    implementations and the chess server, so code the model wrote never
    executes in the agent process.
    """
    try:
        args = _parse_arguments(arguments)
        code = args.get("code")
        if not isinstance(code, str) or not code.strip():
            raise ValueError("run_python needs 'code' as a non-empty string.")
        port = int(port)
    except Exception as exc:
        return _chess_error(exc)

    encoded = base64.b64encode(code.encode("utf-8")).decode("ascii")
    try:
        result = env.execute(
            f"python {SANDBOX_RUNNER} {port} {encoded}",
            timeout=RUN_PYTHON_TIMEOUT_SECONDS,
        )
    except Exception as exc:
        return _chess_error(exc)

    if result.get("returncode") != 0:
        detail = (
            result.get("exception_info")
            or result.get("stderr")
            or result.get("output")
            or f"exit code {result.get('returncode')}"
        )
        return f"<chess_error>The Python sandbox failed: {detail}</chess_error>"
    stdout = result.get("stdout")
    return (stdout if stdout is not None else result.get("output", "")).strip()


def _invoke_skill(skills: dict[str, dict[str, str]], arguments: str) -> str:
    """Existing tool: load one skill's instructions into the conversation."""
    try:
        args = _parse_arguments(arguments)
        name = args.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("invoke_skill needs 'name' as a non-empty string.")
        skill = skills.get(name.strip())
        if skill is None:
            available = ", ".join(sorted(skills)) or "(none)"
            raise ValueError(f"No skill named {name!r}. Available skills: {available}.")
    except Exception as exc:
        return _chess_error(exc)
    return skill["content"]


def _game_state(client: httpx.Client, reset: bool = False) -> dict:
    """Read the live game, or start a new one and read the opening position."""

    method, endpoint = ("POST", "/api/reset") if reset else ("GET", "/api/state")
    return _request_state(client, method, endpoint)
