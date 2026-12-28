# BloodShell

A Unix-style shell written in [Blood](https://blood-lang.org/). It is young: it runs programs,
pipelines and scripts and has job control.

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

It has `cd`, `echo`, `exit`, `export`, `pwd`, `unset`, and `jobs`, `fg`, `bg`, `wait` and `kill %1`, pipes, redirects, `&&`, `||` and
`;`, quoting, `$NAME`, `~`, and
the wildcards `*`, `?` and `[...]`. Ctrl-C stops the running program, not the shell.

At the prompt you get colours, history, suggestions, completion and editing over several lines. `~/.config/bsh/config.bsh` runs before the
first prompt. See [keys and settings](docs/SETTINGS.md), and [coming from Bash](docs/BASH.md) for what differs.

## Tables

`ls`, `ps`, JSON and CSV can be filtered by the names of their columns:

```bsh
ls | where size > 1000000 | sort-by size desc | select name size
ps | where user == "root" and cpu > 5
cat people.json | from json | where age >= 18 | to csv > adults.csv
```

A table can be kept in a variable, with its columns and the kinds of its values:

```bsh
let big = $(ls | where size > 1000000)
$big | sort-by size desc | first 5
for row in big { let name = row.name; echo "$name" }
let first = big[0].name
```

Without such a command after them, `ls` and `ps` are the usual programs. See [pipelines with tables](docs/TABLES.md).

Sizes can be written as in `where size > 1mb`.

## Scripts

Programs can run in the background or be paused:

| | |
|---|---|
| `make &` | runs it in the background; its end is reported before the next prompt |
| Ctrl-Z | pauses the running program and returns to the prompt |
| `jobs` | lists what is paused or in the background |
| `fg`, `fg %2` | brings back the job paused last, or job 2 |
| `bg`, `bg %2` | lets a paused job go on in the background |
| `wait`, `wait %2` | waits for all jobs, or for job 2 |
| `kill %2`, `kill -INT %2` | ends job 2, or sends it another signal |

Ctrl-Z also drops the rest of the line, or the loop, that the program was in. Leaving the shell with paused jobs
takes a second `exit`; they are then ended.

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

## Install

```sh
curl -fsSL https://ameenz7.github.io/BloodShell/install.sh | sh
```

The download runs on 64-bit Intel and AMD with glibc 2.34 or newer. Its guides and examples go to `~/.local/share/bloodshell`. To build `bsh` yourself, run `./install.sh` in a copy of this repository;
see below for what that needs.

`install.sh` puts `bsh` in `~/.local/bin`, or in the directory you give. It ends with a page on how to begin. Run it again to update; shells that are open keep
the old version until you start them again. To remove it, delete `~/.local/bin/bsh` and `~/.local/share/bloodshell`.

## Build and test

You need Blood 0.0.25 and Clang 16 or newer. Only Debian 13 on x86-64 has been tested.

```sh
./check.sh
```

This checks, lints, builds into `build/` and runs every test. Without the script, run
`blood test --skip-tag integration`; the integration tests need the built programs.

## Known limits

- No here-documents, and what a function prints can be piped only through `$(...)`.
- No way to load another file into the shell, no undo in the editor, and completion does not know the options of programs.
- The history file is never shortened; the newest 10,000 entries are loaded.
- After the window is resized, a terminal that does not rewrap its text can show part of the line twice. Ctrl-L cleans up.
- A command inside `$(...)` cannot be paused, as its output is needed. `fg` and `bg` work only at the prompt.
- In a script, `kill %1` reaches a single program, but not the parts of a pipeline or chain.
- A pipeline that opens both ends of one FIFO, such as `echo x > p | cat p`, waits forever. Ctrl-C ends it.
- Wildcards skip file names that are not UTF-8.

See [writing scripts](docs/SCRIPTING.md), [tables](docs/TABLES.md), the [grammar](docs/GRAMMAR.md), [ROADMAP](ROADMAP.md), [ARCHITECTURE](ARCHITECTURE.md) and the [Blood API audit](BLOOD_API_AUDIT.md).

BloodShell is under the [MIT license](LICENSE). Website: https://ameenz7.github.io/BloodShell/
