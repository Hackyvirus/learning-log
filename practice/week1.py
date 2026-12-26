# Vectors, broadcasting; matrix multiply with loops vs vectorised (time both)

# Part 1: Vectors
import numpy as np
A = [1,2,3,4,5]
print(A*2)
for idx ,i in enumerate(A):
    A[idx] = A[idx] * 2
print(A)
B = np.array(A)
print(B * 2)

# Part 2: Broadcasting
m1 = np.array([[1,2,3],[4,5,6]])
print(m1)
m2 = np.array([2,3,4])
print(m1 + m2)
# as we can see here the first matrix is of 2 rows and 3 columns and 1 row with 3 columns, so here shapes are different still we able to do addition this is called broadcasting

#Part 3: Matrix multiply, loops & vectorised, timed
A = np.array([[1,2,3],
              [4,5,6],
              [7,8,9]])
B = np.array([[2,2,3],[3,2,1],[2,2,4]])
def matmul(A, B):
    n, k = A.shape
    k2, m = B.shape
    assert k == k2, "inner size must match"
    C = np.zeros((n,m))
    for i in range(n):
        for j in range(m):
            total= 0.0
            for p in range(k):
                total += A[i,p] * B[p,j]
            C[i,j] = total

    return C
print("*"*10)
var = matmul(A,B)
print(var)
print(A@B)

# time
np.random.seed(42)

import time
print("Time")
for i in [50,100,200]:
    A = np.random.rand(i,i)
    B = np.random.rand(i,i)
    t = time.perf_counter(); c1= matmul(A,B); t_loop = time.perf_counter() - t
    t = time.perf_counter(); c2 = A@B; t_vec = time.perf_counter() - t
    print(f"n={i}: loops {t_loop:.3f} | Vec {t_vec*1000:.3f}ms " f"same answer: {np.allclose(c1, c2)} | {t_loop/t_vec:.0f}x faster")
"""
import time

for n in [50, 100, 200]:
    A = np.random.rand(n, n)
    B = np.random.rand(n, n)

    t = time.perf_counter(); C1 = matmul(A, B); t_loop = time.perf_counter() - t
    t = time.perf_counter(); C2 = A @ B;              t_vec  = time.perf_counter() - t

    print(f"n={n}: loops {t_loop:.3f}s | NumPy {t_vec*1000:.3f}ms | "
          f"same answer: {np.allclose(C1, C2)} | {t_loop/t_vec:.0f}x faster")"""