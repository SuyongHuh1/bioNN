#include "gen.hpp"
// rule family: f(w,k,p,q,...) evaluated via small functor set
double T[7][8][8][8][2][2][2]; // env, L,a,M,e,f, direct
struct St{int age[3]={9,9,9},span[3]={9,9,9},bit[3]={},last[3]={-1,-1,-1};};
template<class F>void play(const S&s,const int*role,F f){
  St z;for(int k=0;k<1635;k++){int p=s.x[k],y=s.w[k]>>role[p]&1;for(int&a:z.age)a=min(9,a+1);
    bool e=z.last[p]>=0&&y!=z.last[p];int L=z.age[p];f(z,p,y,L,e,k);z.span[p]=L;z.age[p]=0;z.bit[p]=e;z.last[p]=y;}}
int main(){
  int envs[]={1,2,3,4,5,0};
  for(int env:envs)for(int s=10000;s<14000;s++){auto d=make(s,env);int role[3]={0,1,2};
    play(d,role,[&](St&z,int p,int y,int L,bool e,int k){if(k>=1539)return;for(int q=0;q<3;q++)if(q!=p&&z.last[q]>=0&&L<8&&z.age[q]<8&&z.span[q]<8)
      T[env][L][z.age[q]][z.span[q]][e][z.bit[q]][p==1||q==1]++;});}
  // R0 table own env, R1 mixed table, R2.. hand rules
  const int NR=12;const char*rn[NR]={"LLR own env","LLR mixed","LLR mixed chg","change-coinc exp","cc2 |d|<=1","cc3 overlap","cc4","epoch","epoch1","epoch2","-","-"};
  auto llr=[&](int env,int L,int a,int M,int e,int f){double A=0,B=0,sA=0,sB=0;
    for(int v:envs)if(env<0||v==env){auto&t=T[v][L][a][M];A+=t[e][f][1];B+=t[e][f][0];for(int i=0;i<4;i++){sA+=t[i/2][i%2][1];sB+=t[i/2][i%2][0];}}
    return log((A+2)/(sA+8)/((B+2)/(sB+8)));};
  static double LT[8][8][8][8][2][2];for(int v=0;v<8;v++)for(int i=0;i<512;i++)for(int j=0;j<4;j++)LT[v][i/64][i/8%8][i%8][j/2][j%2]=llr(v==7?-1:v,i/64,i/8%8,i%8,j/2,j%2);
  for(int env:envs){double one[NR]={},both[NR]={},thr[NR]={};int NS=2000;
   for(int s=0;s<NS;s++){auto d=make(s,env);bool c[NR][3];
    for(int mid=0;mid<3;mid++){int role[3];role[mid]=1;role[(mid+1)%3]=0;role[(mid+2)%3]=2;double w[NR][3]={};
      // epoch rule state: before-symbols, which seen
      int ref[3]={-1,-1,-1};int cur[3]={-1,-1,-1};
      play(d,role,[&](St&z,int p,int y,int L,bool e,int k){
        for(auto&r:w)for(double&v:r)v*=2047/2048.;
        for(int q=0;q<3;q++)if(q!=p&&z.last[q]>=0){int i=E(p,q),a=z.age[q],M=z.span[q];bool f=z.bit[q];
          if(L<8&&a<8&&M<8){double v=LT[env][L][a][M][e][f];w[0][i]+=v;v=LT[7][L][a][M][e][f];w[1][i]+=v;if(e||f)w[2][i]+=v;}
          int dl=abs(L-a-M);
          if(L<9&&M<9&&(e||f)){double g=exp2(-.5*(a+dl));w[3][i]+=g*(e==f?1:-.5);if(a<=2&&dl<=1)w[4][i]+=e==f?1:-.5;
            double ov=double(max(0,min(L,a+M)-a))/max(L,a+M);w[5][i]+=ov*ov*(e==f?1:-.5);w[6][i]+=ov*ov*ov*(e==f?1:-.5);}
        }
        // epoch: cur[] symbols seen since boundary; flip relative to cur closes epoch
        if(cur[p]>=0&&cur[p]!=y){ // contradiction -> new epoch starts here
          for(int a=0;a<3;a++){if(cur[a]>=0)ref[a]=cur[a];else ref[a]=-1;cur[a]=-1;}
        }
        if(cur[p]<0){cur[p]=y;
          for(int q=0;q<3;q++)if(q!=p&&cur[q]>=0&&ref[q]>=0&&ref[p]>=0){int i=E(p,q);bool a=cur[p]!=ref[p],b=cur[q]!=ref[q];
            w[7][i]+=a==b?1:-1;if(a||b)w[8][i]+=a==b?1:-1; if(a||b)w[9][i]+=a==b?1:-.5;}}
      });
      int a=E(mid,(mid+1)%3),b=E(mid,(mid+2)%3),q=3-a-b;
      for(int r=0;r<NR;r++){c[r][mid]=min(w[r][a],w[r][b])>w[r][q];thr[r]+=(w[r][a]>0&&w[r][b]>0&&w[r][q]<=0)/3.;}}
    for(int r=0;r<NR;r++){one[r]+=(c[r][0]+c[r][1]+c[r][2])/3.;both[r]+=(c[r][0]*c[r][1]+c[r][1]*c[r][2]+c[r][0]*c[r][2])/3.;}}
   printf("%s\n",en[env]);for(int r=0;r<10;r++)printf("  %-18s rel one %.3f both %.3f  thr0 one %.3f\n",rn[r],one[r]/NS,both[r]/NS,thr[r]/NS);}
}
