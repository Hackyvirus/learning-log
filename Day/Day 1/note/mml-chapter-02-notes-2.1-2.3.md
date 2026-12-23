# 📐 Mathematics for Machine Learning — Chapter 2 Notes (2.1–2.3)

_Deisenroth, Faisal & Ong · Linear Algebra · Covers: intro, 2.1 Systems of Linear Equations, 2.2 Matrices, 2.3 Solving Systems of Linear Equations_

> All examples are my own. Every number has been checked with NumPy.

---

## 0. What is linear algebra about?

**Linear algebra = the study of vectors and the rules for working with them.**

### What is a vector?
In school, a vector is an arrow. In this book, a vector is **anything you can:**
1. **add** to another vector of the same kind, and
2. **multiply by a number** (a *scalar*),

…and still get the same kind of thing back.

| Example of a vector | Add two of them | Multiply by 3 |
|---|---|---|
| Arrow on paper (geometric vector) | Put arrows head to tail | Arrow 3× longer |
| Polynomial, e.g. 2x² + 1 | (2x² + 1) + (x² + x) = 3x² + x + 1 | 6x² + 3 |
| Audio signal | Mix two sounds | Make it 3× louder |
| List of numbers in ℝⁿ, e.g. (2, 5, 1) | (2,5,1) + (1,0,3) = (3,5,4) | (6,15,3) |

In ML we mostly use **lists of numbers (ℝⁿ)**: one house = (rooms, size, age, price). A computer stores these as **arrays**.

**Closure** = the key question: "If I add or scale things from my set, do I stay inside the set?" Sets where the answer is always yes are called **vector spaces** (coming in 2.4).

---

## 1. Systems of Linear Equations (2.1)

### The idea
A **system of linear equations** = several equations sharing the same unknowns, where unknowns are only multiplied by numbers and added (no x², no xy, no sin x).

### ☕ Everyday example: the chai stall
- 2 teas + 1 samosa = ₹50
- 1 tea + 3 samosas = ₹75

Let *t* = price of tea, *s* = price of samosa:

```
2t +  s = 50
 t + 3s = 75
```

Solution: **t = 15, s = 20** (check: 2·15 + 20 = 50 ✓, 15 + 3·20 = 75 ✓)

### General form
```
a11·x1 + a12·x2 + … + a1n·xn = b1
a21·x1 + a22·x2 + … + a2n·xn = b2
              ⋮
am1·x1 + am2·x2 + … + amn·xn = bm
```
- *m* equations, *n* unknowns
- The *a*'s are known numbers (coefficients), the *b*'s are the right-hand side
- A **solution** = values of x1 … xn that make **every** equation true at the same time

### Only 3 things can happen

| Case | Example | Picture (2 unknowns) |
|---|---|---|
| **Exactly one solution** | 2t + s = 50, t + 3s = 75 | Two lines **cross at one point** |
| **No solution** | x + y = 2, x + y = 5 | Two **parallel** lines, never meet |
| **Infinitely many solutions** | x + y = 2, 2x + 2y = 4 | The **same line** twice (2nd equation is just the 1st × 2) |

> Never exactly 2 or 3 solutions — it's always 0, 1 or infinitely many.

### Geometry
- 2 unknowns → each equation is a **line** in a flat plane; solution = where all lines meet
- 3 unknowns → each equation is a **flat plane** in 3-D space; solution = where all planes meet (a point, a line, a plane, or nothing)

### Compact form: **A x = b**
```
[2 1] [t]   [50]
[1 3] [s] = [75]
  A    x  =  b
```

### Column view (very important idea!)
Read **Ax = b** as:

$$t\begin{bmatrix}2\\1\end{bmatrix} + s\begin{bmatrix}1\\3\end{bmatrix} = \begin{bmatrix}50\\75\end{bmatrix}$$

**"How much of column 1 and how much of column 2 do I mix to get b?"** — like mixing two paint colours to match a target colour. A mix like this is called a **linear combination**.

---

## 2. Matrices (2.2)

**Matrix** = a rectangular table of numbers with *m* rows and *n* columns → size **m × n**. Entry *aᵢⱼ* = row *i*, column *j*.

- A matrix with 1 column = **column vector**; with 1 row = **row vector**
- Think of a matrix as a spreadsheet: rows = houses, columns = features

### 2.2.1 Addition and multiplication

**Addition:** same size only, add entry by entry.
```
[1 2]   [5 6]   [ 6  8]
[3 4] + [7 8] = [10 12]
```

**Multiplication `A B`:** entry (i, j) = **row i of A · column j of B** (multiply pairs and add).

**Size rule:** (m × **n**) · (**n** × k) = (m × k). The inner numbers must match.

> Shopping bill example: quantities (row) × prices (column) = total cost. `[2 tea, 1 samosa] · [15, 20]ᵀ = 2·15 + 1·20 = 50`.

Example:
```
A = [1 2]   B = [0 1]
    [3 4]       [1 0]

AB = [2 1]     BA = [3 4]
     [4 3]          [1 2]
```

⚠️ **Key facts:**
| Fact | Meaning |
|---|---|
| **AB ≠ BA** in general | Order matters (not commutative) — see example above |
| AB may exist while BA doesn't | (2×3)·(3×4) works; (3×4)·(2×3) doesn't |
| Matrix multiplication ≠ element-wise | Element-wise product is called **Hadamard product**: `A * B` in NumPy = [[0,2],[3,0]] |
| **Associative:** (AB)C = A(BC) | You can group however you like |
| **Distributive:** A(B + C) = AB + AC | Works like normal numbers |

**Identity matrix Iₙ** = 1s on the diagonal, 0s elsewhere. It's the "1" of matrices: **AI = IA = A**.
```
I₃ = [1 0 0]
     [0 1 0]
     [0 0 1]
```

### 2.2.2 Inverse and transpose

**Inverse A⁻¹:** the matrix that "undoes" A → **A A⁻¹ = A⁻¹ A = I**
- Only **square** matrices can have one
- Has an inverse → **invertible / regular / non-singular**
- No inverse → **singular / non-invertible** (like dividing by zero)

**2 × 2 shortcut:**

$$\begin{bmatrix}a&b\\c&d\end{bmatrix}^{-1} = \frac{1}{ad-bc}\begin{bmatrix}d&-b\\-c&a\end{bmatrix}$$

If **ad − bc = 0** → no inverse. (*ad − bc* is the **determinant**, covered in Chapter 4.)

Example:
```
A = [2 1]   ad − bc = 2·1 − 1·1 = 1   →   A⁻¹ = [ 1 −1]
    [1 1]                                      [−1  2]
```
Check: A A⁻¹ = I ✓

**Transpose Aᵀ:** flip rows and columns (row 1 becomes column 1).
```
A = [1 2 3]      Aᵀ = [1 4]
    [4 5 6]           [2 5]
                      [3 6]
```

**Rules to memorise:**
| Rule | Note |
|---|---|
| (Aᵀ)ᵀ = A | Flip twice = original |
| (A + B)ᵀ = Aᵀ + Bᵀ | |
| **(AB)ᵀ = BᵀAᵀ** | Order **reverses** |
| **(AB)⁻¹ = B⁻¹A⁻¹** | Order **reverses** (like taking off socks then shoes: undo in reverse) |
| (A⁻¹)ᵀ = (Aᵀ)⁻¹ | |
| ⚠️ (A + B)⁻¹ ≠ A⁻¹ + B⁻¹ | Common mistake! |

**Symmetric matrix:** A = Aᵀ (mirror image across the diagonal). Example: a distance table between cities. Sum of symmetric matrices is symmetric; their product usually isn't.

### 2.2.3 Multiplication by a scalar
Multiply every entry by the number λ: `3 · [1 2; 3 4] = [3 6; 9 12]`.
- (λψ)C = λ(ψC) · (λ + ψ)C = λC + ψC · λ(B + C) = λB + λC · (λC)ᵀ = λCᵀ

### 2.2.4 Compact form of a system
Any system of linear equations = **Ax = b**. From now on we solve equations by working with matrices.

---

## 3. Solving Systems of Linear Equations (2.3)

### 3.1 Particular and general solution

**Big idea:**

$$\boxed{\text{all solutions} = \text{one particular solution} + \text{every solution of } A\mathbf{x} = \mathbf{0}}$$

- **Particular solution xₚ:** any one solution of Ax = b
- **Homogeneous solutions xₕ:** solutions of Ax = **0** (right side all zeros)
- **General solution:** x = xₚ + λ₁xₕ₁ + λ₂xₕ₂ + … for **any** numbers λ

**Why it works:** A(xₚ + xₕ) = Axₚ + Axₕ = b + 0 = b ✓

> Analogy: you found one route to college (particular). The "zero-trips" are detours that bring you back to where you started (homogeneous). Add any detour to your route → still reach college.

#### Worked example
```
x1 + 2x2      +  x4 = 3
          x3 + 2x4 = 4
```
Augmented matrix `[A | b]`:
```
[1 2 0 1 | 3]
[0 0 1 2 | 4]
```
- **Pivot columns** (leading 1s): columns 1 and 3 → **basic variables** x1, x3
- Other columns: 2 and 4 → **free variables** x2, x4 (can be anything)

**Step 1 — Particular solution:** set free variables = 0 → x1 = 3, x3 = 4
xₚ = (3, 0, 4, 0)

**Step 2 — Homogeneous solutions** (solve Ax = 0, set one free variable to 1 at a time):
- x2 = 1, x4 = 0 → x1 = −2, x3 = 0 → **(−2, 1, 0, 0)**
- x2 = 0, x4 = 1 → x1 = −1, x3 = −2 → **(−1, 0, −2, 1)**

**Step 3 — General solution:**

$$\mathbf{x} = \begin{bmatrix}3\\0\\4\\0\end{bmatrix} + \lambda_1\begin{bmatrix}-2\\1\\0\\0\end{bmatrix} + \lambda_2\begin{bmatrix}-1\\0\\-2\\1\end{bmatrix}, \quad \lambda_1,\lambda_2 \in \mathbb{R}$$

2 equations, 4 unknowns → 2 free variables → a whole **2-D plane** of solutions.

### 3.2 Elementary transformations (Gaussian elimination)

Real systems aren't already in a neat form, so we tidy them using **3 moves that never change the solution:**

| Move | Example |
|---|---|
| 1. **Swap** two rows | R1 ↔ R2 |
| 2. **Multiply** a row by a non-zero number | R2 ← 3·R2 |
| 3. **Add a multiple** of one row to another | R3 ← R3 − 2·R1 |

> Like rearranging the lines of a recipe or doubling all ingredients in one line — the dish is the same.

#### Worked example (solve step by step)
```
 x +  y +  z = 6
2x +  y −  z = 1
 x −  y + 2z = 5
```
```
[1  1  1 |  6]
[2  1 −1 |  1]
[1 −1  2 |  5]
```
**R2 ← R2 − 2·R1**, **R3 ← R3 − R1**:
```
[1  1  1 |   6]
[0 −1 −3 | −11]
[0 −2  1 |  −1]
```
**R3 ← R3 − 2·R2**:
```
[1  1  1 |   6]
[0 −1 −3 | −11]
[0  0  7 |  21]
```
**Back-substitution** (bottom to top):
- 7z = 21 → **z = 3**
- −y − 3·3 = −11 → **y = 2**
- x + 2 + 3 = 6 → **x = 1**

✅ Check in all three equations: 1+2+3 = 6, 2+2−3 = 1, 1−2+6 = 5.

#### Row-echelon form (REF) — the "staircase"
1. All-zero rows are at the **bottom**
2. The first non-zero number in each row (the **pivot**) is **strictly to the right** of the pivot above it

```
[★ * * *]
[0 ★ * *]     ★ = pivot
[0 0 0 ★]
[0 0 0 0]
```

#### Reduced row-echelon form (RREF) — the "fully tidy" version
REF **plus:**
3. Every pivot is **1**
4. Each pivot is the **only non-zero** number in its column

The worked example in 3.1 was already in RREF. RREF makes reading off the solution easy.

| Term | Meaning |
|---|---|
| **Pivot** | First non-zero entry in a row (after elimination) |
| **Basic variable** | Variable in a pivot column — determined by the others |
| **Free variable** | Variable in a non-pivot column — can take any value |
| **Gaussian elimination** | Using the 3 moves to reach REF / RREF |

### 3.3 The Minus-1 Trick (shortcut for Ax = 0)

A quick way to read off the homogeneous solutions from RREF.

**Steps:**
1. Put A in RREF (drop any all-zero rows)
2. Make it **square** (n × n) by inserting rows of the form `[0 … 0 −1 0 … 0]` so the diagonal has either a pivot 1 or a **−1**
3. The **columns containing a −1 on the diagonal** are the solutions of Ax = 0

**Example** (same A as in 3.1):
```
RREF:          After adding −1 rows:
[1 2 0 1]      [1  2  0  1]
[0 0 1 2]      [0 −1  0  0]   ← inserted
               [0  0  1  2]
               [0  0  0 −1]   ← inserted
                   ↑      ↑
               column 2  column 4
```
Homogeneous solutions: **(2, −1, 0, 0)** and **(1, 0, 2, −1)**
(These are just −1 × the ones found in 3.1 — same solutions, since any multiple works.)

#### Finding an inverse with Gaussian elimination
Write **[A | I]**, apply row moves until the left becomes I → the right side is **A⁻¹**:

$$[A \mid I] \;\longrightarrow\; [I \mid A^{-1}]$$

Example: `A = [2 1; 1 1]` → after elimination → `A⁻¹ = [1 −1; −1 2]` (matches the 2×2 formula ✓)

### 3.4 Algorithms for solving Ax = b

| Situation | Method | Note |
|---|---|---|
| A square & invertible | **x = A⁻¹b** | Fine on paper; in code, avoid computing the inverse directly |
| A not square / not invertible | **Moore–Penrose pseudo-inverse:** x = (AᵀA)⁻¹Aᵀb | Gives the **least-squares** solution — the "best fit" when no exact solution exists |
| Small / medium systems | **Gaussian elimination** | Cost grows like **n³** → too slow for millions of unknowns |
| Huge systems | **Iterative methods:** Richardson, Jacobi, Gauss–Seidel, SOR, Krylov methods (conjugate gradients, GMRES) | Start with a guess, improve it step by step until the error is tiny |

🔗 **Connection to ML:** the pseudo-inverse formula **(AᵀA)⁻¹Aᵀb** is exactly the **Normal Equation** for linear regression! In Hands-On ML ch. 1 you used `np.linalg.inv(Xb.T @ Xb) @ Xb.T @ y` — that's this. The model finds the line that best "solves" an over-full system (more houses than parameters).

---

## 💻 NumPy practice (type these yourself)

```python
import numpy as np

# Chai stall
A = np.array([[2, 1], [1, 3]])
b = np.array([50, 75])
print(np.linalg.solve(A, b))        # [15. 20.]

# Matrix basics
A = np.array([[1, 2], [3, 4]])
B = np.array([[0, 1], [1, 0]])
print(A + B)                        # addition
print(A @ B)                        # matrix multiplication → [[2 1] [4 3]]
print(B @ A)                        # different! → [[3 4] [1 2]]
print(A * B)                        # Hadamard (element-wise) → [[0 2] [3 0]]
print(A.T)                          # transpose
print(np.eye(3))                    # identity I₃

# Inverse
C = np.array([[2, 1], [1, 1]])
print(np.linalg.inv(C))             # [[ 1. -1.] [-1.  2.]]
print(C @ np.linalg.inv(C))         # identity

# General solution check (section 3.1)
M = np.array([[1, 2, 0, 1], [0, 0, 1, 2]])
xp = np.array([3, 0, 4, 0])
h1 = np.array([-2, 1, 0, 0])
h2 = np.array([-1, 0, -2, 1])
for l1, l2 in [(0, 0), (1, 0), (2, -3)]:
    print(M @ (xp + l1*h1 + l2*h2))   # always [3 4]
print(np.linalg.matrix_rank(M))       # 2 pivots

# Least squares: 3 equations, 2 unknowns (no exact solution)
X = np.array([[1, 1], [1, 2], [1, 3]])
y = np.array([1, 2, 2])
print(np.linalg.inv(X.T @ X) @ X.T @ y)       # pseudo-inverse formula
print(np.linalg.pinv(X) @ y)                   # same
print(np.linalg.lstsq(X, y, rcond=None)[0])    # same → [0.667 0.5]
```

### 🛠️ Build it yourself: Gaussian elimination from scratch

```python
import numpy as np

def gaussian_elimination(A, b):
    A = A.astype(float).copy()
    b = b.astype(float).copy()
    n = len(b)

    # Forward elimination → staircase (REF)
    for col in range(n):
        # pick the row with the biggest number in this column (more stable)
        p = col + np.argmax(np.abs(A[col:, col]))
        if np.isclose(A[p, col], 0):
            raise ValueError("Matrix is singular")
        A[[col, p]] = A[[p, col]]          # move 1: swap rows
        b[[col, p]] = b[[p, col]]
        for row in range(col + 1, n):      # move 3: subtract multiples
            f = A[row, col] / A[col, col]
            A[row, col:] -= f * A[col, col:]
            b[row] -= f * b[col]

    # Back-substitution (bottom to top)
    x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        x[i] = (b[i] - A[i, i+1:] @ x[i+1:]) / A[i, i]
    return x

A = np.array([[1, 1, 1], [2, 1, -1], [1, -1, 2]])
b = np.array([6, 1, 5])
print(gaussian_elimination(A, b))   # [1. 2. 3.]
print(np.linalg.solve(A, b))        # [1. 2. 3.]  ✅ match
```

---

## 💡 Key ideas in one line each

1. A **vector** is anything you can add and scale; in ML it's a list of numbers.
2. A linear system has **0, 1 or ∞** solutions — never 2.
3. **Ax = b** asks: "what mix of A's columns makes b?"
4. Matrix multiplication = **rows · columns**; inner sizes must match; **AB ≠ BA**.
5. **I** is the matrix "1"; **A⁻¹** undoes A; singular matrices have no inverse.
6. Transpose and inverse of a product **reverse the order**.
7. **General solution = particular + all homogeneous solutions.**
8. Gaussian elimination uses **3 safe row moves** to reach a staircase (REF/RREF).
9. **Pivot columns → basic variables; others → free variables.**
10. **Minus-1 trick** reads off solutions of Ax = 0 from RREF.
11. Pseudo-inverse **(AᵀA)⁻¹Aᵀb** = least squares = linear regression's Normal Equation.
12. Big systems → **iterative methods**, not elimination.

---

## ✅ Self-test

1. Is the set of all 2×2 matrices "closed" under addition? Explain.
2. Give your own example of a system with **no** solution and draw it.
3. A is 3×2, B is 2×4. What size is AB? Does BA exist?
4. Compute `[1 2; 0 1] · [3; 4]` by hand.
5. Find the inverse of `[3 1; 2 1]` with the 2×2 formula. Check by multiplying.
6. Why is (AB)⁻¹ = B⁻¹A⁻¹ and not A⁻¹B⁻¹? Use the socks-and-shoes idea.
7. Solve by Gaussian elimination: x + 2y = 5, 3x + 4y = 11.
8. In RREF `[1 0 3 | 2; 0 1 −1 | 1]`, which variables are free? Write the general solution.
9. Use the minus-1 trick on `[1 0 3; 0 1 −1]`.
10. Why don't we use Gaussian elimination for a system with 10 million unknowns?

<details>
<summary>Answers</summary>

1. Yes — adding two 2×2 matrices gives a 2×2 matrix.
2. e.g. x + y = 1, x + y = 3 (parallel lines).
3. AB is 3×4. BA doesn't exist (4 ≠ 3).
4. [1·3 + 2·4; 0·3 + 1·4] = [11; 4].
5. ad − bc = 3 − 2 = 1 → inverse = [1 −1; −2 3].
6. To undo "first B then A", you must undo A first, then B — like taking off shoes before socks.
7. R2 ← R2 − 3R1 → −2y = −4 → y = 2, x = 1.
8. x3 is free. x = (2, 1, 0) + λ(−3, 1, 1).
9. Add row [0 0 −1] → column 3 = (3, −1, −1) is a solution of Ax = 0 (same as −1 × the answer in Q8's homogeneous part).
10. Cost grows like n³ — far too slow and memory-hungry; iterative methods are used instead.
</details>

---

## ➡️ Next: 2.4 Vector Spaces
Groups, vector spaces, vector subspaces — the formal rules behind "closure".
