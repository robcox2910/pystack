---
title: "Build your own plugin-powered stack in Python, step by step"
description: "A hands-on tutorial: build a tiny PyStack in about 100 lines of plain Python, with plugins that add functions to a little language, a safety net for errors, and data that each plugin saves in its own folder."
---

# Build your own plugin-powered stack, step by step

In this tutorial you'll write a tiny version of PyStack from nothing, in
about 100 lines of plain Python (plus a docstring for every part). There
are no libraries and nothing to install. You need Python 3.10 or newer
and a text editor.

The [home page](index.md) calls PyStack the hallways of a school. The
filing cabinet, the cubby holes and the intercom are all separate rooms,
and the hallways let one pupil visit every room in a single trip. In
PyStack the rooms are the other projects in the series, and the pupil is a
Pebble program. PyStack joins them up with plugins. Each plugin brings
some functions for a Pebble module (so a program can write
`import "kv"` and then call `kv_set`), and each plugin keeps its own data
and saves it in its own folder.

Your stack will have three plugins: a key-value
store, a message queue and a Git fingerprint maker. Programs will be
written in a very small language that looks a bit like Pebble, with one
import or one function call on each line. When the stack shuts down, each
plugin saves its data into its own folder, and when a new stack starts up,
each plugin loads its data again.

The real PyStack hands the work to the real projects (PyKV, PyMQ, PyGit
and the rest) and runs real Pebble. Yours does the small jobs itself, so
you can see the plugin system on its own.

Make a new file called `tiny_stack.py` and build it up as you go.

## Step 1: A Safety Net for Errors

A plugin's functions get called by somebody else's program, and that
program might ask for something silly, like a queue nobody has made. If
the plugin's Python code crashed, the whole program would stop. PyStack
catches the error and hands the program a string that starts with
`error:` instead, so the program carries on and can print what went wrong.

PyStack does this with a decorator called `pebble_method`. A decorator
takes a function and gives you back a new function that wraps around it.
This one wraps every call in `try` and `except`:

```python
import ast
import functools
import hashlib
import json
from pathlib import Path


def pebble_method(method):
    """Wrap a plugin method so any error comes back as an 'error: ...' string."""

    @functools.wraps(method)
    def safety_net(self, args):
        try:
            return method(self, args)
        except Exception as error:
            return f"error: {error}"

    return safety_net
```

Every plugin function takes `self` (the plugin) and `args`, a list
holding the arguments the program passed in. That's the same shape
PyStack's plugin methods have.

You'll usually put `@pebble_method` on the line above a method, but
`@` is only a shortcut for calling the decorator yourself. Try it:

```python
divide = pebble_method(lambda self, args: args[0] / args[1])
print(divide(None, [10, 4]))
print(divide(None, [1, 0]))
```

```text
2.5
error: division by zero
```

Dividing by zero raised a `ZeroDivisionError` inside the function, and
the safety net turned it into a string.

## Step 2: The Plugin Base Class

Every plugin shares the same base class, `Plugin`. Each one has a
`module_name`, which is the name a program imports, and a `functions`
method, which says which functions the module has and how many arguments
each one needs.

Each plugin keeps its own data on itself, in `self.data`. PyStack has the
same rule (no plugin data in module-level variables), and one of its
tests checks that the storage plugins follow it. If two plugins shared
one dictionary, one could overwrite the other's data.

`self.data` starts as `None` and only becomes a dictionary when the
plugin is first used. That lets `save_state` tell the difference between
"nothing happened" and "something happened". A plugin that was never used
writes nothing at all, not even an empty folder.

`load_state` and `save_state` both take the plugin's own folder. Saving
is careful: it writes a fresh copy beside the old file and then swaps it
into place in one go. If the computer stopped halfway through, you'd still
have the old file, never half of a new one. PyStack's saves are crash-safe
in the same way.

```python
class Plugin:
    """The base class every plugin builds on: a module name, its functions and its saved data."""

    module_name = "plugin"  # the name a program imports, like import "kv"
    filename = "state.json"

    def __init__(self):
        self.data = None  # nothing yet: made on first use, or loaded from the plugin's folder

    def state(self):
        """Return this plugin's data, starting with an empty dictionary on first use."""
        if self.data is None:
            self.data = {}
        return self.data

    def functions(self):
        """Return {function name: (number of arguments, method)} for this plugin's module."""
        return {}

    def load_state(self, folder):
        """Pick up the saved data in this plugin's folder, if there is any."""
        path = folder / self.filename
        if path.exists():
            self.data = json.loads(path.read_text(encoding="utf-8"))

    def save_state(self, folder):
        """Save the data into this plugin's own folder: write a fresh copy, then swap it in."""
        if self.data is None:
            return  # nothing was used or loaded, so there is nothing to write
        folder.mkdir(parents=True, exist_ok=True)
        fresh = folder / (self.filename + ".tmp")
        fresh.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        fresh.replace(folder / self.filename)
```

In PyStack the base class's `load_state` and `save_state` do nothing, and
each plugin writes its own, because each project saves data in its own
way. Here every plugin keeps a dictionary that can be saved as JSON, so
they can all share one version.

Try saving a plugin that was never used, and one that was, then load the
second one back into a brand-new plugin:

```python
unused = Plugin()
unused.save_state(Path("practice") / "unused")
print("unused plugin wrote a folder:", (Path("practice") / "unused").exists())
notes = Plugin()
notes.state()["lesson"] = "plugins"
notes.save_state(Path("practice") / "notes")
print((Path("practice") / "notes" / "state.json").read_text(encoding="utf-8"))
fresh = Plugin()
fresh.load_state(Path("practice") / "notes")
print("loaded:", fresh.data)
```

```text
unused plugin wrote a folder: False
{
  "lesson": "plugins"
}
loaded: {'lesson': 'plugins'}
```

The unused plugin left no trace, and the new plugin picked up the lesson
that the other one saved.

## Step 3: Three Plugins

Each plugin is a small class that sets its
`module_name`, marks its functions with `@pebble_method` and lists them in
`functions`. The numbers in `functions` say how many arguments each
function needs.

The key-value plugin keeps a dictionary of keys and values, like a wall
of labelled cubby holes. Like PyStack's `kv` module, it keeps every value
as text and says `not found` when a key isn't there:

```python
class KVPlugin(Plugin):
    """A key-value store: one labelled cubby hole for each key."""

    module_name = "kv"
    filename = "store.json"

    @pebble_method
    def kv_set(self, args):
        """Store a value under a key."""
        self.state()[str(args[0])] = str(args[1])
        return "ok"

    @pebble_method
    def kv_get(self, args):
        """Return the value stored under a key, or 'not found'."""
        return self.state().get(str(args[0]), "not found")

    def functions(self):
        """Return the kv module's functions."""
        return {"kv_set": (2, self.kv_set), "kv_get": (1, self.kv_get)}
```

The message queue plugin keeps a list of messages for each queue name.
`mq_put` adds a message to the back of a queue, and `mq_get` takes one
from the front, so they come out in the order they went in. A queue that
has run dry answers `empty`, the same as PyStack's `mq_get`. Asking for a
queue that has never existed raises an error, and the safety net catches
it:

```python
class MQPlugin(Plugin):
    """A message queue: messages wait in line and come out in the order they went in."""

    module_name = "mq"
    filename = "queues.json"

    @pebble_method
    def mq_put(self, args):
        """Add a message to the back of a queue, making the queue if it's new."""
        self.state().setdefault(str(args[0]), []).append(str(args[1]))
        return "ok"

    @pebble_method
    def mq_get(self, args):
        """Take the message at the front of a queue, or 'empty' if there isn't one."""
        if str(args[0]) not in self.state():
            raise LookupError(f"queue '{args[0]}' not found")
        waiting = self.state()[str(args[0])]
        return waiting.pop(0) if waiting else "empty"

    def functions(self):
        """Return the mq module's functions."""
        return {"mq_put": (2, self.mq_put), "mq_get": (1, self.mq_get)}
```

PyStack's `mq` module has an `mq_create` function, and its `mq_put`
complains about a queue that doesn't exist yet. Yours makes the queue on
the first put, which keeps it short.

The Git plugin has one function. Git gives every file a fingerprint, a
hash, worked out from the file's contents. It sticks a short label on the
front (`blob`, a space, the length and a zero byte) and runs SHA-1 over
the lot. Your `git_hash` gives the same answer as running
`git hash-object` on a file holding that text, just like PyStack's
`git_hash`. This plugin has nothing to remember, so it never touches
`self.data` and never saves a thing:

```python
class GitPlugin(Plugin):
    """Git's fingerprints for text. It keeps no data, so it never saves anything."""

    module_name = "git"

    @pebble_method
    def git_hash(self, args):
        """Return the hash Git would give this text if it were a file (a 'blob')."""
        content = str(args[0]).encode()
        return hashlib.sha1(b"blob %d\0" % len(content) + content).hexdigest()

    def functions(self):
        """Return the git module's functions."""
        return {"git_hash": (1, self.git_hash)}
```

Try calling the plugins straight from Python, passing the arguments as a
list just like a program would:

```python
kv = KVPlugin()
print(kv.kv_set(["pet", "Rex"]), kv.kv_get(["pet"]), kv.kv_get(["cat"]))
mq = MQPlugin()
mq.mq_put(["orders", "one coffee"])
print(mq.mq_get(["orders"]), "|", mq.mq_get(["orders"]), "|", mq.mq_get(["biscuits"]))
print(GitPlugin().git_hash(["hello world"]))
print(sorted(mq.functions()))
```

```text
ok Rex not found
one coffee | empty | error: queue 'biscuits' not found
95d09f2b10159347eece71399a7e2e907ea3df4f
['mq_get', 'mq_put']
```

`95d09f2b10159347eece71399a7e2e907ea3df4f` is the hash Git itself gives a
file containing `hello world` with no newline at the end.

## Step 4: The Hallways

The `Stack` class joins everything up. When it starts, it asks each
plugin for its functions, files them under the plugin's module name, and
tells the plugin to load its data from `data_dir / module_name`. With the
usual `data_dir`, the key-value plugin's folder is `pystack_data/kv`. A
real PyStack keeps each plugin's data in `pystack_data/<module>/` too.

`call` runs one line of a program. A line starting with `import` brings
a module's functions into the program. Any other line is a function call
like `kv_get("pet")`: everything before the bracket is the function's
name, and the arguments are read with `ast.literal_eval`, which
understands Python values such as `"Rex"` or `42` but won't run any code.
Then `call` checks the function was imported and was given the right
number of arguments, and calls it.

`run` goes through a whole program line by line. It starts each program
with nothing imported, like a fresh Pebble program, and prints each line
with the answer under it.

```python
class Stack:
    """The hallways: plugins plug in, programs call them, and everything is saved on the way out."""

    def __init__(self, plugins, data_dir="pystack_data"):
        self.plugins = plugins
        self.data_dir = Path(data_dir)
        self.modules = {}  # module name -> {function name: (number of arguments, method)}
        for plugin in plugins:
            self.modules[plugin.module_name] = plugin.functions()
            plugin.load_state(self.data_dir / plugin.module_name)

    def call(self, line, imported):
        """Run one line: an import like import "kv", or a call like kv_get("pet")."""
        if line.startswith("import "):
            module = ast.literal_eval(line.removeprefix("import "))
            if module not in self.modules:
                return f"error: there is no module called '{module}'"
            imported.update(self.modules[module])
            return None
        name, _, rest = line.partition("(")
        if name not in imported:
            return f"error: unknown function '{name}' (did you import its module?)"
        arity, function = imported[name]
        args = ast.literal_eval("[" + rest.removesuffix(")") + "]")
        if len(args) != arity:
            return f"error: {name} needs {arity} argument(s), not {len(args)}"
        return function(args)

    def run(self, program):
        """Run a little program line by line, printing each line and its answer."""
        imported = {}  # every run starts with nothing imported
        for line in program.strip().splitlines():
            print("pystack>", line.strip())
            answer = self.call(line.strip(), imported)
            if answer is not None:
                print(answer)
```

Try a program that makes a few mistakes. The second argument to `Stack`
is the data folder, and this practice stack gets its own, `practice_data`,
so it never mixes with the demo at the end:

```python
stack = Stack([KVPlugin(), MQPlugin(), GitPlugin()], "practice_data")
stack.run("""
    kv_set("pet", "Rex")
    import "kv"
    kv_set("pet", "Rex")
    kv_get("pet", "cat")
    kv_get("pet")
    import "cards"
""")
```

```text
pystack> kv_set("pet", "Rex")
error: unknown function 'kv_set' (did you import its module?)
pystack> import "kv"
pystack> kv_set("pet", "Rex")
ok
pystack> kv_get("pet", "cat")
error: kv_get needs 1 argument(s), not 2
pystack> kv_get("pet")
Rex
pystack> import "cards"
error: there is no module called 'cards'
```

The first `kv_set` failed because nothing had been imported yet. Once the
program imported `kv`, the same line worked. Each mistake came back as an
`error:` message, and the program kept going to the end.

## Step 5: Save on the Way Out

The last piece is `shutdown`. It asks every plugin to save its data into
its own folder. PyStack saves everything when it stops too: when you quit
the shell, when a script ends or when you stop the web server. Add this
to `Stack`:

<!-- fmt:off -->
```python
    def shutdown(self):
        """Ask every plugin to save its data into its own folder."""
        for plugin in self.plugins:
            plugin.save_state(self.data_dir / plugin.module_name)
```
<!-- fmt:on -->

Now restart the stack. Store something, shut down, then start a brand-new
stack on the same folder and ask for it back:

```python
before = Stack([KVPlugin(), MQPlugin(), GitPlugin()], "practice_data")
before.run("""
    import "kv"
    kv_set("colour", "green")
""")
before.shutdown()
after = Stack([KVPlugin(), MQPlugin(), GitPlugin()], "practice_data")
after.run("""
    import "kv"
    kv_get("colour")
""")
print(sorted(path.as_posix() for path in Path("practice_data").rglob("*.json")))
```

```text
pystack> import "kv"
pystack> kv_set("colour", "green")
ok
pystack> import "kv"
pystack> kv_get("colour")
green
['practice_data/kv/store.json']
```

The colour survived because the key-value plugin saved it and the new
plugin loaded it. There's only one file because the queue and Git plugins
were never used, so they had nothing to write.

## The Whole Program

Here's everything together, with a demo at the bottom. Save it as
`tiny_stack.py` and run `python tiny_stack.py`:

<!-- tutorial:program:start -->
```python
import ast
import functools
import hashlib
import json
from pathlib import Path


def pebble_method(method):
    """Wrap a plugin method so any error comes back as an 'error: ...' string."""

    @functools.wraps(method)
    def safety_net(self, args):
        try:
            return method(self, args)
        except Exception as error:
            return f"error: {error}"

    return safety_net


class Plugin:
    """The base class every plugin builds on: a module name, its functions and its saved data."""

    module_name = "plugin"  # the name a program imports, like import "kv"
    filename = "state.json"

    def __init__(self):
        self.data = None  # nothing yet: made on first use, or loaded from the plugin's folder

    def state(self):
        """Return this plugin's data, starting with an empty dictionary on first use."""
        if self.data is None:
            self.data = {}
        return self.data

    def functions(self):
        """Return {function name: (number of arguments, method)} for this plugin's module."""
        return {}

    def load_state(self, folder):
        """Pick up the saved data in this plugin's folder, if there is any."""
        path = folder / self.filename
        if path.exists():
            self.data = json.loads(path.read_text(encoding="utf-8"))

    def save_state(self, folder):
        """Save the data into this plugin's own folder: write a fresh copy, then swap it in."""
        if self.data is None:
            return  # nothing was used or loaded, so there is nothing to write
        folder.mkdir(parents=True, exist_ok=True)
        fresh = folder / (self.filename + ".tmp")
        fresh.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        fresh.replace(folder / self.filename)


class KVPlugin(Plugin):
    """A key-value store: one labelled cubby hole for each key."""

    module_name = "kv"
    filename = "store.json"

    @pebble_method
    def kv_set(self, args):
        """Store a value under a key."""
        self.state()[str(args[0])] = str(args[1])
        return "ok"

    @pebble_method
    def kv_get(self, args):
        """Return the value stored under a key, or 'not found'."""
        return self.state().get(str(args[0]), "not found")

    def functions(self):
        """Return the kv module's functions."""
        return {"kv_set": (2, self.kv_set), "kv_get": (1, self.kv_get)}


class MQPlugin(Plugin):
    """A message queue: messages wait in line and come out in the order they went in."""

    module_name = "mq"
    filename = "queues.json"

    @pebble_method
    def mq_put(self, args):
        """Add a message to the back of a queue, making the queue if it's new."""
        self.state().setdefault(str(args[0]), []).append(str(args[1]))
        return "ok"

    @pebble_method
    def mq_get(self, args):
        """Take the message at the front of a queue, or 'empty' if there isn't one."""
        if str(args[0]) not in self.state():
            raise LookupError(f"queue '{args[0]}' not found")
        waiting = self.state()[str(args[0])]
        return waiting.pop(0) if waiting else "empty"

    def functions(self):
        """Return the mq module's functions."""
        return {"mq_put": (2, self.mq_put), "mq_get": (1, self.mq_get)}


class GitPlugin(Plugin):
    """Git's fingerprints for text. It keeps no data, so it never saves anything."""

    module_name = "git"

    @pebble_method
    def git_hash(self, args):
        """Return the hash Git would give this text if it were a file (a 'blob')."""
        content = str(args[0]).encode()
        return hashlib.sha1(b"blob %d\0" % len(content) + content).hexdigest()

    def functions(self):
        """Return the git module's functions."""
        return {"git_hash": (1, self.git_hash)}


class Stack:
    """The hallways: plugins plug in, programs call them, and everything is saved on the way out."""

    def __init__(self, plugins, data_dir="pystack_data"):
        self.plugins = plugins
        self.data_dir = Path(data_dir)
        self.modules = {}  # module name -> {function name: (number of arguments, method)}
        for plugin in plugins:
            self.modules[plugin.module_name] = plugin.functions()
            plugin.load_state(self.data_dir / plugin.module_name)

    def call(self, line, imported):
        """Run one line: an import like import "kv", or a call like kv_get("pet")."""
        if line.startswith("import "):
            module = ast.literal_eval(line.removeprefix("import "))
            if module not in self.modules:
                return f"error: there is no module called '{module}'"
            imported.update(self.modules[module])
            return None
        name, _, rest = line.partition("(")
        if name not in imported:
            return f"error: unknown function '{name}' (did you import its module?)"
        arity, function = imported[name]
        args = ast.literal_eval("[" + rest.removesuffix(")") + "]")
        if len(args) != arity:
            return f"error: {name} needs {arity} argument(s), not {len(args)}"
        return function(args)

    def run(self, program):
        """Run a little program line by line, printing each line and its answer."""
        imported = {}  # every run starts with nothing imported
        for line in program.strip().splitlines():
            print("pystack>", line.strip())
            answer = self.call(line.strip(), imported)
            if answer is not None:
                print(answer)

    def shutdown(self):
        """Ask every plugin to save its data into its own folder."""
        for plugin in self.plugins:
            plugin.save_state(self.data_dir / plugin.module_name)


if __name__ == "__main__":
    first = Stack([KVPlugin(), MQPlugin(), GitPlugin()])
    first.run("""
        import "kv"
        import "mq"
        kv_set("pet", "Rex")
        kv_set("owner", "Ada")
        mq_put("orders", "one coffee")
        mq_put("orders", "two teas")
        mq_get("orders")
        mq_get("biscuits")
        git_hash("hello world")
    """)
    first.shutdown()
    print("saved:", sorted(path.as_posix() for path in Path("pystack_data").rglob("*.json")))

    second = Stack([KVPlugin(), MQPlugin(), GitPlugin()])
    second.run("""
        import "kv"
        import "mq"
        import "git"
        kv_get("pet")
        kv_get("owner")
        mq_get("orders")
        mq_get("orders")
        git_hash("hello world")
        git_hash()
    """)
    second.shutdown()
```
<!-- tutorial:program:end -->

<!-- tutorial:output:start -->
```text
pystack> import "kv"
pystack> import "mq"
pystack> kv_set("pet", "Rex")
ok
pystack> kv_set("owner", "Ada")
ok
pystack> mq_put("orders", "one coffee")
ok
pystack> mq_put("orders", "two teas")
ok
pystack> mq_get("orders")
one coffee
pystack> mq_get("biscuits")
error: queue 'biscuits' not found
pystack> git_hash("hello world")
error: unknown function 'git_hash' (did you import its module?)
saved: ['pystack_data/kv/store.json', 'pystack_data/mq/queues.json']
pystack> import "kv"
pystack> import "mq"
pystack> import "git"
pystack> kv_get("pet")
Rex
pystack> kv_get("owner")
Ada
pystack> mq_get("orders")
two teas
pystack> mq_get("orders")
empty
pystack> git_hash("hello world")
95d09f2b10159347eece71399a7e2e907ea3df4f
pystack> git_hash()
error: git_hash needs 1 argument(s), not 0
```
<!-- tutorial:output:end -->

In the first run the program forgot to import `git`, so `git_hash` came
back as an error. The run still finished, and at shutdown only `kv` and
`mq` wrote files, because `git` has nothing to keep. In the second run,
which is a brand-new stack, the pet and the owner were still there, and so
was the order for two teas that nobody had taken off the queue. Once that
was taken, the queue was `empty`.

Run the program again and you'll get exactly the same output. Saving the
same keys a second time just writes them over the top, and the queue ends
each run empty.

## Make It Better

Your stack works, but the real one does a lot more. Here are some things
to try, with the pages that show how PyStack does them:

- Let plugins add commands to an operating system shell as well as
  functions for programs. In PyStack, `kv-set` and `kv-get` at the
  `pystack-os>` prompt use the same plugin as `kv_set` in Pebble. See
  [shell commands in PyStack OS](index.md#shell-commands-in-pystack-os)
  and the [plugin system](index.md#plugin-system).
- Find plugins without listing them by hand. PyStack can discover plugins
  that other packages install, through Python entry points in the
  `pystack.plugins` group. See the [plugin system](index.md#plugin-system).
- Refuse to start when a save file is damaged, and say which file it is,
  so a broken file never gets replaced with an empty one. See
  [your data is saved](https://github.com/robcox2910/pystack#your-data-is-saved)
  in PyStack's README.
- Test that saving and loading never loses anything, by trying thousands
  of odd keys and values instead of one or two. See
  [property testing](property-testing.md).
- Swap your little plugins for the real thing. The series has
  build-along tutorials for a [key-value store](https://robcox2910.github.io/pykv/tutorial/),
  a [message queue](https://robcox2910.github.io/pymq/tutorial/) and
  [Git](https://robcox2910.github.io/pygit/tutorial/), and PyStack plugs
  the full versions of all three in.

Or install PyStack and compare it with yours:
`pip install fromscratch-pystack`.

<!-- series:next-tutorial:start -->
## What's Next

Want to go deeper? The [PyStack docs](index.md) explain every idea from this tutorial in more detail and show what the full project can do.

You've reached the end of the series: PyStack is the last tutorial. Well done for getting this far! Pick any tutorial you haven't tried yet from the [Build It Yourself](https://robcox2910.github.io/tutorials/) page, or visit the [series home](https://robcox2910.github.io/) to explore the full projects.
<!-- series:next-tutorial:end -->
