# Changelog

## Unreleased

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
