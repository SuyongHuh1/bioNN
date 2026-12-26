import csv,collections
for name in ['cases.csv','repeat.csv']:
    data={(r['seed'],r['arm']):r['answers'] for r in csv.DictReader(open(name))}
    cnt=collections.Counter((x,y) for (i,k),v in data.items() if k=='F01' for x,y in zip(v,data[i,'F11']))
    print(name,'F01 to F11, columns 1 0 s t')
    for x in '10st':
        print(x,*(cnt[x,y] for y in '10st'))
