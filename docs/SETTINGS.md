# Keys and settings

## Keys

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

Pasted text never runs until you press Enter. A command that starts with a space is not saved in the history.

## Paused and background programs

| Command | Does |
|---|---|
| `make &` | runs it in the background; its end is reported before the next prompt |
| Ctrl-Z | pauses the running program and returns to the prompt |
| `jobs` | lists what is paused or in the background |
| `fg`, `fg %2` | brings back the job paused last, or job 2 |
| `bg`, `bg %2` | lets a paused job go on in the background |
| `wait`, `wait %2` | waits for all jobs, or for job 2 |
| `kill %2`, `kill -INT %2` | ends job 2, or sends it another signal |

Ctrl-Z also drops the rest of the line, or the loop, that the program was in. Leaving the shell with paused jobs takes a second `exit`; they
are then ended.

## Your configuration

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

## Settings

| Variable | Meaning |
|---|---|
| `BSH_PROMPT` | the prompt, such as `'{green}{dir}{reset} {status}$ '`. Colours: `red green yellow blue magenta cyan bold dim`. `{status}` shows a failed command's number, such as `[1]` |
| `BSH_HISTORY` | the history file; empty for none. Normally `~/.local/state/bsh/history`, readable only by you |
| `BSH_SUGGESTION_STYLE` | the look of suggestions, such as `38;2;120;120;120`; normally `90`, which is grey. Empty for no suggestions |
| `NO_COLOR` | turns colours off, and suggestions too, as they would look like typed text |

Set them in the configuration, as in `export BSH_HISTORY=`.

## Colours

`LS_COLORS` says how files look, both in `ls` and in tables, so `ls` and `ls | where kind == "dir"` show a folder the same way.
[examples/config.bsh](../examples/config.bsh) sets it, with folders in bold `#a52000`, and web addresses in `#a09e9d`.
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
