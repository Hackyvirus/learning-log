import sys
print(sys.version)
print(sys._version_info)
print(sys.platform)

assert sys.version_info >= (3,7),"dfadfiasdffifas"


# print(sys.path)

name = "summand"
print(sys.getsizeof(name))
print(sys.getsizeof([1, 2, 3]))
print(sys.executable)
# sys.exit("nothing went wrong")

# print("something broke", file=sys.stderr)
sys.setrecursionlimit(1000)

