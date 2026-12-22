import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib_agg.py')).read().split("if __name__")[0])
pp=run(['0'],arms='MPQ',path=os.environ.get('RAW','raw'))
for a in 'PQ': cmp(pp,a,'M')
