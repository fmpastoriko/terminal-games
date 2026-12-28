# terminal-games

Two terminal games that share one engine: `shp` practises Linux commands, and `dmd` practises data modelling.

## Install

```bash
uv tool install --editable .
```

Or skip the install and run `./play dmd` or `./play shp`.

## Play

```bash
shp
dmd
```

`shp` needs Linux with `bwrap`. Your shell runs in a sandbox, so nothing you type can touch your real files. `dmd` runs anywhere Python 3.13 runs.

Both games keep their own save folder and continue where you stopped. Leave with `exit`.

| Type | What it does |
| --- | --- |
| `goal` | show the level again |
| `next` | start the next level once this one is done |
| `answer <words>` | answer the question of a level |
| `restart` | build the same level again from the start |
| `skip` | give up on a review and go on |
| `levels` | list all levels and their review dates |
| `level N` | practise a finished level |

Finished levels come back for review after 1, 3, 7, 21 and 60 days.

## shp

The game notices by itself when a level is solved, and `goal` ticks the parts that are done.

## dmd

- `check` runs the checks of a build or draw level and stops at the first one that fails.
- Type SQL to query the level data. On build levels your `solution.sql` runs first; if it has an error, that is shown above the result. Ctrl+C stops a running query.
- A line that does not end with `;` waits for more lines with the prompt `  -> `. An empty line ends the statement.
- Your files are in `save/dmd/NN/`: `level.duckdb` holds the level data and opens in any DuckDB client, and `solution.sql` or `erd.mmd` is your answer. `dmd` does not read changes you make to `level.duckdb`.
- `restart` moves your answer file to `previous.sql` or `previous.mmd` unless it is still the starter file.
- On a name level, `answer <term>` checks the term and `next` moves on.

## Save

Saves are in `save/shp` and `save/dmd`. Delete one folder to start that game over.

## Levels

`levels/shp`, `spoilers/dmd` and `tests/test_dmd_erd.py` hold the answers, so do not read them before you play.

To add a level to `shp`, create `levels/shp/31.py` with `TITLE`, `NEW`, `USES` and `build(world)`, which returns a `Puzzle`:

- Take every random name from `world.words()` and every other random choice from `world.rng`.
- Create files only with `world.file()`, `world.folder()` and `world.link()`.
- Write `answer` in lower case.
- Give a `solution` script and two `wrong` scripts.
- Run `uv run pytest`; it plays every level in the sandbox.

To add a level to `dmd`, add one folder, `levels/dmd/NN/`, with the next number. Every level needs `goal.md` and a `level.toml` with `title` and `kind`:

| Kind | The player | `level.toml` also needs | `seed.sql` |
| --- | --- | --- | --- |
| `name` | finds a term | `answers_sha256`: sha256 of each accepted term, lowercase with single spaces | no |
| `build` | writes `solution.sql` | `[[checks]]` with `name` and `sql`; the SQL returns the wrong rows | yes |
| `draw` | writes `erd.mmd` | `[[tables]]` with `name` and `key`, `[[links]]` with `parent`, `child` and `columns` | yes |

The tests also need answers for the new level in `spoilers/dmd/`: the terms in `answers.toml`, or `NN/solution.sql` or `NN/solution.mmd`. Wrong answers go in `NN/wrong/`, each with its failing check in `failing_checks.toml`.

The level format is inspired by [OverTheWire Bandit](https://overthewire.org/wargames/bandit/). All levels here are original.
