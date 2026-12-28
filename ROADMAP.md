# Roadmap

| Milestone | State |
|---|---|
| M0 Toolchain and platform investigation | **done** on Debian x86-64 |
| M1 Lexer and parser | **done** for commands; code is parsed in M5 |
| M2 Minimal shell | **done** on Debian x86-64 |
| M3 Pipelines and redirections | **done** on Debian x86-64 |
| M4 Interactive editing | **done** on Debian x86-64 |
| M5 Scripting | **done** on Debian x86-64 |
| M6 Job control, configuration, structured pipelines | job control and configuration **done** on Debian x86-64; structured pipelines are next |
| M7 macOS and Windows | |

## M0 acceptance

"A Blood executable can launch an external command, receive its output and obtain its exit status."
Tested in `platform/process_tests.blood`.

## M1 acceptance

"Parse representative shell commands correctly without executing them." Tested in
`frontend/parser_tests.blood`; try it with `bsh --parse`.

## M2 acceptance

"A usable interactive shell that launches normal Linux commands." Tested through a real terminal in
`tests/bsh_tests.blood`.

## Changes to the original plan

- **M1 parses commands only.** Variables, functions, conditions and loops are parsed in M5, with their
  runtime; `where` in M6.
- **Process groups and terminal handover moved from M6 to M2.** Without them, Ctrl-C at a running
  command would also end the shell. `fg`, `bg` and `jobs` stay in M6.
- **Wildcards and `~` came with M2.** The plan did not place them.
- **Variables other than exported ones** wait for `let` in M5.
- **M4 uses only the key decoder of `pkg/terminal`**, with an editor of our own. See ARCHITECTURE.
