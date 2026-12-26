#include "model.hpp"
int main(int argc,char**v){
 int seed=stoi(v[1]);for(int j=2;j+1<argc;j+=2)P.at(v[j])=atof(v[j+1]);
 vector<int> role(22);for(int j=18;j<22;j++)role[j]=1;
 Net C(seed,22,role);State s=C.s0;vector<int> f;
 mt19937 rng(seed+110);int B[]={8,9,10,11},Y[]={18,19,20,21},late[]={0,0,1,1};
 for(int*p:{B,Y,late})shuffle(p,p+4,rng);
 vector<char> mute(C.N);fill(mute.begin()+384,mute.begin()+576,1);
 auto step=[&](State&z,int i,int t,bool learn,int mode){
   int a=i/2,g=i%2,b=7+14*(late[a]^g);u64 x=0;
   if(t<3){if(mode!=1)x|=1ull<<a;if(mode!=2)x|=1ull<<(12+g);}
   if(learn&&t>=b&&t<b+3)x|=1ull<<B[a];
   if(learn&&t>=b+9&&t<b+12)x|=1ull<<Y[a];
   C.step(z,x,learn,f);
 };
 auto probe=[&](string tag,int mode){
   C.mute=mode==3?&mute:nullptr;
   mt19937 q(seed+743);
   for(int i=0;i<8;i++){
     int n=0,nb=0,ny=0,sil=0;
     for(int k=0;k<12;k++){
       State z=s;z.g.seed(q());for(int t=0;t<50;t++)C.step(z,0,false,f);
       int count[2][8]={};
       for(int t=0;t<38;t++){
         step(z,i,t,false,mode);
         for(int j:f){
           int c=j/48;
           for(int a=0;a<2;a++)for(int d=0;d<2;d++){
             int off=a?18:8,u=t-(7+14*d+9*a);
             if(c>=off&&c<off+4&&u>=-4&&u<=5)count[a][4*d+c-off]++;
           }
         }
       }
       auto win=[&](int a,int c){
         int idx=(late[i/2]^(i%2))*4+c;
         for(int j=0;j<8;j++)if(j!=idx&&count[a][j]>=count[a][idx])return false;
         return true;
       };
       bool hb=win(0,B[i/2]-8),hy=win(1,Y[i/2]-18);
       n+=hb&&hy;nb+=hb;ny+=hy;sil+=*max_element(count[0],count[0]+8)==0;
     }
     cout<<seed<<","<<tag<<","<<mode<<","<<i/2<<","<<i%2<<","<<7+14*(late[i/2]^(i%2))<<","<<B[i/2]<<","<<Y[i/2]<<",12,"<<nb<<","<<ny<<","<<n<<","<<sil<<"\n";
   }
   C.mute=nullptr;
 };
 try{
 for(int j=0;j<200;j++)C.step(s,0,true,f);auto init=s;
 for(int branch=0;branch<2;branch++){
   s=init;mt19937 order(seed+932);
   for(int r=1;r<=(branch?80:40);r++){
     vector<int> o;for(int i=0;i<8;i++)if(!branch||i%2==(r>40))o.push_back(i);
     shuffle(o.begin(),o.end(),order);
     for(int i:o){int L=60+order()%60;for(int t=0;t<L;t++)step(s,i,t,true,0);}
     if(!branch&&r==1)probe("one",0);
     if(!branch&&r==40)for(int k=0;k<4;k++)probe("mix",k);
     if(branch&&(r==40||r==80))probe(r==40?"first":"add",0);
   }
 }
 }catch(Burst&){return 2;}
}
