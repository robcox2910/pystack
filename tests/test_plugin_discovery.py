"""Installed plugins are found in every PyStack mode.

A plugin someone else wrote is like a new game cartridge. Whether you
play on the big screen (OS mode), the handheld (``pystack pebble``) or
in the browser (``pystack web``), the cartridge should work the same.
These tests pretend a plugin was installed under the ``pystack.plugins``
entry point group and check every mode picks it up exactly once.
"""

from pathlib import Path
from typing import ClassVar

import pytest
from pebble.builtins import Value as PebbleValue
from pebble.stdlib import StdlibModule

from pystack.environment import PyStackEnvironment
from pystack.plugins.base import Plugin, PluginInfo
from pystack.plugins.registry import ENTRY_POINT_GROUP
from pystack.web.app import create_app

PLUGIN_NAME = "HelloCartridge"
MODULE_NAME = "hello"
GREETING = "Hi from an installed plugin!"


class _HelloPlugin(Plugin):
    """A pretend third-party plugin with a tiny Pebble module."""

    def info(self) -> PluginInfo:
        """Return the plugin's name tag."""
        return PluginInfo(name=PLUGIN_NAME, description="Says hi", version="1.0.0")

    def pebble_stdlib(self) -> StdlibModule | None:
        """Offer a ``greet()`` function (from ``import "hello"``) to Pebble programs."""

        def _greet(_args: list[PebbleValue]) -> PebbleValue:
            return GREETING

        return StdlibModule(functions={"greet": (0, _greet)}, constants={})

    def pebble_module_name(self) -> str:
        """Return the import name ``hello``."""
        return MODULE_NAME


class _FakeEntryPoint:
    """Stand in for one installed entry point."""

    def load(self) -> type[Plugin]:
        """Return the plugin class, like importing it would."""
        return _HelloPlugin


class _FakeEntryPoints:
    """Stand in for ``importlib.metadata.entry_points()``."""

    groups_asked: ClassVar[list[str]] = []

    def select(self, *, group: str) -> list[_FakeEntryPoint]:
        """Return our one fake plugin for the PyStack group only."""
        self.groups_asked.append(group)
        return [_FakeEntryPoint()] if group == ENTRY_POINT_GROUP else []


@pytest.fixture
def installed_plugin(monkeypatch: pytest.MonkeyPatch) -> None:
    """Pretend ``_HelloPlugin`` is installed via an entry point."""
    monkeypatch.setattr(
        "pystack.plugins.registry.importlib.metadata.entry_points", _FakeEntryPoints
    )


def _plugin_names(env: PyStackEnvironment) -> list[str]:
    """Return the names of every plugin the environment registered."""
    return [info.name for info in env.plugin_registry.list_plugins()]


@pytest.mark.usefixtures("installed_plugin")
class TestDiscoveryInEveryMode:
    """Third-party plugins load without OS mode too."""

    def test_plain_mode_discovers_plugin(self, tmp_path: Path) -> None:
        """``PyStackEnvironment()`` (used by ``pystack pebble``) finds the plugin."""
        env = PyStackEnvironment(db_path=tmp_path)
        try:
            assert _plugin_names(env).count(PLUGIN_NAME) == 1
            output = env.run_pebble_source('import "hello"\nprint(greet())')
        finally:
            env.shutdown()
        assert output == f"{GREETING}\n"

    def test_os_mode_discovers_plugin_once(self, tmp_path: Path) -> None:
        """OS mode still finds the plugin, and only once."""
        env = PyStackEnvironment(db_path=tmp_path, os_mode=True)
        try:
            assert _plugin_names(env).count(PLUGIN_NAME) == 1
        finally:
            env.shutdown()

    def test_web_discovers_plugin(self, tmp_path: Path) -> None:
        """The web UI's environment finds the plugin."""
        app = create_app(tmp_path)
        env: PyStackEnvironment = app.extensions["pystack_env"]
        try:
            assert _plugin_names(env).count(PLUGIN_NAME) == 1
        finally:
            env.shutdown()
