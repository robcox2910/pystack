# PyStack

Build one platform that joins every project in the series together, so a single Pebble program can use a database, a message queue, a language model and more.

Part of the [From scratch in Python](https://robcox2910.github.io/) series.

PyStack joins every project in the "from scratch in Python" series into
one integrated platform. Think of it like a school:

| Project | Role | School Analogy |
|---------|------|----------------|
| **PyOS** | Operating system | The school building |
| **Pebble** | Programming language | The language students speak |
| **PyDB** | Database engine | The filing cabinet |
| **PyCrypt** | Cryptography toolkit | The combination lock |
| **PyWeb** | HTTP web server | The front office |
| **PyNet** | Networking library | The phone system |
| **PyGit** | Version control | The yearbook archive |
| **PySearch** | Full-text search engine | The library index |
| **PyMQ** | Message queue | The intercom |
| **PyKV** | Key-value store | The cubby holes — one labelled box per thing |
| **PyDocDB** | Document database | The index-card box — every card has its own fields |
| **PyGraphDB** | Graph database | The friendship map — who knows whom |
| **PyTSDB** | Time-series database | The attendance logbook — readings over time |
| **PyVecDB** | Vector database | The "find similar" recommendation board |
| **PyColDB** | Column-family store | The flexible report cards |
| **PyLLM** | Language model | The imagination — the brain that dreams up new text |
| **PyScheduler** | Job scheduler | The timetable — runs jobs at the right time |
| **PyCPU** | A computer built from NAND gates | The clockwork robot in the science lab — every cog on show |
| **PyStack** | Integration layer | The hallways connecting everything |

PyStack is the hallways. Without hallways, you can't get from the
filing cabinet to the front office. PyStack lets a Pebble program
query a database, hash a password, fetch a web page, search documents,
and send messages -- all in one program.

## What Can You Do?

PyStack gives Pebble a module for each project a program can use. Just
`import` the one you need. The `db` module comes from PyStack's database
adapter; the others come from plugins.

### Database -- `import "db"`

```
import "db"

db_execute("CREATE TABLE pets (name TEXT, kind TEXT)")
db_execute("INSERT INTO pets VALUES ('Buddy', 'dog')")

let pets = db_query("SELECT * FROM pets")
for pet in pets {
    print(pet["name"] + " is a " + pet["kind"])
}

let tables = db_tables()
print(tables)
```

### Cryptography -- `import "crypto"`

```
import "crypto"

let h = hash("secret password")
print(h)

let encrypted = caesar_encrypt("HELLO", 3)
print(encrypted)

let decrypted = caesar_decrypt(encrypted, 3)
print(decrypted)

let tag = hmac_sign("important message", "my-key")
let ok = hmac_verify("important message", tag, "my-key")
print(ok)
```

### Web -- `import "web"`

```
import "web"

let page = http_get("http://example.com")
print(page)

let parts = url_parse("https://example.com:8080/hello?q=1")
print(parts["host"])
print(parts["port"])
```

### Git -- `import "git"`

```
import "git"

let h = git_hash("hello world")
print(h)

let d = git_diff("old version", "new version")
print(d)
```

### Networking -- `import "net"`

```
import "net"

let ip = dns_lookup("example.com")
print(ip)

let parts = url_parse("https://example.com/page")
print(parts["scheme"])

let encoded = base64_encode("Hello!")
print(encoded)

let decoded = base64_decode(encoded)
print(decoded)
```

### Search -- `import "search"`

```
import "search"

let engine = search_create()
search_add(engine, "doc1", "the cat sat on the mat")
search_add(engine, "doc2", "the dog chased the cat")

let results = search_query(engine, "cat")
print(results)
```

### Message Queue -- `import "mq"`

```
import "mq"

let q = mq_create("orders")
mq_put("orders", "one coffee please")
mq_put("orders", "two teas")

let msg = mq_get("orders")
print(msg)

mq_subscribe("news")
mq_publish("news", "school is cancelled!")
let messages = mq_receive("news")
print(messages)
```

### Key-Value Store -- `import "kv"`

```
import "kv"

kv_set("name", "Alice")
let who = kv_get("name")
print(who)

kv_delete("name")   # "ok", or "error: key 'name' not found"
let keys = kv_keys()
print(keys)
```

### Document Database -- `import "docdb"`

```
import "docdb"

doc_insert("students", {"name": "Alice", "age": 14})
let results = doc_find("students", {"name": "Alice"})
print(results)

let total = doc_count("students")
print(total)
```

### Graph Database -- `import "graphdb"`

```
import "graphdb"

graph_add_node("alice", "Person")
graph_add_node("bob", "Person")
graph_add_edge("alice", "bob", "KNOWS")

let path = graph_shortest_path("alice", "bob")
print(path)
```

### Time-Series Database -- `import "tsdb"`

```
import "tsdb"

ts_add("temperature", 72.5)
ts_add("temperature", 74.0)

let readings = ts_query("temperature")
print(readings)

let avg = ts_avg("temperature", 3600)
print(avg)
```

### Vector Database -- `import "vecdb"`

```
import "vecdb"

vec_insert("song1", [0.9, 0.1, 0.3])
vec_insert("song2", [0.2, 0.8, 0.4])

let similar = vec_search([0.85, 0.15, 0.35], 1)
print(similar)
```

### Column-Family Store -- `import "coldb"`

```
import "coldb"

col_set("grades", "alice", "math", "A+")
let grade = col_get("grades", "alice", "math")
print(grade)
```

### Language Model -- `import "llm"`

```
import "llm"

let code = llm_generate("add two numbers")
print(code)

let valid = llm_write_pebble("add two numbers")
print(valid)

let name = llm_dream("pik")
print(name)
```

`llm_generate` lets the model write freely, so its Pebble-flavoured code doesn't
always parse. `llm_write_pebble` calls in PyLLM's grammar **referee**, which
vetoes every illegal character, so what comes back is always real, parseable
Pebble. A plain-English request is pinned to the top as a comment and the model
writes code underneath. The model picks at random, so every run is different.
One run of `print(llm_write_pebble("add two numbers"))` printed:

```
# add two numbers

let total = 95 * (a - n)
```

It parses, though it doesn't add two numbers: the referee checks the grammar,
not the meaning.

### Computer from NAND gates -- `import "cpu"`

A NAND gate is the tiniest switch there is: it answers "no" only when both of
its inputs say "yes". [PyCPU](https://robcox2910.github.io/pycpu/) stacks
thousands of them, like LEGO bricks, into adders, memory and a whole
processor. Handing it a Pebble program is like handing a recipe to a cook who
only reads number codes: PyCPU translates the recipe into those codes, and the
gate-built computer carries them out one instruction at a time.

```
import "cpu"

let program = "let a = 6\nlet b = 7\nprint(a * b)"
print(cpu_run(program))
print(cpu_steps(program))

print(cpu_run("print(1)\nlet x = 0\nprint(10 // x)"))
print(cpu_run("print([1, 2])"))
```

prints:

```
42

393
1
Division by zero at line 3
error: lists are not supported on PyCPU yet at line 1, column 7
```

`cpu_run` gives back what the program printed (here `42` and its newline, so
`print` adds a blank line). `cpu_steps` counts the instructions the computer
carried out. If the program goes wrong, you get what it printed so far and a
sentence saying what happened; if it uses something PyCPU can't do yet, like a
list, you get an `error:` message instead.

To watch the gates themselves, type `cockpit` in `pystack os`. It opens PyCPU's
Cockpit in the background and tells you where to look:

```
pystack-os> cockpit
The Cockpit is open at http://127.0.0.1:8765
```

Building the full-size computer takes a few seconds. The Cockpit closes when
PyStack stops.

## All Commands

| Command | What It Does |
|---------|-------------|
| `pystack pebble <file.pbl>` | Run a Pebble program with every PyStack module available |
| `pystack sql` | Interactive SQL REPL |
| `pystack os` | PyOS shell with Pebble, SQL, and plugin commands |
| `pystack web` | Browser-based UI at http://localhost:8080 (needs `pip install "fromscratch-pystack[web]"`) |
| `pystack --help` | Show available commands |
| `pystack <file.pbl>` | Shortcut for `pystack pebble <file.pbl>` |

If a Pebble program goes wrong partway through, you still see everything it
printed before the problem, then an `Error:` line saying what went wrong. The
same goes for `pebble run` and `pebble eval` in `pystack os` and the Pebble
panel in `pystack web`.

## Shell Commands

When you run `pystack os`, these commands are available at the
`pystack-os>` prompt:

| Command | What It Does | From |
|---------|-------------|------|
| `pebble run <file.pbl>` | Run a Pebble program | PyOS + Pebble |
| `pebble eval '<code>'` | Evaluate Pebble code inline | PyOS + Pebble |
| `sql <statement>` | Run a SQL statement | PyOS + PyDB |
| `save` | Save everything to `pystack_data/` straight away | PyStack |
| `hash <text>` | Print the SHA-256 hash | PyCrypt |
| `curl <url>` | Fetch a URL | PyWeb + PyNet |
| `webdemo` | Start a real PyWeb async server on localhost: public page, a doorman who says 401 until you log in, a session cookie wristband, then three live events | PyWeb |
| `dns <hostname>` | Resolve hostname to IP | PyNet |
| `overlap [n] [seconds]` | Run n sleeps at once on PyNet's event loop and time them | PyNet |
| `netecho <text>` | Send a message through a local PyNet server and time the round trip | PyNet |
| `wsecho <text>` | Send a message through a local PyNet WebSocket server and print the echo | PyNet |
| `git-hash <text>` | Print the Git blob hash (same as `git hash-object`) | PyGit |
| `git-diff <old> <new>` | Show a diff between two strings | PyGit |
| `mq-put <queue> <msg>` | Put a message on a queue | PyMQ |
| `mq-get <queue>` | Get the next message from a queue | PyMQ |
| `mqnet` | Run a real PyMQ broker on localhost: one worker crashes, its lease comes back to another, a poison job lands in the dead-letter box | PyMQ |
| `dbcrash` | Pull the plug on a journalled PyDB: a helper commits three job runs (with dates and timestamps) and dies mid-way through a fourth; reopening brings back the three and not the fourth | PyDB |
| `kv-set <key> <value>` | Store a value under a key | PyKV |
| `kv-get <key>` | Get a value by key | PyKV |
| `kv-delete <key>` | Delete a key (says so if it wasn't there) | PyKV |
| `kv-keys` | List all keys | PyKV |
| `doc-insert <collection> <json>` | Insert a document | PyDocDB |
| `doc-find <collection> [query]` | Find documents | PyDocDB |
| `doc-count <collection>` | Count documents | PyDocDB |
| `graph <add-node\|add-edge\|path> ...` | Graph database operations | PyGraphDB |
| `ts-add <series> <value>` | Add a data point | PyTSDB |
| `ts-query <series>` | Query a series | PyTSDB |
| `ts-avg <series> <window_seconds>` | Average over a time window | PyTSDB |
| `vec <insert\|search\|cosine> ...` | Vector database operations | PyVecDB |
| `col <set\|get> <family> <row> <col> [value]` | Column-family operations | PyColDB |
| `dream <prompt>` | Dream up new Pokemon names | PyLLM |
| `cockpit` | Open PyCPU's Cockpit in the background and print its address | PyCPU |

## Quick Start

```bash
# Install dependencies (released versions of every sibling project)
uv sync --all-extras

# Run an example program
uv run pystack pebble examples/hello.pbl

# Try the interactive SQL REPL
uv run pystack sql

# Launch the OS shell
uv run pystack os

# Open the browser UI
uv run pystack web

# Run tests
uv run pytest
```

## Developing Alongside a Sibling

Every sibling project comes from its PyPI release (`fromscratch-*` in
`pyproject.toml`), and `uv.lock` records the exact version. A change merged
into a sibling can't affect PyStack until the sibling publishes a release and
PyStack chooses to upgrade.

To try an unreleased change from a sibling checkout next to this one, install
it over the released version:

```bash
uv pip install -e ../pebble-lang
uv run --no-sync pytest
```

Use `uv run --no-sync` while you do this: a plain `uv run` (like `uv sync`)
puts the released version back, which is how you undo the override.

To upgrade a sibling, raise its minimum version in `pyproject.toml`, run
`uv lock --upgrade-package fromscratch-<name>`, and open a pull request so CI
checks the pair together.

## Releasing

1. Merge the change to `main`.
2. Release it: `gh release create vX.Y.Z --target main --generate-notes`
   (or push a `vX.Y.Z` tag); the release workflow publishes it to PyPI.
   A change to the public API bumps the minor version (`v0.1.0` → `v0.2.0`);
   anything else bumps the patch (`v0.1.0` → `v0.1.1`).

## Your Data Is Saved

PyStack is like a real database: what you store is still there next time.
Your SQL tables and the data in `kv`, `docdb`, `graphdb`, `coldb`, `tsdb`,
`vecdb`, `search` and `mq` are all kept in the `pystack_data/` folder. Each
plugin has its own sub-folder (for example `pystack_data/kv/store.json`).

PyStack saves when it stops: `.quit` or `exit`, the end of a script, or
stopping the web server with Ctrl-C. Type `save` in the shell to save
straight away. If PyStack crashes, changes since the last save are lost.

Saving is crash-safe: a fresh copy is written beside the old file and
swapped in at once, so a file is never half-written. If a save file is ever
damaged, PyStack refuses to start and names the file, rather than starting
empty and overwriting your data.

Message queues (`mq`) work like a real broker: messages still waiting in a
queue are saved in `pystack_data/mq/queues.json` and are there next time, in
the same order. Pub/sub subscriptions are different. They are like live
radio: a message published while nobody is listening is gone, and
subscriptions don't outlive the run.

Because data is kept, running the same example twice can add the same
data twice (and the `db` example stops the second time, because its table
already exists). To start fresh, delete the `pystack_data/` folder (or just one
plugin's folder, like `pystack_data/kv/`). Saved search engines keep their
ids; `search_list()` lists them, so a later program can find them. Files in
`pystack_data/search/` that aren't named like a saved engine (`engine_7.json`)
are left alone, with a warning in the log naming each one.

## Plugin System

PyStack uses a plugin system to integrate projects. The built-in
plugins are:

| Plugin | Pebble Module | Shell Commands |
|--------|--------------|----------------|
| CryptoPlugin | `crypto` | `hash` |
| WebPlugin | `web` | `curl`, `webdemo` |
| GitPlugin | `git` | `git-hash`, `git-diff` |
| NetPlugin | `net` | `dns`, `overlap`, `netecho`, `wsecho` |
| SearchPlugin | `search` | (none -- used from Pebble) |
| MQPlugin | `mq` | `mq-put`, `mq-get`, `mqnet` |
| PyDBPlugin | (none) | `dbcrash` |
| PySchedulerPlugin | (none) | `sched`, `schedagents`, `schedalerts`, `schedweb` |
| KVPlugin | `kv` | `kv-set`, `kv-get`, `kv-delete`, `kv-keys` |
| DocDBPlugin | `docdb` | `doc-insert`, `doc-find`, `doc-count` |
| GraphDBPlugin | `graphdb` | `graph` |
| TSDBPlugin | `tsdb` | `ts-add`, `ts-query`, `ts-avg` |
| VecDBPlugin | `vecdb` | `vec` |
| ColDBPlugin | `coldb` | `col` |
| LLMPlugin | `llm` | `dream` |
| CPUPlugin | `cpu` | `cockpit` |

The `db` module comes from the Pebble-DB adapter instead of a plugin,
because it needs this environment's database.

PyStack hands Pebble each environment's own modules on every run (through
Pebble's public `run_source`), so two environments never see each other's
data.

Each plugin can:

- Add a new stdlib module to the Pebble language (`import "crypto"`)
- Add new commands to the PyOS shell (`hash`, `curl`, `dns`, etc.)
- Load its saved data at start-up (`load_state(folder)`), save it
  (`save_state(folder)`) and clean up (`on_shutdown()`)
- Run custom setup logic at boot time (`on_boot()`)

A plugin keeps its data on itself (`self`), never in module-level
variables, and saves into its own folder, `pystack_data/<module>/`.

The built-in plugins are registered in `PyStackEnvironment`. Every time
PyStack starts (`pystack pebble`, `pystack os` or `pystack web`), it also
discovers plugins from other installed packages through Python entry points
(the `pystack.plugins` group).

<!-- series:start -->
## Related Projects

This project is one of a series that builds real systems "from scratch in Python" to teach how they work. See the [series home](https://robcox2910.github.io/) for the full story.

| Project | What it teaches | Repository | Docs | PyPI |
| --- | --- | --- | --- | --- |
| PyOS | Operating systems | [py-os](https://github.com/robcox2910/py-os) | [Docs](https://robcox2910.github.io/py-os/) | [fromscratch-pyos](https://pypi.org/project/fromscratch-pyos/) |
| Pebble | Compilers and programming languages | [pebble-lang](https://github.com/robcox2910/pebble-lang) | [Docs](https://robcox2910.github.io/pebble-lang/) | [fromscratch-pebble](https://pypi.org/project/fromscratch-pebble/) |
| PyDB | Relational databases | [pydb](https://github.com/robcox2910/pydb) | [Docs](https://robcox2910.github.io/pydb/) | [fromscratch-pydb](https://pypi.org/project/fromscratch-pydb/) |
| PyKV | Key-value stores | [pykv](https://github.com/robcox2910/pykv) | [Docs](https://robcox2910.github.io/pykv/) | [fromscratch-pykv](https://pypi.org/project/fromscratch-pykv/) |
| PyDocDB | Document databases | [pydoc-db](https://github.com/robcox2910/pydoc-db) | [Docs](https://robcox2910.github.io/pydoc-db/) | [fromscratch-pydocdb](https://pypi.org/project/fromscratch-pydocdb/) |
| PyGraphDB | Graph databases | [pygraphdb](https://github.com/robcox2910/pygraphdb) | [Docs](https://robcox2910.github.io/pygraphdb/) | [fromscratch-pygraphdb](https://pypi.org/project/fromscratch-pygraphdb/) |
| PyTSDB | Time-series databases | [pytsdb](https://github.com/robcox2910/pytsdb) | [Docs](https://robcox2910.github.io/pytsdb/) | [fromscratch-pytsdb](https://pypi.org/project/fromscratch-pytsdb/) |
| PyVecDB | Vector databases | [pyvecdb](https://github.com/robcox2910/pyvecdb) | [Docs](https://robcox2910.github.io/pyvecdb/) | [fromscratch-pyvecdb](https://pypi.org/project/fromscratch-pyvecdb/) |
| PyColDB | Column-family databases | [pycoldb](https://github.com/robcox2910/pycoldb) | [Docs](https://robcox2910.github.io/pycoldb/) | [fromscratch-pycoldb](https://pypi.org/project/fromscratch-pycoldb/) |
| PyCrypt | Cryptography | [pycrypt](https://github.com/robcox2910/pycrypt) | [Docs](https://robcox2910.github.io/pycrypt/) | [fromscratch-pycrypt](https://pypi.org/project/fromscratch-pycrypt/) |
| PyNet | Computer networking | [pynet](https://github.com/robcox2910/pynet) | [Docs](https://robcox2910.github.io/pynet/) | [fromscratch-pynet](https://pypi.org/project/fromscratch-pynet/) |
| PyWeb | HTTP web servers | [pyweb](https://github.com/robcox2910/pyweb) | [Docs](https://robcox2910.github.io/pyweb/) | [fromscratch-pyweb](https://pypi.org/project/fromscratch-pyweb/) |
| PyGit | Version control | [pygit](https://github.com/robcox2910/pygit) | [Docs](https://robcox2910.github.io/pygit/) | [fromscratch-pygit](https://pypi.org/project/fromscratch-pygit/) |
| PySearch | Search engines | [pysearch](https://github.com/robcox2910/pysearch) | [Docs](https://robcox2910.github.io/pysearch/) | [fromscratch-pysearch](https://pypi.org/project/fromscratch-pysearch/) |
| PyMQ | Message queues | [pymq](https://github.com/robcox2910/pymq) | [Docs](https://robcox2910.github.io/pymq/) | [fromscratch-pymq](https://pypi.org/project/fromscratch-pymq/) |
| PyLLM | Language models (the brain) | [pyllm](https://github.com/robcox2910/pyllm) | [Docs](https://robcox2910.github.io/pyllm/) | [fromscratch-pyllm](https://pypi.org/project/fromscratch-pyllm/) |
| PyScheduler | Job scheduling | [pyscheduler](https://github.com/robcox2910/pyscheduler) | [Docs](https://robcox2910.github.io/pyscheduler/) | [fromscratch-pyscheduler](https://pypi.org/project/fromscratch-pyscheduler/) |
| PyCPU | Computers from logic gates | [pycpu](https://github.com/robcox2910/pycpu) | [Docs](https://robcox2910.github.io/pycpu/) | [fromscratch-pycpu](https://pypi.org/project/fromscratch-pycpu/) |
| **PyStack** | **Full-stack integration** | [pystack](https://github.com/robcox2910/pystack) | [Docs](https://robcox2910.github.io/pystack/) | [fromscratch-pystack](https://pypi.org/project/fromscratch-pystack/) |
<!-- series:end -->

<!-- docs:start -->
## Documentation

Full docs (with kid-friendly explanations of every idea): https://robcox2910.github.io/pystack/

## Install

[![PyPI](https://img.shields.io/pypi/v/fromscratch-pystack)](https://pypi.org/project/fromscratch-pystack/)

```bash
pip install fromscratch-pystack
```
<!-- docs:end -->

## License

MIT
