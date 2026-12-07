# uv for beginners: set up and run this repo

> ~10 min read · no prerequisites · ← [Environment setup](environment.md)

## In one sentence

**uv** is one tool that installs Python packages, keeps each project's packages separate, and
runs your scripts, so "it works on my machine" also works on yours.

## Why do we need it?

Without a tool like uv, every project on your computer installs packages into the **same**
Python. Sooner or later two projects need different versions of one package, and one of them
breaks:

```
 WITHOUT uv (one shared Python)            WITH uv (one .venv per project)

   Mac Python                                Mac Python (nothing installed in it)
   ├── elasticsearch 8  ← project A needs      ├── project A/.venv → elasticsearch 8
   └── elasticsearch 9  ← project B needs      └── project B/.venv → elasticsearch 9
        ✗ only one can be installed                ✓ each project has its own
```

uv also writes down the **exact** version of every package in a lock file, so a new person gets
exactly the same packages you have.

| | pip (old way) | uv |
|---|---|---|
| Create an environment | `python -m venv .venv`, then `source .venv/bin/activate` | automatic |
| Install packages | `pip install x`, then remember to update `requirements.txt` | `uv add x` (updates the files for you) |
| Same versions for everyone | not guaranteed | yes, from `uv.lock` |
| Speed | slow | very fast |

## The 3 files uv uses

```
 pyproject.toml  ──(uv lock)──►  uv.lock  ──(uv sync)──►  .venv/
 ① what you want                ② exact versions          ③ the installed packages
 "langchain >= 1.5"             "langchain == 1.5.2"       (a folder with Python + packages)
 you edit it (via uv add)       uv writes it               uv builds it
 ✅ commit                       ✅ commit                   ❌ never commit (in .gitignore)
```

- **`pyproject.toml`**: the list of packages the project needs. `uv add` edits it for you.
- **`uv.lock`**: the exact versions that were installed. Think of it as the recipe.
- **`.venv/`**: the installed packages. Think of it as the dish cooked from the recipe. If it ever
  breaks, delete it and run `uv sync` to cook it again.

**Rule:** uv works on the project whose `pyproject.toml` is in your current folder (or the
nearest folder above it). So **which folder you are in decides which project you are using.**

## This repo has 2 uv projects

| Project | Folder to run commands from | What it is | How you run things |
|---|---|---|---|
| Learning modules | repo root `Agentic-System-Design/` | the course exercises (`modules/`) | `uv run modules/01-rag/1_semantic_rag.py` |
| Capstone | `capstone_project/` | the AI coding agent `my_claude` | `my_claude` (from any folder) |

They have separate `pyproject.toml`, `uv.lock` and `.venv/` folders, so the capstone's packages
never mix with the exercises' packages.

## Step by step: first-time setup

### 1. Install uv (once per computer)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Close and reopen the terminal, then check it works:

```bash
uv --version
```

uv can also download Python for you, so you don't need to install Python yourself.

### 2. Get the code

```bash
git clone git@github.com:prudhivi99/Agentic-System-Design.git
cd Agentic-System-Design
```

### 3. Set up the learning modules (repo root)

```bash
uv sync                      # creates .venv/ and installs everything from uv.lock
cp .env.example .env         # then open .env and fill in OPENAI_API_KEY
uv run modules/01-rag/1_semantic_rag.py
```

The first `uv sync` is large (PyTorch comes with `sentence-transformers`), so give it a few
minutes.

### 4. Set up the capstone (`capstone_project/`)

The capstone also needs **Docker Desktop** ([download](https://www.docker.com/products/docker-desktop/))
for Elasticsearch and Neo4j. ChromaDB needs nothing: it runs inside Python.

```bash
cd capstone_project
uv sync                              # creates capstone_project/.venv
cp .env.example .env                 # fill in OPENAI_API_KEY and choose a NEO4J_PASSWORD (8+ chars)
docker compose up -d                 # start Elasticsearch + Neo4j (Docker Desktop must be open)
uv tool install --editable . --python 3.12   # makes `my_claude` work in any folder
```

Now run it from any project folder:

```bash
cd ../sample_data/sample_project
my_claude                      # type /exit to quit
```

**Or the tutor's way: activate the capstone's `.venv`.** This also works from any folder, but
only in the terminal where you ran `source` (repeat it in every new terminal):

```bash
source /path/to/Agentic-System-Design/capstone_project/.venv/bin/activate
my_claude
deactivate                           # when you're done
```

This is the uv version of the tutor's
`source $(poetry -C <path>/capstone_project env info --path)/bin/activate`. With uv the venv
is always at `capstone_project/.venv`, so you don't need a command to find it.

When you're done for the day: `cd capstone_project && docker compose down` (your data is kept).

### Why the capstone uses Python 3.12

The code parser uses `tree-sitter-languages`, which is no longer updated and only works up to
Python 3.12. So `capstone_project/` is pinned to 3.12 (`requires-python` in `pyproject.toml`
and the `.python-version` file). uv downloads 3.12 by itself the first time. The learning
modules at the repo root are not affected.

## Everyday commands

Run these from the folder of the project you mean (repo root **or** `capstone_project/`).

| I want to… | Command |
|---|---|
| Install everything (new computer, or after `git pull`) | `uv sync` |
| Add a package | `uv add <package>` |
| Add a package with a minimum version | `uv add "langchain>=1.5"` |
| Remove a package | `uv remove <package>` |
| See what's installed | `uv pip list` |
| Run a script | `uv run path/to/script.py` |
| Run a command from the project | `uv run my_claude` |
| Rebuild a broken `.venv` | `rm -rf .venv && uv sync` |

**Capstone only** (`my_claude` command):

| I want to… | Command |
|---|---|
| Install the command (once) | `uv tool install --editable . --python 3.12` |
| Update it **after `uv add` / `uv remove`** | `uv tool install --editable . --force --python 3.12` |
| See installed commands | `uv tool list` |
| Remove the command | `uv tool uninstall my-claude` |

**Why the `--force` step?** `uv tool install` gives the `my_claude` command its **own**
environment (separate from `capstone_project/.venv`). Thanks to `--editable`, code changes show
up immediately, but new packages only reach that environment when you reinstall.

```
 you edit main.py        → shows up right away          (editable)
 you run uv add rich     → capstone_project/.venv has it
                           my_claude command doesn't, until:
                           uv tool install --editable . --force --python 3.12
```

## Coming from pip or Poetry?

| pip | Poetry | uv |
|---|---|---|
| `python -m venv .venv` | (automatic) | (automatic) |
| `pip install -r requirements.txt` | `poetry install` | `uv sync` |
| `pip install x` | `poetry add x` | `uv add x` |
| `pip uninstall x` | `poetry remove x` | `uv remove x` |
| `source .venv/bin/activate`, then `python x.py` | `poetry run python x.py` | `uv run x.py` |
| `source .venv/bin/activate` | `source $(poetry -C <path> env info --path)/bin/activate` | `source <path>/capstone_project/.venv/bin/activate` |
| `pipx install -e .` | (none) | `uv tool install --editable . --python 3.12` |
| `requirements.txt` | `poetry.lock` | `uv.lock` |

Your course tutor uses Poetry. When you see a `poetry ...` command in the course, use the uv
command in the same row.

## Common problems

| You see | Why | Fix |
|---|---|---|
| `warning: VIRTUAL_ENV=... does not match the project environment path .venv and will be ignored` | Another project's `.venv` is active in your terminal (VS Code activates the root one). uv uses the right one anyway. | Ignore it, or run `deactivate` first. |
| `my_claude: command not found` | The command isn't installed, or `~/.local/bin` isn't on your PATH | Run `uv tool install --editable . --python 3.12` in `capstone_project/`. If it still fails: `uv tool update-shell`, then reopen the terminal. |
| `ModuleNotFoundError` when running `my_claude`, but `uv run my_claude` works | You added a package but didn't update the command's own environment | `uv tool install --editable . --force --python 3.12` |
| `ModuleNotFoundError` with `uv run` | You're in the wrong folder (the other project), or you didn't `uv add` the package | `cd` into the right project folder, then `uv add <package>` |
| `Expected a Python module at: my_claude/__init__.py` | uv needs this (empty) file to build the package; Poetry doesn't | Create an empty `my_claude/__init__.py` |
| `SSLCertVerificationError` (e.g. connecting to Neo4j Aura or any HTTPS site) | The python.org installer for macOS doesn't set up certificates | Run `/Applications/Python 3.13/Install\ Certificates.command` (use your Python version) |
| `tree-sitter-languages have no wheels with a matching Python version tag (e.g. cp313)` | The package only supports Python ≤ 3.12 | Use Python 3.12 for the capstone (already pinned). Check with `uv run python --version`. |
| `Cannot connect to the Docker daemon` | Docker Desktop isn't open | Open Docker Desktop, wait until it says running, try again |

## Check yourself

1. You cloned the repo on a new laptop. Which command installs the packages, and where do the
   exact versions come from?
2. You ran `uv add rich` in `capstone_project/`. Why does `my_claude` still say
   `No module named 'rich'`?
3. Which of `pyproject.toml`, `uv.lock`, `.venv/` do you commit to git, and why?
4. You run `uv add pandas` from the repo root, but you meant it for the capstone. What happened?

<details>
<summary>Answers</summary>

1. `uv sync`. The exact versions come from `uv.lock`, so you get the same packages as everyone
   else.
2. The command has its own environment. `uv add` only installed `rich` into
   `capstone_project/.venv`. Run `uv tool install --editable . --force --python 3.12` to update the command.
3. Commit `pyproject.toml` and `uv.lock` (the wish list and the recipe). Never commit `.venv/`:
   it's big, only works on your computer, and `uv sync` can rebuild it from `uv.lock`.
4. It went into the **root** project (the learning modules), because uv uses the
   `pyproject.toml` of the folder you're in. Undo it with `uv remove pandas` at the root, then
   `cd capstone_project && uv add pandas`.
</details>

---

← [Environment setup](environment.md) · [Capstone README](../../capstone_project/README.md) →
