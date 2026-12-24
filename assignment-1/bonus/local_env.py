"""A Modal-free stand-in for `assignment.env.Environment`.

It runs commands with `subprocess` inside a throwaway copy of a repository, so
the unchanged `CodeAgent` can work on local projects. It is NOT a security
sandbox: only point it at code and models you trust.
"""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
import tempfile
from pathlib import Path


class LocalEnvironment:
    def __init__(self, repo: str | Path):
        self._root = Path(tempfile.mkdtemp(prefix="agent-workspace-"))
        self.cwd = str(self._root / "testbed")
        shutil.copytree(repo, self.cwd, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
        if not (Path(self.cwd) / ".git").exists():
            for cmd in (["git", "init", "-q"], ["git", "add", "-A"],
                        ["git", "-c", "user.name=agent", "-c", "user.email=agent@local",
                         "commit", "-qm", "baseline"]):
                subprocess.run(cmd, cwd=self.cwd, check=True)
        uname = platform.uname()
        self.system, self.release, self.version, self.machine = (
            uname.system, uname.release, uname.version, uname.machine)

    def execute(self, command, timeout=None, cwd=None, env=None, shell=True, check=False):
        shell = True if shell is None else shell
        try:
            proc = subprocess.run(
                command, shell=shell, cwd=cwd or self.cwd, timeout=timeout or 600,
                env={**os.environ, **(env or {})}, capture_output=True, text=True, check=check,
            )
        except Exception as exc:
            return {"stdout": "", "stderr": str(exc), "output": str(exc), "returncode": -1,
                    "exception_info": f"An error occurred while executing the command: {exc}"}
        return {"stdout": proc.stdout, "stderr": proc.stderr, "output": proc.stdout + proc.stderr,
                "returncode": proc.returncode, "exception_info": ""}

    def stop(self):
        shutil.rmtree(self._root, ignore_errors=True)
