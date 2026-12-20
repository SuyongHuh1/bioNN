#include<bits/stdc++.h>
using namespace std;
using V=array<float,112*8>;
struct Edge{int j,d;};
struct Net{Edge e[128][8];int sign[128],th[128],idx[128],port[128],pat[2][2][8];
Net(int s,int sc){
 mt19937 g(77890+s),h(93200+s),gen(180000+s),dl(851000+s),u(71923+s);
 iota(idx,idx+128,0);
 int p[128];iota(p,p+128,0);
 for(int i=0;i<128;i+=16){
 shuffle(p+i,p+i+16,g);fill(th+i,th+i+8,2);fill(th+i+8,th+i+16,4);shuffle(th+i,th+i+16,h);}
 for(int i=0;i<128;i++){
 sign[p[i]]=i%16<2?-1:1;
 int a[32],n=0;for(int j=0;j<128;j++){int d=abs(i-j);if(i!=j&&min(d,128-d)<=16)a[n++]=j;}
 for(int k=0;k<8;k++){swap(a[k],a[k+gen()%(32-k)]);e[i][k]={a[k],1+int(dl()%3)};}
 }
 if(sc)shuffle(idx,idx+128,u);
 for(int i=0;i<128;i++)port[idx[i]]=i;
 for(int k=0;k<2;k++)for(int t=0;t<2;t++){
 int *a=pat[t][k];for(int i=0;i<8;i++)a[i]=i%2;
 do{shuffle(a,a+8,u);}while(t&&inner_product(a,a+8,pat[0][k],0)!=2);
 }
}};
struct State{
 int x[4][128]={},t=0;float h[128]={},f[128][8]={},s[128][8]={};
 void clear(){memset(x,0,sizeof x);memset(h,0,sizeof h);t=0;}
 void rest(int ticks){clear();float a=exp2f(-ticks/64.f),b=exp2f(-ticks/512.f);
 for(int i=0;i<128;i++)for(int k=0;k<8;k++){f[i][k]*=a;s[i][k]*=b;}}
 void step(const Net&n,int mode,int task,int cue,int target,bool clamp,bool learn,int drop=-1){
 int *y=x[t%4];
 for(int i=0;i<128;i++){
 int p=n.port[i];if(clamp&&p<16){int l=p%2,r=l?target:cue;
 y[i]=r>=0&&((n.pat[task][l][p/2]^r)!=0)&&!(l==0&&p/2==drop);}
 else{
 float sum=0;
 for(int k=0;k<8;k++){auto e=n.e[i][k];if(x[(t+4-e.d)%4][e.j]){
 float w=1;if(mode==2)w+=.70f*f[i][k];if(mode==3)w+=.70f*s[i][k];if(mode==4)w+=.35f*(f[i][k]+s[i][k]);
 sum+=n.sign[e.j]*w;}}
 y[i]=sum+(mode==1?1.25f*h[i]:0)>=n.th[i]-.5f;}
 if(learn&&mode>=2)for(int k=0;k<8;k++){
 auto e=n.e[i][k];int a=x[(t+4-e.d)%4][e.j];float z=n.sign[e.j]*(2*a-1);
 float &v=f[i][k],&b=s[i][k];v*=.989228013f;b*=.9986471129f;
 if(y[i]){v+=.18f*(z-v);b+=.025f*(z-b);}
 }
 h[i]+=.25f*(y[i]-h[i]);}
 t++;}
};
V response(State st,const Net&n,int m,int task,bool partner,bool partial=false){
 V v={};
 for(int b=0;b<2;b++){
 State u=st;int drop=-1;
 if(partial)for(int j=0;j<8;j++)if(n.pat[task][0][j]^b){drop=j;break;}
 for(int t=0;t<10;t++){
 u.step(n,m,task,partner?-1:b,partner?b:-1,t<6,false,drop);
 if(t>=2)for(int i=16;i<128;i++)v[(t-2)*112+i-16]+=(1-2*b)*u.x[(u.t-1)%4][n.idx[i]];}
 }return v;}
double dot(const V&a,const V&b){return inner_product(a.begin(),a.end(),b.begin(),0.);}
double cosi(const V&a,const V&b){return dot(a,b)/sqrt(max(1.,dot(a,a)*dot(b,b)));}
void block(State&u,const Net&n,int m,int task,int rev,int order){
 for(int i=0;i<2;i++)for(int t=0;t<12;t++)u.step(n,m,task,i^order,i^order^rev,t<6,true);
}
int main(int argc,char**argv){
 int id=atoi(argv[1]),lo=atoi(argv[2]),hi=atoi(argv[3]);
 ofstream out("r"+to_string(lo)+"_"+to_string(id)+".csv");
 out<<"seed,sc,mode,rep,condition,align,win,alive,margin,template,delta\n";
 for(int seed=lo+id;seed<hi;seed+=8)for(int sc:{0,1}){
 Net n(seed,sc);mt19937 g(55500+seed);int order[32];for(int &i:order)i=g()%2;
 State blank;
 V T[2]={response(blank,n,0,0,true),response(blank,n,0,1,true)};
 for(int m=0;m<5;m++){
 State u[2];
 auto measure=[&](State *a,int rep,string name,int rest,int task=0,bool partial=false){
 V v[2];double score=0,win=0,alive=0,margin=0;
 for(int b=0;b<2;b++){
 State z=a[b];if(rest>=0)z.rest(rest);
 v[b]=response(z,n,m,task,false,partial);double val=(1-2*b)*cosi(v[b],T[task]);
 score+=val/2;win+=val>0?.5:val==0?.25:0;alive+=(dot(v[b],v[b])>0)*.5; margin+=val*sqrt(dot(v[b],v[b])*dot(T[task],T[task]))/2;
 }
 double delta=0;for(int k=0;k<int(v[0].size());k++)delta+=abs(v[0][k]-v[1][k]);
 if(rest>=0&&m<2)assert(score==0&&delta==0);
 out<<seed<<','<<sc<<','<<m<<','<<rep<<','<<name<<','<<score<<','<<win<<','<<alive<<','<<margin<<','<<(dot(T[task],T[task])>0)<<','<<delta<<'\n';};
 for(int r=1;r<=16;r++){
 for(int b=0;b<2;b++)block(u[b],n,m,0,b,order[r-1]);
 if(r!=1&&r!=4&&r!=16)continue;
 measure(u,r,"live",-1);
 for(int j:{0,64,256,1024})measure(u,r,"rest"+to_string(j),j);
 }
 measure(u,16,"partial",64,0,true);
 State alt[2],sh[2],q[2],task2[2];
 for(int b=0;b<2;b++){
 sh[b]=u[b];mt19937 perm(9000+seed);
 for(int i=0;i<128;i++)for(int k=0;k<8;k++){
 int j=k+perm()%(8-k);swap(sh[b].f[i][k],sh[b].f[i][j]);swap(sh[b].s[i][k],sh[b].s[i][j]);}
 q[b]=u[b];q[b].clear();
 for(int j=0;j<16;j++){
 block(alt[b],n,m,0,b^(j%2),order[j]);block(q[b],n,m,1,b,order[16+j]);block(task2[b],n,m,1,b,order[16+j]);}
 }
 measure(alt,16,"alternating",64);measure(sh,16,"shuffle",64);measure(q,16,"AafterB",64);measure(u,16,"Arest",448);measure(q,16,"BafterA",64,1);measure(task2,16,"Bonly",64,1);
 }
 }
}
