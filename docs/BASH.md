# Coming from Bash

Running programs works as you know it. The language around them is new, so scripts for Bash still need `bash`.

## What stays the same

```bsh
grep -r TODO . | wc -l > count.txt
make && ./run || echo "failed with $?"
sleep 60 &
LANG=C sort names.txt 2>/dev/null
cp *.txt ~/backup
```

Pipes, redirects, `&&`, `||`, `;`, `&`, quotes, `$NAME`, `$(...)`, `~` and the wildcards `*`, `?` and `[...]` mean the same. So do Ctrl-C,
Ctrl-Z, `jobs`, `fg` and `bg`.

## What you write differently

| Bash | BloodShell |
|---|---|
| `x=5` | `let x = 5` |
| `x=$((x + 1))` | `set x = x + 1` |
| `list=(a b)`, `${list[0]}` | `let list = ["a", "b"]`, `list[0]` |
| `if [ "$x" = yes ]; then ...; fi` | `if x == "yes" { ... }` |
| `if grep -q root file; then ...; fi` | `if try grep -q root file { ... }` |
| `for f in *.txt; do ...; done` | `for f in files("*.txt") { ... }` |
| `while read -r line; do ...; done < file` | `for line in lines($(cat file)) { ... }` |
| `greet() { echo "hi $1"; }` | `fn greet(name) { echo "hi $name" }` |
| `greet Sam` | `greet("Sam")` |
| `$1`, `$#` | `args[0]`, `len(args)` |
| `read -p "Name? " x` | `let x = read("Name? ")` |
| `. lib.sh` | `source lib.bsh` |
| `alias ll='ls -l'` | `alias ll = ls -l` |
| `~/.bashrc` | `~/.config/bsh/config.bsh` |

After `let`, `set`, `if`, `for`, `while` and `return`, and between the brackets of a call, names have no `$` and text has quotes. Everywhere else it is
as in Bash. [Writing scripts](SCRIPTING.md) has the details.

## What behaves differently

- **You need no quotes around `$file`.** A variable is always one argument, also with spaces in it.
- **A name that is not defined is an error,** not an empty text. This is `set -u`, always on.
- **A script stops at the first command that fails.** This is `set -e` with `pipefail`, but it also works inside functions. Write
  `|| true` where a failure is fine.
- **A script with a syntax error does not start,** so it cannot stop halfway because of one.
- **`echo` knows only `-n`.** Use `printf` for `\t` and `\n`.

## What is not there

| Bash | Instead |
|---|---|
| `` `command` `` | `$(command)` |
| `cat <<END` | `printf 'one\ntwo\n'`, or a file |
| `${x:-default}` | `$(printenv X \|\| echo default)` for an environment variable |
| `$((1 + 2))` | `let x = 1 + 2`, then `$x` |
| `[[ $x == a* ]]` | `starts_with(x, "a")` |
| `{a,b}`, `<(...)`, `(...)`, `case`, `trap`, `eval`, `!!` | nothing yet |

`bsh` says so when it meets most of these. For anything else, `bash -c '...'` and `bash script.sh` work from here too.
