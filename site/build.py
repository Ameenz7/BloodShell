#!/usr/bin/env python3
"""Makes the site in build/site, from docs/*.md and this folder. Needs what is in requirements.txt."""
import os, pathlib, re, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = ROOT / "build" / "site-source"
OUT = ROOT / "build" / "site"
PAGES = ["BASH.md", "SCRIPTING.md", "TABLES.md", "SETTINGS.md"]

def address(link):
    """Pages link to each other, and to GitHub for the files that are no pages."""
    to, mark, part = link[1].partition("#")
    if ":" in to or not to: return link[0]
    if to in PAGES: return f"]({to.lower()}{mark}{part})"
    file = (ROOT / "docs" / to).resolve()
    if not file.exists(): sys.exit(f"no such file: {to}")
    return f"](https://github.com/Ameenz7/BloodShell/blob/main/{file.relative_to(ROOT)}{mark}{part})"

for old in (WORK, OUT): shutil.rmtree(old, ignore_errors=True)
shutil.copytree(HERE / "files", WORK / "pages")
shutil.copytree(HERE / "theme", WORK / "theme")
for name in ("index.md", "style.css"): shutil.copy(HERE / name, WORK / "pages")
shutil.copy(HERE / "zensical.toml", WORK)
(WORK / "pages" / "docs").mkdir()
for name in PAGES:
    text = re.sub(r"\]\(([^)]+)\)", address, (ROOT / "docs" / name).read_text())
    # GitHub wants `a\|b` in a table, and Zensical would show the backslash.
    text = re.sub(r"`[^`\n]+`", lambda m: m[0].replace("\\|", "|"), text)
    (WORK / "pages" / "docs" / name.lower()).write_text(re.sub(r"^```sh$", "```bsh", text, flags=re.M))
# For bsh_code.py.
env = os.environ | {"PYTHONPATH": str(HERE), "PYTHONDONTWRITEBYTECODE": "1"}
subprocess.run([sys.executable, "-m", "zensical", "build", "--clean", "--strict"], cwd=WORK, env=env, check=True)
shutil.move(WORK / "html", OUT)
print(f"made {OUT}")
