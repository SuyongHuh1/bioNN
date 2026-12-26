from collect import args
from pathlib import Path
import subprocess,csv
src=Path('../bioF7S3')
subprocess.run(['g++','-std=c++17','-O3','-march=native','-ffast-math',str(src/'run.cpp'),'-o','reference'],check=True)
for i,a in [('460000','E'),('486000','R')]:
    actual=subprocess.check_output(['./study',i,a]+args(a),text=True).splitlines()
    if i=='486000':assert actual==Path('jobs/'+i+a).read_text().splitlines()
    for cont in [0,1]:
        z=subprocess.check_output(['./reference',i,'14']+args(a)+['CONT',str(cont-1)],text=True).splitlines()
        for r,s in zip(actual[1+3*cont:4+3*cont],z[:3]):
            p,t,k,c,n,h,w,b,d=r.split(',')
            _,m,x,y,_=s.split(',')
            assert {'W':'seen','H':'new','Q':'path'}[k]==m and int(c)==cont
            assert round(float(x)*int(n))==int(h) and round(float(y)*int(n))==int(b)
            if i=='460000' and not cont and k!='W':
                rec=next(q for q in csv.reader((src/'seeds.csv').open()) if q[:3]==['event','14',m])
                assert int(rec[4].split()[0])==int(h)
            print(i,a,cont,k,n,h,b,'matched')
