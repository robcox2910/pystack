"""A Pebble program that crashes still shows what it printed first.

Imagine a robot that says "Step one done!" and then trips over. You want
to hear "Step one done!" as well as "Ouch!", so you know how far it got.
Every way of running Pebble in PyStack (the ``pystack pebble`` command,
the PyOS ``pebble`` shell command and the web panel) keeps the printed
text and then shows the error.
"""

import io
import json
from pathlib import Path

import pytest
from py_os.kernel import Kernel
from py_os.syscalls import SyscallNumber

from pystack.cli import main
from pystack.environment import PyStackEnvironment
from pystack.web.app import create_app

CRASHING_PROGRAM = 'print("before")\nlet x = 1 / 0\nprint("after")\n'
BEFORE_LINE = "before"
AFTER_LINE = "after"
ERROR_TEXT = "Division by zero"
EXIT_FAILURE = 1


class TestCliKeepsOutput:
    """``pystack pebble`` shows output printed before a runtime error."""

    def test_output_then_error(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Print the program's output on stdout, then the error on stderr."""
        program = tmp_path / "boom.pbl"
        program.write_text(CRASHING_PROGRAM, encoding="utf-8")
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr("sys.argv", ["pystack", "pebble", str(program)])
        with pytest.raises(SystemExit) as caught:
            main()
        assert caught.value.code == EXIT_FAILURE
        captured = capsys.readouterr()
        assert captured.out == f"{BEFORE_LINE}\n"
        assert ERROR_TEXT in captured.err
        assert AFTER_LINE not in captured.out


class TestEnvironmentOutputStream:
    """``run_pebble_source`` can stream printed text as it happens."""

    def test_output_stream_keeps_text_before_error(self, tmp_path: Path) -> None:
        """Text printed before the crash is already in the stream."""
        env = PyStackEnvironment(db_path=tmp_path)
        stream = io.StringIO()
        try:
            with pytest.raises(Exception, match=ERROR_TEXT):
                env.run_pebble_source(CRASHING_PROGRAM, output=stream)
        finally:
            env.shutdown()
        assert stream.getvalue() == f"{BEFORE_LINE}\n"


class TestShellKeepsOutput:
    """The PyOS ``pebble`` command shows output printed before an error."""

    def test_eval_shows_output_then_error(self, tmp_path: Path) -> None:
        """``pebble eval`` keeps the printed text in front of the error."""
        env = PyStackEnvironment(db_path=tmp_path, os_mode=True)
        try:
            output = env.execute_shell("pebble eval 'print(\"before\") let x = 1 / 0'")
        finally:
            env.shutdown()
        assert output.startswith(f"{BEFORE_LINE}\nError: ")
        assert ERROR_TEXT in output

    def test_run_shows_output_then_error(self, tmp_path: Path) -> None:
        """``pebble run`` keeps the printed text in front of the error."""
        env = PyStackEnvironment(db_path=tmp_path, os_mode=True)
        try:
            kernel = env.kernel
            assert isinstance(kernel, Kernel)
            kernel.syscall(SyscallNumber.SYS_CREATE_FILE, path="/boom.pbl")
            kernel.syscall(
                SyscallNumber.SYS_WRITE_FILE, path="/boom.pbl", data=CRASHING_PROGRAM.encode()
            )
            output = env.execute_shell("pebble run /boom.pbl")
        finally:
            env.shutdown()
        assert output.startswith(f"{BEFORE_LINE}\nError: ")
        assert ERROR_TEXT in output
        assert AFTER_LINE not in output


class TestWebKeepsOutput:
    """The web Pebble panel shows output printed before an error."""

    def test_web_shows_output_then_error(self, tmp_path: Path) -> None:
        """``/api/pebble`` returns the printed text followed by the error."""
        app = create_app(tmp_path)
        try:
            with app.test_client() as client:
                response = client.post(
                    "/api/pebble",
                    data=json.dumps({"source": CRASHING_PROGRAM}),
                    content_type="application/json",
                )
        finally:
            app.extensions["pystack_env"].shutdown()
        data = json.loads(response.data)
        assert data["error"] is True
        assert data["output"].startswith(f"{BEFORE_LINE}\nError: ")
        assert ERROR_TEXT in data["output"]
