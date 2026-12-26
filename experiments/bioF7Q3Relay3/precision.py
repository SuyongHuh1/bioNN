from pathlib import Path
import subprocess
src=Path('run.cpp').read_text()
src=src.replace('struct Replay:Passive', '''using Wide=array<array<double,96>,33>;
const Wide* wide=nullptr;
__attribute__((optimize("no-fast-math"),noinline))
double scale(const Pulse& x,const Pulse& y,Wide& w,int t){
    double u=0,v=0,m=0;
    for(int j=0;j<96;j++){u+=x[t][j];v+=y[t][j];}
    for(int j=0;j<96;j++){w[t][j]=(double(x[t][j])/u)*v;m+=w[t][j];}
    return abs(m/v-1);
}
struct Replay:Passive''').replace('e+=(*donor)[t][i-384];','e+=wide?(*wide)[t][i-384]:(*donor)[t][i-384];')
src=src.replace('Pulse T=x,P=x,J=x,E=x;', '''Pulse T=x,P=x,J=x,E=x;
                Wide altT{},altP{};double check=0;
                for(int t=0;t<33;t++)for(int q=0;q<96;q++)altT[t][q]=altP[t][q]=x[t][q];''')
src=src.replace('common+=u;', '''check=max({check,scale(x,y,altT,t),scale(y,x,altP,t)});
                        common+=u;''').replace('err=max({err,','''if(max(abs(sum(T[t])/v-1),abs(sum(P[t])/u-1))>1e-5)
                            cerr<<setprecision(12)<<seed<<','<<r<<','<<b<<','<<a<<','<<d<<','<<t<<','<<v<<','<<sum(T[t])<<','<<abs(sum(T[t])-v)<<','<<u<<','<<sum(P[t])<<','<<abs(sum(P[t])-u)<<'\\n';
                        err=max({err,''')
src=src.replace('out<<r<<', '''wide=&altT;char ct=play(T);wide=&altP;char cp=play(P);wide=nullptr;
                out<<seed<<','<<ct<<','<<cp<<','<<check<<','<<r<<''')
Path('wide.cpp').write_text(src)
subprocess.run('g++ -O3 -march=native -ffast-math -std=c++17 wide.cpp -o wide'.split(),check=True)
from collect import jobs
with open('wide.csv','x') as f, open('errors.csv','x') as g:
    print('seed,ct,cp,check,r,b,a,d,N,R,T,P,J,E,F,total,common,both,one,err',file=f,flush=True)
    print('seed,r,b,a,d,t,Ttarget,Tactual,Tabs,Ptarget,Pactual,Pabs',file=g,flush=True)
    for job in jobs:
        if job[0] in ('382010','382012') and job[-1]=='W':
            subprocess.run(['./wide',*job],stdout=f,stderr=g,check=True)
