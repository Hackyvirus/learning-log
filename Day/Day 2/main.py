import numpy as np

# A = np.array([[2, 1], [1, 3]])
# b = np.array([50, 75])
# print(np.linalg.solve(A, b))

A = np.array([[1,2],[3,4]])
B = np.array([[0,1],[1,0]])

# print(A + B)
# print(A - B)
# print(A * B)
# print(A @ B)
# print(A.T)
# print(np.eye(5))


# Inverse

C = np.array([[2,1],[1,1]])
# print(C)
# print(np.linalg.inv(C))
# print(C @ np.linalg.inv(C))

# General Solution
M = np.array([[1,2,0,1],[0,0,1,2]])
xp = np.array([3,0,4,0])
h1 = np.array([-2,1,0,0])
h2 = np.array([-1,0,-2,1])
# print(M.shape)
# print(xp.shape)
# for l1, l2 in [(0,0),(1,0),(2,-3)]:
    # print(M @( xp+ l1*h1 + l2*h2))
# print(np.linalg.matrix_rank(M))

X = np.array([[1,1],[1,2],[1,3]])
y = np.array([1,2,2])
print(X.shape)
print(y.shape)
print(np.linalg.inv(X.T @ X) @ X.T @y)
print(np.linalg.pinv(X) @ y)
print(np.linalg.lstsq(X,y,rcond=None)[0])