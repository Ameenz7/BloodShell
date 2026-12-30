[![BSH: Ask your system. Get an answer.](https://ameenz7.github.io/BloodShell/preview.png)](https://ameenz7.github.io/BloodShell/)

# BloodShell

A new shell for Linux. It runs your programs like any other, and works with files, processes, JSON and CSV as tables.
It is written from scratch in [Blood](https://blood-lang.org/).

![A session in bsh: a table shows which program uses the most CPU, a loop stops it, another table shows two failed services, and a loop restarts them.](https://ameenz7.github.io/BloodShell/demo.gif)

## Install

```sh
curl -fsSL https://ameenz7.github.io/BloodShell/install.sh | sh
```

Then type `bsh`. You need Linux on 64-bit Intel or AMD, with glibc 2.34 or newer: Debian 12, Ubuntu 22.04 and later.

The program goes to `~/.local/bin/bsh`, and its guides and examples to `~/.local/share/bloodshell`. Run the line again to update; delete
the two to remove it.

It is young, so keep your login shell and start `bsh` from there, or as the command of your terminal.

## Tables

`ls`, `ps`, JSON and CSV can be filtered, sorted and converted by the names of their columns:

```bsh
ls | where size > 1mb | sort-by size desc | select name size
ps | sort-by memory desc | first 3 | select name memory
from json < people.json | where age >= 18 | to csv > adults.csv
```

A variable can keep a table, and a loop goes through its rows:

```bsh
let big = $(ls | where size > 1mb)
$big | first 5 | select name
for row in big { let name = row.name; echo "$name" }
```

Without such a command after them, `ls` and `ps` are the usual programs.

## Scripts

```bsh
let count = 0
for file in files("*.txt") {
    cp $file "backup/$file"
    set count = count + 1
}
echo "saved $count files"
if try grep -q TODO notes.txt { echo "there is work left" }
```

- **A script stops when a command fails.** Write `|| true` where that is fine.
- **A variable is always one argument,** also with spaces in it, so `$file` needs no quotes.
- **A name that is not defined is an error,** so `rm -r $dir/` cannot become `rm -r /`.
- **A script with a syntax error does not start,** so it cannot stop halfway because of one.

It is not Bash: pipes, redirects, `&&` and `$NAME` are the same, but `if`, loops, functions and variables are written differently.
Bash scripts still run with `bash`.

## At the prompt

Colours show a mistake before you press Enter, and the history suggests the rest of the line. There is Tab completion, history search with
Ctrl-R, editing over several rows, and job control with Ctrl-Z, `jobs`, `fg` and `bg`. Nothing needs setting up;
`~/.config/bsh/config.bsh` is there for aliases and colours.

## Guides

- [Coming from Bash](docs/BASH.md)
- [Writing scripts](docs/SCRIPTING.md)
- [Pipelines with tables](docs/TABLES.md)
- [Keys and settings](docs/SETTINGS.md)

They are also on the [website](https://ameenz7.github.io/BloodShell/docs/bash.html).

```text
bsh                 start a shell, or run the script on standard input
bsh FILE [ARG...]   run a script, which finds the ARGs in `args`
bsh -c SOURCE       run SOURCE
bsh --parse SOURCE  show how SOURCE is parsed, without running it
```

## Known limits

- There are no here-documents, `case`, `trap`, brace expansion or `eval`, and what a function prints can be piped only through `$(...)`.
- Completion knows commands and files, not the options of programs or the columns of tables. The editor has no undo.
- A command inside `$(...)` cannot be paused. `fg` and `bg` work only at the prompt.
- `cd`, `exit`, `unset` and `export NAME=...` are refused inside a pipeline, where Bash ignores their effect.
- In a script, `kill %1` reaches a single program, but not the parts of a pipeline or chain.
- A pipeline that opens both ends of one FIFO, such as `echo x > p | cat p`, waits forever. Ctrl-C ends it.
- Tab completion leaves out file names that are not UTF-8, and `to json` refuses them.
- The history file is never shortened; the newest 10,000 entries are loaded.
- After the window is resized, a terminal that does not rewrap its text can show part of the line twice. Ctrl-L cleans up.

## Build it yourself

You need Blood 0.0.28 and Clang 16 or newer.

```sh
git clone https://github.com/Ameenz7/BloodShell
cd BloodShell
./install.sh        # build and install; a directory can follow, instead of ~/.local/bin
./check.sh          # check, lint, build into build/ and run every test
```

The tests run on Debian 13. The download was also installed and started on Debian 12, Ubuntu 22.04, Fedora and Arch.

More about the inside: [architecture](ARCHITECTURE.md), [grammar](docs/GRAMMAR.md), [roadmap](ROADMAP.md),
[changes](CHANGELOG.md) and the [audit of Blood's library](BLOOD_API_AUDIT.md).

## License

[MIT](LICENSE)
