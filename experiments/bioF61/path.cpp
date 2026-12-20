#include "engine.h"
using clk=chrono::steady_clock;
int main(int argc,char**argv){
 if(argc==1){tiny();return 0;}
 int seed=atoi(argv[1]),type=atoi(argv[2]),rev=atoi(argv[3]),rng=100*seed+2*type+rev;
 string id=to_string(seed)+"_"+to_string(type)+"_"+to_string(rev);
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);prepare(n,base,seed);target=(rev?9:6)+16*(seed%2?9:6);
 Learner z(n,base,22,F,seed);
 ifstream f("../bioF60/confirm/"+id+".A");assert(f);int q;
 while(f>>q){assert(okcell[q/8]);z.flip(q);}
 W init=extract(z.s);
 auto flip=[&](W&w,int q){w[q]=3*n.sign[n.e[q/8][q%8].j]-w[q];};
 auto eval=[&](const W&w){return 255^target^fast(n,w);};
 auto check=[&](const W&w){return 255^target^verify(z,w);};
 int start=check(init),initial=pc(start)*200+margin;
 assert(start==15+16*atoi(argv[4]));
 if(argc==6){cout<<id<<" "<<start<<endl;return 0;}
 auto safe=[](int m){return (m&15)==15;};
 auto gain=[&](int m){return safe(m)?max(0,pc(m)-pc(start)):0;};
 int single[M]={};vector<int> active,first;vector<bitset<176>> arrival(M);
 for(int q:valid){auto e=n.e[q/8][q%8];
 for(int t=e.d;t<22;t++)for(int r=0;r<8;r++)if((x[t+3-e.d][e.j]>>(8*r))&1)arrival[q].set(8*t+r);
 if(arrival[q].any())active.push_back(q);}
 ofstream singles("raw/"+id+".single");
 W w=init;
 for(int q:valid){
 flip(w,q);int m=eval(w);single[q]=m;singles<<q<<" "<<m<<" "<<arrival[q].count()<<"\n";
 if(!arrival[q].any())assert(m==start);
 if(gain(m))assert(check(w)==m);
 flip(w,q);}
 singles.close();
 for(int q:active)if(any_of(active.begin(),active.end(),[&](int p){return q!=p&&q/8==p/8;}))first.push_back(q);
 assert(first.size()>=2&&active.front()/8!=active.back()/8);
 mt19937 g(rng);ofstream pairs("raw/"+id+".pairs");auto ts=clk::now();
 for(int i=0;i<1024&&chrono::duration<double>(clk::now()-ts).count()<60;i++){
 int q=first[g()%first.size()];
 for(int local:{1,0}){int p;do{p=active[g()%active.size()];}while(q==p||int(q/8==p/8)!=local);
 flip(w,q);flip(w,p);int m=eval(w);
 if(gain(m))assert(check(w)==m);
 pairs<<i<<" "<<local<<" "<<q<<" "<<p<<" "<<single[q]<<" "<<single[p]<<" "<<m<<" "<<(n.e[q/8][q%8].j==p/8||n.e[p/8][p%8].j==q/8)<<" "<<(arrival[p]&arrival[q]).count()<<"\n";
 flip(w,q);flip(w,p);}}
 pairs.close();
 for(char mode:string("SNFRPL")){
 g.seed(rng);ofstream out("raw/"+id+"."+mode);
 int cur=start,score=initial,best=start,count=0,accepted=0,steps=0,extra=0,changed=0;
 bool dual=mode=='P'||mode=='L';w=init;
 ts=clk::now();
 while(count<4096&&chrono::duration<double>(clk::now()-ts).count()<60){
 if(count%512==0){w=init;cur=start;score=initial;steps=0;}
 int q=valid[g()%valid.size()],p=-1;
 if(dual){do{p=mode=='L'?8*(q/8)+int(g()%8):valid[g()%valid.size()];}while(q==p);}
 bool lucky=g()%100<2;flip(w,q);if(dual)flip(w,p);
 int m=eval(w),value=200*pc(m)+margin;
 bool allowed=safe(m)||(mode=='R'&&pc(m&15)>=3);
 bool take=allowed&&(mode=='S'?pc(m)>pc(cur):value>=score||(mode!='N'&&lucky));
 out<<q<<" "<<p<<" "<<m<<" "<<take<<"\n";count++;
 if(!take){flip(w,q);if(dual)flip(w,p);continue;}
 cur=m;score=value;accepted++;steps++;
 if(pc(m)>pc(best))best=m;
 if(m==255)break;
 }
 double elapsed=chrono::duration<double>(clk::now()-ts).count();
 out.close();ifstream in("raw/"+id+"."+mode);
 ofstream path("raw/"+id+"."+mode+".path");
 int endmask=start;
 for(int j=0;j<count;j++){
 if(j%512==0){w=init;endmask=start;}
 int q,p,m,take;assert(in>>q>>p>>m>>take);if(!take)continue;
 int l=-1,r=-1;
 if(dual&&cur==255&&j/512==(count-1)/512){
 flip(w,q);l=check(w);flip(w,q);flip(w,p);r=check(w);flip(w,p);extra+=2;}
 flip(w,q);if(dual)flip(w,p);
 assert(check(w)==m);
 endmask=m;
 path<<j<<" "<<q<<" "<<p<<" "<<m<<" "<<l<<" "<<r<<"\n";
 }
 assert(endmask==cur&&check(w)==cur);
 save("raw/"+id+"."+mode+".end",w);
 cout<<id<<","<<mode<<","<<start<<","<<cur<<","<<best<<","<<count<<","<<elapsed<<","<<accepted<<","<<steps<<","<<extra<<endl;
 }}
