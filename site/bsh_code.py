"""Colours for examples in `bsh`, in the way the shell colours what is typed."""
import re
from markdown import Extension
from pygments.lexer import Lexer
from pygments.lexers import LEXERS
from pygments.token import Comment, Keyword, Name, Number, Operator, String, Text

# Pygments looks here for the lexer.
__all__ = ["BshLexer"]

CODE = {"let", "set", "fn", "if", "for", "while", "return"}
WORDS = {"in", "and", "or", "not", "true", "false"}
TABLE = {"where", "select", "sort-by", "first", "from", "to"}
TOKEN = re.compile(r"""(?P<space>[ \t]+)|(?P<line>\n)|(?P<comment>\#[^\n]*)|(?P<raw>'[^']*')|(?P<text>"(?:\\.|[^"\\])*")
    |(?P<open>\$\()|(?P<var>\$(?:\w+|\?))|(?P<op>\|\||&&|\d?>&\d|\d?>>|[=!<>]=|[|;&<>={}()\[\],])|(?P<word>[^\s|;&<>={}()\[\],"'$]+|.)""", re.X)

class BshLexer(Lexer):
    name, aliases = "BloodShell", ["bsh"]

    def get_tokens_unprocessed(self, src):
        # What the next word is: `start` of a command, `pipe` for one after a `|`, its `args`, `code`, or an `alias` name.
        mode, outer = "start", []
        for m in TOKEN.finditer(src):
            kind, s, at = m.lastgroup, m[0], m.start()
            if kind == "space": yield at, Text, s
            elif kind == "line":
                yield at, Text, s
                if not outer: mode = "start"
            elif kind == "comment": yield at, Comment, s
            elif kind == "raw": yield at, String, s
            elif kind == "text":
                for part in re.finditer(r"\$(?:\w+|\?)|\\.|[^$\\]+|.", s, re.S):
                    yield at + part.start(), Name.Variable if len(part[0]) > 1 and part[0][0] == "$" else String, part[0]
            elif kind == "var":
                yield at, Name.Variable, s
                if mode in ("start", "pipe"): mode = "args"
            elif kind == "open" or s == "(":
                yield at, Operator, s
                outer.append(mode)
                mode = "start" if kind == "open" else "code"
            elif s == ")":
                yield at, Operator, s
                if outer: mode = outer.pop()
            elif kind == "op":
                yield at, Operator, s
                if s == "|": mode = "pipe"
                elif s in ("||", "&&", ";", "&", "{", "}") or (s == "=" and mode == "alias"): mode = "start"
            else:
                follows = src[m.end():m.end() + 1]
                if mode == "alias": yield at, Name.Variable, s
                elif mode == "code":
                    if s == "try": mode = "start"
                    yield at, (Keyword if s in WORDS or s == "try" else Number if s[0].isdigit() else
                               Name.Function if follows == "(" else Name.Variable if s[0].isalpha() else Text), s
                elif mode == "args": yield at, Text, s
                elif follows == "(":
                    yield at, Name.Function, s
                    mode = "code"
                elif follows == "=" and mode == "start":
                    # `NAME=value` before a command.
                    yield at, Name.Variable, s
                    mode = "value"
                elif mode == "value":
                    yield at, Text, s
                    mode = "start"
                elif s in CODE and mode == "start":
                    yield at, Keyword, s
                    mode = "code"
                elif s in ("else", "try", "break", "continue") and mode == "start": yield at, Keyword, s
                elif s == "alias":
                    yield at, Keyword, s
                    mode = "alias"
                elif s in TABLE and (mode == "pipe" or re.match(r"from\s+(json|csv)\b", src[at:])):
                    yield at, Keyword, s
                    mode = "code" if s == "where" else "args"
                else:
                    yield at, Name.Function, s
                    mode = "args"

class BshCode(Extension):
    def extendMarkdown(self, md):
        LEXERS["BshLexer"] = ("bsh_code", "BloodShell", ("bsh",), ("*.bsh",), ())

def makeExtension(**options): return BshCode(**options)
