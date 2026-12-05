---
title: "Build your own full software stack in Python"
description: "Join every project in the From scratch in Python series into one working platform, so a single Pebble program can use a database, a message queue, a language model and more."
---

# PyStack: Build Your Own Full Software Stack in Python

A school is more than its rooms: the hallways join the library, the
filing cabinets and the front office, so you can walk from one to the
next. PyStack is the hallways for the whole series. It joins every other
project into one platform, so a single Pebble program can use a database,
a message queue, a language model and more.

## What You'll Learn

- How separate programs can be joined up so they work as one system.
- How a small programming language (Pebble) can be given new powers by
  handing it extra functions, called modules.
- How plugins let you add a new part to a system without changing the
  parts that are already there.
- How a plugin can keep its own data in its own folder, so it is still
  there next time.

## Where to Start

1. Build your own tiny version in the
   [step-by-step tutorial](tutorial.md): a key-value store, a message
   queue and a Git plugin, each saving its data in its own folder.
2. Then try the real thing with [Four Ways to Use PyStack](#four-ways-to-use-pystack)
   below.
3. Then read the rest of this page in order, and finish with
   [Property Testing](property-testing.md), which checks that saving and
   loading never loses anything.

## Install

You need Python 3.14 or newer.

```bash
pip install fromscratch-pystack
```

It pulls in every other project in the series too. Check it works:

```bash
pystack --help
```

The web UI needs the `web` extra (it uses the Flask library):

```bash
pip install "fromscratch-pystack[web]"
```

### Working From a Clone

To read the code or run the tests, clone it from
[GitHub](https://github.com/robcox2910/pystack). This uses
[uv](https://docs.astral.sh/uv/getting-started/installation/), a tool that
installs Python packages and runs project commands.

```bash
# Clone the repository
git clone https://github.com/robcox2910/pystack.git
cd pystack

# Install all dependencies (every project in the series, wired together)
uv sync --all-extras

# Run an example
uv run pystack pebble examples/hello.pbl

# Run the tests
uv run pytest
```

## What's a "Full Stack"?

A **full stack** is all the layers of software that make a computer
useful. Think of it like a school. A school isn't just one thing -- it's
a building, a language, filing cabinets, locks, a phone system, a
library, an intercom, and hallways that connect them all.

PyStack connects every other project in the "from scratch in Python"
series. Each one teaches you how a real piece of technology works:

| Project | What It Is | School Analogy |
|---------|-----------|----------------|
| **PyOS** | Operating system | The school building -- manages everything |
| **Pebble** | Programming language | The language students speak |
| **PyDB** | Database engine | The filing cabinet -- stores and retrieves data |
| **PyKV** | Key-value store | The cubby holes -- one labelled box per thing |
| **PyDocDB** | Document database | The index-card box -- every card has its own fields |
| **PyGraphDB** | Graph database | The friendship map -- who knows whom |
| **PyTSDB** | Time-series database | The attendance logbook -- readings over time |
| **PyVecDB** | Vector database | The "find similar" recommendation board |
| **PyColDB** | Column-family store | The flexible report cards |
| **PyCrypt** | Cryptography toolkit | The combination lock -- keeps secrets safe |
| **PyWeb** | HTTP web server | The front office -- talks to visitors |
| **PyNet** | Networking library (DNS, event loop, messaging, WebSockets) | The phone system -- connects to the outside world |
| **PyGit** | Version control | The yearbook archive -- tracks every change |
| **PySearch** | Full-text search engine | The library index -- finds things fast |
| **PyMQ** | Message queue | The intercom -- sends messages between rooms |
| **PyLLM** | Language model | The imagination -- dreams up new text |
| **PyScheduler** | Job scheduler | The timetable -- runs jobs at the right time |
| **PyCPU** | A computer built from NAND gates | The clockwork robot in the science lab |
| **PyStack** | Integration layer | The hallways connecting everything |

Each project is built from scratch in this series. PyStack is the
hallways -- it lets a single Pebble program use any of these systems
together.

## Pebble Modules

When PyStack runs a Pebble program, it hands Pebble a set of extra
**modules**. A module is a named box of functions. Write
`import "modulename"` at the top of your Pebble program to use one.
The `db` module comes from PyStack's database adapter; all the others
come from plugins (more on both [below](#how-it-works)).

| Module | Project | Functions |
|--------|---------|-----------|
| `db` | PyDB | `db_query(sql)`, `db_execute(sql)`, `db_tables()` |
| `crypto` | PyCrypt | `hash(text)`, `caesar_encrypt(text, shift)`, `caesar_decrypt(text, shift)`, `hmac_sign(msg, key)`, `hmac_verify(msg, tag, key)` |
| `web` | PyWeb + PyNet | `http_get(url)`, `url_parse(url)` |
| `git` | PyGit | `git_hash(text)`, `git_diff(old, new)` |
| `net` | PyNet | `dns_lookup(hostname)`, `url_parse(url)`, `base64_encode(text)`, `base64_decode(text)` |
| `search` | PySearch | `search_create()`, `search_add(engine, id, text)`, `search_query(engine, query)`, `search_list()` |
| `mq` | PyMQ | `mq_create(name)`, `mq_put(name, msg)`, `mq_get(name)`, `mq_publish(topic, msg)`, `mq_subscribe(topic)`, `mq_receive(topic)` |
| `kv` | PyKV | `kv_set(key, value)`, `kv_get(key)`, `kv_delete(key)`, `kv_keys()` |
| `docdb` | PyDocDB | `doc_insert(collection, doc)`, `doc_find(collection, query)`, `doc_count(collection)` |
| `graphdb` | PyGraphDB | `graph_add_node(id, label)`, `graph_add_edge(source, target, label)`, `graph_bfs(start)`, `graph_shortest_path(source, target)` |
| `tsdb` | PyTSDB | `ts_add(series, value)`, `ts_query(series)`, `ts_avg(series, window_seconds)` |
| `vecdb` | PyVecDB | `vec_insert(id, vector)`, `vec_search(vector, k)`, `vec_cosine(a, b)` |
| `coldb` | PyColDB | `col_set(family, row, column, value)`, `col_get(family, row, column)`, `col_delete(family, row, column)` |
| `llm` | PyLLM | `llm_generate(prompt)`, `llm_write_pebble(prompt)`, `llm_dream(prompt)` |
| `cpu` | PyCPU | `cpu_run(source)`, `cpu_steps(source)` |

Every one of them calls real code from a real project in the series.
(PyOS and PyScheduler don't add a module: PyOS runs the shell, and
PyScheduler adds shell commands.)

## Four Ways to Use PyStack

### 1. Run a Pebble Program With Every Module Available

Write a program that creates a table, adds data, and queries it:

```
import "db"

db_execute("CREATE TABLE friends (name TEXT, age INTEGER)")
db_execute("INSERT INTO friends VALUES ('Alice', 12)")
db_execute("INSERT INTO friends VALUES ('Bob', 13)")

let friends = db_query("SELECT * FROM friends")
for f in friends {
    print(f["name"] + " is " + str(f["age"]))
}
```

Save it as `hello_db.pbl` and run it:

```bash
pystack pebble hello_db.pbl
```

It prints:

```
Alice is 12
Bob is 13
```

PyStack keeps your data in a `pystack_data/` folder, so the table is still
there next time. Run the program a second time and it stops with
`Error: CREATE TABLE failed: Table 'friends' already exists`. Delete the
`pystack_data/` folder to start fresh.

If a program goes wrong partway through, you still see what it printed
before the problem, then an `Error:` line. Save this as `countdown.pbl`:

```
print("Counting down")
let steps = 0
print(10 // steps)
```

`pystack pebble countdown.pbl` prints:

```
Counting down
Error: Division by zero at line 3, column 10
```

### 2. Use the Integrated OS Shell

A **shell** is a program where you type commands and it answers. The
PyStack OS shell has `pebble`, `sql`, and all plugin commands built in:

```
$ pystack os
pystack-os> pebble eval 'print(1 + 2)'
3
pystack-os> sql CREATE TABLE scores (player TEXT, score INTEGER)
┌────────────────────────┐
│ result                 │
├────────────────────────┤
│ Table 'scores' created │
└────────────────────────┘
1 row returned
pystack-os> hash hello
2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824
pystack-os> mq-put orders "one coffee"
Queued on 'orders': "one coffee"
pystack-os> mq-get orders
"one coffee"
pystack-os> mqnet
broker: listening on a free local port
boss: declared queue 'jobs' (2 attempts per job)
worker A: took job-1 (attempt 1) and crashed - connection lost
broker: took job-1 back from worker A (lease returned, attempt 1 used up)
worker B: job-1 done (attempt 2)
worker B: job-2 done (attempt 1)
worker B: job-boom failed (attempt 1)
worker B: job-boom failed (attempt 2)
dead: job-boom (max_attempts) - poison job
announced: $sys.dead.jobs
broker: closed
```

Type `exit` to leave the shell.

### 3. Open the Web UI

A browser-based interface with three panels, one per tab. It needs the `web` extra
(it uses the Flask library), so install that first:

```bash
pip install "fromscratch-pystack[web]"
pystack web
```

Then open <http://localhost:8080> in your browser.

- **OS Terminal** -- type shell commands
- **Pebble Editor** -- write and run code
- **SQL Console** -- query the database

### 4. Use the Interactive SQL REPL

A REPL (read, evaluate, print, loop) reads a line you type, runs it,
prints the answer and waits for the next line.

```
$ pystack sql
pydb> CREATE TABLE cards (name TEXT, power INTEGER)
pydb> INSERT INTO cards VALUES ('Pikachu', 55)
pydb> SELECT * FROM cards
┌─────────┬───────┐
│ name    │ power │
├─────────┼───────┤
│ Pikachu │    55 │
└─────────┴───────┘
1 row returned
```

(Each command also prints a small result table, left out here.) Type
`.quit` to leave.

## Shell Commands in PyStack OS

When you run `pystack os`, these commands are available at the prompt.
The first four come from the core adapters. The rest come from plugins.

| Command | What It Does | Provided By |
|---------|-------------|-------------|
| `pebble run <file>` | Run a Pebble program | Core (OS-Pebble adapter) |
| `pebble eval '<code>'` | Evaluate Pebble code inline | Core (OS-Pebble adapter) |
| `sql <statement>` | Run a SQL statement | Core (OS-DB adapter) |
| `save` | Save everything to `pystack_data/` straight away | Core |
| `hash <text>` | Print the SHA-256 hash of text | CryptoPlugin |
| `curl <url>` | Fetch a URL and print the body | WebPlugin |
| `webdemo` | Visit PyWeb's async restaurant: read the public menu, get turned away by the doorman, log in for a wristband (session cookie), then listen to a live stream of three events | WebPlugin |
| `dns <hostname>` | Resolve a hostname to an IP address | NetPlugin |
| `overlap [n] [seconds]` | Run n sleeps at once on PyNet's event loop and time them | NetPlugin |
| `netecho <text>` | Send a message through a local PyNet server and time the round trip | NetPlugin |
| `wsecho <text>` | Send a message through a local PyNet WebSocket server and print the echo | NetPlugin |
| `git-hash <text>` | Print the SHA-1 hash (Git-style) | GitPlugin |
| `git-diff <old> <new>` | Show a unified diff | GitPlugin |
| `mq-put <queue> <msg>` | Put a message on a named queue | MQPlugin |
| `mq-get <queue>` | Get the next message from a queue | MQPlugin |
| `mqnet` | Visit PyMQ's networked post office: one worker crashes, its lease comes back to another, a poison job lands in the dead-letter box | MQPlugin |
| `dbcrash` | Pull the plug on PyDB's diary-keeping (journalled) database: three finished job runs survive a crash, the unfinished fourth is gone | PyDBPlugin |
| `sched` | Run a tiny job chain on PyScheduler: a flaky job passes on its retry, a cleanup job is skipped because nothing failed, and the history survives a restart | PySchedulerPlugin |
| `schedagents` | Hand PyScheduler jobs to two helper agents on other desks: one job is pinned to `build-01`, one asks for a helper tagged `gpu`, and the output says who ran each | PySchedulerPlugin |
| `schedalerts` | Make a PyScheduler job fail and follow its alert: stored first, routed to a log notifier, delivered once | PySchedulerPlugin |
| `schedweb [--seconds N]` | Open PyScheduler's web UI over a dozen demo jobs and three days of runs (log in as admin / demo); stops on Ctrl-C or after N seconds | PySchedulerPlugin |
| `kv-set <key> <value>` | Store a value under a key | KVPlugin |
| `kv-get <key>` | Get a value by key | KVPlugin |
| `kv-delete <key>` | Delete a key (says so if it wasn't there) | KVPlugin |
| `kv-keys` | List all keys | KVPlugin |
| `doc-insert <collection> <json>` | Insert a document | DocDBPlugin |
| `doc-find <collection> [query]` | Find documents | DocDBPlugin |
| `doc-count <collection>` | Count documents | DocDBPlugin |
| `graph <add-node\|add-edge\|path> ...` | Graph database operations | GraphDBPlugin |
| `ts-add <series> <value>` | Add a data point | TSDBPlugin |
| `ts-query <series>` | Show every point in a series | TSDBPlugin |
| `ts-avg <series> <window_seconds>` | Average over time windows | TSDBPlugin |
| `vec <insert\|search\|cosine> ...` | Vector database operations | VecDBPlugin |
| `col <set\|get> <family> <row> <col> [value]` | Column-family operations | ColDBPlugin |
| `dream <prompt>` | Dream up new Pokemon names | LLMPlugin |
| `cockpit` | Open PyCPU's Cockpit, a web page for watching a NAND-gate computer work, in the background and print its address; it closes when PyStack stops | CPUPlugin |

Plus all the standard PyOS commands like `ls`, `cat`, `mkdir`, `help`,
and more.

## Run Pebble on a Computer Made of NAND Gates

A NAND gate is the tiniest switch there is: it answers "no" only when both of
its inputs say "yes". [PyCPU](https://robcox2910.github.io/pycpu/) stacks
thousands of them, like LEGO bricks, into adders, memory and a whole
processor. Handing it a Pebble program is like handing a recipe to a cook who
only reads number codes: PyCPU translates the recipe into those codes, and the
gate-built computer carries them out one instruction at a time.

| Function | What It Gives Back |
|----------|--------------------|
| `cpu_run(source)` | What the program printed; if it went wrong, what it printed so far and a sentence saying what happened |
| `cpu_steps(source)` | How many instructions the computer carried out |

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

The blank line is there because `cpu_run` hands back `42` with its own
newline, and `print` adds another. Lists are something PyCPU can't run yet, so
that program comes back as an `error:` message.

To watch the gates themselves, type `cockpit` in `pystack os`:

```
pystack-os> cockpit
The Cockpit is open at http://127.0.0.1:8765
```

Open the address in your browser. Building the full-size computer takes a few
seconds, and the Cockpit closes when PyStack stops.

## How It Works

PyStack uses **adapters** and **plugins** to connect projects together.
Think of them like translators between people who speak different
languages.

```
Your Pebble program calls db_query("SELECT * FROM pets")
    |
    +-- The adapter translates this for PyDB
    |       |
    |       +-- PyDB parses the SQL and runs it
    |               |
    |               +-- Results come back as a Pebble list
    |
    +-- print(results)  -- your program gets the data!
```

**Adapters** connect the core systems (Pebble to PyDB, PyOS to Pebble).
They are small: each is a single short file.

**Plugins** connect every other project (PyCrypt, PyWeb, PyKV, PyMQ and
the rest). A plugin can give Pebble a module, add shell commands, or both.

## Plugin System

Every project beyond the core three (PyOS, Pebble, PyDB) has its own
plugin, and PyDB has one too, for its crash demo:

| Plugin | Pebble Module | Shell Commands | Project |
|--------|--------------|----------------|---------|
| CryptoPlugin | `import "crypto"` | `hash` | PyCrypt |
| WebPlugin | `import "web"` | `curl`, `webdemo` | PyWeb |
| GitPlugin | `import "git"` | `git-hash`, `git-diff` | PyGit |
| NetPlugin | `import "net"` | `dns`, `overlap`, `netecho`, `wsecho` | PyNet |
| SearchPlugin | `import "search"` | (none) | PySearch |
| MQPlugin | `import "mq"` | `mq-put`, `mq-get`, `mqnet` | PyMQ |
| PyDBPlugin | (none) | `dbcrash` | PyDB |
| PySchedulerPlugin | (none) | `sched`, `schedagents`, `schedalerts`, `schedweb` | PyScheduler |
| KVPlugin | `import "kv"` | `kv-set`, `kv-get`, `kv-delete`, `kv-keys` | PyKV |
| DocDBPlugin | `import "docdb"` | `doc-insert`, `doc-find`, `doc-count` | PyDocDB |
| GraphDBPlugin | `import "graphdb"` | `graph` | PyGraphDB |
| TSDBPlugin | `import "tsdb"` | `ts-add`, `ts-query`, `ts-avg` | PyTSDB |
| VecDBPlugin | `import "vecdb"` | `vec` | PyVecDB |
| ColDBPlugin | `import "coldb"` | `col` | PyColDB |
| LLMPlugin | `import "llm"` | `dream` | PyLLM |
| CPUPlugin | `import "cpu"` | `cockpit` | PyCPU |

The `db` module is handled separately by the Pebble-DB adapter because
it needs a live database instance.

Each plugin is a Python class built on the `Plugin` base class (it
*extends* `Plugin`, which means it starts with everything `Plugin` has and
adds its own parts). A plugin can:

1. **Register a Pebble module** -- so programs can `import` it
2. **Add shell commands** -- available in `pystack os`
3. **Run boot logic** -- custom setup when PyStack starts (`on_boot()`)
4. **Load and save its data** -- `load_state(folder)` at start-up and
   `save_state(folder)` when PyStack saves, each in its own folder
   inside `pystack_data/`
5. **Clean up** -- `on_shutdown()` when PyStack stops

Every time PyStack starts (`pystack pebble`, `pystack os` or
`pystack web`), it also looks for plugins from other installed packages,
through Python entry points (the `pystack.plugins` group), so other
packages can extend PyStack without changing its code. An entry point is
a label a package adds to its install details, saying "here is a plugin
for PyStack, and this is where to find it".

Want to build one yourself first? The
[step-by-step tutorial](tutorial.md) has you write a tiny plugin-powered
stack, with a key-value store, a message queue and a Git plugin that each
keep their own data in their own folder, in about 100 lines of plain Python.

This project is part of the [From scratch in Python](https://robcox2910.github.io/) series.
