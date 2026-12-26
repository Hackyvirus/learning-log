from packaging import version
from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet

import sklearn
print(1.10 > 1.9)

print(version.parse("1.10") > version.parse("1.9"))
print(version.parse(str(1.10))> version.parse(str(1.9)))

print(version.parse(sklearn.__version__)> version.parse("1.0.1"))

v = version.parse("3.2.1a3")
print(v.major)
print(v.micro)
print(v.is_prerelease)

# specifier

allowed = SpecifierSet(">=1.0,<2")
print("1.2" in allowed)

# Requirement
req = Requirement("a>=1.2")
print(req.name)
print(req.specifier)