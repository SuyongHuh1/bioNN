# Lossless seed outcomes per condition, encoded as modal record + differences
from collections import Counter,defaultdict
import csv,sys
for path in sys.argv[1:]:
    z=defaultdict(dict)
    for row in list(csv.reader(open(path)))[1:]:
        key=','.join(row[1:7])
        z[key][int(row[0])]=','.join(row[7:])
    for k,rows in z.items():
        assert list(rows)==list(range(min(rows),max(rows)+1))
        most=Counter(rows.values()).most_common(1)[0][0]
        print(path,k,min(rows),max(rows),most)
        for seed,v in rows.items():
            if v!=most:print(seed,v)
