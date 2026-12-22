# 📚 Learning Log — Sushant Atram

My public, daily record of the books I read, the code I practise, and the papers I study on the way to becoming an AI research engineer.

**Rule:** every day I read for ~1 hour, write what I learned **in my own words**, and push at least one piece of practice code.

## 🔥 Progress

<!-- STATS:START -->
| Days logged | Current streak | Longest streak | Last entry |
|---|---|---|---|
| 1 | 1 🔥 | 1 | 2026-12-22 |
<!-- STATS:END -->

## 📖 Currently reading

See [books/README.md](books/README.md) for the full list.

| Book | Status | Notes |
|---|---|---|
| _Add your current book_ | Reading | [notes](books/) |

## 🗂️ How this repo is organised

```
logs/YYYY/MM/YYYY-MM-DD.md   one short entry per day
books/<book-name>/notes.md   chapter notes, one file per book
practice/<topic>/            code I wrote while studying (PyTorch, linear algebra, ...)
papers/                      one note per research paper
templates/                   templates for daily logs, book notes, paper notes
day.py                       creates today's log and updates the stats above
```

## ⚙️ Daily workflow (about 10 minutes)

```bash
python day.py          # creates today's log file from the template + updates stats
# ...fill in the log, add practice code...
git add .
git commit -m "Day N: <what you studied>"
git push
```
