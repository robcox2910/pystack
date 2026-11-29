"""PyCPU integration plugin for PyStack.

PyCPU is a whole computer built from one tiny switch, the NAND gate, stacked
up like LEGO bricks into adders, memory and a processor. Handing it a Pebble
program is like handing a recipe to a cook who only understands number
codes: PyCPU translates the recipe into those codes and the gate-built
computer carries them out.

Pebble module name: ``cpu``. ``cpu_run(source)`` runs a Pebble program on
PyCPU and returns what it printed; ``cpu_steps(source)`` says how many
instructions that took.

Shell command ``cockpit`` opens PyCPU's Cockpit, a web page where you can
watch every gate of the computer work, in the background, and prints its
address. It closes when PyStack shuts down.

Example Pebble usage::

    import "cpu"
    print(cpu_run("print(6 * 7)"))
    print(cpu_steps("print(6 * 7)"))
"""

import threading

from pebble import PebbleError, StdlibModule
from pebble import Value as PebbleValue
from pycpu.__main__ import ADDRESS_BITS, HOST, PORT, START_EXAMPLE, open_cockpit
from pycpu.translator.program import PebbleRun, run_pebble
from pycpu.translator.subset import PebbleCPUError
from pynet.loop import Cancelled, Event, EventLoop, Task, current_task, get_running_loop, run

from pystack.plugins.base import Plugin, PluginInfo, ShellCommand, pebble_method

MAX_STEPS = 1_000_000  # run_pebble's own limit
JOIN_SECONDS = 10.0
# PyCPU's full 4K-word computer takes about 4 s to build; 60 s leaves plenty of
# room for a slow machine, yet still frees the shell if the start is truly stuck.
START_TIMEOUT_SECONDS = 60.0


def _run(source: str, max_steps: int) -> PebbleRun | str:
    """Run ``source`` on PyCPU, or return an ``"error: ..."`` string if it can't run."""
    try:
        return run_pebble(source, max_steps=max_steps)
    except (PebbleError, PebbleCPUError) as exc:
        return f"error: {exc}"


class CPUPlugin(Plugin):
    """Integrate PyCPU into PyStack: the Pebble ``cpu`` module and the ``cockpit`` command.

    Attributes:
        address_bits: How many address wires the Cockpit computer's RAM has
            (PyCPU's full 12 by default; tests use a small one, which builds fast).
        start_example: The example the Cockpit loads first, or None for the
            little assembly demo.
        max_steps: The most instructions ``cpu_run`` and ``cpu_steps`` carry out.
        port: The port the Cockpit listens on (0 picks a free one).
        start_timeout: Seconds the ``cockpit`` command waits for the Cockpit to start.

    """

    def __init__(self) -> None:
        """Start with PyCPU's defaults and no Cockpit open."""
        self.address_bits = ADDRESS_BITS
        self.start_example: str | None = START_EXAMPLE
        self.max_steps = MAX_STEPS
        self.port = PORT
        self.start_timeout = START_TIMEOUT_SECONDS
        self._lock = threading.Lock()
        self._give_up = False
        self._main: Task[None] | None = None
        self._thread: threading.Thread | None = None
        self._address: str | None = None
        self._stop: Event | None = None
        self._loop: EventLoop | None = None
        self._error: BaseException | None = None

    @pebble_method
    def cpu_run(self, args: list[PebbleValue]) -> PebbleValue:
        """Run a Pebble program on PyCPU and return what it printed.

        If the program stopped because something went wrong, or ran out of
        steps, the friendly sentence saying so is added after the output.
        """
        result = _run(str(args[0]), self.max_steps)
        if isinstance(result, str):
            return result
        if result.halted and result.fault is None:
            return result.output
        return result.output + result.describe()

    @pebble_method
    def cpu_steps(self, args: list[PebbleValue]) -> PebbleValue:
        """Return how many instructions PyCPU carried out to run a Pebble program."""
        result = _run(str(args[0]), self.max_steps)
        if isinstance(result, str):
            return result
        return result.steps

    def info(self) -> PluginInfo:
        """Return plugin metadata."""
        return PluginInfo(
            name="PyCPU",
            description="A computer built from NAND gates that runs Pebble programs",
            version="0.1.0",
        )

    def pebble_module_name(self) -> str:
        """Return the Pebble import name."""
        return "cpu"

    def pebble_stdlib(self) -> StdlibModule:
        """Return the cpu stdlib module with cpu_run and cpu_steps."""
        return StdlibModule(
            functions={
                "cpu_run": (1, self.cpu_run),
                "cpu_steps": (1, self.cpu_steps),
            },
            constants={},
        )

    def shell_commands(self) -> list[ShellCommand]:
        """Return the ``cockpit`` shell command."""
        return [
            ShellCommand(
                name="cockpit",
                handler=self._cockpit_cmd,
                help_text="Open PyCPU's Cockpit in the background and print its address",
            )
        ]

    def _cockpit_cmd(self, args: list[str]) -> str:  # noqa: ARG002 -- the shell passes args
        """Open the Cockpit (once) and say where it is."""
        if self._address is None:
            self._open()
        if self._address is None:
            if isinstance(self._error, TimeoutError):
                return f"error: {self._error}"
            return f"error: could not open the Cockpit: {self._error}"
        return f"The Cockpit is open at {self._address}"

    def _open(self) -> None:
        """Start the Cockpit's thread and wait until it is listening (or has failed)."""
        ready = threading.Event()
        self._error = None
        self._give_up = False
        thread = threading.Thread(
            target=self._serve, args=(ready,), name="pycpu-cockpit", daemon=True
        )
        thread.start()
        if not ready.wait(self.start_timeout):
            self._abandon(thread)
            return
        if self._address is None:
            thread.join(JOIN_SECONDS)
            return
        self._thread = thread

    def _abandon(self, thread: threading.Thread) -> None:
        """Stop a Cockpit start that is taking too long and wait for its thread to end."""
        with self._lock:
            self._give_up = True
            main, loop = self._main, self._loop
            if main is not None and loop is not None:
                loop.call_soon_threadsafe(main.cancel)
        thread.join(JOIN_SECONDS)
        self._error = TimeoutError("the Cockpit did not start in time")
        self._main = None
        self._loop = None

    def _serve(self, ready: threading.Event) -> None:
        """Run the Cockpit on this thread's own PyNet loop until asked to stop."""
        try:
            run(self._serve_cockpit(ready))
        except Cancelled:
            pass  # we gave up waiting; _open reports it
        except Exception as exc:  # noqa: BLE001 -- reported by the cockpit command
            self._error = exc
        finally:
            ready.set()

    async def _serve_cockpit(self, ready: threading.Event) -> None:
        """Open the Cockpit, note its address, and close it once ``_stop`` is set."""
        with self._lock:
            if self._give_up:
                return
            self._main = current_task()
            self._loop = get_running_loop()
        server = await open_cockpit(self.port, self.address_bits, self.start_example)
        stop = Event()
        self._stop = stop
        self._address = f"http://{HOST}:{server.port}"
        ready.set()
        try:
            await stop.wait()
        finally:
            await server.close()

    def on_shutdown(self) -> None:
        """Close the Cockpit, if it is open, and wait for its thread to finish."""
        thread, stop, loop = self._thread, self._stop, self._loop
        if thread is None or stop is None or loop is None:
            return
        loop.call_soon_threadsafe(stop.set)
        thread.join(JOIN_SECONDS)
        self._thread = None
        self._stop = None
        self._loop = None
        self._address = None
