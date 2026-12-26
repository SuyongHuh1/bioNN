from analyze import *
for b in [491,492]:
    rows=list(csv.DictReader(Path(f'scores{b}.csv').read_text().splitlines()))
    def effect(group,r,arm):
        def val(tag):return [float(x['hit']) for x in rows if x['group']==group and x['r']==str(r) and x['arm']==tag]
        return [x-y for x,y in zip(val(arm),val('replay'))]
    def sub(a,b):return [x-y for x,y in zip(a,b)]
    for arm in ['within','full']:
        d=effect('diff',40,arm)
        print(b,arm,'diff 40-5',ci(sub(d,effect('diff',5,arm))),'diff - same at 40',ci(sub(d,effect('same',40,arm))))
