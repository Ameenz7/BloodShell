# Architecture

What exists today, then the decisions that shape what comes next.

## Packages

| Package | Holds | Host access |
|---|---|---|
| `app` | the `bsh` command line and prompt (`namespace bsh`) | `Env`, `Fs`, `Stdio`; provides `platform.Unix` |
| `frontend` | lexer, parser, syntax tree | none (`caps: []`) |
| `platform` | programs, `PATH` lookup, the terminal, the current directory | `ffi` |
| `runtime` | shell state, word expansion, built-ins, running scripts | `Fs`, `Stdio`; needs `platform.Unix` |
| `tests` | tests that need a real terminal, and the job-control proof | `ffi` |

`execution` (pipelines) and `terminal` (line editing) will be added when they have code.

## Decisions

**Only `platform` talks to the OS about processes.** Other packages use its types (`ExitStatus`,
`LaunchError`, `Captured`), not `std.sys`. When Blood changes an API, one package changes.

**The compiler enforces it.** Blood refuses C calls in a package that doesn't declare `ffi`, and only
`platform` does. A function that can reach the OS through it must say `needs { platform.Unix }`. `frontend` has `caps: []`, so parsing cannot read a file or start a program.

**Words are bytes.** Unix arguments need not be UTF-8, so `platform` takes `Vec<Bytes>`.

**Exit statuses keep signals separate.** `Signal(15)` and `Code(143)` differ until the shell must
give one number.

**Foreground programs get their own process group and the terminal**, in interactive shells only. The
child takes the terminal before it starts, so there is no moment when it could be refused input. In
scripts, programs share the shell's group, so Ctrl-C ends both.

**The shell keeps its own environment** and passes it to each program. It also searches `PATH` itself,
because `std` would search the one `bsh` was started with.

**The lexer works on demand.** The parser asks for one token at a time, so it can later read
`where cpu > 5` as an expression without the lexer guessing.

**Unfinished input is a separate error.** `ParseError.Incomplete` lets a prompt ask for another line.

**Planned syntax is refused, not guessed.** `let x = 1` is an error today rather than a program named `let`.

## Two languages

Blood is what BloodShell is written in. BloodShell's own language is described in
[docs/GRAMMAR.md](docs/GRAMMAR.md). Only its commands are parsed so far; its code is not.

## Open questions

- Does unquoted `$(...)` give one argument or one per line? Decide before M5.
- The grammar of code: expressions, blocks, functions. Decide before M5.
