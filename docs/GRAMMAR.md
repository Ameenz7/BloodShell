# BloodShell grammar

Parts marked **(later)** are reserved: the parser rejects them with a clear error today.

## Code or command?

At the start of a statement:

1. An unquoted `let`, `set`, `fn`, `if`, `for`, `while`, `return`, `break` or `continue` starts code.
2. A name directly followed by `(` is a call: `deploy(app)`.
3. Anything else is a command: `git status`. Quote a word to force this: `"if" x`.

After a `|`, `where` reads code up to the next command, so `>` compares there. Everywhere else in a command `>`
redirects. `$name` alone before a table command, as in `$big | first 5`, is the table in that variable. As the first command, `where` is an ordinary program (Windows has one).

The other words for [tables](TABLES.md), `select sort-by first from to`, are ordinary commands to the parser. It only checks
that text and tables do not meet. `ls` and `ps` give a table if a command that takes one follows.

## Statements

```text
script    = { statement ( ";" | newline ) | chain "&" }
statement = chain | "let" name "=" expr | "set" name "=" expr
          | "if" expr block { "else" "if" expr block } [ "else" block ]
          | "for" name "in" expr block | "while" expr block | "break" | "continue"
          | "alias" word "=" pipeline
          | "fn" name "(" [ name { "," name } ] ")" block | "return" [ expr ]
block     = "{" script "}"
chain     = step { ( "&&" | "||" ) step }
step      = pipeline | call
call      = name "(" [ expr { "," expr } ] ")"
```

- In a block, a word that is only an unquoted `}` ends the block, also after a command: `{ echo hi }`.
  After `try` in a condition, a lone `{` begins the block. Elsewhere both are ordinary.
- `alias NAME = pipeline` ends where the pipeline does. The parser puts those commands in the place of an unquoted
  `NAME` that is the first word of a command, and not a call. Arguments and output redirects are added to the last of them, `<` and
  `NAME=word` to the first. In its own text the name means the program. `alias` without ` = ` is an ordinary command.
- `fn` stands only outside blocks. `return` stands only in a function, `break` and `continue` in a loop.
- `else` follows its `}` on the same line.

What scripts mean, and what happens when something fails, is in [SCRIPTING](SCRIPTING.md).

## Expressions

```text
expr    = expr operator expr | "not" expr | "-" operand | operand
operand = number [ "." digits ] [ unit ] | "true" | "false" | "'text'" | "\"text\"" | name | call | "$(" script ")"
        | "[" [ expr { "," expr } ] "]" | "(" expr ")" | operand "[" expr "]" | operand "." name | "try" step
```

From loosest to tightest: `or`; `and`; `not`; `== != < <= > >=`; `+ -`; `* / %`. Comparisons do not chain.

- Text must be quoted. A bare name is a variable, and `$name` outside quotes is an error.
- A unit is `kb mb gb tb` or `kib mib gib tib`, in capitals or not, directly after the number.
- After a `.` any word is a name, also `in` or `try`. It must follow the `.` directly.
- `try` takes one pipeline or call, up to the end of the line, a `;`, a `)`, or the `{` of a condition's block.
- A line can break after `=`, an operator or a comma, and inside `[ ]` and the brackets of a call.
- Whole numbers have 64 bits, and fractions up to 100 digits. A result that does not fit is an error.

## Commands

```text
pipeline  = command { "|" command }
command   = { NAME=word } word { word | redirect } | "where" expr
redirect  = [digit] ( "<" | ">" | ">>" ) word
          | [digit] ( ">&" | "<&" ) digit
          | ( "&>" | "&>>" ) word
```

- Redirects may appear anywhere in a command and apply left to right. Each names one file. They also
  apply to the shell's own messages about the command: `nope 2>/dev/null` is silent.
- A pipeline's status is that of the last command that failed, or 0.
- `&` puts the whole chain before it in the background: `a && b &` runs both there, one after the other.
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

A variable is one argument, or one for each item if it is a list. It is never split at spaces, unlike in
Bash. Using one that is not set is an error.
`{` and `}` are ordinary characters in a command's arguments, so `find . -exec rm {} +` works.
The parser records which text was quoted, so `*` and `~` can be expanded later only where unquoted.

Unquoted `*`, `?`, `[abc]`, `[a-z]` and `[!a]` list matching files, except in `export`. Hidden files need a
written `.`. A pattern that matches nothing is passed on as written. `~` at the start of a word, or
after `=` in `export`, is the home directory. Neither happens in the text of a variable.

## Not supported

These are errors, not silent differences: backticks (use `$(...)`), `$((...))`, `${name:-x}`, `$1` and
`$@`, `<<`, `<<<`, `<(...)`, `>|`, `( ... )` subshells, `!` before a command, and file descriptors above 9.
