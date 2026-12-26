from pathlib import Path
h=Path('../bioF7S3/model.hpp').read_text()
h=h.replace('struct Net{','''inline double sums[3][4]={},spikes[4]={};
inline int tick=-100;
struct Net{''')
a='if(AGE>0&&AGL)x*=fac[min(255,k+d[j])];'
assert h.count(a)==1
h=h.replace(a,'''float raw=x;'''+a+'''
if(p<384&&i>=384&&i<576&&tick>=0){
 auto u=sums[(d[j]>8)+(d[j]>17)];
 u[0]+=ETA*raw;u[1]+=ETA*er*raw;u[2]+=ETA*er*x;u[3]+=ETA*er*x*(1-s.w[j]);
}''')
Path('trace.hpp').write_text(h)
r=Path('../bioF7Q3Relay8/study.cpp').read_text()
r=r[:r.index(' auto test=')].replace('model.hpp','trace.hpp')
r=r.replace('GT=14;string arm=v[2];exchangeE=arm.size()>1;shuffleE.seed(seed+12761);','GT=stoi(v[2]);')
r=r.replace('{0,GT,GT+7,GT+16}','{0,GT,21,30}')
r+=r''' try{
 for(int j=0;j<200;j++)C.step(s,0,true,f);
 vector<Ep> V=W;for(int j=0;j<3;j++)V.insert(V.end(),Q.begin(),Q.end());
 auto train=[&](auto& Z,mt19937&o){
   shuffle(Z.begin(),Z.end(),o);
   for(auto&e:Z){
     int L=60+o()%60;
     for(tick=0;tick<L;tick++){
       C.step(s,sig(e,tick,4),true,f);
       for(int i:f)if(i>=384&&i<576)spikes[tick<21?0:tick<26?1:tick<36?2:3]++;
     }
   }
 };
 auto dump=[&](int stage){
   cout<<setprecision(12);
   for(int j=0;j<3;j++){
     cout<<seed<<","<<GT<<","<<stage<<","<<j;
     for(double&x:sums[j]){cout<<","<<x;x=0;}
     for(double x:spikes)cout<<","<<x;
     cout<<"\n";
   }
   for(double&x:spikes)x=0;
 };
 for(int r=0;r<120;r++)train(V,ord);
 dump(0);s.g.seed(seed+16430);mt19937 o(seed+9341);auto Z=H;
 for(int r=1;r<=40;r++){train(Z,o);if(r==5||r==40)dump(r);}
 }catch(Burst&){return 2;}
}
'''
Path('trace.cpp').write_text(r)
