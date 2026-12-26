# 🐚 Missing Semester 2026 — Lecture 1: Course Overview + Introduction to the Shell

_MIT "The Missing Semester of Your CS Education" · Video: youtu.be/MSgoeuMqUmU · Official notes: missing.csail.mit.edu/2026/course-shell/_

> Built from the official lecture notes and the video's chapter list, rewritten in simple words with my own examples. All commands were tested in bash. Run them in **WSL Ubuntu** as you read.

---

## 🗺️ What the video covers (chapters)

| Time | Topic | Section below |
|---|---|---|
| 0:00 | Introduction | 1 |
| 1:20 | Motivation | 1 |
| 3:50 | Class structure and logistics | 1 |
| 7:06 | What is the shell? | 2 |
| 11:59 | Why should you care? | 2 |
| 14:04 | Navigating in the shell | 3–5 |
| 28:02 | What is available in the shell? | 6–7 |
| 58:50 | The shell language (bash) | 8–12 |
| 1:14:05 | Conclusion | 13 |

---

## 1. About the course

- Taught by three ex-MIT students (Anish, Jon, Jose). **Free**, no money involved, all videos on YouTube.
- **Why it exists:** university teaches algorithms and theory, but nobody teaches the **tools** you use every day — the shell, editors, Git, debugging. Most people just copy-paste commands from the internet without understanding them. This course fixes that.
- **Format:** 9 lectures of about 1 hour, each with exercises. No office hours — ask on the OSSU Discord (`#missing-semester-forum`) or by email.

**2026 lectures:** Shell → Command-line environment → Dev environment & tools → Debugging & profiling → Git → Packaging & shipping code → Agentic coding → Beyond the code → Code quality.

---

## 2. What is the shell, and why care?

| Word | Simple meaning | Analogy |
|---|---|---|
| **Shell** | A program where you **type commands** to run other programs, give them input and read their output. It's also a small **programming language**. | Talking to a chef directly instead of pointing at pictures on a menu |
| **Terminal** | The **window** the shell runs inside | The phone you use to call the chef |
| **bash** | The most common shell on Linux and macOS — what this lecture uses | One particular chef |
| zsh, fish | Popular alternative shells with nicer features | Other chefs |

**How to open a terminal:**
- Linux: `Ctrl + Alt + T`
- macOS: `Cmd + Space` → type "Terminal"
- Windows: the native shells (cmd, PowerShell) are **not covered** → use **WSL** or a Linux virtual machine

**Why bother when we have mouse-and-click apps?**
- Clicking only lets you do what the app's buttons allow. The shell lets you **combine** small tools to do almost anything.
- You can **automate** repeated work (rename 1,000 files in one line).
- Servers, cloud machines and GPUs for ML usually have **no screen** — only a shell.

### Reading the prompt
```
missing:~$
```
| Part | Meaning |
|---|---|
| `missing` | The computer's name (hostname) |
| `~` | Where you are now — `~` means your **home folder** |
| `$` | You are a normal user (`#` would mean **root**, the all-powerful admin) |

---

## 3. Running your first commands

```bash
date                      # prints today's date and time
echo hello                # prints its arguments → hello
echo hello world          # → hello world
```

**Arguments** = the words after the command. The shell **splits them on spaces**.

So this is a problem:
```bash
cd My Photos              # ❌ shell sees two arguments: "My" and "Photos"
```
Three ways to fix it:
```bash
cd "My Photos"            # double quotes
cd 'My Photos'            # single quotes
cd My\ Photos             # backslash "escapes" the space
```

### Getting help
```bash
man ls                    # full manual for ls (press q to quit, / to search)
ls --help                 # quick help built into most commands
tldr ls                   # (install tldr) short real-life examples — the friendliest option
```

---

## 4. Navigating folders

```bash
pwd                       # "print working directory" — where am I?
echo $PWD                 # same thing, using a variable
cd /home                  # go to /home
cd ..                     # go up one level (parent folder)
cd ~                      # go home  (plain `cd` also goes home)
cd -                      # go back to the previous folder
ls                        # list what's here
```

- Press **TAB** to auto-complete file and folder names. Press it twice to see all options. Use it constantly — it saves time and avoids typos.
- Tip tool: **`zoxide`** — type `z proj` to jump to your most-visited folder matching "proj".

### Absolute vs relative paths

| Type | Starts with | Example | Meaning |
|---|---|---|---|
| **Absolute** | `/` | `/home/sushant/code` | The full address from the very top (root) |
| **Relative** | anything else | `code/ml` | Starting from where you are now |

Special names:
- `.` = this folder
- `..` = parent folder
- `~` = home folder

So `bin/../bin` = go into `bin`, go back up, go into `bin` again = just `bin`.

> Analogy: absolute path = full postal address with country and PIN code. Relative path = "two houses left of here".

### Why `cd` is special
Most commands are separate **programs** stored on disk. `cd` is **built into the shell** itself — `which cd` finds nothing.
**Why?** A separate program runs in its own little world. If it changed folders, only *its* world would change, then it would exit — your shell would stay where it was. Only the shell itself can change the shell's own folder. (This is exercise 7.)

---

## 5. How the shell finds programs: `$PATH`

When you type `ls`, how does the shell know where the `ls` program lives?

```bash
echo $PATH
# /usr/local/bin:/usr/bin:/bin:...
```
- `$PATH` = a list of folders separated by `:`
- The shell searches these folders **in order** and runs the first match

```bash
which ls                  # /usr/bin/ls — shows which file will run
/usr/bin/ls               # run it by full path, skipping $PATH completely
ls /bin                   # see the programs available in /bin
```

> Analogy: `$PATH` is the list of shelves you check, in order, when looking for a book.

Tip tool: **`eza`** — a prettier, more readable `ls`.

---

## 6. Core tools: viewing and filtering text

Unix philosophy: **many small tools, each doing one job well**, joined together.

Practice file:
```bash
printf 'banana\napple\napple\ncherry\napple\n' > fruits.txt
```

| Command | What it does | Example |
|---|---|---|
| `cat` | Print a whole file | `cat fruits.txt` |
| `head` | First lines (default 10) | `head -n 2 fruits.txt` |
| `tail` | Last lines | `tail -n 2 fruits.txt` · `tail -f log.txt` (keep watching as it grows) |
| `sort` | Sort lines | `sort fruits.txt` · `sort -rn` (numbers, biggest first) |
| `uniq` | Remove **neighbouring** duplicate lines | `sort fruits.txt \| uniq` |
| `uniq -c` | Count neighbouring duplicates | see below |
| `wc -l` | Count lines | `wc -l fruits.txt` → 5 |

⚠️ `uniq` only removes duplicates that are **next to each other** → always `sort` first.

```bash
sort fruits.txt | uniq -c | sort -rn
#   3 apple
#   1 cherry
#   1 banana
```
This "sort → uniq -c → sort -rn" pattern = **"count and rank"**. You'll use it all the time.

Tip tool: **`bat`** = `cat` with colours and line numbers.

### `grep` — find lines that match
```bash
grep apple fruits.txt         # lines containing "apple"
grep -i APPLE fruits.txt      # ignore upper/lower case
grep -v apple fruits.txt      # lines NOT containing apple
grep -n apple fruits.txt      # show line numbers
grep -c apple fruits.txt      # count matching lines
grep -r "TODO" .              # search every file in every subfolder
```
The pattern is a **regular expression** (a mini-language for patterns), e.g. `grep "^a" file` = lines starting with "a".
Tip tool: **`ripgrep` (`rg`)** — much faster, but not installed everywhere.

### `sed` — find and replace in a stream of text
```bash
sed 's/apple/mango/g' fruits.txt        # print with replacements (file unchanged)
sed -i 's/apple/mango/g' fruits.txt     # change the file itself ("in place")
```
| Part | Meaning |
|---|---|
| `s/old/new/` | **s**ubstitute old with new |
| `g` | **g**lobal — every match on the line, not just the first |
| `-i` | edit the file **in place** (careful — no undo) |
| `-E` | use extended regular expressions |

Replacements can reuse the matched text: `sed -E 's/(apple)/[\1]/'` → `[apple]`.

### `find` — search for files by conditions
```bash
find . -name "*.py"                              # all Python files below here
find . -type f -name "*.zip" -mtime +30          # ZIP files older than 30 days
find . -type d -name "data"                      # folders named data
find . -size +100M                               # files bigger than 100 MB
find . -size +100M -exec ls -lh {} \;            # run ls -lh on each match
find . -name "*.py" -exec grep -l "TODO" {} \;   # Python files containing TODO
```
| Option | Meaning |
|---|---|
| `-type f` / `-type d` | files / folders |
| `-name "*.zip"` | name pattern (quote it!) |
| `-mtime +30` | modified more than 30 days ago |
| `-size +100M` | larger than 100 MB |
| `-exec CMD {} \;` | run CMD on each result; `{}` = the file, `\;` ends the command |

Tip tool: **`fd`** — simpler syntax: `fd "\.py$"`.

### `awk` — work with columns
`awk` is a small language for **table-like text**. Each line is split into columns: `$1`, `$2`, … (`$0` = the whole line).

```bash
printf 'name,score,city\nAsha,120,Pune\nRavi,80,Mumbai\nSam,150,Bristol\n' > s.csv

awk -F, '{print $1}' s.csv                          # first column (names)
awk -F, 'NR>1 && $2>100 {print $3, $2, $1}' s.csv   # score > 100, columns reversed
# Pune 120 Asha
# Bristol 150 Sam
```
| Part | Meaning |
|---|---|
| `-F,` | columns are separated by commas (default: spaces) |
| `NR` | line number → `NR>1` skips the header |
| `$2>100` | condition: only lines where column 2 > 100 |
| `{print ...}` | what to do with matching lines |

---

## 7. Combining tools: a real-world pipeline

The lecture shows a long pipeline that reads a server's SSH login log and finds the **top 10 usernames** in disconnect messages. It uses: `ssh` (run on a remote server) → `journalctl` (read system logs) → `grep` (keep the relevant lines) → `sed -E` (cut out just the username) → `sort | uniq -c` (count) → `sort -nk1,1 | tail -n10` (top 10) → `awk '{print $2}'` (keep the name only) → `paste -sd,` (join into one comma-separated line).

The same idea, on your own computer — **your 10 most-used commands**:
```bash
cat ~/.bash_history | awk '{print $1}' | sort | uniq -c | sort -rn | head -n 10
```
Read it left to right: take history → keep the first word → sort → count → rank → top 10.

---

## 8. The shell as a language: streams, pipes and redirection

Every program has 3 channels:
| Stream | Number | Meaning |
|---|---|---|
| **stdin** | 0 | input (keyboard by default) |
| **stdout** | 1 | normal output (screen) |
| **stderr** | 2 | error messages (screen) |

### Pipes `|`
Send one program's **stdout** into the next program's **stdin**.
```bash
cat fruits.txt | sort | uniq
```
> Like a factory line: each worker does one job and passes the item on.

### Redirection
```bash
echo hi > file.txt        # write stdout to file (OVERWRITES it)
echo again >> file.txt    # append to the end
sort < fruits.txt         # read input from a file
ls /nonexistent /tmp > out.txt 2> err.txt   # stdout and stderr to separate files
ls /nonexistent /tmp > all.txt 2>&1         # both into one file
ls /nonexistent 2> /dev/null                # throw errors away
```
- `2>` redirects stream 2 (stderr)
- `2>&1` = "send stderr to wherever stdout is going"
- `/dev/null` = a black hole that deletes anything sent to it

### `tee` — save AND show
```bash
python train.py | tee full_log.txt | grep "loss"
```
`tee` writes everything to `full_log.txt` **and** passes it on, so the screen shows only the loss lines while the file keeps the full log.
> Like a T-shaped pipe junction: water goes two ways.

---

## 9. Variables, quoting and command substitution

### Variables
```bash
name=Sushant              # ⚠️ NO spaces around =
echo $name                # Sushant
echo "Hello, $name"       # Hello, Sushant
```
Built-in variables: `$HOME`, `$PWD`, `$PATH`, `$SHELL`, `$USER`.

Special ones (used in scripts):
| Variable | Meaning |
|---|---|
| `$0` | script's name |
| `$1`, `$2` … | 1st, 2nd … argument |
| `$@` | all arguments |
| `$#` | number of arguments |
| `$?` | **exit code** of the last command |
| `$!` | process ID of the last background job |
| `$$` | process ID of this shell |

### Single vs double quotes
```bash
echo 'cost $5'            # cost $5     ← single quotes: everything literal
echo "home: $HOME"        # home: /home/sushant  ← double quotes: variables expand
echo $'line1\nline2'      # two lines   ← $'...' understands \n, \t
```
**Rule of thumb:** wrap variables in **double quotes** (`"$file"`) so names with spaces don't break.

### Command substitution `$(...)`
Put a command's **output** inside another command.
```bash
echo "Today is $(date +%F)"                   # Today is 2026-12-25
cp notes.txt "notes-$(date +%F).txt"          # dated backup (exercise 11)
```
Prefer `$(...)` over old backticks `` `...` `` — it can be nested and is easier to read.

---

## 10. Exit codes, conditions and loops

### Exit codes
Every command finishes with a number:
- **0 = success**
- **anything else = failure**

```bash
ls /tmp;         echo $?      # 0
ls /nonexistent; echo $?      # 2 (error)
```

### `&&` and `||`
```bash
mkdir demo && echo "created"           # run 2nd only if 1st SUCCEEDS
cd /nope || echo "folder missing"      # run 2nd only if 1st FAILS
[ -d /tmp/mydir ] || mkdir /tmp/mydir  # create only if it doesn't exist (exercise 6)
```

### `if`
`if` doesn't test true/false values — it checks whether a **command succeeded**.
```bash
if grep -q apple fruits.txt; then
    echo "found apple"
else
    echo "no apple"
fi
```

### `test` / `[ ]` / `[[ ]]`
```bash
[ -f data.csv ]           # is it a file that exists?
[ -d data ]               # is it a folder?
[ "$a" = "$b" ]           # are two strings equal?
[ "$n" -gt 5 ]            # number greater than 5? (-lt, -eq, -ge, -le, -ne)
[[ $name == S* ]]         # bash's safer version, supports patterns
```
⚠️ The spaces inside `[ ... ]` are **required**. `[` is actually a command, so it needs spaces like any command.

### Loops
```bash
for f in *.txt; do                      # over a list of files
    echo "Processing $f"
done

for i in 1 2 3; do echo "Epoch $i"; done

count=0
while [ $count -lt 3 ]; do              # repeat while the test succeeds
    echo $count
    count=$((count + 1))                # $(( )) = arithmetic
done
```

---

## 11. Globbing (wildcards for file names)

The shell expands these **before** running the command:
| Pattern | Matches | Example |
|---|---|---|
| `*` | anything (any length) | `ls *.py` |
| `?` | exactly one character | `ls file?.txt` → file1.txt, fileA.txt |
| `{a,b,c}` | each option in turn | `echo file{1,2,3}.txt` → file1.txt file2.txt file3.txt |

```bash
mkdir -p project/{data,src,notebooks}   # make 3 folders in one go
```

---

## 12. Writing scripts

A **script** = commands saved in a file so you can run them again.

```bash
#!/bin/bash
set -euo pipefail

file="$1"
if [ -f "$file" ]; then
    echo "$file exists ($(wc -l < "$file") lines)"
else
    echo "$file not found"
    exit 1
fi
```
Save as `check.sh`, then:
```bash
bash check.sh fruits.txt      # works without permission
./check.sh fruits.txt         # ❌ "Permission denied"
chmod +x check.sh             # give it permission to run as a program
./check.sh fruits.txt         # ✅ works
```

| Part | Meaning |
|---|---|
| `#!/bin/bash` | **Shebang** — first line telling the system which program runs this file. `#!/usr/bin/env python3` makes it a Python script. |
| `chmod +x` | Make the file executable. Without it, the OS refuses to run it directly (exercise 9). |
| `exit 1` | Stop and report failure |

### `set -euo pipefail` — "strict mode" (put it at the top of every script)
| Flag | Meaning | Why |
|---|---|---|
| `-e` | Stop at the **first failing command** | Don't keep going after something breaks |
| `-u` | Error if a variable is **undefined** | Catches typos like `$flie` instead of `$file` |
| `-o pipefail` | A pipeline fails if **any** part fails | Normally only the last command's result counts |
| `set -x` | (debugging) print each command before running it | See exactly what the script does (exercise 10) |

### The lecture's example script (in words)
Hunting a **flaky test** (one that sometimes fails):
1. Start a CPU-heavy program **in the background** with `&`, so the computer is busy (this makes timing bugs show up)
2. Save its process ID from `$!`
3. Create a log file named with the time: `test_$(date +%s).log` (`%s` = seconds since 1970)
4. Run the test again and again in a loop, appending output to the log
5. Stop at the first failure, `kill` the background program, and print the last 20 lines of the log with `tail -n 20`

### Tips
- Check scripts with **`shellcheck`** — it catches common bash mistakes.
- If a script grows beyond about **100 lines**, rewrite it in **Python** — bash has many traps.
- Topics to study more later: arithmetic `$(( ))`, background jobs, advanced redirection, functions.

---

## 13. Conclusion and next lecture

- The shell = **small tools + pipes + a little programming** → huge power.
- Next lecture: **Command-line Environment** — doing more complex tasks and automation with command-line tools.

---

## 🧾 Quick-reference cheat sheet

```bash
# Navigate
pwd · cd DIR · cd .. · cd ~ · cd - · ls -la · TAB
# Help
man CMD · CMD --help · tldr CMD
# Find programs
echo $PATH · which CMD
# View / filter
cat · head -n N · tail -n N · tail -f · sort · sort -rn · uniq -c · wc -l
grep [-i -v -n -c -r] PATTERN FILE
sed 's/old/new/g' FILE · sed -i ...
find . -type f -name "*.ext" [-mtime +N] [-size +100M] [-exec CMD {} \;]
awk -F, '{print $2}' FILE
# Combine
A | B · > · >> · < · 2> · 2>&1 · /dev/null · tee FILE
# Language
var=value · "$var" · '$literal' · $(command) · $? · && · ||
if CMD; then ...; else ...; fi
[ -f F ] · [ -d D ] · [ "$a" = "$b" ] · [[ ... ]]
for x in LIST; do ...; done · while CMD; do ...; done
* · ? · {a,b,c}
# Scripts
#!/bin/bash · set -euo pipefail · chmod +x · $1 $@ $# · set -x · shellcheck
```

---

## 🏋️ The 18 official exercises (try them in WSL)

1. Check you're in a Unix shell: `echo $SHELL`.
2. Run `ls -l` and explain the first 10 characters of each line (file type + read/write/execute permissions for owner, group, others).
3. What is a glob? Try `*`, `?` and `{a,b,c}`.
4. Compare `'...'`, `"..."` and `$'...'`. Print a literal `$`, a `!` and a newline.
5. Send stdout and stderr of `ls /nonexistent /tmp` to two separate files, then to one file.
6. Using `$?`, `&&` and `||`, create `/tmp/mydir` only if it doesn't exist.
7. Explain why `cd` must be built into the shell.
8. Write a script that uses `test -f` to check whether the file given as an argument exists.
9. Run it with and without `chmod +x`. Why does the permission matter?
10. Add `set -x` and watch the trace.
11. Copy a file to a backup with today's date in its name.
12. Change the flaky-test script to take the test command as an argument (`$1` or `$@`).
13. With pipes, find the 5 most common file extensions in your home folder.
14. Use `find` + `xargs` (not `-exec`) to count lines in every `.sh` file. Bonus: handle names with spaces using `-print0` and `xargs -0`.
15. Use `curl -s` to download the course homepage and `grep` to count the lectures.
16. Use `curl` + `jq` to extract names of people with version > 6 from a JSON sample.
17. Use `awk` to print lines where column 2 > 100, swapping columns 1 and 3.
18. Explain the SSH log pipeline, then build one for your most-used commands from your shell history.

<details>
<summary>Hints for a few</summary>

- **2:** `-rwxr-xr--` → first character `-` file / `d` folder / `l` link; then 3 groups of `rwx` for owner, group, everyone else.
- **6:** `[ -d /tmp/mydir ] || mkdir /tmp/mydir`, or `mkdir /tmp/mydir 2>/dev/null; [ $? -eq 0 ] && echo made || echo existed`
- **11:** `cp file.txt "file-$(date +%F).txt"`
- **13:** `find ~ -type f -name "*.*" | sed 's/.*\.//' | sort | uniq -c | sort -rn | head -n 5`
- **14:** `find . -name "*.sh" -print0 | xargs -0 wc -l`
- **17:** `awk '$2 > 100 {print $3, $2, $1}' input.txt`
</details>

---

## ✅ Self-test

1. What's the difference between a shell and a terminal?
2. What does `~` mean, and what does `#` at the end of a prompt mean?
3. Absolute vs relative path — one example of each.
4. What is `$PATH` and what does `which` show?
5. Why must you `sort` before `uniq`?
6. What's the difference between `>` and `>>`? What does `2>&1` do?
7. What does exit code 0 mean? What does `$?` show?
8. `cmd1 && cmd2` vs `cmd1 || cmd2` — when does cmd2 run?
9. What do `-e`, `-u` and `-o pipefail` each do?
10. Why does `./script.sh` fail until you run `chmod +x`?
