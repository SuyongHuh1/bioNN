#include "net.hpp"
int main(){
 cout<<"d,seed,t,repair,split,rule,mode,need,fix,hurt,edits,exact,pool,contains,perfect\n";
 for(int D:{8,12,20})for(int seed=7400;seed<7480;seed++){
 int Q=(D-4)*96;mt19937 g(100000*D+seed);Net n(D,g);vector<Row> h(D+1),old(D+1),alt(D+1);
 vector<int> idx(256);iota(idx.begin(),idx.end(),0);shuffle(idx.begin(),idx.end(),g);
 B test,v,u;for(int i=128;i<256;i++)test.set(idx[i]);for(int i=0;i<64;i++){v.set(idx[i]);u.set(idx[i+64]);}
 Row orig=n.run(n.init,old);
 for(int t=0;t<8;t++){
 int hidden=g()%Q;S teacher=n.init;toggle(teacher,hidden);Row target=n.run(teacher,alt);
 B bad=err(target,orig);if((bad&test).none()||(bad&~test).none())continue;
 int cues[512],trial[512];for(int i=0;i<512;i++){cues[i]=idx[g()%128];trial[i]=g()%Q;}
 for(int repair:{0,1})for(int split:{0,1})for(int rule:{0,1,2}){
 // reference is always original, only repair has a physical change
 auto &cur=repair?alt:old;
 auto delta=[&](int l,int j){return abs(int((old[l][j]&v).count())-int((cur[l][j]&(split?u:v)).count()));};
 vector<int> pool;
 for(int i=0;i<Q/8;i++){int p=delta(i/12+1,i%12);if(rule==0)for(auto j:n.src[i])p-=delta(i/12,j);if(rule==2){p*=8;for(auto j:n.src[i])p-=delta(i/12,j);}if(p>0)pool.push_back(i);}
 bool hit=find(pool.begin(),pool.end(),hidden/8)!=pool.end();
 S start=repair?teacher:n.init,goal=repair?n.init:teacher;auto &label=repair?orig:target;
 vector<int> times;
 for(int mode:{0,2}){
 mt19937 pick(seed*120+t);S s=start;int edits=0;B wrong=bad;
 if(mode==1||mode==2)for(int j=0;j<512;j++){
 if(!wrong[cues[j]])continue;
 if(mode==2&&pool.empty())break;
 int q=trial[j];
 if(mode==2){times.push_back(j);q=8*pool[pick()%pool.size()]+q%8;}
 toggle(s,q);wrong=err(n.run(s,h),label);edits++;}
 if(mode==3){for(int j:times){toggle(s,trial[j]);edits++;}wrong=err(n.run(s,h),label);}
 cout<<D<<','<<seed<<','<<t<<','<<repair<<','<<split<<','<<rule<<','<<mode<<','<<(bad&test).count()<<','<<(bad&~wrong&test).count()<<','<<(~bad&wrong&test).count()<<','<<edits<<','<<(s==goal)<<','<<pool.size()<<','<<hit<<','<<(wrong&test).none()<<'\n';
 }
 }
 }
 }
}
