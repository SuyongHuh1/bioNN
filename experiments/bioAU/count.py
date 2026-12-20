import itertools as it,collections as c
patterns=list(it.product([0,1],repeat=8))
functions=[tuple(int(sum(x[i] for i in indices)>=2) for x in patterns) for indices in it.combinations(range(8),4)]
print(len(set(functions)),c.Counter(map(sum,functions)))
print('disagreements after one swap',sum(x!=y for x,y in zip(functions[0],functions[1])))
assert len(set(functions))==70 and set(map(sum,functions))=={176}
