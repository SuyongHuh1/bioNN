#include<bits/stdc++.h>
using namespace std;
using U=uint16_t;
using S=__uint128_t;
struct Result{U value,unst;};
inline U cell(U a,U b,U c,U d){return (a&b)|(c&d)|((a|b)&(c|d));}
int dim;
inline int bad(Result r,int t){return (r.value^t)|r.unst;}
inline bool depends(int f){
 for(int j=0;j<4;j++){bool d=false;for(int i=0;i<16;i++)d|=((f>>i)^(f>>(i^(1<<j))))&1;if(!d)return false;}return true;}
struct Trace{U v[43][32];};
inline Result simulate(S s,Trace* tr=nullptr){
 U x[33]={},z=0,d=0;U pol[32][4];
 for(int i=0;i<dim;i++)for(int j=0;j<4;j++)pol[i][j]=-int((s>>(4*i+j))&1);
 for(int k=1;k<=dim+10;k++){
 U p=k<=4?0xaaaa:k<=8?0xf0f0:0,q=k<=4?0xcccc:k<=8?0xff00:0;
 for(int i=dim-1;i>=0;i--)x[i]=cell(p^pol[i][0],q^pol[i][1],(i?x[i-1]:0)^pol[i][2],x[i]^pol[i][3]);
 if(tr)copy_n(x,dim,tr->v[k]);
 if(k==dim+5)z=x[dim-1];if(k>dim+5)d|=z^x[dim-1];
 }
 return {z,d};}
inline S toggle(S s,int j){return s^(S(1)<<j);}
inline int eligible(S s,int j,int row,Trace &a,Trace &b){
 int r=j/4+1;if(r>=dim)return 0;
 int mask=0;for(int k=2;k<=dim+10;k++){
 if(!((a.v[k-1][r-1]^b.v[k-1][r-1])>>row&1))continue;
 int sum=0,x[4]={k<=4?row&1:k<=8?row>>2&1:0,k<=4?row>>1&1:k<=8?row>>3&1:0,a.v[k-1][r-1]>>row&1,a.v[k-1][r]>>row&1};
 for(int h=0;h<4;h++){x[h]^=int((s>>(4*r+h))&1);sum+=x[h];}
 if((sum==2&&x[2])||(sum==1&&!x[2]))for(int h:{0,1,3})if(x[h]==x[2])mask|=1<<h;
 }
 return mask;
}
Result table[65536];Trace cacheT[65536];
inline Result eval(S s){return dim==4?table[int(s)]:simulate(s);}
inline int select(int mask,unsigned u){
 int k=u%__builtin_popcount(mask);while(k--)mask&=mask-1;return __builtin_ctz(mask);}
void trial(int task,int rep,S init,int mode,int rule,int budget,ofstream&f){
 mt19937 g(23000000+task*32+rep);g();mt19937 h(71939+task*73+rep);
 S s=init;int used=0,changes=0,eligibleN=0,pairs=0,success=0,both=0,accepted=0,fix=0;
 Result cur=eval(s);
 while(used<budget){
 int row=g()%16;used++;
 if(!(bad(cur,task)>>row&1))continue;
 S before=s;Result old=cur;bool solved=false;
 int span=rule>=2?4:1;
 // mode 0,rule 0 is an AA-style single edit; modes have same query accounting
 for(int k=0;k<span&&used<budget;k++){
 int j=g()%(4*dim),src=j/4;unsigned choice=h(),coin=h(),which=h();
 S a=toggle(s,j),candidate=a;changes++;
 bool pair=mode&&coin%2;
 int j2=-1;
 if(pair){
 pairs++;int r=src==dim-1?src-1:src+1;
 if(mode==1)r=(src+1+which%(dim-1))%dim;
 int mask=0;
 if(mode>=3&&src<dim-1){
 int bRow=mode==3?row:(row+1)%16;
 if(dim==4)mask=eligible(s,j,bRow,cacheT[int(s)],cacheT[int(a)]);
 else{Trace t1,t2;simulate(s,&t1);simulate(a,&t2);mask=eligible(s,j,bRow,t1,t2);}
 eligibleN+=mask!=0;}
 j2=4*r+(mask?select(mask,choice):choice%4);
 candidate=toggle(a,j2);changes++;
 }
 auto next=eval(candidate);used++;solved=!(bad(next,task)>>row&1);
 if(pair&&solved){success++;both+=((bad(eval(a),task)>>row&1)&&(bad(eval(toggle(s,j2)),task)>>row&1));}
 s=candidate;cur=next;
 if(solved){fix++;break;}
 }
 if(!solved&&(rule==1||rule==2)){s=before;cur=old;}else accepted+=s!=before;
 }
 int e=bad(cur,task);
 f<<dim<<','<<task<<','<<rep<<','<<mode<<','<<rule<<','<<budget<<','<<!e<<','<<16-__builtin_popcount(e)<<','<<changes<<','<<pairs<<','<<eligibleN<<','<<success<<','<<both<<','<<accepted<<','<<fix<<'\n';
}
string head="depth,task,rep,mode,rule,budget,all,correct,edits,pairs,eligible,pairFix,needBoth,accepted,fix\n";
