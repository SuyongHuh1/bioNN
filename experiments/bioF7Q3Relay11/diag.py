from run import *
h=(root/'model.hpp').read_text()
h=h.replace('struct Net{','''int mode=0,tick=-100,cut=0;
float inh=0;
double plusW[2]={},minusW[2]={};
int group11(int p,int q){
 int a=p/48,b=q/48;
 bool B=b>=8&&b<12,g=a==12||a==13,Y=b==18||b==19;
 return a<8&&B?0:((g&&(B||Y))||(a>=8&&a<12&&Y))?1:-1;
}
struct Net{''')
h=h.replace('f.clear();','inh=ih;f.clear();')
h=h.replace('s.w[j]+=NEWR?', 'float old=s.w[j];if(mode!=2)s.w[j]+=NEWR?').replace('ETA*er*(x-s.w[j]);','ETA*er*(x-s.w[j]);if(mode==1){int g=group11(p,i);if(g>=0)plusW[g]+=s.w[j]-old;}')
h=h.replace('s.buf[((s.t+d[i*N+q])%R)*N+q]+=w[q]*sg;', '''{
 int t=tick+d[i*N+q];
 if(cut&&group11(i,q)==0&&((cut&1&&t>=0&&t<21)||(cut&2&&t>=21&&t<26)))continue;
 s.buf[((s.t+d[i*N+q])%R)*N+q]+=w[q]*sg;}''')
h=h.replace('w[q]*=1-PAY;', '''{float old=w[q];if(mode!=3)w[q]*=1-PAY;if(mode==1){int g=group11(i,q);if(g>=0)minusW[g]+=old-w[q];}}''')
Path('diagnostic.hpp').write_text(h)
s=prefix.replace('model.hpp','diagnostic.hpp').replace('C.step(z,sig(e,t,3),false,f);','tick=t;C.step(z,sig(e,t,3),false,f);tick=-100;')
build('diag',s+k+Path('diag.inc').read_text())
