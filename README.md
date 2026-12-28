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

At the prompt you get colours, history, completion and editing over several lines:

| Key | Does |
|---|---|
| Tab | completes a command or file; lists the choices if there are several |
| Up, Down (Ctrl-P, Ctrl-N) | older and newer commands, or the row above and below |
| → or End at the end of the line | takes the grey suggestion; Ctrl-→ or Alt-F takes one word of it |
| Ctrl-R | searches the history; again for an older match, Esc to cancel |
| Alt-Enter | starts a new row. Enter does too while a quote is open or the line ends in `\|` |
| Ctrl-A, Ctrl-E, Alt-B, Alt-F | start and end of the row, a word back and forward |
| Ctrl-W, Ctrl-U, Ctrl-K, then Ctrl-Y | cuts a word, to the start, to the end; puts it back |
| Ctrl-L, Ctrl-C, Ctrl-D | clears the screen, drops the line, leaves the shell |

While you type, the newest command from the history that begins like yours is shown in grey after the cursor. Enter runs only what
you typed or took.

Pasted text never runs until you press Enter.

| Variable | Meaning |
|---|---|
| `BSH_PROMPT` | the prompt, such as `'{green}{dir}{reset} {status}$ '`. Colours: `red green yellow blue magenta cyan bold dim`. `{status}` shows a failed command's number, such as `[1]` |
| `BSH_HISTORY` | the history file; empty for none. Normally `~/.local/state/bsh/history`, readable only by you |
| `BSH_SUGGESTION_STYLE` | the look of suggestions, such as `38;2;120;120;120`; normally `90`, which is grey. Empty for no suggestions |
| `NO_COLOR` | turns colours off, and suggestions too, as they would look like typed text |

A command that starts with a space is not saved.

## Colours

`LS_COLORS` says how files look, both in `ls` and in tables, so `ls` and `ls | where kind == "dir"` show a folder the same way.
[examples/config.bsh](examples/config.bsh) sets it, with folders in bold `#a52000`, and web addresses in `#a09e9d`.
Copy it to `~/.config/bsh/config.bsh` to start from:

```bsh
let folder = "1;38;2;165;32;0"
export LS_COLORS="di=$folder"
export BSH_URL_STYLE="38;2;160;158;157"
alias ls = ls --color=auto
```

- Each entry is a kind of file or an ending such as `*.zip`, and a look: `1` is bold, `4` underlined, `38;2;R;G;B` a colour.
- `BSH_URL_STYLE` is the look of `http`, `https` and `ftp` addresses in the line you type and in tables. What programs print
  goes straight to the terminal, so there it changes nothing.
- Without `LS_COLORS`, file names in tables have no colours. There are also none in files and pipes, with `NO_COLOR` set, or if `TERM` is `dumb`.
- Tables do not know `ln=target`, which gives a link the look of what it leads to.
- `ls` itself does not look at `NO_COLOR`, so the example asks before it makes the alias.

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

## Configuration

`~/.config/bsh/config.bsh` is a script that runs before the first prompt. Its variables and functions stay:

```bsh
export BSH_PROMPT='{cyan}{dir}{reset} $ '
export EDITOR=vi

alias ll = ls -l
alias top5 = ps | sort-by memory desc | first 5

fn mkcd(dir) {
    mkdir -p $dir
    cd $dir
}
```

Then `ll /tmp` runs `ls -l /tmp`, and `mkcd('new')` makes a directory and goes there. A change counts from the next `bsh` you start, or after
`source ~/.config/bsh/config.bsh`. A long one can be split: `source more.bsh` in it runs the file beside it.

- If a command in it fails, `bsh` says where and goes on. A mistake in code ends the configuration, but not the shell.
  Ctrl-C skips the rest.
- An alias is a short name for a command or a pipeline. What you type after it is added at the end. `alias` lists them,
  `unalias ll` removes one, and `"ls"` in quotes is the program even if `ls` is an alias. `ls` and `ps` before a table command, as in
  `ls | where size > 5`, never use one. An alias works from the next line on, and only in what you type. For more than that, write a function.
- Scripts do not run it, so they work the same for everyone.
- `BSH_CONFIG` names another file. Start `BSH_CONFIG= bsh` to run none.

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
./install.sh
```

This builds `bsh` and puts it in `~/.local/bin`, or in the directory you give. It ends with a page on how to begin. Run it again to update; shells that are open keep
the old version until you start them again. To remove it, delete `~/.local/bin/bsh`.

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
