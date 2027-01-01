# Changelog

## Unreleased

- Built with Blood 0.0.30.

## 0.0.4

- CSV is read about twice as fast, and large tables are sorted about three times as fast.

## 0.0.3

- Wildcards and `ls` as a table find files whose names are not UTF-8. They were left out without a word.
- `*/` no longer matches links to files.
- Built with Blood 0.0.28.

## 0.0.2

- Commands inside `$(...)` are coloured while you type, like those outside.
- `from json` and `from csv` at the start of a line are coloured as the table commands they are.

## 0.0.1

The first release.

- `read("Name? ")` asks the user for a line.
- **Changed:** `read` can no longer name a function in a script.
- Suggestions from the history while typing, as in fish and zsh-autosuggestions: → takes one.
- `install.sh` installs `bsh` for the current user, and shows a welcome page.
- `source FILE` loads functions and variables from another file.
- Sizes in code: `where size > 1mb`, also `kb gb tb`, and `kib mib gib tib` for steps of 1024.
- `x == ""` and `x != ""` also work if `x` is a number or true or false.
- `BSH_URL_STYLE` gives web addresses a look, at the prompt and in tables.
- **Changed:** the example configuration no longer changes the look of symbolic links.
- Rows and cells: `big[0]`, `big[0].name`, `row["unit price"]`, `for row in big { }`, and `big.count`, `big.columns`, `big.empty`.
- Tables in variables: `let big = $(ls | where size > 1000000)`, then `$big | first 5`. Functions can take and return them.
- `to text`. `from csv` and `from json` work without a table command after them.
- **Changed:** `len($(ls | select name))` counts rows; it counted characters.
- File names in tables have the colours of `LS_COLORS`, as in `ls`. `examples/config.bsh` is a configuration to start from.
- **Changed:** `TERM=dumb` or no `TERM` now also turns colours off.
- Aliases for the prompt: `alias ll = ls -l`, also for pipelines; `alias` lists them and `unalias` removes one.
- Tables: `where`, `select`, `sort-by`, `first`, `from` and `to` for JSON and CSV, with `ls` and `ps` as sources (M6).
- Exact fractions in code, JSON and CSV: `where price > 9.99`, and `7.0 / 2` is `3.5`. `7 / 2` is still `3`.
- `column("unit price")` in `where`, for columns whose names are not plain words.
- Fixed: at the prompt, a signal sent to a job that had only just started was lost, as in `sleep 9 & kill %1`.
- **Changed:** after a `|`, those words are no longer looked up as programs. `<` and `>` in code now also order texts.
- `~/.config/bsh/config.bsh` runs before the first prompt (M6).
- Job control: `&`, Ctrl-Z, `jobs`, `fg`, `bg`, `wait` and `kill %1` (M6).
- **Changed:** Ctrl-Z pauses a program instead of resuming it at once.
- **Changed:** the prompt no longer shows the status of a failed command. `$?` has it, and `{status}` in `BSH_PROMPT`
  brings it back.
- Fixed: `echo -n -n` printed the second `-n`.
- Scripting: `let`, `set`, `if`, `for`, `while`, functions, `try`, `$(...)` and script arguments (M5).
- **Changed:** a script now stops at a command that fails, unless `||` or `try` handles it.
- Fixed: Ctrl-C could rarely be ignored at the prompt until the next key, and pasting many lines was slow.
- Starting a program takes about a third less time.
- Line editing over several rows, history with search, Tab completion, colours and `BSH_PROMPT` (M4).
- Fixed: Ctrl-C or Ctrl-Z could be lost, or hang the shell, while a pipeline was starting; opening a FIFO
  could not be interrupted; the terminal was not given back on exit or repaired after a crash; `bsh`
  started in the background did not wait; inherited descriptors 3 to 9 could not be used; exit statuses
  were lost if the parent ignored SIGCHLD; `[...]` did not match non-ASCII characters.
- Pipelines and redirects (M3).
- An interactive shell and script runner, with built-ins, `PATH` lookup, variables, wildcards and
  Ctrl-C handling (M2).
- `platform` package: process launching with byte-exact arguments and output.
- `frontend` package: grammar, lexer and parser for commands, and `bsh --parse` (M1).
- Terminal tests, including a proof that Blood can do job control.
- Audit of Blood 0.0.25.
