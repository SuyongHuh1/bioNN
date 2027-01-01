import itertools
# a=current second digit, b=previous first digit
def allowed(g,a,b):
 y=2*(a%2)+(b>=2)
 z=2*(b%2)+(a>=2)
 assert y!=z
 return (g[a]==y)+(g[b]==z)>(g[a]==z)+(g[b]==y)
pairs=list(itertools.combinations(range(4),2))
bad=[sum(not allowed(g,*p) for p in pairs) for g in itertools.product(range(4),repeat=4)]
print('failed necessary pair conditions, frequency',[(i,bad.count(i)) for i in sorted(set(bad))])
assert len(bad)==256 and min(bad)>=1
print('minimum integer errors out of 128 at least',8*min(bad))
