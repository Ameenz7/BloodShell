# BloodShell grammar

Parts marked **(later)** are reserved: the parser rejects them with a clear error today.

## Code or command?

At the start of a command:

1. An unquoted `let`, `fn`, `if`, `for`, `while` or `return` starts code **(later)**.
2. A name directly followed by `(` is a call: `deploy(app)` **(later)**.
3. Anything else is a command: `git status`. Quote a word to force this: `"if" x`.

After a `|`, `where` reads its arguments as an expression, so `>` compares **(later)**. Everywhere
else `>` redirects. As the first command, `where` is an ordinary program (Windows has one).

A name that is both native and a program, such as `sort`, means the native command only when its
input is structured. The parser doesn't decide this; the runtime does.

## Commands

```text
script    = { statement ( ";" | "&" | newline ) }
statement = pipeline { ( "&&" | "||" ) pipeline }
pipeline  = command { "|" command }
command   = { NAME=word } word { word | redirect }
redirect  = [digit] ( "<" | ">" | ">>" ) word
          | [digit] ( ">&" | "<&" ) digit
          | ( "&>" | "&>>" ) word
```

- Redirects may appear anywhere in a command and apply left to right. Each names one file. They also
  apply to the shell's own messages about the command: `nope 2>/dev/null` is silent.
- A pipeline's status is that of the last command that failed, or 0.
- A line may end after `|`, `&&` or `||`. The next line may also begin with `|`, in scripts; at a
  prompt, the first line has already run.
- `#` at the start of a word begins a comment.
- `NAME=word` before a command sets its environment. Alone it is an error; use `let` or `export`.

## Words

| Written | Means |
|---|---|
| `'text'` | exactly that text |
| `"text"` | text with `$` expansion; `\` escapes only `$`, `"`, `\`, `` ` `` and newline |
| `\c` | the character `c`; before a newline, both disappear |
| `$name`, `${name}` | a variable |
| `$?` | the last exit status |
| `$(script)` | that script's output |

A variable is always one argument, and using one that is not set is an error. It is never split at spaces, unlike in Bash.
`{` and `}` are ordinary characters in a command's arguments, so `find . -exec rm {} +` works.
The parser records which text was quoted, so `*` and `~` can be expanded later only where unquoted.

Unquoted `*`, `?`, `[abc]`, `[a-z]` and `[!a]` list matching files, except in `export`. Hidden files need a
written `.`. A pattern that matches nothing is passed on as written. `~` at the start of a word, or
after `=` in `export`, is the home directory. Neither happens in the text of a variable.

## Not supported

These are errors, not silent differences: backticks (use `$(...)`), `$((...))`, `${name:-x}`, `$1` and
`$@`, `<<`, `<<<`, `<(...)`, `>|`, `( ... )` subshells, `!` before a command, and file descriptors above 9.
