---
title: BloodShell
template: main.html
hide: [navigation, toc, footer]
---

<div class="hero" markdown>
<div markdown>

# Ask your system. Get an answer.

BloodShell is a new shell for Linux. It runs your programs like any other, and works with files, processes, JSON and CSV as tables.
It is written from scratch in [Blood](https://blood-lang.org/).

```bsh
curl -fsSL https://ameenz7.github.io/BloodShell/install.sh | sh
```

For 64-bit Intel and AMD, with glibc 2.34 or newer: Debian 12, Ubuntu 22.04 and later.
{ .quiet }

[Read the docs](docs/bash.md){ .md-button .md-button--primary }
[See the code](https://github.com/Ameenz7/BloodShell){ .md-button }

</div>
<pre class="logo" role="img" aria-label="BSH">
 ▄▄▄▄       ██████    ██░ ██
▓█████▄   ▒██    ▒   ▓██░ ██▒
▒██▒ ▄██  ░ ▓██▄     ▒██▀▀██░
▒██░█▀      ▒   ██▒  ░▓█ ░██
░▓█  ▀█▓  ▒██████▒▒  ░▓█▒░██▓
░▒▓███▀▒  ▒ ▒▓▒ ▒ ░   ▒ ░░▒░▒
▒░▒   ░   ░ ░▒  ░ ░   ▒ ░▒░ ░
 ░    ░   ░  ░  ░     ░  ░░ ░
 ░              ░     ░  ░  ░
      ░</pre>
</div>

## Find what is wrong. Fix it.

<picture>
<source media="(prefers-reduced-motion: reduce)" srcset="demo.png">
<img class="demo" src="demo.gif" width="932" height="655" alt="A session in bsh: a table shows which program uses the most CPU, a loop stops it, another table shows two failed services, and a loop restarts them.">
</picture>

<div class="cards" markdown>
<div markdown>

## What is using my memory?

```bsh
ps | sort-by memory desc | first 3 | select name memory
```

```text
name      memory
brave  618631168
brave  540266496
brave  457699328
```

</div>
<div markdown>

## Who in this JSON is an adult?

```bsh
from json < people.json | where age >= 18 | select name city
```

```text
name  city
Ana   Rabat
Bo    Lima
```

</div>
<div markdown>

## Which files are big? Compress them.

```bsh
for file in $(ls | where size > 1mb) {
    let name = file.name
    gzip $name
}
```

</div>
<div markdown>

## And it finishes your sentences

<pre class="typed"><span>docker</span> com<i>pose up --build</i></pre>

Suggestions from your history and colours that show a mistake before you press Enter. Nothing to set up.

</div>
</div>

## How fast is it?

The same jobs in BloodShell and Bash. Shorter is faster, and each job has its own scale.

<div class="speed">
<section><div><strong>100,000 function calls</strong></div><div><div class="bsh"><span>BSH</span><i style="width:9.8%"></i><em>47 ms</em></div><div class="bash"><span>Bash</span><i style="width:70.0%"></i><em>335 ms</em></div></div><b>7.1× faster</b></section>
<section><div><strong>Loop, 1 million rounds</strong></div><div><div class="bsh"><span>BSH</span><i style="width:16.2%"></i><em>322 ms</em></div><div class="bash"><span>Bash</span><i style="width:70.0%"></i><em>1,393 ms</em></div></div><b>4.3× faster</b></section>
<section><div><strong>Filter JSON, 100,000 rows</strong><small>Bash with <code>jq</code></small></div><div><div class="bsh"><span>BSH</span><i style="width:46.5%"></i><em>117 ms</em></div><div class="bash"><span>Bash</span><i style="width:70.0%"></i><em>176 ms</em></div></div><b>1.5× faster</b></section>
<section><div><strong>Start 1,000 programs</strong></div><div><div class="bsh"><span>BSH</span><i style="width:63.3%"></i><em>542 ms</em></div><div class="bash"><span>Bash</span><i style="width:70.0%"></i><em>599 ms</em></div></div><b>1.1× faster</b></section>
<section><div><strong>Filter and sort CSV, 100,000 rows</strong><small>Bash with <code>awk</code> and <code>sort</code></small></div><div><div class="bsh"><span>BSH</span><i style="width:70.0%"></i><em>67 ms</em></div><div class="bash"><span>Bash</span><i style="width:41.8%"></i><em>40 ms</em></div></div><b>Bash 1.7× faster</b></section>
</div>

bsh 0.0.4 and Bash 5.2.37 on a Ryzen 5 5600H with Debian 13. [Measure it yourself](https://github.com/Ameenz7/BloodShell/blob/main/bench/bash.py).
{ .quiet }

<ul class="facts">
<li><strong>1 ms</strong> to start</li>
<li><strong>1 MB</strong> in one file</li>
<li><strong>0</strong> plugins needed</li>
</ul>

Version 0.0.4. It has its own language, so Bash scripts still run with `bash`.
{ .quiet }
