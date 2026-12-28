# BloodShell

A Unix-style shell written in [Blood](https://blood-lang.org/). It is young: it runs programs,
pipelines and scripts, but has no job control or configuration file yet.

```console
$ build/bsh
~/src $ export GREETING="hello  world"
~/src $ printf '[%s]\n' $GREETING *.md
[hello  world]
[README.md]
~/src $ false || echo "failed with $?"
failed with 1
~/src $ ls /usr/bin | grep zip | wc -l > count.txt 2>/dev/null
```

It has `cd`, `echo`, `exit`, `export`, `pwd` and `unset`, pipes, redirects, `&&`, `||` and
`;`, quoting, `$NAME`, `~`, and
the wildcards `*`, `?` and `[...]`. Ctrl-C stops the running program, not the shell.

At the prompt you get colours, history, completion and editing over several lines:

| Key | Does |
|---|---|
| Tab | completes a command or file; lists the choices if there are several |
| Up, Down (Ctrl-P, Ctrl-N) | older and newer commands, or the row above and below |
| Ctrl-R | searches the history; again for an older match, Esc to cancel |
| Alt-Enter | starts a new row. Enter does too while a quote is open or the line ends in `\|` |
| Ctrl-A, Ctrl-E, Alt-B, Alt-F | start and end of the row, a word back and forward |
| Ctrl-W, Ctrl-U, Ctrl-K, then Ctrl-Y | cuts a word, to the start, to the end; puts it back |
| Ctrl-L, Ctrl-C, Ctrl-D | clears the screen, drops the line, leaves the shell |

Pasted text never runs until you press Enter.

| Variable | Meaning |
|---|---|
| `BSH_PROMPT` | the prompt, such as `'{green}{dir}{reset} {status}$ '`. Colours: `red green yellow blue magenta cyan bold dim` |
| `BSH_HISTORY` | the history file; empty for none. Normally `~/.local/state/bsh/history`, readable only by you |
| `NO_COLOR` | turns colours off |

A command that starts with a space is not saved. Settings last for the session: `export` them before starting `bsh`.

Scripts have variables, conditions, loops and functions, and stop when a command fails:

```bsh
let count = 0
for file in files("*.txt") {
    cp $file "backup/$file"
    set count = count + 1
}
if try grep -q TODO notes.txt { echo "saved $count files, with work left" }
```

[Writing scripts](docs/SCRIPTING.md) explains it all, including what happens when something fails.

```text
bsh                 start a shell, or run the script on standard input
bsh FILE [ARG...]   run a script, which finds the ARGs in `args`
bsh -c SOURCE       run SOURCE
bsh --parse SOURCE  show how SOURCE is parsed, without running it
```

## Different from Bash

- A script stops when a command fails. Write `|| true` where that is fine.
- A variable is always one argument, even if it contains spaces. Only a list gives several.
- Using a variable that isn't set is an error, so `rm -r $dir/` cannot become `rm -r /`.
- A pipeline fails if any command in it fails, not only the last. A program cut off because the next
  one stopped reading, as in `yes | head -1`, has not failed. Note that `grep` fails if it finds nothing.
- `cd`, `exit`, `unset` and `export NAME=...` are refused inside a pipeline, where Bash ignores their effect.
- A redirect's wildcard must match exactly one file.
- Unsupported syntax is an error, and a script containing any does not start.

## Build and test

You need Blood 0.0.25 and Clang 16 or newer. Only Debian 13 on x86-64 has been tested.

```sh
./check.sh
```

This checks, lints, builds into `build/` and runs every test. Without the script, run
`blood test --skip-tag integration`; the integration tests need the built programs.

## Known limits

- No `&` or here-documents, no fractions, and what a function prints can be piped only through `$(...)`.
- No configuration file yet, no undo in the editor, and completion does not know the options of programs.
- The history file is never shortened; the newest 10,000 entries are loaded.
- After the window is resized, a terminal that does not rewrap its text can show part of the line twice. Ctrl-L cleans up.
- Ctrl-Z resumes the program at once, because there is no `fg` yet.
- A pipeline that opens both ends of one FIFO, such as `echo x > p | cat p`, waits forever. Ctrl-C ends it.
- Wildcards skip file names that are not UTF-8.

See [writing scripts](docs/SCRIPTING.md), the [grammar](docs/GRAMMAR.md), [ROADMAP](ROADMAP.md), [ARCHITECTURE](ARCHITECTURE.md) and the [Blood API audit](BLOOD_API_AUDIT.md).
