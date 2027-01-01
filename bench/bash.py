#!/usr/bin/env python3
"""Times the same jobs in bsh and in Bash: bench/bash.py [PATH-TO-BSH]. Needs jq. Each time is the median of several runs."""
import csv, json, os, pathlib, random, shutil, statistics, subprocess, sys, tempfile, time

BSH = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else shutil.which("bsh")
if not BSH or not shutil.which("jq"): sys.exit("bsh and jq are needed")

# Name, runs, for Bash, for bsh.
JOBS = [
    ("start and quit", 60, "true", "true"),
    ("100,000 function calls", 7,
     "f() { r=$(($1+1)); }; r=0; for ((i=0;i<100000;i++)); do f $r; done; echo $r",
     "fn f(x) { return x + 1 }\nlet r = 0\nlet i = 0\nwhile i < 100000 { set r = f(r)\n set i = i + 1 }\necho $r"),
    ("loop, 1 million rounds", 7,
     "s=0; for ((i=0;i<1000000;i++)); do ((s+=i)); done; echo $s",
     "let i = 0\nlet s = 0\nwhile i < 1000000 { set s = s + i\n set i = i + 1 }\necho $s"),
    ("filter JSON, 100,000 rows", 7,
     "jq '[.[]|select(.age>=18)]|length' p.json",
     "let t = $(from json < p.json | where age >= 18)\nlet n = len(t)\necho $n"),
    ("start 1,000 programs", 9,
     "for i in {1..1000}; do /bin/true; done",
     "let i = 0\nwhile i < 1000 { /bin/true\n set i = i + 1 }"),
    ("500 times $(program)", 9,
     "for ((i=0;i<500;i++)); do x=$(/bin/echo hi); done; echo $x",
     "let i = 0\nlet x = \"\"\nwhile i < 500 { set x = $(/bin/echo hi)\n set i = i + 1 }\necho $x"),
    ("wildcard, 20,000 files", 15, "echo many/*.txt", "echo many/*.txt"),
    ("pipeline of 3 programs", 20, "cat p.csv | grep Lima | wc -l", "cat p.csv | grep Lima | wc -l"),
    ("filter and sort CSV, 100,000 rows", 9,
     "echo name,age; awk -F, 'NR>1 && $2>=18 {print $1\",\"$2}' p.csv | sort -t, -k2,2nr -s | head -n 5",
     "from csv < p.csv | where age >= 18 | sort-by age desc | first 5 | select name age | to csv"),
]

def prepare():
    random.seed(1)
    rows = [{"name": f"user{i}", "age": random.randint(1, 90), "city": random.choice(["Rabat", "Lima", "Oslo"])} for i in range(100000)]
    pathlib.Path("p.json").write_text(json.dumps(rows))
    with open("p.csv", "w", newline="") as f:
        out = csv.DictWriter(f, ["name", "age", "city"], lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    os.mkdir("many")
    for i in range(20000): pathlib.Path(f"many/{i}.txt").touch()

with tempfile.TemporaryDirectory() as folder:
    os.chdir(folder)
    prepare()
    env = {k: v for k, v in os.environ.items() if k not in ("BASH_ENV", "ENV")} | {"LC_ALL": "C.UTF-8"}
    print(f"{'milliseconds':36}{'bash':>9}{'bsh':>9}")
    for name, runs, for_bash, for_bsh in JOBS:
        commands = [["bash", "--norc", "--noprofile", "-c", for_bash], [BSH, "-c", for_bsh]]
        answers = [subprocess.run(c, capture_output=True, env=env, check=True).stdout for c in commands]
        if answers[0] != answers[1]: sys.exit(f"{name}: the answers differ")
        times = [[], []]
        for _ in range(runs):
            for c, t in zip(commands, times):
                start = time.perf_counter()
                subprocess.run(c, stdout=subprocess.DEVNULL, env=env)
                t.append((time.perf_counter() - start) * 1000)
        print(f"{name:36}" + "".join(f"{statistics.median(t):9.1f}" for t in times))
    os.chdir("/")
