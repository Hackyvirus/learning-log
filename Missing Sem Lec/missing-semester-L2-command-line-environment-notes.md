# 🖥️ Missing Semester 2026 — Lecture 2: Command-line Environment

_MIT "The Missing Semester of Your CS Education" · Official notes: missing.csail.mit.edu/2026/command-line-environment/_

> Built from the official lecture notes, rewritten in simple words with my own examples. Shell examples were tested in bash. Run them in **WSL Ubuntu** as you read.

---

## 🗺️ Big picture

The shell is a language for **running programs and joining them together**. For that to work, every command-line program follows the same **5 conventions**:

| # | Convention | One-line meaning |
|---|---|---|
| 1 | **Arguments** | The words you give a program when you start it |
| 2 | **Streams** | Where input comes from and output goes (stdin, stdout, stderr) |
| 3 | **Environment variables** | Settings every program can read (`HOME`, `PATH` …) |
| 4 | **Return codes** | The number a program gives back: 0 = success |
| 5 | **Signals** | Messages sent to a running program (stop, pause, quit) |

Then: **SSH** (remote machines), **tmux** (many terminals in one), **customising your shell** (dotfiles, aliases), **AI in the shell**, and **terminal emulators**.

> Analogy: programs are workers in an office. Arguments = the instructions on their desk. Streams = in-tray and out-tray. Environment variables = the office rules on the wall. Return codes = "done ✅ / failed ❌" sticky note. Signals = the manager tapping them on the shoulder.

---

## 1. Arguments

When you type `ls -l folder/`, the shell runs the program `/bin/ls` and hands it a list of **plain text strings**: `['-l', 'folder/']`. The program decides what they mean.

### Inside a script
| Variable | Meaning |
|---|---|
| `$0` | the script's own name |
| `$1` … `$9` | 1st … 9th argument |
| `$@` | all arguments |
| `$#` | how many arguments |

### Flags (options)
| Style | Example | Notes |
|---|---|---|
| **Short** | `-l`, `-a` | One dash, usually one letter. Can be grouped: `-la` = `-l -a` |
| **Long** | `--all`, `--help` | Two dashes, a full word. Easier to read in scripts |

- `-a` and `--all` often mean the same thing
- Flag order usually doesn't matter
- Almost every program has `--help`, `--version`, and often `--verbose` (print more detail)
- In Python, the `argparse` library reads flags for you, so your own scripts can behave like real tools

Many commands accept several arguments of the same kind:
```bash
mkdir src docs tests        # 3 folders at once
```

### The special `--`
`--` means "**no more flags after this**". Useful when a file name starts with a dash:
```bash
touch -myfile        # ❌ treated as flags
touch -- -myfile     # ✅ creates a file called "-myfile"
```

### Globbing (wildcards) — the shell expands them before the program runs
| Pattern | Matches | Example |
|---|---|---|
| `*` | zero or more characters | `rm *.py` |
| `?` | exactly one character | `ls img?.png` |
| `{a,b,c}` | each option | `touch image.{png,jpg}` → image.png image.jpg |
| combined | | `mv *{.py,.sh} scripts/` → all .py and .sh files |
| `**` (zsh) | any folder depth | `rm **/*.py` (all .py files in every subfolder) |

> `rm *.py` replaces a whole loop like "for each file in `ls | grep .py` → delete it".

---

## 2. Streams

Every program has 3 channels:
| Stream | Number | Default |
|---|---|---|
| **stdin** | 0 | keyboard |
| **stdout** | 1 | screen |
| **stderr** | 2 | screen |

### Pipelines run at the same time
In `cat file | grep x | uniq -c`, **all three programs start together**. The shell connects each one's stdout to the next one's stdin, and data flows through like water in pipes. (The lecture shows this using `sleep` commands and `ps` to list running processes.)

⚠️ A pipe passes **only stdout**. Errors (stderr) still appear on the screen — that's on purpose, so you see problems.

Many programs accept **`-`** as a file name meaning "read from stdin".

### Redirection summary
| Symbol | Meaning |
|---|---|
| `>` | send stdout to a file (overwrite) |
| `>>` | append stdout to a file |
| `2>` | send stderr to a file |
| `&>` | send **both** stdout and stderr to a file |
| `2>&1` | merge stderr into stdout |
| `<` | read stdin from a file |
| `> /dev/null` | throw output away |

```bash
python train.py &> run.log          # everything into one log
python train.py 2> errors.log       # only errors
```

### `fzf` — fuzzy finder ⭐
Give it any list of lines; it shows an **interactive search box** where you type a few letters and pick a line.
```bash
ls | fzf                            # pick a file
cat ~/.bash_history | fzf           # pick an old command
```
> Like the search bar in your phone's contacts: type "snh" and "Snehal" appears.

---

## 3. Environment variables

### Basics
```bash
foo=bar                 # ⚠️ NO spaces around =
echo $foo               # bar
echo '$foo'             # $foo     ← single quotes: literal
echo "$foo"             # bar      ← double quotes: expand
```
- **All shell variables are text strings** (even numbers)

### Getting output into variables
| Syntax | Name | What it does | Example |
|---|---|---|---|
| `$(cmd)` | Command substitution | Replaced by the command's **output text** | `today=$(date +%F)` |
| `<(cmd)` | Process substitution | Makes the output look like a **file** | `diff <(ls src) <(ls docs)` |

Process substitution example — compare two folders without temporary files:
```bash
diff <(ls src) <(ls docs)
```

### Local variable vs environment variable
A normal variable stays **inside your current shell**. Programs you start (child processes) **can't see it** unless you `export` it.

```bash
foo=bar
bash -c 'echo "[$foo]"'      # []      ← child can't see it
export foo
bash -c 'echo "[$foo]"'      # [bar]   ← now it can
```

| Command | Effect |
|---|---|
| `VAR=value command` | Set VAR **only for that one command** |
| `export VAR=value` | Set VAR for **all programs started from now on** |
| `unset VAR` | Delete it |
| `printenv` | List all environment variables |

```bash
CUDA_VISIBLE_DEVICES=0 python train.py   # use GPU 0 for this run only
```

> Analogy: a normal variable is a note in your own pocket. `export` pins it on the notice board so everyone you hire can read it.

**Convention:** environment variables are in **ALL_CAPS**. Common ones: `HOME` (home folder), `PATH` (where to find programs), `TZ` (time zone).

---

## 4. Return codes (exit codes)

- **0 = success**, anything else = failure
- `$?` = exit code of the last command
- `exit 3` in a script ends it with code 3

```bash
true;  echo $?     # 0   (true is a program that always succeeds)
false; echo $?     # 1   (false always fails)
```

| Operator | Runs the 2nd command when… | Example |
|---|---|---|
| `&&` | 1st **succeeded** | `make && ./app` |
| `\|\|` | 1st **failed** | `cd data \|\| mkdir data` |

Both **short-circuit**: they skip the second command when it isn't needed.
`if` and `while` also decide based on exit codes, not on true/false values.

---

## 5. Signals — messages to running programs

| Keys / command | Signal | Meaning | Can the program ignore it? |
|---|---|---|---|
| **Ctrl-C** | SIGINT | "Please stop" (interrupt) | Yes |
| **Ctrl-\\** | SIGQUIT | "Quit now" (stronger) | Yes, but rarely does |
| `kill -TERM PID` | SIGTERM | "Please finish up and exit" — the polite way | Yes |
| **Ctrl-Z** | SIGTSTP | "Pause" (stop in the terminal) | Yes |
| `kill -KILL PID` / `kill -9` | SIGKILL | "Die immediately" | **No** — but can leave child processes orphaned |
| (terminal closes) | SIGHUP | "Your terminal hung up" | Yes |

- The lecture shows a Python program that **catches Ctrl-C and ignores it** → you then use **Ctrl-\\** to kill it.
- `kill -l` lists all signals; `man signal` explains them.

> Analogy: SIGINT = "please stop", SIGTERM = "please pack up and leave", SIGKILL = security guards carrying you out.

### Job control (managing programs in one terminal)
| Command | Meaning |
|---|---|
| `command &` | Start it **in the background** (you get your prompt back) |
| **Ctrl-Z** | Pause the current program |
| `jobs` | List background/paused jobs |
| `bg` | Resume a paused job **in the background** |
| `fg` | Bring a job back to the **foreground** |
| `%1`, `%2` | Refer to job number 1, 2 (`kill %1`, `fg %2`) |
| `$!` | Process ID of the last background job |

Example session:
```bash
sleep 1000          # oops, blocks the terminal
# press Ctrl-Z      → [1]+ Stopped  sleep 1000
bg                  # keeps running in the background
jobs                # [1]+ Running  sleep 1000 &
kill %1             # stop it
```

### Keeping jobs alive after closing the terminal
When the terminal closes, background jobs get **SIGHUP** and die. To protect them:
```bash
nohup python train.py &     # start immune to SIGHUP (output goes to nohup.out)
disown %1                   # detach an already-running job from this terminal
```
(Even better for long jobs: **tmux**, section 7.)

### `trap` — clean up when a script ends or is interrupted
```bash
#!/bin/bash
trap 'echo "cleaning up"; rm -f /tmp/mytemp' EXIT
echo working
# … even if you press Ctrl-C, the trap runs
```
You can trap `EXIT`, `SIGINT`, `SIGTERM`.

---

## 6. Remote machines: SSH

**SSH = Secure Shell** — log into another computer's shell over the network (cloud servers, GPU machines, university lab computers).

```bash
ssh alice@server.example.com
```

### Running a remote command without logging in
```bash
ssh alice@server ls | wc -l        # ls runs remotely, wc runs on YOUR computer
ssh alice@server 'ls | wc -l'      # both run on the server
```
The quotes decide **where** each part runs.

### Mosh
An SSH alternative that **survives** Wi-Fi drops, laptop sleep and switching networks — great on trains or bad connections.

### Key-based login (no more passwords)
| File | What it is | Share it? |
|---|---|---|
| `~/.ssh/id_ed25519` | **Private key** — works like a password | ❌ **Never** |
| `~/.ssh/id_ed25519.pub` | **Public key** — like a lock you can give out | ✅ Yes |
| `~/.ssh/authorized_keys` (on the server) | List of public keys allowed to log in | — |

> Analogy: you give the server a padlock (public key). Only your key (private key) opens it.

```bash
ssh-keygen -a 100 -t ed25519 -f ~/.ssh/id_ed25519   # create a key pair (set a passphrase!)
ssh-keygen -y -f ~/.ssh/id_ed25519                   # check your passphrase / show public key
ssh-copy-id alice@server                              # install your public key on the server
cat ~/.ssh/id_ed25519.pub | ssh alice@server 'cat >> ~/.ssh/authorized_keys'   # manual way
```

### Copying files
| Tool | Use |
|---|---|
| `scp file alice@server:path/` | Simple copy over SSH |
| `rsync -av folder/ alice@server:path/` | Smarter: skips files that are already identical, keeps permissions and links, `--partial` resumes broken transfers |

### `~/.ssh/config` — shortcuts for servers
```
Host gpu
    User sushant
    HostName 192.168.1.50
    Port 2222
    IdentityFile ~/.ssh/id_ed25519

Host *.mit.edu
    User myuser
```
Now just type `ssh gpu`. `scp`, `rsync` and `mosh` also read this file.

---

## 7. Terminal multiplexer: tmux ⭐

tmux turns **one terminal into many**, and keeps them running **even if you disconnect**. Essential on remote servers: start training, detach, close your laptop, reattach later — still running.

**Structure:**
```
Session  (a whole workspace — e.g. "thesis")
 └── Windows  (like browser tabs)
      └── Panes  (split screens inside a window)
```

### Starting
| Command | Meaning |
|---|---|
| `tmux` | New session |
| `tmux new -s ml` | New session named "ml" |
| `tmux ls` | List sessions |
| `tmux a` | Attach to the last session |
| `tmux a -t ml` | Attach to session "ml" |

### Keys — press **Ctrl-b**, let go, then the key
| Key | Action |
|---|---|
| **Sessions** | |
| `d` | **Detach** (session keeps running) |
| **Windows (tabs)** | |
| `c` | Create a new window |
| `0`–`9` | Go to window N |
| `p` / `n` | Previous / next window |
| `,` | Rename the window |
| `w` | List all windows |
| `Ctrl-d` (no prefix) | Close a window by exiting its shell |
| **Panes (splits)** | |
| `"` | Split top/bottom |
| `%` | Split left/right |
| Arrow keys | Move between panes |
| `z` | Zoom a pane to full screen (press again to undo) |
| `[` | Scroll mode — Space to start selecting, Enter to copy |
| Space | Cycle through layouts |

Typical ML workflow:
```bash
ssh gpu
tmux new -s train
python train.py         # running…
# Ctrl-b d              → detach, close laptop, go home
ssh gpu
tmux a -t train         # training is still going ✅
```

---

## 8. Customising your shell

### Dotfiles
Config files are **hidden** files in your home folder whose names start with a dot (`ls -a` shows them):
| File | Configures |
|---|---|
| `~/.bashrc` / `~/.bash_profile` | bash |
| `~/.zshrc` | zsh |
| `~/.gitconfig` | Git |
| `~/.vimrc` | Vim |
| `~/.ssh/config` | SSH |
| `~/.tmux.conf` | tmux |

(The order in which the shell reads its startup files is complicated — the lecture links a guide.)

### Adding a folder to PATH
```bash
export PATH="$PATH:$HOME/bin"     # put this in ~/.bashrc so it lasts
```

### Package managers
| System | Command |
|---|---|
| Ubuntu / Debian (**your WSL**) | `sudo apt install ripgrep` |
| macOS | `brew install ripgrep` |
| Fedora | `dnf install …` |
| Arch | `pacman -S …` |

**Recommended tools:** `ripgrep` (`rg`, fast grep) · `fd` (easy find) · `tldr` (example-based help: `tldr fd`) · command-not-found.com (which package gives a missing command).

⚠️ **Safety:** `curl https://… | bash` runs code from the internet **without you seeing it**. Download it, read it, then run it.

### Aliases — short names for long commands
```bash
alias ll="ls -lh"         # ⚠️ no spaces around =
alias gs="git status"
alias gc="git commit"
alias sl=ls               # fix a common typo
alias mv="mv -i"          # ask before overwriting
alias mkdir="mkdir -p"    # create parent folders automatically
alias df="df -h"          # human-readable disk sizes
alias lla="ll -a"         # aliases can build on other aliases
```
| Command | Effect |
|---|---|
| `\ls` | Run the real `ls`, ignoring the alias |
| `unalias ll` | Remove an alias |
| `alias ll` | Show what `ll` means |

- Put aliases in `~/.bashrc` so they load every time
- Aliases **can't take arguments in the middle** → use a **function** instead:
```bash
mkcd() { mkdir -p "$1" && cd "$1"; }    # make a folder and enter it
```

### History search
- **Ctrl-R** → type part of an old command → it appears. Press Ctrl-R again for older matches.
- With **fzf** installed, Ctrl-R becomes a fuzzy, searchable list.

### Managing dotfiles like a pro
1. Keep all dotfiles in **one folder** (e.g. `~/dotfiles`) under **Git**
2. Write an install script that creates **symlinks** (`ln -s ~/dotfiles/bashrc ~/.bashrc`)
3. Push to GitHub

Benefits: set up a new computer in minutes, same setup everywhere, history of every change. Learn settings from docs and other people's dotfiles — but **don't copy blindly**; understand each line.

### Frameworks and plugins (zsh)
- Frameworks: **oh-my-zsh**, **prezto**
- Plugins: `zsh-syntax-highlighting` (colours commands as you type), `zsh-autosuggestions` (suggests from history), `zsh-completions`, `zsh-history-substring-search`, `powerlevel10k` (fancy prompt)
- **fish** shell has many of these built in
- ⚠️ Too many plugins = slow startup → install only what you use

---

## 9. AI in the shell

- **Generate commands from English:**
```bash
llm cmd "find all python files larger than 1MB modified this week"
```
- **Use an LLM inside a pipeline** — e.g., pass messy log lines through `llm` with an instruction to pull out usernames. Store the instruction in a variable and **quote it** (`"$prompt"`) because it contains spaces.
- **AI coding shells** like **Claude Code** turn plain English into shell commands and file edits.

---

## 10. Terminal emulators

The **terminal emulator** = the app window that hosts your shell. You can customise font, colours, key shortcuts, tabs/panes, scrollback length and speed.
Fast, GPU-accelerated examples: **Alacritty**, **Ghostty**. (On Windows: Windows Terminal works well with WSL.)

---

## 🧾 Quick-reference cheat sheet

```bash
# Arguments
$0 $1 $@ $#   ·   -a  --all   ·   --   ·   * ? {a,b} **
# Streams
|  >  >>  2>  &>  2>&1  <  /dev/null  ·  ls | fzf
# Variables
foo=bar · "$foo" · '$foo' · $(cmd) · <(cmd) · VAR=x cmd · export VAR=x · unset VAR · printenv
# Return codes
$? · exit N · true · false · && · ||
# Signals & jobs
Ctrl-C (INT) · Ctrl-\ (QUIT) · Ctrl-Z (pause) · kill -TERM PID · kill -9 PID · kill -l
cmd & · jobs · fg · bg · %1 · $! · nohup cmd & · disown · trap '...' EXIT
# SSH
ssh user@host · ssh host 'cmd' · ssh-keygen -t ed25519 · ssh-copy-id host
scp f host:path · rsync -av dir/ host:path · ~/.ssh/config
# tmux  (Ctrl-b then…)
tmux new -s NAME · tmux ls · tmux a -t NAME
d detach · c new window · n/p next/prev · , rename · w list
" split ↕ · % split ↔ · arrows move · z zoom · [ scroll
# Customise
~/.bashrc · export PATH="$PATH:dir" · alias x="..." · \cmd · unalias · Ctrl-R
sudo apt install ripgrep fd-find tldr fzf tmux
```

---

## 🏋️ Official exercises

**Arguments and globs**
1. What does `--` do? Try `touch -- -myfile`, then remove it.
2. Write an `ls` command that shows hidden files, human-readable sizes, newest first, and colour.
3. Use process substitution to `diff` the output of `printenv` and `export`.

**Environment variables**
4. Write two functions in `marco.sh`: `marco` saves the current folder, `polo` takes you back to it from anywhere. Load them with `source marco.sh`.

**Return codes**
5. Write a script that reruns a flaky command until it fails, saves its output and errors, and (bonus) reports how many runs it took.

**Signals and job control**
6. Start `sleep 10000`, pause it with Ctrl-Z, continue it with `bg`, then find it with `pgrep` and kill it with `pkill -lf`.
7. Make a command wait for `sleep 60 &` to finish: first with `wait`, then write your own `pidwait` function using `kill -0` and `sleep`.

**Files (advanced)**
8. Find the most recently modified file in a folder tree; list all files by recency.

**tmux**
9. Follow a tmux tutorial and customise `~/.tmux.conf`.

**Aliases and dotfiles**
10. Make `dc` an alias for `cd`.
11. Find your top 10 commands from history and create short aliases for them.
12. Create a dotfiles folder under Git, configure at least one program (e.g. your prompt `$PS1`), write an install script using `ln -s`, test it on a fresh VM, move all your configs in, and publish it on GitHub.

**SSH (with a Linux VM)**
13. Check for or create SSH keys.
14. Add a `vm` entry to `~/.ssh/config` with `LocalForward`.
15. Run `ssh-copy-id vm`.
16. Start a Python web server on the VM and open it through the forwarded port.
17. Turn off password and root login in `sshd_config`, restart sshd, reconnect.
18. (Challenge) Try Mosh while disconnecting the VM's network.
19. (Challenge) Learn what `ssh -N` and `-f` do; set up a background port forward.

<details>
<summary>Hints for a few</summary>

- **2:** `ls -laht --color=auto` (`-a` hidden, `-h` human sizes, `-t` by time, `-l` long list)
- **3:** `diff <(printenv | sort) <(export | sort)`
- **4:**
  ```bash
  marco() { export MARCO="$(pwd)"; }
  polo()  { cd "$MARCO"; }
  ```
- **5:**
  ```bash
  count=0
  while ./flaky.sh &>> out.log; do count=$((count+1)); done
  echo "Failed after $count successful runs"; tail out.log
  ```
- **7:** `sleep 60 & wait $!; echo done` · `pidwait() { while kill -0 "$1" 2>/dev/null; do sleep 1; done; }`
- **8:** `find . -type f -printf '%T@ %p\n' | sort -n | tail -1`
- **10:** `alias dc=cd`
</details>

---

## ✅ Self-test

1. What are the 5 conventions every command-line program follows?
2. What's the difference between `-la` and `--all`? What does `--` do?
3. Why do errors still show on screen when you pipe output?
4. `$(cmd)` vs `<(cmd)` — what's the difference?
5. Why can't a child program see `foo=bar` until you `export` it?
6. Ctrl-C vs Ctrl-Z vs `kill -9` — what does each do?
7. How do you keep a training job running after closing your laptop? (Name 2 ways.)
8. Which SSH key must you never share?
9. `ssh host ls | wc -l` vs `ssh host 'ls | wc -l'` — where does `wc` run?
10. In tmux, how do you split the screen left/right, and how do you detach?
