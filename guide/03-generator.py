def steps():
    print("  （1 つ目の yield まで進む）")
    yield "A"
    print("  （2 つ目の yield まで進む）")
    yield "B"
    print("  （最後まで進む）")

g = steps()                        # まだ 1 行も動かない
print("g を作った")
print("受け取った:", next(g))
print("受け取った:", next(g))
try:
    next(g)
except StopIteration:
    print("もう続きがない（StopIteration）")
