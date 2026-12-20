from pathlib import Path
s=Path('frozen.cpp').read_text().split('int main(int argc')[0]
s=s.replace('Stats evaluate','int omit; Stats evaluate').replace(' B normal=',' int phase=k<=24?0:k<=48?1:2;int g=omit==4*phase+i/12?0:gain[i]; B normal=').replace('if(gain[i]','if(g')
s+='''
int main(int argc,char**argv){
 int b=atoi(argv[1]);ofstream f("timing"+to_string(b)+".csv");
 f<<"seed,full,only4,omit,loss,loss4,newpairs,example0,example1\\n";
 for(int seed=16200+b;seed<16440;seed+=8){
 network(seed);Stats r[16];omit=-1;
 for(int m=0;m<16;m++)r[m]=evaluate(seed,1,m,false);
 vector<pair<int,int>> base,strict;
 for(int i=0;i<256;i++)for(int j=0;j<i;j++)if((r[15].one[i]&&r[15].zero[j])||(r[15].one[j]&&r[15].zero[i])){
 base.emplace_back(i,j);bool ok=true;
 for(int k=0;k<15;k++)if((r[k].one[i]&&r[k].zero[j])||(r[k].one[j]&&r[k].zero[i]))ok=false;
 if(ok)strict.emplace_back(i,j);}
 for(omit=0;omit<12;omit++){
 Stats s=evaluate(seed,1,15,false);
 auto loss=[&](auto& vec){int n=0;for(auto [i,j]:vec) n+=!((s.one[i]&&s.zero[j])||(s.one[j]&&s.zero[i]));return n;};
 int l=loss(base);
 auto output=[&](int x){return s.one[x]?1:(s.zero[x]?0:-1);};
 f<<seed<<','<<base.size()<<','<<strict.size()<<','<<omit<<','<<l<<','<<loss(strict)<<','<<int(s.one.count()*s.zero.count())-int(base.size())+l<<','<<output(9)<<','<<output(2)<<'\\n';
 }
 }}
'''
Path('timing.cpp').write_text(s)
