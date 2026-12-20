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
 ifstream in("raw/"+id+".csv");string row;
 vector<int> seq;char how='-';
 while(getline(in,row)){replace(row.begin(),row.end(),',',' ');istringstream is(row);string name;char k;int st,en,be,count;
 is>>name>>k>>st>>en>>be>>count;if(en!=255)continue;
 ifstream data("raw/"+id+"."+k+".path");int j,p,m,l,h;seq.clear();bool ok=true;
 while(data>>j>>q>>p>>m>>l>>h)if(j/512==(count-1)/512){
 if(m%16!=15){ok=false;break;}
 if(p>=0){if(l%16!=15&&h%16!=15){ok=false;break;}if(l%16!=15)swap(q,p);}
 seq.push_back(q);if(p>=0)seq.push_back(p);}
 if(ok){how=k;break;}}
 if(how=='-')return 0;
 int calls=0;auto ts=clk::now();
 auto limit=[&](){return calls>=30000||chrono::duration<double>(clk::now()-ts).count()>45;};
 auto test=[&](vector<int> &cand){
 W w=init;for(int v:cand)flip(w,v);calls++;if(eval(w)!=255)return false;
 w=init;for(int v:cand){if(limit())return false;flip(w,v);calls++;if(eval(w)%16!=15)return false;}return true;};
 cout<<how<<" "<<seq.size()<<endl;
 for(int len=seq.size()/2;len>0&&!limit();len/=2){
 for(int j=0;j+len<=int(seq.size())&&!limit();){
 auto cand=seq;cand.erase(cand.begin()+j,cand.begin()+j+len);
 if(test(cand))seq.swap(cand);else j+=len;}}
 cout<<calls<<" "<<seq.size()<<" "<<start<<endl;
 W w=init;int m=start;for(int v:seq){flip(w,v);m=check(w);assert(m%16==15);cout<<v<<" "<<m<<endl;}assert(m==255);
 if(seq.size()==2){flip(w,seq[0]);cout<<"reverse "<<check(w)<<endl;}
}
