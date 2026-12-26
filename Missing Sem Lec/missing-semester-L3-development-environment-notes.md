# 🛠️ Missing Semester 2026 — Lecture 3: Development Environment and Tools

_MIT "The Missing Semester of Your CS Education" · Official notes: missing.csail.mit.edu/2026/development-environment/_

> Built from the official lecture notes, rewritten in simple words with my own examples. Practise the Vim parts by typing — reading alone won't make it stick.

---

## 🗺️ Big picture

A **development environment** = the set of tools you use to write code. At its core is **text editing**, plus helpers:

| Helper | What it does | Analogy |
|---|---|---|
| Syntax highlighting | Colours code by meaning | Highlighter pens in your notes |
| Autocomplete | Suggests the rest of what you're typing | Phone keyboard predictions |
| Formatting | Tidies spacing and layout automatically | Auto-format in Word |
| Type checking | Warns when you use the wrong kind of value | A teacher spotting "you added a word to a number" |
| Linting | Warns about likely bugs and bad style | Spell-check for code |

This lecture covers 4 things:
1. **Text editing with Vim**
2. **Code intelligence** (language servers)
3. **AI-powered coding** (autocomplete, inline chat)
4. **Extensions** and other IDE features

---

## 1. Two ways to set up your environment

| | **IDE** (e.g. VS Code) | **Terminal workflow** |
|---|---|---|
| What it is | One app with everything built in | Separate tools combined: **tmux** + **Vim** + **zsh** + command-line tools (e.g. **Ruff** = Python linter/formatter, **Mypy** = Python type checker) |
| Strengths | Easier to learn, better built-in AI features | Lightweight; works on servers with **no screen** or where you can't install apps |
| Weakness | Heavier; needs a GUI | Steeper learning curve |

**Lecture's advice:** learn the basics of both, **master one**. If you have no preference, **start with VS Code**.

> For you: VS Code day-to-day + enough Vim to edit files on a remote GPU server over SSH.

---

## 2. Vim — editing at the speed of thought

### Why Vim?
Programmers spend most of their time **jumping around and changing** existing code, not typing new text from top to bottom. Vim is built for exactly that.

**Philosophy:**
- Your keystrokes form a **language** (verbs + nouns) that you can combine
- No mouse, no arrow keys → hands stay on the keyboard → faster

You can use Vim keys **everywhere**: VS Code (**VSCodeVim** extension), zsh (built-in vi mode), and Claude Code (Vim editor mode).

### 2.1 Modes — the most important idea

In Vim, the **same key does different things depending on the mode**.

| Mode | Purpose | How to enter (from Normal) |
|---|---|---|
| **Normal** | Move around and edit — **you spend most time here** (default) | `ESC` from anywhere |
| **Insert** | Type text like a normal editor | `i` |
| **Replace** | Type over existing text | `R` |
| **Visual** | Select characters | `v` |
| **Visual Line** | Select whole lines | `V` |
| **Visual Block** | Select a rectangle | `Ctrl-v` |
| **Command-line** | Run `:` commands (save, quit, search…) | `:` |

Example — the key `x`:
- Insert mode → types the letter "x"
- Normal mode → **deletes** the character under the cursor
- Visual mode → **deletes** the selection

> Analogy: a car's gear stick. The same pedal does different things in Drive vs Reverse. `ESC` = put it back in neutral (Normal).

💡 **Tip:** remap **Caps Lock → Escape** (you'll press ESC constantly).

### 2.2 Survival kit (day 1)
| Keys | Action |
|---|---|
| `vim file.py` | Open a file |
| `i` | Start typing |
| `ESC` | Stop typing (back to Normal) |
| `:w` | Save (**w**rite) |
| `:q` | Quit |
| `:wq` | Save and quit |
| `:q!` | Quit **without saving** |
| `u` | Undo |
| `Ctrl-r` | Redo |

That's enough to edit a config file on a server. Everything below makes you fast.

### 2.3 Movement = the "nouns" (where to go)

| Keys | Moves to |
|---|---|
| `h` `j` `k` `l` | left · down · up · right |
| `w` | start of the **next word** |
| `b` | **back** to start of word |
| `e` | **end** of word |
| `0` | very start of line |
| `^` | first non-space character of line |
| `$` | end of line |
| `H` / `M` / `L` | **H**igh (top) / **M**iddle / **L**ow (bottom) of screen |
| `Ctrl-u` / `Ctrl-d` | scroll **u**p / **d**own half a screen |
| `gg` / `G` | start / end of file |
| `:42` Enter or `42G` | go to line 42 |
| `%` | jump to the matching bracket `( ) [ ] { }` |
| `f{c}` / `F{c}` | **f**ind character c forward / backward on the line |
| `t{c}` / `T{c}` | move **t**ill (just before) character c |
| `;` / `,` | repeat the last f/t forward / backward |
| `/text` Enter | search forward; `n` next match, `N` previous |

💡 Memory trick for `hjkl`: `j` looks like a down-arrow hook ↓.

### 2.4 Editing = the "verbs" (what to do)

| Keys | Action |
|---|---|
| `i` / `a` | insert **before** / **a**fter cursor |
| `I` / `A` | insert at start / end of line |
| `o` / `O` | **o**pen a new line below / above and start typing |
| `d{motion}` | **d**elete — e.g. `dw` (word), `d$` (to end of line), `d0` (to start) |
| `dd` | delete the whole line |
| `c{motion}` | **c**hange = delete then type — e.g. `cw` (change word) |
| `cc` | change the whole line |
| `x` | delete one character (same as `dl`) |
| `s` | substitute one character (same as `cl`) |
| `y{motion}` / `yy` | **y**ank (copy) / copy whole line |
| `p` / `P` | **p**aste after / before |
| `u` / `Ctrl-r` | undo / redo |
| `~` | flip upper/lower case |
| `J` | **J**oin the next line onto this one |
| `.` | repeat the last change |
| In Visual mode: `d` / `c` / `y` | delete / change / copy the selection |

### 2.5 The Vim "grammar" ⭐

$$\text{[count]} + \text{verb} + \text{[modifier]} + \text{noun}$$

| Command | Read it as |
|---|---|
| `dw` | **d**elete a **w**ord |
| `d$` | delete to end of line |
| `cw` | change word |
| `3w` | move 3 words forward |
| `5j` | move 5 lines down |
| `7dw` | delete 7 words |
| `y$` | copy to end of line |

**Counts** = put a number in front to repeat.

**Modifiers** `i` (**inside**) and `a` (**around**) — choose a block of text:
| Command | Effect | Example (cursor anywhere inside) |
|---|---|---|
| `ci(` | change everything **inside** the brackets | `print(old)` → `print(|)` ready to type |
| `ci"` | change inside double quotes | `"helo"` → `"|"` |
| `di[` | delete inside square brackets | `[1, 2, 3]` → `[]` |
| `da'` | delete a single-quoted string **including** the quotes | `x = 'hi'` → `x = ` |
| `ciw` | change the word under the cursor (cursor can be mid-word) | |
| `dap` | delete a paragraph (block of lines) | |

> Analogy: Vim is like giving instructions in a sentence — "delete three words", "change inside quotes" — instead of dragging a mouse.

### 2.6 Worked example (my own, same idea as the lecture's FizzBuzz fix)

Start file `hello.py`:
```python
def greet(name):
    print("Helo, " + name)

names = ["asha", "ravi"]
for n in names:
    greet(n)
```

| Goal | Keystrokes | Why |
|---|---|---|
| Fix typo "Helo" | `/Helo` Enter → `cw` → type `Hello` → `ESC` | search jumps there; change word |
| Capitalise names | `:2` Enter → `$` → `i` → type `.title()` → `ESC` | go to line 2; end of line is the final `)`; insert before it |
| Add a third name | `/ravi` Enter → `f]` → `i` → type `, "sam"` → `ESC` | find the `]`, insert before it |
| Add a main guard | `G` → `o` → type `if __name__ == "__main__": pass` → `ESC` | go to end, open a line below |
| Change the greeting text | cursor inside `"Hello, "` → `ci"` → type `Hi, ` → `ESC` | change inside quotes |
| Save and quit | `:wq` Enter | |

Result:
```python
def greet(name):
    print("Hi, " + name.title())

names = ["asha", "ravi", "sam"]
for n in names:
    greet(n)
if __name__ == "__main__": pass
```

(The lecture does the same with a buggy FizzBuzz program: adds the missing call to `main()` at the bottom with `G` + `o`, fixes a `range` that started at 0 using `/range` and small inserts, and fixes a wrong `"fizz"` using `:6` + `ci"`.)

### 2.7 How to learn Vim
1. Learn the basics above
2. **Turn on Vim mode everywhere** (VS Code, your shell)
3. Avoid the mouse and arrow keys — you can even **unbind the arrow keys** to force the habit
4. When something feels slow, look up a faster way

**Resources:** run `vimtutor` in your terminal (30-minute built-in lesson ⭐) · Vim Adventures (a game) · Vim Tips Wiki · Vim Advent Calendar · **VimGolf** (do edits in the fewest keystrokes) · Vi/Vim Stack Exchange · Vimcasts · book *Practical Vim* · last year's Missing Semester Vim lecture

---

## 3. Code intelligence and language servers

Your editor doesn't understand Python by itself. A **language server** is a separate helper program that understands one language. The editor talks to it using the **Language Server Protocol (LSP)** — a common "language" so any editor can use any server.

> Analogy: the editor is a hotel reception; language servers are translators on call. LSP is the phone system that connects them.

| Language | Server |
|---|---|
| Python | **Pylance** (VS Code) |
| Go | gopls |

### What you get
| Feature | Meaning |
|---|---|
| **Code completion** | Suggests function names, arguments, attributes |
| **Hover docs** | Hover over a function → see its documentation |
| **Jump to definition** | Ctrl/Cmd-click → open where the function is defined (even inside libraries like NumPy) |
| **Find references** | Every place a function is used |
| **Import help** | Organise imports, remove unused ones, flag missing ones |
| **Code quality** | Formatting, type checking and linting **as you type** (more in a later lecture) |

### Configuring
- Some languages work as soon as you install the extension
- Others need the editor **pointed at your environment** — e.g. select your Python interpreter / virtual environment so it can see the packages you installed (otherwise you get false "module not found" warnings)
- You can tweak settings, e.g. turn **off strict type checking** in projects without type hints
- Environments are covered in the packaging lecture

**VS Code:** `Ctrl-Shift-P` → "Python: Select Interpreter".

---

## 4. AI-powered development

Background: **GitHub Copilot** (2021, built on OpenAI Codex) made AI coding mainstream.

Three forms:
| Form | How it works | Best for |
|---|---|---|
| **Autocomplete** | Greyed-out suggestion appears at your cursor as you type; press Tab to accept | Filling in function bodies, boilerplate |
| **Inline chat** | Select code → describe a change → AI edits it | Refactoring a block |
| **Coding agents** | AI plans and makes multi-file changes itself | (covered in a later lecture) |

### Autocomplete tips
- Steer it with **comments**, **clear function names** and **docstrings**:
```python
def download_lecture_notes(url):
    """Download the page and extract all Markdown links."""
    # ← AI fills in the body (e.g. using requests + a regex)
```
- ⚠️ **Limitation:** it only writes **at the cursor**, so it may put things in the wrong place — e.g. an `import` **inside** a function instead of at the top of the file. Always read what it writes.

### Inline chat example
Select a function that uses `requests` → ask "use the standard library `urllib` instead" → it rewrites that block.

### Recommended tools
- **VS Code + GitHub Copilot** (free for students via the GitHub Student Pack ✅), or **Cursor**
- The field changes fast; most top tools have similar features

---

## 5. Extensions and other IDE features

| Feature | What it is | When useful |
|---|---|---|
| **Extensions** | Add-ons that add features (browse the VS Code Marketplace; Vim Awesome for Vim plugins) | Language support, themes, Git tools, Jupyter |
| **Dev containers** | Run your tools inside a container (like Docker) | Same setup on every machine; keep projects isolated |
| **Remote development** | Edit and run code on another computer over SSH | Coding on a cloud **GPU server** as if it were local |
| **Collaborative editing** | Several people edit at once, like Google Docs (e.g. VS Code **Live Share**) | Pair programming |

> For your MSc/ML work, **Remote-SSH** + **Jupyter** + **Python/Pylance** + **VSCodeVim** is a strong VS Code setup.

---

## 🧾 Vim cheat sheet

```
MODES     i insert · R replace · v visual · V line · Ctrl-v block · : command · ESC normal
FILE      :w save · :q quit · :wq save+quit · :q! quit without saving
MOVE      h j k l · w b e · 0 ^ $ · gg G · :N / NG · H M L · Ctrl-u Ctrl-d · %
FIND      f{c} t{c} F{c} T{c} · ; , · /text n N
EDIT      i a I A · o O · x s · ~ · J · . (repeat)
VERBS     d delete · c change · y yank(copy) · p P paste
LINES     dd cc yy
GRAMMAR   [count] verb [i/a] noun   →  3w · 7dw · d$ · cw · ci( · ci" · da' · ciw · dap
UNDO      u undo · Ctrl-r redo
```

## 🧾 VS Code quick setup checklist
- [ ] Install VS Code (+ WSL extension on Windows)
- [ ] Extensions: Python + Pylance, Jupyter, VSCodeVim, Remote-SSH, GitHub Copilot
- [ ] `Ctrl-Shift-P` → Python: Select Interpreter → choose your venv
- [ ] Try **F12** (go to definition) on a NumPy function; **Shift-F12** (find references)
- [ ] Turn on format-on-save (e.g. Ruff)

---

## 🏋️ Official exercises

1. Turn on **Vim mode in every tool** that supports it and use it for a **month**. Whenever something feels slow, search for a faster way.
2. Complete a **VimGolf** challenge.
3. Set up an IDE extension + language server for a **real project**. Check that features like **jump-to-definition** work, including into library code. (No project? Use an open-source one such as `spf13/cobra`.)
4. Browse IDE extensions and install one that looks useful.

**Extra practice (mine):**
- Run `vimtutor` today (30 min)
- Redo the worked example in section 2.6 from memory
- Edit one of your learning-log files using only Vim keys

---

## ✅ Self-test

1. IDE vs terminal workflow — one strength of each.
2. Name the Vim modes and how to enter each from Normal mode.
3. What does `x` do in Insert, Normal and Visual mode?
4. How do you save and quit? Quit without saving?
5. What do `w`, `b`, `e`, `0`, `$`, `gg`, `G` do?
6. Read these as sentences: `3dw`, `ci"`, `da'`, `yy`, `5j`.
7. What's the difference between `i` and `a` as modifiers (`ci(` vs `ca(`)?
8. What is a language server, and what is LSP for?
9. Name 4 features a language server gives you.
10. Why might AI autocomplete put an import in the wrong place?
