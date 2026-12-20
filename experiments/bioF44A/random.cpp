#include "base.h"
constexpr int K=10;
const char *names[K]={"X","Y","V","XY","XV","pivot","Xh","XPlinear","XPproduct","XpastV"};
struct Row{double x[8],p[8],v=0,h=0,pv=0;int y=0;};
struct Stat{
 double fit=0,drop=0,forced=0,transfer=0,transferDrop=0,swap=0;
 void emit(ostream&f,int den){for(double v:{fit,drop,forced,transfer,transferDrop,swap})f<<','<<v/den;f<<'\n';}
};
void assess(double X[28][16],int d,int start,Stat &s){
 double M[4][5]={},avg[16]={},w[16]={};int y[]={1,-1,-1,1};
 for(int j=0;j<d;j++)for(int i=0;i<4;i++)avg[j]+=.25*X[start+i][j];
 for(int i=0;i<4;i++){
 M[i][4]=y[i];M[i][i]=.01;
 for(int k=0;k<4;k++)for(int j=0;j<d;j++)M[i][k]+=(X[start+i][j]-avg[j])*(X[start+k][j]-avg[j]);
 }
 for(int i=0;i<4;i++){
 double p=M[i][i];assert(p>0);for(int j=i;j<5;j++)M[i][j]/=p;
 for(int k=0;k<4;k++)if(i!=k){double r=M[k][i];for(int j=i;j<5;j++)M[k][j]-=r*M[i][j];}
 }
 for(int k=0;k<4;k++)for(int j=0;j<d;j++)w[j]+=M[k][4]*(X[start+k][j]-avg[j]);
 auto score=[&](int a,int b){double r=0;
 for(int i=a;i<b;i++){
 double z=0;for(int j=0;j<d;j++)z+=w[j]*(X[i][j]-avg[j]);
 z*=y[i%4];r+=abs(z)<1e-7?.5:z>0;
 }return r/(b-a);};
 if(!start){s.fit+=score(0,4);s.drop+=score(4,20);}
 else{s.forced+=.5*score(start,start+4);s.transfer+=.5*score(0,4);
 s.transferDrop+=.5*score(4,20);s.swap+=.5*score(44-start,48-start);}
}
int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream f("random"+to_string(id)+".csv");
 f<<"seed,gap,phase,feature,fit,drop,forced,transfer,transferDrop,swap\n";
 for(int start:{13000,14000})for(int seed=start+id;seed<start+512;seed+=8)for(int gap:{0,8}){
 Net n(seed,0);bool skip[8][8]={};mt19937 g(seed+52590);
 for(int j=0;j<8;j++){int m=0;int p[8];iota(p,p+8,0);shuffle(p,p+8,g);
 for(auto e:n.e[2*j+1])m+=(e.j<16&&e.j%2);
 for(int r=0;r<m;r++)skip[j][p[r]]=true;}Stat stats[2][K]={};Row R[8][8][28]={};
 for(int i=0;i<28;i++){
 Net m=n; State u;int h=(i%4)/2,b=i%2,k=i<20?i/4:0;
 if(k)for(int j=0;j<8;j++)if((m.pat[0][0][j]^b)&&!--k){m.pat[0][0][j]^=1;break;}
 double hist[8][8]={};
 for(int t=-4-gap;t<10;t++){
 for(int j=0;j<8;j++){
 int o=2*j+1;Row a;a.h=u.h[o];
 for(int r=0;r<8;r++){
 auto e=n.e[o][r];a.x[r]=skip[j][r]?0:u.x[(u.t+4-e.d)%4][e.j];a.v+=n.sign[e.j]*a.x[r];
 a.p[r]=hist[j][r];a.pv+=n.sign[e.j]*a.p[r];hist[j][r]+=.25*(a.x[r]-hist[j][r]);
 }
 a.y=a.v>=n.th[o]-.5;if(t>=2)R[t-2][j][i]=a;
 }
 if(t<0)u.step(m,3,1,h,-1,t<-gap,false);
 else u.step(m,3,0,b,i<20?-1:h^b^(i>=24),t<6,false,-2);
 }}
 for(int t=0;t<8;t++)for(int j=0;j<8;j++)for(int mode=0;mode<K;mode++){
 double X[28][16]={};int d=mode==0?8:mode<=2?1:16;
 for(int i=0;i<28;i++){
 auto &a=R[t][j][i];if(mode==1||mode==2){X[i][0]=mode==1?a.y:a.v;continue;}
 for(int r=0;r<8;r++){
 double x=X[i][r]=a.x[r],z=0;
 switch(mode){
 case 3:z=x*a.y;break;case 4:z=x*a.v;break;
 case 5:z=(a.v-x*n.sign[n.e[2*j+1][r].j]>=n.th[2*j+1]-.5)!=a.y;break;
 case 6:z=x*a.h;break;case 7:z=a.p[r];break;case 8:z=x*a.p[r];break;case 9:z=x*a.pv;break;
 }X[i][8+r]=z;
 }}
 for(int s:{0,20,24})assess(X,d,s,stats[t/4][mode]);
 }
 for(int p:{0,1})for(int k=0;k<K;k++){f<<seed<<','<<gap<<','<<p<<','<<names[k];stats[p][k].emit(f,32);}
 }}
