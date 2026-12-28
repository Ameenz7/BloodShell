#!/usr/bin/env python3
"""Makes the pages in site/docs from docs/*.md. Knows only the Markdown that is used there, and fails on what it does not."""
import html, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = "https://github.com/Ameenz7/BloodShell"
# In the order of the menu.
PAGES = {"BASH.md": "Coming from Bash", "SCRIPTING.md": "Scripting", "TABLES.md": "Tables", "SETTINGS.md": "Keys and settings"}

def address(link):
    name, _, part = link.partition("#")
    part = "#" + part if part else ""
    if re.match(r"\w+:", link) or not name: return link
    if name in PAGES: return name[:-3].lower() + ".html" + part
    file = (ROOT / "docs" / name).resolve()
    if not file.exists(): sys.exit(f"no such file: {link}")
    return f"{SOURCE}/blob/main/{file.relative_to(ROOT)}{part}"

def inline(text):
    out = []
    # Code first, as nothing in it means anything.
    for i, piece in enumerate(re.split(r"(``.+?``|`[^`]+`)", text)):
        if i % 2:
            code = piece[2:-2].strip() if piece.startswith("``") else piece[1:-1]
            out.append(f"\0{html.escape(code, quote=False)}\1")
        else:
            out.append(html.escape(piece, quote=False))
    text = "".join(out)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{address(m[2])}">{m[1]}</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return text.replace("\0", "<code>").replace("\1", "</code>")

def slug(title): return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")

def cells(row): return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", row.strip()[1:-1])]

def convert(text):
    lines, out, i = text.split("\n"), [], 0
    def until(stop):
        nonlocal i
        start = i
        while i < len(lines) and not stop(lines[i]): i += 1
        return lines[start:i]
    while i < len(lines):
        line = lines[i]
        if not line: i += 1
        elif line.startswith("```"):
            i += 1
            code = html.escape("\n".join(until(lambda l: l == "```")), quote=False)
            i += 1
            out.append(f"<pre><b>{code}</b></pre>")
        elif m := re.match(r"(#{1,3}) (.+)", line):
            level = len(m[1]); i += 1
            out.append(f'<h{level} id="{slug(m[2])}">{inline(m[2])}</h{level}>')
        elif line.startswith("|"):
            head, _, *body = until(lambda l: not l.startswith("|"))
            rows = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in cells(r)) + "</tr>\n" for r in body)
            names = cells(head)
            top = "<tr>" + "".join(f"<th>{inline(c)}</th>" for c in names) + "</tr>\n" if any(names) else ""
            out.append(f"<table>\n{top}{rows}</table>")
        elif line.startswith("- "):
            items = []
            for l in until(lambda l: not l.startswith(("- ", "  "))):
                if l.startswith("- "): items.append(l[2:])
                else: items[-1] += " " + l.strip()
            out.append("<ul>\n" + "".join(f"<li>{inline(t)}</li>\n" for t in items) + "</ul>")
        elif re.match(r"[ \t>]|\d+\. |[*+] ", line): sys.exit(f"line {i + 1} is not understood: {line}")
        else: out.append("<p>" + inline(" ".join(until(lambda l: not l or l.startswith(("```", "|", "- ", "#"))))) + "</p>")
    return "\n".join(out)

def page(name):
    here, text = PAGES[name], (ROOT / "docs" / name).read_text()
    outside_code = re.sub(r"^```.*?^```$", "", text, flags=re.M | re.S)
    parts = "".join(f'<li><a href="#{slug(t)}">{inline(t)}</a></li>\n' for t in re.findall(r"^## (.+)", outside_code, re.M))
    tabs = "".join(f'<li><a href="{address(n)}" aria-current="page">{t}</a>\n<ul>\n{parts}</ul></li>\n' if n == name
                   else f'<li><a href="{address(n)}">{t}</a></li>\n' for n, t in PAGES.items())
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{here} - BloodShell</title>
<link rel="stylesheet" href="../style.css">
<script src="../copy.js" defer></script>
</head>
<body class="docs">
<nav class="top">
  <a href="../index.html">BloodShell</a>
  <a href="bash.html" aria-current="page">Docs</a>
  <a href="{SOURCE}">Source</a>
</nav>
<div class="columns">
<nav class="side" aria-label="Docs">
<ul>
{tabs}</ul>
</nav>
<main>
{convert(text)}
</main>
</div>
</body>
</html>
"""

if __name__ == "__main__":
    to = ROOT / "site" / "docs"
    to.mkdir(exist_ok=True)
    for name in PAGES: (to / address(name)).write_text(page(name))
    print(f"made {len(PAGES)} pages in {to}")
