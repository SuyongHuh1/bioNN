exec(open('probe.py').read().split("print('positive'")[0])
print([g for g in itertools.product(range(4),repeat=4) if feasible(g)])
