"""Tests for the PyCPU plugin: the Pebble ``cpu`` module and the ``cockpit`` command.

PyCPU is a computer built from NAND gates. The plugin lets a Pebble program hand
another Pebble program to that computer, and opens the Cockpit, PyCPU's web page
for watching the gates work.
"""

import socket
import time
import urllib.error
import urllib.request
from collections.abc import Iterator
from pathlib import Path

import pytest
from pycpu.__main__ import ADDRESS_BITS, PORT
from pynet.loop import Event

from pystack.environment import PyStackEnvironment
from pystack.plugins import cpu_plugin
from pystack.plugins.cpu_plugin import START_TIMEOUT_SECONDS, CPUPlugin
from pystack.plugins.registry import PluginRegistry

SMALL_ADDRESS_BITS = 6  # 64 words of memory: quick to build, as PyCPU's own tests do
SMALL_MAX_STEPS = 1000
DEFAULT_MAX_STEPS = 1_000_000
OK = 200
REQUEST_SECONDS = 5.0
TINY_TIMEOUT = 0.2
QUICK_SECONDS = 5.0
STALLED_ERROR = "error: the Cockpit did not start in time"
ADDRESS_PREFIX = "http://127.0.0.1:"
STILL_RUNNING = f"The program was still running after {SMALL_MAX_STEPS} steps"


def _run(plugin: CPUPlugin, source: str) -> object:
    """Call the plugin's ``cpu_run`` the way Pebble does."""
    return plugin.cpu_run([source])


def _small_plugin() -> CPUPlugin:
    """Return a plugin with a tiny Cockpit, a free port and a short step limit."""
    plugin = CPUPlugin()
    plugin.port = 0
    plugin.address_bits = SMALL_ADDRESS_BITS
    plugin.start_example = None
    plugin.max_steps = SMALL_MAX_STEPS
    return plugin


def _cockpit(plugin: CPUPlugin) -> str:
    """Run the plugin's ``cockpit`` shell command and return what it says."""
    commands = {c.name: c.handler for c in plugin.shell_commands()}
    return commands["cockpit"]([])


def _address(message: str) -> str:
    """Return the address the Cockpit message points at."""
    return message.rsplit(" ", 1)[-1]


@pytest.fixture
def registry() -> Iterator[tuple[PluginRegistry, CPUPlugin]]:
    """Yield an activated registry holding one small CPU plugin, shut down afterwards."""
    plugin = _small_plugin()
    reg = PluginRegistry()
    reg.register(plugin)
    reg.activate_all()
    yield reg, plugin
    reg.shutdown_all()


class TestCPURun:
    """``cpu_run`` runs a Pebble program on the NAND-gate computer."""

    def test_prints_what_the_program_prints(self) -> None:
        """A finished program's output comes back exactly as printed."""
        assert _run(CPUPlugin(), "print(1 + 2)") == "3\n"

    def test_a_function_call_runs(self) -> None:
        """Functions work on PyCPU too."""
        source = "fn double(n) {\n  return n * 2\n}\nprint(double(21))"
        assert _run(CPUPlugin(), source) == "42\n"

    def test_a_fault_keeps_the_output_and_says_why(self) -> None:
        """A division by zero returns what was printed, then the friendly sentence."""
        source = "let x = 0\nprint(7)\nprint(10 // x)"
        assert _run(CPUPlugin(), source) == "7\nDivision by zero at line 3"

    def test_a_runaway_program_says_it_was_still_running(self) -> None:
        """A loop that never ends stops at the plugin's step limit."""
        assert _run(_small_plugin(), "while true {}") == STILL_RUNNING

    def test_a_list_program_is_an_error(self) -> None:
        """Lists are something PyCPU cannot run yet."""
        result = _run(CPUPlugin(), "print([1, 2])")
        assert isinstance(result, str)
        assert result.startswith("error: ")
        assert "lists are not supported on PyCPU yet" in result

    def test_a_syntax_error_is_an_error(self) -> None:
        """Pebble's own mistakes come back as an error string too."""
        result = _run(CPUPlugin(), "let = ")
        assert isinstance(result, str)
        assert result.startswith("error: ")


class TestCPUSteps:
    """``cpu_steps`` counts the instructions the computer carried out."""

    def test_steps_are_a_positive_whole_number(self) -> None:
        """A small program takes some steps."""
        steps = CPUPlugin().cpu_steps(["print(1 + 2)"])
        assert isinstance(steps, int)
        assert steps > 0

    def test_a_runaway_program_uses_the_whole_limit(self) -> None:
        """The step count of a loop that never ends is the limit."""
        assert _small_plugin().cpu_steps(["while true {}"]) == SMALL_MAX_STEPS

    def test_a_program_pycpu_cannot_run_is_an_error(self) -> None:
        """Counting the steps of an unsupported program gives an error string."""
        result = CPUPlugin().cpu_steps(["print([1, 2])"])
        assert isinstance(result, str)
        assert result.startswith("error: ")


class TestThroughPyStack:
    """The ``cpu`` module is reachable from PyStack's own Pebble front door."""

    def test_import_cpu(self, tmp_path: Path) -> None:
        """A Pebble program can import "cpu" and run another program on PyCPU."""
        env = PyStackEnvironment(db_path=tmp_path)
        try:
            out = env.run_pebble_source('import "cpu"\nprint(cpu_run("print(6 * 7)"))')
            assert out == "42\n\n"
        finally:
            env.shutdown()

    def test_cockpit_is_a_shell_command(self, tmp_path: Path) -> None:
        """The PyOS shell lists the cockpit command."""
        env = PyStackEnvironment(db_path=tmp_path, os_mode=True)
        try:
            assert "cockpit" in env.execute_shell("help")
        finally:
            env.shutdown()


class TestPluginInfo:
    """The plugin's name, module and defaults."""

    def test_info_module_and_commands(self) -> None:
        """The plugin is called PyCPU, its module is cpu and it adds cockpit."""
        plugin = CPUPlugin()
        assert plugin.info().name == "PyCPU"
        assert plugin.pebble_module_name() == "cpu"
        assert set(plugin.pebble_stdlib().functions) == {"cpu_run", "cpu_steps"}
        assert [c.name for c in plugin.shell_commands()] == ["cockpit"]

    def test_defaults_match_pycpu(self) -> None:
        """By default the Cockpit is full size on PyCPU's port, with run_pebble's limit."""
        plugin = CPUPlugin()
        assert plugin.address_bits == ADDRESS_BITS
        assert plugin.port == PORT
        assert plugin.max_steps == DEFAULT_MAX_STEPS


class TestCockpit:
    """The ``cockpit`` command opens PyCPU's web page in the background."""

    def test_opens_and_answers(self, registry: tuple[PluginRegistry, CPUPlugin]) -> None:
        """The command says where the Cockpit is, and the page answers there."""
        _, plugin = registry
        message = _cockpit(plugin)
        assert message.startswith(f"The Cockpit is open at {ADDRESS_PREFIX}")
        with urllib.request.urlopen(_address(message), timeout=REQUEST_SECONDS) as response:  # noqa: S310
            assert response.status == OK

    def test_a_second_call_gives_the_same_address(
        self, registry: tuple[PluginRegistry, CPUPlugin]
    ) -> None:
        """Opening it twice does not start a second Cockpit."""
        _, plugin = registry
        assert _cockpit(plugin) == _cockpit(plugin)

    def test_shutdown_closes_it(self, registry: tuple[PluginRegistry, CPUPlugin]) -> None:
        """After PyStack shuts down, nothing answers at the address any more."""
        reg, plugin = registry
        address = _address(_cockpit(plugin))
        assert reg.shutdown_all() == []
        with pytest.raises(urllib.error.URLError):
            urllib.request.urlopen(address, timeout=REQUEST_SECONDS)  # noqa: S310

    def test_shutdown_without_a_cockpit_is_fine(self) -> None:
        """Shutting down a plugin that never opened the Cockpit does nothing."""
        CPUPlugin().on_shutdown()

    def test_a_busy_port_is_a_friendly_error(
        self, registry: tuple[PluginRegistry, CPUPlugin]
    ) -> None:
        """If the port is taken, the command says so, and a later try can still work."""
        _, plugin = registry
        with socket.socket() as busy:
            busy.bind(("127.0.0.1", 0))
            busy.listen()
            plugin.port = busy.getsockname()[1]
            assert _cockpit(plugin).startswith("error: ")
        plugin.port = 0
        assert _cockpit(plugin).startswith("The Cockpit is open at")

    def test_start_timeout_default_is_generous(self) -> None:
        """The default wait comfortably covers building the full-size computer."""
        assert CPUPlugin().start_timeout == START_TIMEOUT_SECONDS

    def test_a_cockpit_that_never_starts_gives_up(
        self,
        registry: tuple[PluginRegistry, CPUPlugin],
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """A hung start gives a friendly error fast, shuts down, and a retry works."""
        reg, plugin = registry

        async def hang(*_args: object) -> None:
            """Never finish, like a Cockpit that is stuck."""
            await Event().wait()

        with monkeypatch.context() as patch:
            patch.setattr(cpu_plugin, "open_cockpit", hang)
            plugin.start_timeout = TINY_TIMEOUT
            started = time.monotonic()
            assert _cockpit(plugin) == STALLED_ERROR
            assert time.monotonic() - started < QUICK_SECONDS
            assert reg.shutdown_all() == []
        plugin.start_timeout = START_TIMEOUT_SECONDS
        assert _cockpit(plugin).startswith("The Cockpit is open at")
