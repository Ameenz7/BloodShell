# Blood API audit

Compiler: **blood 0.0.30**, pinned in `workspace.blood`. The audit was made with 0.0.25; for 0.0.26
the signatures used here were compared, with no difference. 0.0.30 passes `./check.sh` without a change. Since 0.0.28 the terminal decoder reports a line feed as
Ctrl-J and no longer as Enter, which `editor/keys.blood` turns back.
Host: Debian 13 (trixie), x86-64, clang 19.1.7. Blood is pre-alpha and promises no backward
compatibility before 1.0, so redo this audit before changing the pin.

Read any entry below with `blood show NAME` (source and docs). Signatures are in
`~/.blood/toolchains/v0.0.28/share/skill/std.sig` and `pkg.sig`. Guides: `blood guide TOPIC`.
Website: <https://blood-lang.org/>, <https://blood-lang.org/llms.txt>.

**Evidence:** *test* = covered by `./check.sh`. *probe* = ran once on this machine in throwaway code.
*read* = source or docs only, not run.

## Processes

| Need | API | Evidence |
|---|---|---|
| Run on inherited stdio, raw-byte arguments | `std.sys.run_raw_inherit` | probe; replaced by our own `fork` and `execve` |
| Capture stdout and stderr as bytes, raw-byte arguments | `std.sys.run_bytes_batch` | test |
| Exit code and signal kept apart | `std.sys.Exit` | test |
| Not found / not executable | `IoKind.NotFound` / `IoKind.Denied` | test |
| `PATH` lookup | automatic for bare names; `std.sys.which` | test / read |
| Per-child directory and environment | `RawCommand.in_dir`, `RawCommand.env` (`EnvMap`) | read |
| Redirect to a file, append, `2>&1` | `Stream.File`, `Stream.MergeStdout`: not general enough, so we open files and use `dup2` | test |
| Streaming child with pipes | `std.sys.spawn_io` | read |
| Child to child through a kernel pipe | our own `pipe2`, `fork`, `close` | test |

Behaviour that would have caused bugs:

- `std.sys.argv_command` **discards stdout**. Use `std.sys.command` or `RawCommand.new`.
- `Process.run`, `run_status` and `IoChild.close` decode output lossily. Only the `BytesOutput` calls keep the bytes.
- Capturing calls give the child a null stdin.
- Capture stops at 128 MiB (`MAX_CAPTURE_BYTES`). `run_bytes_batch` reports this as `EFBIG` with an
  empty path, not through `truncated`.
- `std.sys.which` skips relative `PATH` entries.
- `Stream.File` can truncate the file even if the program then fails to start, and its path is
  relative to the shell's directory, not the command's `cwd`.
- `std.sys.Fs.list` leaves out names that are not UTF-8, and only the real file system sorts them. `Fs.list_lossless` gives those
  too, but its directory must be UTF-8; `platform.list_entries` reaches any other through `/proc/self/fd`. `Fs.stat_os` takes raw names. *test*
- Children inherit the signals blocked by `std.sys.Signals`; ours are started with none blocked.
- In Blood strings `$name` interpolates. A literal `$` is `$$`.

## Terminal, PTY and signals

| Need | API | Evidence |
|---|---|---|
| Is it a terminal | `std.sys.Stdio.is_tty` | test |
| Window size, raw mode and restore | `std.sys.Tty` | probe |
| Watch SIGINT without dying | `std.sys.Signals` | test |
| Wait for the keyboard or a signal | `std.sys.Poll` | test |
| PTY | `pkg/pty` | test |
| Key and paste decoding | `terminal.next_event` | test |
| Inline drawing, resize events | `terminal.Host`: not suitable next to job control | read |
| Checking what a terminal would show | `pkg/vt` | test |
| Full-screen UI, text input widget | `pkg/tui` | read |

- `std.sys.Tty` takes an owned `Fd`. For stdin, use `std.os.from_raw(0)` and hand it back with
  `std.os.into_raw`, as `std` itself does.
- `Signals` watches only INT, TERM, HUP, QUIT, USR1 and USR2: **not** TSTP, CHLD or WINCH.
- `pkg/pty` compiles a small C file on Linux and macOS. BloodShell uses it only in tests.
- `pkg/terminal` needs `allow_ffi` and also pulls in `ansi` and `ui.tokens`.

## Missing from `std`

| Gap | Way round it | Evidence |
|---|---|---|
| `tcsetpgrp`, `tcgetpgrp`, `getpgrp` | `extern service`, no C file | test (`tests/jobctl.blood`) |
| Noticing a stopped child (`WUNTRACED`) | pass `2` to `ProcSys.wait` | test |
| `chdir` | `extern service` taking `std.ffi.CStr` | test |
| `setenv` | not needed: the shell keeps an `EnvMap` and passes it to each child | test |
| Spawning with arguments that are not UTF-8 (`ProcSys.spawn_attrs` takes `str`) | bind `execve` with arrays of `CStr` addresses | test |
| SIGCHLD, SIGTSTP, SIGWINCH watching | `ProcSys.signal` can ignore them; watching works with `signalfd` through FFI | test |

With those, a job was stopped, the terminal taken back, the job resumed, and Ctrl-C delivered to
the job while its parent survived. **Job control is possible in Blood with no C source.**

`posix_spawn` is unsuitable for job control: it waits until the program is running, and hangs if the new
process is stopped first. `fork` works from Blood, called through FFI in a program with one thread.

A Blood function could not be passed to C as a signal handler (`@c_fn` names are refused as values), so
`bsh` blocks signals and collects them with `sigtimedwait`.

## Capabilities

`ProcSys`, `FsSys` (so `std.sys.cwd()` too) and `Libc` can only be provided by a package that declares
`ffi`. Declaring it is not enough for a helper in a dependency: C services must be passed down from
`main` with `needs`. `main` can provide a dependency's own C service (with `allow_ffi: true`), but not
`std`'s, so `platform` declares every C call it uses itself.

## Other platforms

Cross-building `bsh` from this machine compiles, then stops at linking, because the target's
system libraries or linker are missing (tried: macOS arm64, Windows x64, Linux arm64). **Nothing
has run outside Linux x86-64.** Blood calls its Windows support experimental, its Linux x86-64
builds need a Haswell or Zen CPU or newer, and `ProcSys` does not exist on Windows.

## Not yet audited

`Fs` metadata, concurrency under a REPL.

## Slow in 0.0.25

`std.ffi.CStr.from_bytes` takes about 5 microseconds for each string, however short (measured in a release build).
`platform.CText` puts all the strings for `execve` in one buffer instead. Single calls still use `CStr`.
