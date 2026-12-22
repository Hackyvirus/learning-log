# 📘 Day 1 Cheat Sheet — Hands-On ML, Chapter 1

_22 Dec 2026 · The Machine Learning Landscape_

---

## 1. Big ideas of Chapter 1

| Idea | In simple words | Example |
|---|---|---|
| **Machine learning** | Show the computer examples; it finds the pattern itself (no hand-written rules) | Countries + happiness → model learns "more GDP, a bit happier" |
| **Supervised** | Examples come **with answers** (labels) | GDP → happiness score |
| **Unsupervised** | **No answers**; computer finds groups by itself | Sort players into batsmen/bowlers from stats |
| **Reinforcement** | Learn by trial, reward and penalty | Robot learning to walk |
| **Batch learning** | Learn from all data at once, then stop | Train once, deploy |
| **Online learning** | Keep learning bit by bit as new data arrives | Stock price model updating daily |
| **Instance-based** | Memorise examples, compare new ones to them | **k-NN** |
| **Model-based** | Learn a formula, then forget the examples | **Linear regression** |

**Two main supervised tasks:** regression (predict a number) and classification (predict a category).

---

## 2. The scikit-learn recipe (works for EVERY model)

```python
model = SomeModel()        # 1. choose
model.fit(X, y)            # 2. train (learn from examples)
model.predict(X_new)       # 3. predict for new data
```

- `X` = input (features), **must be 2-D**: rows = examples, columns = features
- `y` = output (target)
- Swap models by changing one line

```python
from sklearn.linear_model import LinearRegression
from sklearn.neighbors import KNeighborsRegressor

model = LinearRegression()                  # straight line
model = KNeighborsRegressor(n_neighbors=3)  # average of 3 closest examples
```

---

## 3. Linear regression

**Formula:** `happiness = θ0 + θ1 × GDP`

| Symbol | Meaning | sklearn name (after `fit`) |
|---|---|---|
| θ0 | Starting height of the line (intercept) | `model.intercept_` |
| θ1 | Slope: change per extra dollar | `model.coef_` |

- Trailing `_` = "learned during training"
- Parameters (θ0, θ1) = learned by the model
- **Hyperparameters** (like k, alpha) = chosen by **you** before training
- Cyprus check: 3.75 + 0.0000678 × 37,655 ≈ **6.30**

---

## 4. My k-NN experiment (Cyprus, GDP = 37,655)

| k | Prediction |
|---|---|
| 1 | 7.20 |
| 2 | 6.55 |
| 3 | 6.33 |
| 4 | 6.25 |
| 5 | 6.26 |
| 6 | 6.17 |
| all countries | 6.57 (= `y.mean()`) |

**What I learned:**
- **k = 1** → copies one country → jumpy → **overfitting**
- **k = all** → averages everyone → same answer for every country, GDP ignored → **underfitting**
- **k ≈ 3** → balance
- Linear regression (6.30) roughly agrees with k = 3–6 ✅

---

## 5. What can go wrong

| Problem | Meaning | Seen in notebook |
|---|---|---|
| Not enough data | Too few examples to learn from | — |
| **Unrepresentative data** | Training data doesn't match the real world | Line trained on middle-income countries only; adding poor/rich countries made it flatter |
| Poor quality data | Errors, missing values, noise | — |
| Irrelevant features | Inputs that don't help | — |
| **Overfitting** | Memorises training data, fails on new data | Degree-10 polynomial = wiggly curve |
| **Underfitting** | Too simple to capture the pattern | k-NN with k = all |
| Pattern by luck | Fake pattern in a small sample | "Countries with W are happy" |

**Fixes for overfitting:** more data · simpler model · fewer features · **regularisation** (`Ridge(alpha=...)` = penalty for extreme slopes) · less noise.

---

## 6. Testing

| Set | Used for |
|---|---|
| Training set | The model learns from it |
| Validation set | Compare models, tune hyperparameters (like k) |
| Test set | Final check on unseen data — **touch only once at the end** |
| Train-dev set | Spot mismatch between training data and real data |

⚠️ Tuning on the test set = overfitting the test set → over-optimistic results.

---

## 7. pandas used in notebook 1

```python
import pandas as pd

df = pd.read_csv("file.csv")                    # load a table
df[["col"]].values                              # 2-D NumPy array (for sklearn)
df[df["Year"] == 2020]                          # filter rows
df[(df["gdp"] >= a) & (df["gdp"] <= b)]         # AND  (each condition in brackets)
df[(df["gdp"] < a) | (df["gdp"] > b)]           # OR
df.drop(["Code", "Year"], axis=1)               # delete columns (axis=1 = columns)
df.columns = ["Country", "GDP"]                 # rename columns
df.set_index("Country", inplace=True)           # row labels = country names
df.loc["Cyprus"]                                # look up a row by label
df.pivot(index="Country", columns="Indicator", values="Value")  # long → wide
pd.merge(left=a, right=b, left_index=True, right_index=True)    # join (like VLOOKUP)
df.sort_values(by="GDP", inplace=True)          # sort
df.to_csv("out.csv")                            # save
df.plot(kind="scatter", x="GDP", y="Happiness") # quick plot
```

---

## 8. NumPy & Matplotlib bits

```python
import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)                 # same "random" results every run
np.linspace(0, 100, 1000)          # 1000 evenly spaced numbers
np.c_[my_list]                     # list → one-column table
X[:, np.newaxis]                   # flat array → one-column table
arr.ravel()                        # flatten to 1-D
y.mean()                           # average

plt.plot(x, y, "r--")              # red dashed line ("ro" = red dots, "b:" = blue dotted)
plt.axis([xmin, xmax, ymin, ymax]) # axis limits
plt.annotate("text", xy=(x, y), xytext=(tx, ty), arrowprops=dict(...))
plt.show()
```

---

## 9. Helper libraries

### `sys` — Python's ID card
```python
import sys
sys.version_info >= (3, 7)   # version check (tuples compare left to right)
sys.platform                 # 'linux', 'win32', 'darwin'
sys.path                     # where Python looks for imports
sys.getsizeof(obj)           # memory in bytes
sys.argv                     # words typed after the script name
sys.exit("message")          # stop the program
print("err", file=sys.stderr)
```

### `packaging` — compare versions correctly
```python
from packaging import version
"1.10" > "1.9"                                 # False ❌ (text)
version.parse("1.10") > version.parse("1.9")   # True ✅
v = version.parse("2.3.1rc1"); v.major, v.minor, v.micro, v.is_prerelease

from packaging.specifiers import SpecifierSet
"1.5" in SpecifierSet(">=1.0,<2.0")            # True
```
MAJOR.MINOR.PATCH = breaking changes . new features . bug fixes

### `pathlib` — file & folder addresses
```python
from pathlib import Path
p = Path("datasets") / "lifesat" / "lifesat.csv"   # "/" joins parts
p.exists(); p.is_file(); p.is_dir()
p.name, p.stem, p.suffix, p.parent   # lifesat.csv, lifesat, .csv, datasets/lifesat
Path("notes").mkdir(parents=True, exist_ok=True)
p.write_text("hi"); p.read_text()
Path(".").iterdir()        # list folder
Path(".").glob("*.csv")    # this folder only
Path(".").rglob("*.csv")   # all subfolders too
p.rename("new.csv"); p.unlink(); p.resolve(); p.stat().st_size
```

### `urllib` — fetch from the internet
```python
import urllib.request
urllib.request.urlretrieve(url, "file.csv")            # download to file

with urllib.request.urlopen(url, timeout=10) as r:      # read into Python
    text = r.read().decode("utf-8")

from urllib.parse import urlparse, urlencode, quote, urljoin
urlencode({"q": "chai recipe"})   # q=chai+recipe
quote("Pune city")                # Pune%20city

from urllib.error import HTTPError, URLError
# HTTPError = server answered with an error (404, 403)
# URLError  = couldn't reach the server at all
```

---

## 10. Download-once pattern (all helpers together)

```python
data_dir = Path("datasets") / "lifesat"
data_dir.mkdir(parents=True, exist_ok=True)
file = data_dir / "lifesat.csv"
if not file.is_file():
    urllib.request.urlretrieve(url, file)
```

---

## ✅ Self-test

1. Why does `X` need double brackets `[["col"]]`?
2. What are the 3 steps of every sklearn model?
3. Parameter vs hyperparameter — give one example of each.
4. k = 1 vs k = all — which overfits, which underfits?
5. Why was the line trained on middle-income countries wrong?
6. What does `Ridge` do differently from `LinearRegression`?
7. Why must you never tune on the test set?
8. `glob` vs `rglob`? `HTTPError` vs `URLError`?

## ➡️ Next

- [ ] Build linear regression & k-NN from scratch in NumPy and match sklearn
- [ ] Answer the 19 chapter exercises from memory
- [ ] `tools_numpy.ipynb` → `tools_pandas.ipynb` → `tools_matplotlib.ipynb`
- [ ] Chapter 2: end-to-end project