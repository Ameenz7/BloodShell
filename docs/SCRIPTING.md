# Writing scripts

A script is a list of commands, as you would type them, plus code. Run one with `bsh FILE ARG...`, or start
it with `#!/path/to/bsh` and make it executable. The exact grammar is in [GRAMMAR](GRAMMAR.md).

## Commands and code

| | Command | Code |
|---|---|---|
| Where | everywhere else | after `let`, `set`, `if`, `for`, `while`, `return`; between the brackets of a call |
| Text | bare or quoted: `echo hi` | always quoted: `"hi"` |
| Variables | `$name` | `name` |
| `>` | writes to a file | compares |

Inside `"..."` it is `$name` in both. `try` and `$( )` go back from code to a command.

## Variables

```bsh
let name = "world"
if len(args) > 0 { set name = args[0] }
echo "Hello, $name"
```

- `let` creates a variable. It is an error if the script, or the function, already has one of that name.
- `set` changes one. It is an error if there is none, so a mistyped name is never silently created.
- A variable made inside `{ }` ends with the block. One made in a function ends with the function.
- A function also sees the variables that the script made outside any block, and can `set` them.
- `args` is the list of the script's arguments.
- Environment variables can be read by name and changed with `set`. `let` hides one without changing what
  programs get. `export name` passes a variable on to programs.

## Values

Text, numbers, `true` and `false`, tables, and lists such as `["a", "b"]`, whose items are `list[0]`, `list[1]`... Tables have [rows and cells](TABLES.md#rows-and-cells).

| | |
|---|---|
| `+ - * / %` | numbers. `+` also joins two texts or two lists |
| `== !=` | two values of the same kind |
| `< <= > >=` | two numbers, or two texts by their bytes; not two texts that are both numbers |
| `and or not` | true and false; the right side is evaluated only if needed |

Fractions are exact: `0.1 + 0.2` is `0.3`, and `1.50` keeps its zero. Between two whole numbers `/` drops the remainder, so `7 / 2` is `3`,
but `7.0 / 2` is `3.5`. A result keeps up to 20 places; `printf "%.2f" $x` shows fewer.

`1kb`, `1mb`, `1gb` and `1tb` are numbers in steps of 1000, and `1kib`, `1mib`, `1gib` and `1tib` in steps of 1024: `1.5kb` is `1500`.
This is only in code, so `bs=1mb` in a command stays as it is.

`x == ""` asks whether `x` is empty, and `x` may be a number or true or false too. Any other comparison of those with text is an error.

Arguments and output are text. `number(args[0]) > 5` compares one as a number; without `number` it is an error.

| Function | Gives |
|---|---|
| `len(x)` | the number of items, of rows, or of characters |
| `lines(text)` | a list of its lines |
| `files("*.txt")` | the files that match, sorted; an empty list if none do |
| `number(text)` | the number it says, such as `12`, `1.5` or `1e-7` |
| `read("Name? ")` | a line that the user types; see below |
| `contains(x, y)`, `starts_with(x, y)`, `ends_with(x, y)` | true or false; `contains` also looks in a list |

In a command `$list` alone is one argument for each item. Inside other text a list is an error.

## Conditions and loops

```bsh
let count = 0
for file in files("*.txt") {
    cp $file "$file.bak"
    set count = count + 1
}
if count == 0 {
    echo "nothing to back up"
} else if count == 1 {
    echo "saved one file"
} else {
    echo "saved $count files"
}
```

`for` goes over the items of a list or the rows of a table. `while CONDITION { }` repeats, `break` leaves a loop and `continue` starts its next turn. `else` must be on the
same line as the `}`. A lone `}` ends the block even after a command; quote it to use it as an argument.

## Asking the user

```bsh
let answer = read("Delete them? (y/n) ")
if answer == "y" { echo "deleting" } else { echo "nothing was deleted" }
```

`read` waits for a line and gives it as text, without the line break. For a number write `number(read("How many? "))`.

- The question is shown only if someone can answer. If the input is a file or a pipe, `read()` takes its next line, and programs get what is left.
- **If there is no more input, `read` fails** and the script stops, as after Ctrl-D. So a script never goes on without an answer.

## Output of a command

```bsh
let system = $(uname -s)
for user in lines($(cut -d: -f1 /etc/passwd)) {
    if user == "root" { echo "$system has $user" }
}
```

`$( )` is one piece of text without the line breaks at its end, or a [table](TABLES.md#tables-in-variables). It runs in a copy of the shell, so a `cd` or
`set` inside changes nothing outside.

## Functions

```bsh
fn size(path) {
    return $(wc -c $path | cut -d " " -f 1)
}

let bytes = size("/etc/hostname")
echo "$bytes bytes"
```

A function can be used above the place where it is written. To pipe what one prints, use `$(name(...))`.

Aliases are only for the prompt, so that a script means the same for everyone. In a script, use a function.

## Several files

```sh
source lib/names.bsh
hello("Sam")
```

`source FILE` runs a file in this shell, so its functions and variables stay.

- A path is relative to the file that says it, not to the current directory. At the prompt, and with `bsh -c`, it is the current directory.
- The file runs outside every block and function, also if `source` stands in one. It sees only variables made there.
- It is like a script: a failed command ends it, and then `source` has failed, so `source x.bsh || echo "without x"` works. A mistake
  in its code ends the script that loads it too. `exit` leaves the shell. Aliases do not work in it.
- Loading a file again first removes the variables that it made. So two files can both load a third, and a changed file can be loaded again
  at the prompt. A function of the same name is replaced.
- It cannot be part of a pipeline or be redirected; `$(source FILE)` gives what it prints.

## In the background

```bsh
sleep 0.2 &
sh -c "exit 3" &
echo "both have started"
wait || echo "one failed with $?"
```

`&` runs a command, a chain such as `a && b`, or a call without waiting for it, in a copy of the shell. It reads from
`/dev/null`. A failure there does not stop the script. `wait` fails if a job did, so end with `wait` to notice.
The same goes for a mistake in code there. A script does not wait at its end by itself.

## When something fails

There are two kinds of failure.

**A command fails** when its status is not 0. For a pipeline that is the last command in it that failed.

- A script stops there, with that status, and says where it was if anything was left to do. This also goes for
  commands in blocks, loops, functions and `$( )`.
- What counts is the whole `a && b || c`. So `rm x || true` goes on, and `false && echo x` stops.
- `if`, `while` and `let` can ask with `try` instead. It is true if the command worked. The status is in `$?`.

```bsh
if try grep -q root /etc/passwd { echo "found" }
let result = try grep -q nobody-has-this-name /etc/passwd
echo $result
ls /nowhere 2>/dev/null || echo "handled: $?"
```

- `try` and `||` also work on a function, which fails if a command in it does: `if try deploy("web") { }`.
- Some programs use a status for an answer: `grep` fails if it finds nothing. Use `try` or `|| true` there.

**Code is wrong** when it uses a name that is not defined, compares text with a number, divides by zero, and
so on. A `$name` in a command that is not defined counts too, and so does a mistake inside `$( )`. That always
ends the script with status 2. `try` and `||` do not catch it, so they cannot hide a typo.

For an environment variable that may be missing, ask a program:

```bsh
let editor = $(printenv EDITOR || echo vi)
```

A script with a syntax error does not start at all.

**At the prompt** neither kind ends the shell. After a failed command the rest of the line still runs; a block or
function stops as in a script. A mistake in code drops the rest of the line.
