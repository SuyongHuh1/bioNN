import pandas as pd
r=pd.concat(pd.read_csv('dev%d.csv'%i) for i in range(8)).groupby(['mode','lambda'])[['edits','errors']].sum()
rates=[float(i) for i in open('rates.txt').read().split(',')]
adj=[v*r.loc[(i,v),'errors']/r.loc[(i,v),'edits'] for i,v in enumerate(rates,2)]
s=open('main.cpp').read().replace('"main"','"aux"').replace('if(!home&&start!=18700)','if(!home)').replace('end:{14,22}','end:{22}').replace('for(method=0;method<=4;method++){','for(int zmode=0;zmode<5;zmode++){method=zmode<2?1:zmode;').replace('rates[method]','rates[zmode]').replace('<<method<<','<<zmode<<')
s=s[:s.index('double rates[]=')]+ 'double rates[]={'+','.join(map(str,rates[:2]+adj))+'};\n '+s[s.index('for(int seed='):]
open('aux.cpp','w').write(s)
