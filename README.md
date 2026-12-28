# BloodShell

A Unix-style shell written in [Blood](https://blood-lang.org/). It is young: it runs programs and
pipelines, interactively or from scripts, but **has no scripting language yet**.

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

```text
bsh                 start a shell, or run the script on standard input
bsh FILE            run a script
bsh -c SOURCE       run SOURCE
bsh --parse SOURCE  show how SOURCE is parsed, without running it
```

## Different from Bash

- A variable is always one argument, even if it contains spaces.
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

- No `&`, `$(...)`, here-documents, or scripting (`let`, `if`, functions).
- No history, completion or line editing beyond the terminal's own.
- Ctrl-Z resumes the program at once, because there is no `fg` yet.
- A pipeline that opens both ends of one FIFO, such as `echo x > p | cat p`, waits forever. Ctrl-C ends it.
- Wildcards skip file names that are not UTF-8.

See the [grammar](docs/GRAMMAR.md), [ROADMAP](ROADMAP.md), [ARCHITECTURE](ARCHITECTURE.md) and the [Blood API audit](BLOOD_API_AUDIT.md).
