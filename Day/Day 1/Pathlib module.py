from pathlib import Path
p = Path("temp") / "hacker"/'dsfas.txt'
print(p)
print(Path.cwd())
print(Path.home())
print(Path.exists("D:\\learning-log\\learning-log\\Day"))
print(Path.is_file("D:\\learning-log\\learning-log\\Day"))
print(Path.is_dir("D:\\learning-log\\learning-log\\Day"))


p = Path("datasets/lifesat/lifesat.csv")

print(p.name)
print(p.parent)
print(p.suffix)
print(p.stem)


folder = Path("note")
folder.mkdir(parents=True, exist_ok=True)

file = folder/ "temp.txt"
file.write_text("I am hacker")
print(file.read_text())


for i in Path(".").iterdir():
    print(i)

for i in Path(".").glob(".txt"):
    print(i)
for csv in Path(".").rglob("*.txt"):
    print(csv)

# Path("Hacker2.txt").unlink()

print(Path("note/temp.txt").resolve())