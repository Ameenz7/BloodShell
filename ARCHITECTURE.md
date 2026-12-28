# Architecture

What exists today, then the decisions that shape what comes next.

## Packages

| Package | Holds | Host access |
|---|---|---|
| `app` | the `bsh` command line and prompt (`namespace bsh`) | `Env`, `Fs`, `Stdio`; provides `platform.Unix` |
| `data` | values and tables: sorting, choosing columns, CSV, JSON, layout as text | none (`caps: []`) |
| `editor` | the line being typed: keys, history, search, drawing | none used; `terminal` makes it declare `Env` and `ffi` |
| `frontend` | lexer, parser, syntax tree (whose fractions are from `data`), and what an editor asks about unfinished source | none (`caps: []`) |
| `platform` | programs, pipes, redirect files, `PATH` lookup, the terminal, the current directory | `ffi` |
| `runtime` | shell state, word expansion, completion, built-ins, running scripts and pipelines | `Fs`, `Stdio`; needs `platform.Unix` |
| `style` | how things look on a terminal: whether to use colours, their escape codes, `LS_COLORS` | none (`caps: []`) |
| `tests` | tests that need a real terminal, and the job-control proof | `ffi` |

The planned `execution` package turned out
to be one file, `runtime/pipeline.blood`.

## Decisions

**Only `platform` talks to the OS about processes.** Other packages use its types (`ExitStatus`,
`LaunchError`, `Captured`), not `std.sys`. When Blood changes an API, one package changes.

**The compiler enforces it.** Blood refuses C calls in a package that doesn't declare `ffi`, and only
`platform` does. A function that can reach the OS through it must say `needs { platform.Unix }`. `frontend` has `caps: []`, so parsing cannot read a file or start a program.

**Words are bytes.** Unix arguments need not be UTF-8, so `platform` takes `Vec<Bytes>`.

**Exit statuses keep signals separate.** `Signal(15)` and `Code(143)` differ until the shell must
give one number.

**Foreground programs get their own process group and the terminal**, in interactive shells only. In
scripts, programs share the shell's group, so Ctrl-C ends both.

**No key is lost while a pipeline starts.** The job gets the terminal only once all its programs are in its
group. Until then the shell holds Ctrl-C and Ctrl-Z back (both are blocked) and then passes them on. A
program that reads the terminal too early is stopped by the kernel, given the terminal and resumed.

**A pipeline is prepared, then started, then waited for.** Files are opened and built-ins run before any
program exists, so nothing that can wait does so with half a pipeline running. The price: a pipeline
cannot open both ends of one FIFO, as in `echo x > p | cat p`.

**A background command runs in a copy of the shell**, also a single one, which the program then replaces. So a slow
`$(...)` or a FIFO in it never holds up the prompt, and pipelines, chains and calls need no different treatment.
At a prompt each job has its own process group. In a script they stay in that of the script, so that Ctrl-C and Ctrl-Z
reach all of it.

**Each paused job keeps its terminal settings**, and gets them back with `fg`. The shell has its own.

**Children are collected in one place**, `next_change`. Waiting for one job can bring news of another, which goes to
the list in `runtime/jobs.blood`. Jobs are reported only before a prompt, never in the middle of a line.

**Ctrl-Z while editing is dropped when it comes**, not when a command starts. One typed just after Enter is for the command.

**The configuration is an ordinary script** run by the interactive shell, before it reads any setting. Nothing in it can
keep the prompt from appearing, as that may be the only way to repair it. Scripts never run it.

**Tables are values like any other.** A cell has the same type, `data.Value`, as a variable. `data` knows nothing of terminals, files,
processes or pipelines; its layout gets a width and gives text. A table is itself a kind of
`Value`, so variables, arguments, results of functions and copying needed nothing new.

**Fractions are decimal, not binary.** Prices and measurements are written in decimal, and `0.1 + 0.2 == 0.3` should hold. Blood has no
decimal type and no 128-bit integers, so `data/decimal.blood` keeps the digits in a `BigInt`. Whole numbers stay `i64`.

**One place writes colours.** The prompt, the line editor and tables all use `style`, which also decides from `NO_COLOR` and `TERM`
whether there are any. `ls` is a program of its own and draws itself, so what it shares with tables is the setting, `LS_COLORS`; a test
compares the two for all kinds but sockets and devices. `data` stays free of terminals: a row carries a `mark`, such as `di`, and the caller of
`Table.layout` turns it into a look once the text has been cut and aligned.

**An alias is syntax, not text.** The parser reads it as commands and puts them in the pipeline. Bash pastes its text into the line, so
that `alias n='echo 2'` turns `n>file` into `echo 2>file`. The text of the aliases stands before the typed line in one buffer
(`frontend.Source`), so an offset is enough to say where a mistake is, in either. While an alias is read it is not known itself, so
none can go round in circles. It must happen before tables are checked, as in `procs | where cpu > 5`.

**A table leaves a `$(...)` whole.** That runs in a copy of the shell, so the table has to cross to the other process. It does so in a file of its own,
in a private form (`data/transfer.blood`) that keeps everything, and not through JSON, which has no bytes or `1.50`. What is printed still
goes through the other file, so a program cannot be mistaken for a table. `$big | ...` is one more source beside `ls` and `from`. The copy of the
shell that runs the steps has the variable already.

**A row is a table with one row** (`Value.Row`), so everything for tables works on it. What `x[i]`, `x.name` and `for` find in a value is decided in
`data/parts.blood`, without the shell. `runtime` only evaluates the operands and says where a mistake is. It looks into a variable in place, as
copying a table for each `big[i]` would make a loop take quadratic time.

**`source` runs a file with only the outermost variables** (`runtime/load.blood`). The frames of functions and blocks are set aside meanwhile. The shell notes
which variables each file made, by its real path, and drops them when the file is loaded again.

**The parser decides what works on tables**, in `frontend/tables.blood`. So `cat x | where a > 1` is refused before anything
runs, and a pipeline without table commands takes the same path as before.

**Table commands next to each other run together in one copy of the shell.** To the rest of the pipeline that is a
program: it waits for its input while other programs run, and Ctrl-C, Ctrl-Z, `&` and `head` closing the pipe need nothing special.

**Programs are started with `fork` and `execve`.** `posix_spawn` returns only when the program is running,
so a Ctrl-Z that stopped the new process earlier hung the shell for good. `bsh` has one thread, so
`fork` is safe.

**Built-ins return their output.** They never print, so redirects and pipes need no special cases.
Output for the next command goes into a pipe if it fits and into a memory file if not, because the
program that would empty the pipe has not started yet.

**The shell's own descriptors are 10 and above**, clear of the 0 to 9 that scripts can name. Moving
them into place in a program then cannot overwrite one still needed, as in `3>&1 1>&2 2>&3`.

**The editor is ours, on Blood's key decoder.** `pkg/terminal` decodes keys and pastes well, and `editor`
uses that. Its `Host` was not used: it takes over the terminal, handles suspending itself and draws in an
area of fixed height, which conflicts with giving the terminal to jobs.

**A suggestion can be taken only once it has been drawn.** `Line.offer` finds it for the drawing, and any change to the line drops it. So keys that arrive
together cannot accept a command nobody saw.

**Keys go in and text comes out.** `editor` never touches a terminal. Its tests feed it bytes and check the
result on Blood's `vt` emulator. `app` connects it to the real one.

**Ctrl-C stays a signal while editing.** As a key, one pressed just after Enter would sit in the input and
never reach the command. For the same reason the shell reads one byte at a time: the rest of what was typed
ahead belongs to the program.

**Colours and completion use the real lexer**, so they cannot disagree with the parser about quotes.
Completion only adds text at the cursor and never rewrites what was typed.

**Commands and code have a lexer each**, over the same source. The parser switches between them at fixed
places, so `>` never has to be guessed. The editor's colours follow the same switches.

**A failed command and a mistake in code are different.** `Flow.Stop` can be caught by `try` and `||`;
`Flow.Broken` cannot, so error handling never hides a mistyped name. The copy of the shell that runs a
`$(...)` reports it through a second file, as its status 2 could also come from a command.

**`$(...)` runs in a forked copy of the shell** and writes to a file in memory. With a pipe the shell would be
stuck reading while the command was stopped by Ctrl-Z. Colours and completion never run one.

**Nesting is limited, not the number of calls.** The stack is used by every open block and expression, so
those are counted. The parser limits how much a single function can add.

**Values are copied, but not where it shows.** Blood has no shared references for this, so a list is copied when it
is assigned or passed. `list[i]`, `len(list)` and `set list = list + [x]` work in place, and a function keeps copies
of its body for later calls. Otherwise ordinary loops would take quadratic time.

**Leaks are compile errors.** `Held` (open files) and `Job` (running programs) are `linear`: code that
forgets to close or wait for them does not compile.

**The shell keeps its own environment** and passes it to each program. It also searches `PATH` itself,
because `std` would search the one `bsh` was started with.

**The lexer works on demand.** The parser asks for one token at a time, so it can later read
`where cpu > 5` as an expression without the lexer guessing.

**Unfinished input is a separate error.** `ParseError.Incomplete` lets a prompt ask for another line.

**Planned syntax is refused, not guessed.** `let x = 1` is an error today rather than a program named `let`.

## Two languages

Blood is what BloodShell is written in. BloodShell's own language is described in
[docs/GRAMMAR.md](docs/GRAMMAR.md) and [docs/SCRIPTING.md](docs/SCRIPTING.md).
