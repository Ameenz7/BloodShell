# Pipelines with tables

Programs pass text, so finding large files means counting columns and hoping that no name has a space in it:

```sh
ls -l | awk '$5 > 1000000 { print $9 }'
```

In a table, columns have names and numbers are numbers:

```bsh
ls | where size > 1mb | select name
```

## Examples

```bsh
ps | where cpu > 5
ps | where user == "root" and memory > 100000000 | sort-by memory desc | first 5
ls | where kind == "dir"
ls /usr | sort-by modified desc | first 10
cat people.json | from json | where age >= 18 | select name email
cat items.csv | from csv | where column("unit price") > 9.99 | sort-by "unit price" desc
from csv < sales.csv | sort-by total | to json > sales.json
```

## Where tables come from

| | Columns |
|---|---|
| `ls [-a] [PATH...]` | `name kind size modified`. Kinds are `file dir link other`, sizes are in bytes |
| `ps` | `pid name user cpu memory`, for all processes. `cpu` is a whole percentage since the start, as in `ps`; `memory` is in bytes |
| `$name` | those of the table in that variable; see below |
| `from json` | the keys of a list of objects, or of one object |
| `from csv` | those named in the first line |

`ls` and `ps` are the ordinary programs, with all their options and output. They give a table only if the next command
in the pipeline is one of those below. `ls -l | wc -l` and plain `ls` are not affected. `ls` with one directory lists what is in
it; with several paths, such as `ls *.txt`, it lists those.

## What works on tables

| | |
|---|---|
| `where CONDITION` | keeps the rows for which it is true |
| `select COLUMN...` | keeps these columns, in this order |
| `sort-by COLUMN [asc\|desc]` | sorts; empty cells come last either way |
| `first N` | keeps the first N rows |
| `to json`, `to csv` | writes it as text, for a file or a program |
| `to text` | writes aligned columns, complete and without colours; of a single column only the values |

These words, and `from`, are special only after a `|`, or for `from` also at the start, as in `from csv < f`. Quote one to run a program of
that name: `ls | "first"`.

## Tables in variables

```bsh
let big = $(ls | where size > 1000000)
$big | sort-by size desc | select name size
let names = $($big | select name)
let count = len(big)
$big | to json > big.json
```

- `$( )` gives a table if it is one pipeline that ends with a table. Nothing is turned into text on the way: numbers stay numbers, `1.50`
  keeps its zero, and `007` stays text. With `to json`, `to csv` or `to text` at the end it gives text.
- `$big` alone, or before a `|`, is the table. Inside code it is written without `$`, as every variable: `len(big)`, `return big`.
- **A table never changes behind your back.** `where`, `sort-by` and the others make a new one, and so does `let copy = big`. To keep a result,
  say so: `set big = $($big | first 5)`.
- Functions can take and return tables: `fn large(n) { return $(ls | where size > n) }`, then `let t = large(5)` and `$t | first 3`.
- `==` compares two tables with everything in them, and `len` counts rows.
- **Where text is needed**, a table with one column is its lines, so `lines(names)`, `echo $names` and `if names == ""` work. One with more
  columns is an error that says what to do.
- `$(ls)` and `$(ps)` are the ordinary programs and so give text. For everything as a table write `$(ls | where true)`.

## Rows and cells

```bsh
let big = $(ls | where size > 1000000)
for row in big {
    let name = row.name
    if row.size > 1000000000 { echo "huge: $name" }
}
if not big.empty {
    let first = big[0].name
    echo "the first is $first"
}
```

| | |
|---|---|
| `big[0]` | a row, counted from 0 |
| `big[0].name`, `row.name` | a cell, with its type: `size` is a number |
| `row["unit price"]` | a cell whose column is not a plain word, or whose name is in a variable: `row[column]` |
| `for row in big { }` | each row in turn, of the table as it was when the loop began |
| `big.count`, `big.empty` | how many rows there are, and whether there are none |
| `big.columns` | the list of the names |

- This is code, so it goes after `let`, `if`, `for` and so on. **In a command, `$row.name` is `$row` followed by `.name`**, as in `$file.bak`.
  Use `let name = row.name` and then `$name`.
- A row is a value: it can be kept, compared, put in a list, and given to a function. `$row | to json` treats it as a table of one row.
- A row or column that does not exist is a mistake in code, which `try` and `||` do not hide.
- `big.name` is an error, as a table has many names; for one column use `$($big | select name)`.
- `count`, `empty` and `columns` belong to tables. In a row, `row.count` is the column of that name.

## Conditions

`where` takes code, as `if` does: text is quoted, names have no `$`, and `>` compares. There are `== != < <= > >=`,
`and or not`, arithmetic and functions such as `starts_with(name, "a")`.

- A name is a column, or else a variable. One that is neither is a mistake, and so is comparing text with a number. The message
  says in which row. As everywhere, `try` and `||` do not hide mistakes in code.
- `column("unit price")` is a column whose name is not a plain word, or is also a word of the language such as `if`. In `select` and
  `sort-by`, quote such a name.
- Text is ordered byte by byte, so `modified > "2025-03"` works. Two texts that are both numbers are refused, as `"10"` would
  come before `"9"`; use `number(...)`.
- The condition ends at a `|`, a `;`, the end of the line, or the `{` of a block. So a redirect needs another command first:
  `ls | where size > 5 | to csv > big.csv`. `&&` and `||` cannot follow it directly.

## Values

A cell is text, a number, true or false, or empty. Fractions are exact; see [values](SCRIPTING.md#values).

- **JSON** says what each value is, and one column can hold several kinds. `null` and missing keys are empty cells. Lists and
  objects are kept and written back unchanged, but cannot be compared.
- **CSV** does not, so a column is numbers only if all its values are, written the usual way: `9.99` is one, but `007`, `.5` and `1e5` stay text, as they may be codes. Numbers are written back as they were. The same goes for `true` and `false`.
- **An empty cell** equals `""`, as empty text does, and nothing else, and is neither less nor more than anything. So `where age > 18` leaves out rows
  without an age, and `where email != ""` keeps those with an email. This works for a column of numbers as well.
- If one column has both `40` and `"40"`, write `where number(age) > 18`. `sort-by` refuses such a column.

## Where tables go

At a terminal a table is shown in aligned columns. Long values are cut with `…`, columns that do not fit are left out, and
no more than 1000 rows are shown. The `name` of a file has the colours that `LS_COLORS` gives it, as in `ls`. The last line says what is missing. If the output of the whole script goes elsewhere, nothing is
cut.

A program, a file and `$( )` take text:

- A table with one column becomes one line for each value: `ls | where size == 0 | select name | wc -l`.
- One with more columns is an error that suggests `select`, `to csv` and `to json`. Guessing would break scripts silently.

```bsh
for name in lines($(ls | where size == 0 | select name)) { echo "empty: $name" }
```

Giving text to a table command, as in `cat x | where a > 1`, is refused before anything runs.

## Limits

- Cells and rows cannot be changed in place; make a new table with the commands above.
- A table is read completely before anything is shown, so it must have an end and fit in memory.
- `ps` works only on Linux.
