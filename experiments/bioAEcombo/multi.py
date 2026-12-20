from pathlib import Path
s=Path('wide.cpp').read_text().split('int main')[0]
s+='''
int main(int argc,char**argv){
 int id=atoi(argv[1]);ifstream in("pairs.csv");ofstream f("multi"+to_string(id)+".csv");f<<"D,r,mode,main,aux,joint,right,resetFront,resetBack,resetFirst\\n";
 int D,r,t,u;while(in>>D>>r>>t>>u)if(r<128&&r%8==id){
 int n=32,k=D/2;
 mt19937 gen(119000+D*10000+r);Wide init{};init.n=n;init.D=D;
 auto randlayer=[&](Layer&l,int i){
 for(int j=0;j<n;j++){
 int a[32];iota(a,a+n,0);l.s[j]=gen()%16;
 for(int h=0;h<4;h++){swap(a[h],a[h+gen()%((i?n:4)-h)]);l.a[j][h]=a[h];}}};
 for(int i=0;i<D;i++)randlayer(init.l[i],i);
 Wide aux=init;for(int i=k;i<D;i++)randlayer(aux.l[i],i);
 for(int mode:{0,1,2,3,4,5}){
 Wide w[2]={init,aux};if(mode==5)w[1].D=k+1;
 mt19937 g(5000000+D*100000+r),h(15000000+D*100000+r);
 int a=0,bud[]={mode>=4||mode==3?2048:4096,mode>=4?2048:0},goal[]={t,u};
 vector<int> live;
 auto flip=[&](int j){w[a].flip(j);if(j<k*4*n)w[1-a].flip(j);};
 while(bud[0]+bud[1]){
 if(!bud[a])a^=1;int row=g()%16;
 for(;;){
 bud[a]--;if(!(((w[a].eval(0)^goal[a])>>row)&1))break;
 if(!bud[a]){for(int j:live)flip(j);break;}
 for(int i=int(live.size())-1;i>=0;i--)if(h()%8>=6){flip(live[i]);live[i]=live.back();live.pop_back();}
 int lo=mode==1?k*n*4:mode==2?(D-1)*n*4:0;
 int j=lo+g()%((w[a].D-1)*n*4+4-lo);flip(j);
 auto it=find(live.begin(),live.end(),j);if(it==live.end())live.push_back(j);else live.erase(it);
 }
 live.clear();a^=1;
 }
 int err=__builtin_popcount(w[0].eval(0)^t),ok=w[1].eval(0)==u;
 Wide front=w[0],back=w[0],first=w[0];first.l[0]=init.l[0];
 for(int i=0;i<D;i++)(i<k?front:back).l[i]=init.l[i];
 f<<D<<','<<r<<','<<mode<<','<<!err<<','<<ok<<','<<(!err&&ok)<<','<<16-err<<','<<(front.eval(0)==t)<<','<<(back.eval(0)==t)<<','<<(first.eval(0)==t)<<'\\n';
 }
 }
}
'''
Path('multi.cpp').write_text(s)
